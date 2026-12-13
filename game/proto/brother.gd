class_name Brother
extends CharacterBody3D
## أخ: يتحكم فيه اللاعب، أو يتبع أخاه، أو ينتظر مكانه، أو يمسك يد أخيه.
## الإحساس: تسارع وتباطؤ قصيران (جسد له وزن لا مؤشر)، سرعة تتدرج مع ميلان العصا،
## وسرعة الأنيميشن = السرعة الفعلية (لا انزلاق أقدام).

const GRAV := 18.0
const ACCEL := 0.12  # ثوانٍ للوصول للسرعة الكاملة
const DECEL := 0.09
var who := "ghanim"
var height := 1.8
var walk := 3.0     # ميلان متوسط
var jog := 4.6      # ميلان كامل
var run := 6.4      # جري المطاردة / Shift
var stride_walk := 1.5  # م/ث عند سرعة أنيميشن 1
var stride_run := 3.2
var active := false
var follow_target: Brother = null
var goto_pos = null  # الأخ غير النشط يمشي بنفسه لنقطة (يتموضع للمسك، يروح للعربة…)
var goto_speed := 3.0
static var use_hull := false
var walk_guard := Callable()  # المرحلة تخبر الأخ الذكي أين لا يمشي (ماء، حافة)
var hold_target: Brother = null  # ممسك بيد أخيه: يلتصق بجانبه
var hold_side := 1.0
var input_dir := Vector2.ZERO
var running := false
var chase_boost := false
var speed_mult := 1.0  # الخوف يبطئ صخر
var carry_mult := 1.0  # حمل ثقيل (تمثال الفصل 7)
## أثر الأقدام: الأخ التابع يمشي على طريق أخيه (مفتوح أكيداً) بدل خط مستقيم يصدم الجدار
signal stuck
var trail: Array[Vector3] = []
var _crumb = null
var path_fn := Callable()  # (من، إلى) -> طريق مشي من خريطة المستوى: يعرف الأرض من الجدار
var _gnext = null
var _gnext_t := 0.0
var _crumb_t := 0.0
var _stuck_t := 0.0
var _stuck_p := Vector3.ZERO
var _ai_jump := false
var pivot := Node3D.new()
var placeholder: Array[Node3D] = []
var anim: AnimationPlayer = null
var model: Node3D = null
var skeleton: Skeleton3D = null
var hand_marker := Marker3D.new()  # نقطة التقاء اليدين
var arm_mod: LookAtModifier3D = null
var dust: CPUParticles3D
var _turn_dust := 0.0
# قفز وحمل ورمي ومسك
var jump_v := 5.6
var want_jump := false
var carrying: Node3D = null
var ready_pose := false  # ينتظر شيئاً طائراً ليمسكه
var look_at_pos = null   # الأخ الذي لا تتحكم فيه يلتفت لما يهمه (أخوه، أو شيء طائر)
var scared := false
var _air_t := 0.0
# مساعدات خفية (Celeste وأمثالها): اللعبة تحكم بما يراه اللاعب لا بالبكسل
const COYOTE := 0.10      # تقدر تقفز بعد ما تطلع من الحافة بعُشر ثانية
const JUMP_BUFFER := 0.12  # ضغطة القفز قبل الهبوط بقليل لا تضيع
const EDGE_PROBE := 0.32   # الحافة اللاصقة: الماشي ببطء يقف عند الحافة، والراكض يقفز منها
var _since_floor := 0.0
var _jump_buf := 0.0
var _jumped := false
var edge_hold := true
var _oneshot := ""
var carry_anchor := Marker3D.new()
const LOOPS := ["idle", "walk", "run", "carry_idle", "carry_walk", "ready", "push", "fall", "scared"]

const OUTLINE_SHADER := """
shader_type spatial;
render_mode unshaded, cull_front, depth_draw_opaque;
uniform vec4 color : source_color = vec4(0.04, 0.03, 0.07, 1.0);
uniform float grow = 0.022;
void vertex() { VERTEX += NORMAL * grow; }
void fragment() { ALBEDO = color.rgb; }
"""


func setup(name_: String, h: float, color: Color) -> void:
	who = name_
	height = h
	if name_ == "sakhr":  # صخر: خطوته أقصر، وأخف فيقفز أعلى (1.10 م مقابل 0.81: سور 0.9 م بوابة بينهما)
		stride_walk = 0.95
		stride_run = 2.1
		jump_v = 6.3
	else:
		jump_v = 5.4
	var col := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.32
	cap.height = h
	col.shape = cap
	col.position.y = h / 2.0
	add_child(col)
	add_child(pivot)
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	var body := MeshInstance3D.new()
	var cm := CapsuleMesh.new()
	cm.radius = 0.32
	cm.height = h
	body.mesh = cm
	body.position.y = h / 2.0
	body.material_override = m
	pivot.add_child(body)
	placeholder.append(body)
	_make_dust()


func _make_dust() -> void:
	dust = CPUParticles3D.new()
	dust.emitting = false
	dust.amount = 10
	dust.lifetime = 0.45
	dust.one_shot = false
	dust.explosiveness = 0.0
	dust.direction = Vector3(0, 1, 0)
	dust.spread = 70
	dust.initial_velocity_min = 0.3
	dust.initial_velocity_max = 0.8
	dust.gravity = Vector3(0, -0.6, 0)
	dust.scale_amount_min = 0.7
	dust.scale_amount_max = 1.3
	var q := BoxMesh.new()
	q.size = Vector3(0.07, 0.07, 0.07)
	var dm := StandardMaterial3D.new()
	dm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dm.vertex_color_use_as_albedo = true
	dm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	q.material = dm
	dust.mesh = q
	var g := Gradient.new()
	g.set_color(0, Color(0.78, 0.66, 0.5, 0.7))
	g.set_color(1, Color(0.5, 0.42, 0.35, 0.0))
	dust.color_ramp = g
	dust.position.y = 0.05
	add_child(dust)


## يبدّل الكبسولة بالمجسم ثلاثي الأبعاد المتحرك: تظليل متدرج (toon) + حدود داكنة بقشرة مقلوبة.
func set_model(path: String, natural_h := 0.0) -> void:
	for n in placeholder:
		n.visible = false
	model = load(path).instantiate()
	model.rotation.y = PI  # المجسم يواجه +Z، والأخ يمشي نحو -Z
	if natural_h > 0.0:
		var k := height / natural_h
		model.scale = Vector3(k, k, k)
	pivot.add_child(model)
	var outline := ShaderMaterial.new()
	outline.shader = Shader.new()
	outline.shader.code = OUTLINE_SHADER
	for mi in model.find_children("*", "MeshInstance3D", true, false):
		var mesh: Mesh = (mi as MeshInstance3D).mesh
		for si in mesh.get_surface_count():
			var m := StandardMaterial3D.new()
			var orig = mesh.surface_get_material(si)
			if orig is BaseMaterial3D and orig.albedo_texture != null:
				# الرسمة الأصلية ملفوفة على المجسم: بكسلات صريحة بلا تنعيم
				m.albedo_texture = orig.albedo_texture
				m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
			else:
				m.vertex_color_use_as_albedo = true
			m.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
			m.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
			m.roughness = 1.0
			# تفاصيل الوجه (عيون، حواجب، فم) بلا حدّ أسود، وإلا صارت العيون نظارات
			# الحدود الآن تُحسب من عمق الصورة (render/pixel_outline.gdshader): لا قشرة سوداء منفوخة
			if use_hull and not (orig != null and orig.resource_name.contains("noline")):
				m.next_pass = outline
			(mi as MeshInstance3D).set_surface_override_material(si, m)
		(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var aps := model.find_children("*", "AnimationPlayer", true, false)
	if aps.size() > 0:
		anim = aps[0]
		for a in anim.get_animation_list():
			anim.get_animation(a).loop_mode = Animation.LOOP_LINEAR if a in LOOPS or not anim.has_animation("throw") else Animation.LOOP_NONE
		anim.play("idle")
		anim.animation_finished.connect(func(_n): _oneshot = "")
	var sks := model.find_children("*", "Skeleton3D", true, false)
	if sks.size() > 0:
		skeleton = sks[0]
		arm_mod = LookAtModifier3D.new()
		arm_mod.forward_axis = SkeletonModifier3D.BONE_AXIS_PLUS_Y
		arm_mod.influence = 0.0
		skeleton.add_child(arm_mod)
	add_child(hand_marker)
	carry_anchor.position = Vector3(0, height * 0.62, -0.38)  # أمام الصدر
	pivot.add_child(carry_anchor)


## حركة لمرة واحدة (رمي، مسك، نداء) تغلب الحركة العادية حتى تنتهي.
func play_once(n: String, speed := 1.0) -> void:
	if anim == null or not anim.has_animation(n):
		return
	_oneshot = n
	anim.play(n, 0.06, speed)


## مسك اليد: الذراع الأقرب للأخ تمتد نحو نقطة بينهما على ارتفاع اليد.
func set_holding(partner: Brother, on: bool) -> void:
	if arm_mod == null or skeleton == null:
		return
	if on:
		var best := ""
		var bd := 1e9
		for bn in ["upper_arm.L", "upper_arm.R"]:
			var i := skeleton.find_bone(bn)
			if i < 0:
				continue
			var gp: Vector3 = skeleton.global_transform * skeleton.get_bone_global_pose(i).origin
			var d := gp.distance_to(partner.global_position + Vector3(0, partner.height * 0.5, 0))
			if d < bd:
				bd = d
				best = bn
		if best != "":
			arm_mod.bone_name = best
			arm_mod.target_node = arm_mod.get_path_to(hand_marker)
	create_tween().tween_property(arm_mod, "influence", 0.75 if on else 0.0, 0.25)


func _animate() -> void:
	if anim == null:
		return
	var hs := Vector2(velocity.x, velocity.z).length()
	if _oneshot != "" and anim.is_playing() and anim.current_animation == _oneshot:
		return
	var want := "idle"
	var spd := 1.0
	var c := "carry_" if carrying != null else ""
	if not is_on_floor() and _air_t > 0.08:
		want = "fall" if _air_t > 0.9 else "jump"
		if want == "jump" and anim.current_animation == "jump":
			return  # تبقى على وضعية التكوّر حتى الهبوط
		if want == "jump":
			anim.play("jump", 0.05)
			return
	elif hs > 0.25:
		if hs > 2.6 * (height / 1.8) and c == "":
			want = "run"
			spd = hs / stride_run
		else:
			want = c + "walk"
			spd = hs / stride_walk
	elif ready_pose and carrying == null:
		want = "ready"
	elif scared and carrying == null:
		want = "scared"
	else:
		want = c + "idle"
	if not anim.has_animation(want):
		want = "walk" if hs > 0.25 else "idle"
	if anim.current_animation != want:
		anim.play(want, 0.15)
	anim.speed_scale = clampf(spd, 0.4, 2.6) if want.ends_with("walk") or want == "run" else 1.0


## هل أمامي فراغ (حافة أعلى من 0.6 م)؟ الراكض بسرعة كاملة لا يُوقف: يقفز من الحافة عمداً.
func _edge_ahead() -> bool:
	var hv := Vector3(velocity.x, 0, velocity.z)
	if hv.length() < 0.2 or hv.length() > jog * 0.97:
		return false
	var space := get_world_3d().direct_space_state
	# مسباران: شق صغير بين بلاطتين ليس حافة، الحافة فراغ عند الاثنين
	for d: float in [EDGE_PROBE, EDGE_PROBE + 0.3]:
		var from := global_position + hv.normalized() * d + Vector3(0, 0.3, 0)
		var q := PhysicsRayQueryParameters3D.create(from, from + Vector3(0, -0.95, 0))
		q.exclude = [get_rid()]
		if not space.intersect_ray(q).is_empty():
			return false
	return true


func _flat_d(p: Vector3) -> float:
	return Vector2(p.x - global_position.x, p.z - global_position.z).length()


## خط مفتوح من صدري إلى النقطة؟ (لا جدار بيننا)
func _clear(p: Vector3) -> bool:
	var space := get_world_3d().direct_space_state
	var ex := [get_rid()]
	if follow_target:
		ex.append(follow_target.get_rid())
	for h: float in [0.45, 1.1]:
		var q := PhysicsRayQueryParameters3D.create(global_position + Vector3(0, h, 0), p + Vector3(0, h, 0))
		q.exclude = ex
		if not space.intersect_ray(q).is_empty():
			return false
	return true


## النقطة التالية على طريق الخريطة نحو الهدف (null إذا ما فيه طريق كامل يوصل)
func _nav_next(goal: Vector3):
	if not path_fn.is_valid():
		return null
	var pth: PackedVector3Array = path_fn.call(global_position, goal)
	if pth.size() < 2:
		return null
	var last := pth[pth.size() - 1]
	if Vector2(last.x - goal.x, last.z - goal.z).length() > 1.0 or absf(last.y - goal.y) > 0.8:
		return null  # الطريق ما يوصل (يحتاج قفزة أو مسدود): نرجع لأثر الأخ
	for k in range(1, pth.size()):
		if _flat_d(pth[k]) > 0.4:
			return pth[k]
	return last


## أحدث نقطة من أثر أخي أقدر أوصلها مباشرة
func _visible_crumb():
	var tr: Array[Vector3] = follow_target.trail
	var i := tr.size() - 1
	var step := 1 if tr.size() < 60 else 3
	var checks := 0
	while i >= 0 and checks < 50:
		if _clear(tr[i]):
			return tr[i]
		i -= step
		checks += 1
	return null


## السرعة المطلوبة من ميلان العصا: منطقة ميتة، ثم مشي متدرج، ثم هرولة عند الميلان الكامل.
func _speed_for(tilt: float) -> float:
	if tilt < 0.18:
		return 0.0
	if running or (chase_boost and tilt > 0.6):  # المطاردة: ادفع العصا للآخر = جري
		return run
	if tilt > 0.8:
		return jog
	return lerpf(1.0, walk, inverse_lerp(0.18, 0.8, tilt))


func _physics_process(delta: float) -> void:
	var dir := Vector3.ZERO
	var spd := 0.0
	var face := Vector3.ZERO
	if hold_target != null and not active:
		# ملتصق بجانب أخيه: يمشي معه خطوة بخطوة
		var side := hold_target.pivot.global_basis.x * hold_side
		var spot := hold_target.global_position + side * 0.72
		var to := spot - global_position
		to.y = 0
		var want := to * 9.0
		var lead_v := Vector3(hold_target.velocity.x, 0, hold_target.velocity.z)
		want = (lead_v + want).limit_length(run + 1.0)
		velocity.x = want.x
		velocity.z = want.z
		face = lead_v if lead_v.length() > 0.3 else Vector3.ZERO
	else:
		if active:
			dir = Vector3(input_dir.x, 0, input_dir.y)
			spd = _speed_for(input_dir.length())
		elif goto_pos != null:
			var to: Vector3 = goto_pos - global_position
			to.y = 0
			_gnext_t -= delta
			if _gnext_t <= 0.0:
				_gnext_t = 0.25
				_gnext = null if _clear(goto_pos) else _nav_next(goto_pos)
			if to.length() > 0.25:
				dir = to.normalized()
				if _gnext != null:
					var tg: Vector3 = _gnext - global_position
					tg.y = 0
					if tg.length() > 0.05:
						dir = tg.normalized()
				spd = minf(goto_speed, to.length() * 3.0 + 0.6)
			else:
				goto_pos = null
		elif follow_target:
			var to := follow_target.global_position - global_position
			to.y = 0
			if to.length() > 1.6:
				var aim := follow_target.global_position
				_crumb_t -= delta
				if _crumb_t <= 0.0:
					_crumb_t = 0.2
					_crumb = null
					if not _clear(aim):
						_crumb = _nav_next(aim)
						if _crumb == null:
							_crumb = _visible_crumb()
				if _crumb != null:
					aim = _crumb
					if _crumb.y - global_position.y > 0.3 and _flat_d(_crumb) < 1.7:
						_ai_jump = true
					if _flat_d(_crumb) < 0.45:
						_crumb_t = 0.0
				var ta := aim - global_position
				ta.y = 0
				dir = ta.normalized()
				var lead := Vector2(follow_target.velocity.x, follow_target.velocity.z).length()
				spd = clampf(maxf(lead, to.length() * 1.4), 1.2, run)
		if chase_boost and not active:
			spd = 7.0
		# الأخ الذي لا تتحكم فيه لا يرمي نفسه في الماء ولا من الحافة: يقف ويستناك
		if not active and dir.length() > 0.01 and walk_guard.is_valid() and not walk_guard.call(global_position + dir.normalized() * 0.7):
			dir = Vector3.ZERO
			spd = 0.0
		spd *= speed_mult
		if dir.length() > 1.0:
			dir = dir.normalized()
		var target := Vector3(dir.x, 0, dir.z).normalized() * spd if dir.length() > 0.01 else Vector3.ZERO
		var cur := Vector3(velocity.x, 0, velocity.z)
		var top := maxf(spd, 0.1)
		var rate := (top / ACCEL) if target.length() >= cur.length() else (maxf(cur.length(), 0.1) / DECEL)
		cur = cur.move_toward(target, rate * delta)
		# التفاتة حادة أثناء السرعة = غبار
		if cur.length() > 3.0 and target.length() > 0.1 and cur.normalized().dot(target.normalized()) < 0.2:
			_turn_dust = 0.25
		velocity.x = cur.x
		velocity.z = cur.z
		face = dir
	# علق؟ (يريد يتحرك ولا يتقدم): يوقف ويخبر بدل ما يحك في الجدار
	if not active and dir.length() > 0.01 and (follow_target != null or goto_pos != null):
		if global_position.distance_to(_stuck_p) > 0.4:
			_stuck_p = global_position
			_stuck_t = 0.0
		else:
			_stuck_t += delta
			if _stuck_t > 2.6:
				_stuck_t = 0.0
				follow_target = null
				goto_pos = null
				stuck.emit()
	else:
		_stuck_t = 0.0
		_stuck_p = global_position
	if is_on_floor() and (trail.is_empty() or global_position.distance_to(trail[trail.size() - 1]) > 0.5):
		trail.append(global_position)
		if trail.size() > 240:
			trail.remove_at(0)
	var was_air := _air_t > 0.25
	if _ai_jump and not active and is_on_floor():
		velocity.y = jump_v
		_air_t = 0.1
	_ai_jump = false
	if want_jump and active:
		_jump_buf = JUMP_BUFFER
	want_jump = false
	_jump_buf = maxf(0.0, _jump_buf - delta)
	if is_on_floor():
		_since_floor = 0.0
		_jumped = false
		if velocity.y < 0:
			velocity.y = 0
	else:
		_since_floor += delta
	if _jump_buf > 0.0 and active and not _jumped and _since_floor <= COYOTE:
		velocity.y = jump_v * (0.85 if carrying != null else 1.0)
		_air_t = 0.1
		_jumped = true
		_jump_buf = 0.0
		if anim:
			anim.play("jump", 0.04)
	elif active and edge_hold and is_on_floor() and _edge_ahead():
		# حافة أمامك وأنت ماشٍ (مو راكض): توقف عندها بدل السقوط. تجاوز بكسل أو بكسلين لا يُسقطك
		velocity.x = 0.0
		velocity.z = 0.0
	velocity.y -= GRAV * delta
	move_and_slide()
	if is_on_floor():
		if was_air:
			play_once("land", 1.4)
		_air_t = 0.0
	else:
		_air_t += delta
	# الأخ الذي لا تتحكم فيه: إذا وقف يلتفت لما يهمه بدل أن يحدّق في الجدار
	if face.length() < 0.1 and look_at_pos != null and Vector2(velocity.x, velocity.z).length() < 0.3:
		var to: Vector3 = look_at_pos - global_position
		if Vector2(to.x, to.z).length() > 0.4:
			face = Vector3(to.x, 0, to.z).normalized() * 0.2
	if face.length() > 0.05:
		pivot.rotation.y = lerp_angle(pivot.rotation.y, atan2(-face.x, -face.z), 1.0 - exp(-14.0 * delta))
	var hs := Vector2(velocity.x, velocity.z).length()
	_turn_dust = maxf(0.0, _turn_dust - delta)
	dust.emitting = is_on_floor() and (hs > 4.0 or _turn_dust > 0.0)
	if hold_target != null:
		hand_marker.global_position = (global_position + hold_target.global_position) * 0.5 + Vector3(0, minf(height, hold_target.height) * 0.42, 0)
	_animate()
