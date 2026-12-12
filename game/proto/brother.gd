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
var hold_target: Brother = null  # ممسك بيد أخيه: يلتصق بجانبه
var hold_side := 1.0
var input_dir := Vector2.ZERO
var running := false
var chase_boost := false
var speed_mult := 1.0  # الخوف يبطئ صخر
var pivot := Node3D.new()
var placeholder: Array[Node3D] = []
var anim: AnimationPlayer = null
var model: Node3D = null
var skeleton: Skeleton3D = null
var hand_marker := Marker3D.new()  # نقطة التقاء اليدين
var arm_mod: LookAtModifier3D = null
var dust: CPUParticles3D
var _turn_dust := 0.0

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
	if h < 1.3:  # صخر: خطوته أقصر
		stride_walk = 0.95
		stride_run = 2.1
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
func set_model(path: String) -> void:
	for n in placeholder:
		n.visible = false
	model = load(path).instantiate()
	model.rotation.y = PI  # المجسم يواجه +Z، والأخ يمشي نحو -Z
	pivot.add_child(model)
	var outline := ShaderMaterial.new()
	outline.shader = Shader.new()
	outline.shader.code = OUTLINE_SHADER
	for mi in model.find_children("*", "MeshInstance3D", true, false):
		var m := StandardMaterial3D.new()
		m.vertex_color_use_as_albedo = true
		m.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
		m.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
		m.roughness = 1.0
		m.next_pass = outline
		(mi as MeshInstance3D).material_override = m
		(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var aps := model.find_children("*", "AnimationPlayer", true, false)
	if aps.size() > 0:
		anim = aps[0]
		for a in anim.get_animation_list():
			anim.get_animation(a).loop_mode = Animation.LOOP_LINEAR
		anim.play("idle")
	var sks := model.find_children("*", "Skeleton3D", true, false)
	if sks.size() > 0:
		skeleton = sks[0]
		arm_mod = LookAtModifier3D.new()
		arm_mod.forward_axis = SkeletonModifier3D.BONE_AXIS_PLUS_Y
		arm_mod.influence = 0.0
		skeleton.add_child(arm_mod)
	add_child(hand_marker)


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
	var want := "idle"
	var spd := 1.0
	if hs > 0.25:
		if hs > 2.6 * (height / 1.8):
			want = "run"
			spd = hs / stride_run
		else:
			want = "walk"
			spd = hs / stride_walk
	if anim.current_animation != want:
		anim.play(want, 0.18)
	anim.speed_scale = clampf(spd, 0.4, 2.6)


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
		elif follow_target:
			var to := follow_target.global_position - global_position
			to.y = 0
			if to.length() > 1.6:
				dir = to.normalized()
				var lead := Vector2(follow_target.velocity.x, follow_target.velocity.z).length()
				spd = clampf(maxf(lead, to.length() * 1.4), 1.2, run)
		if chase_boost and not active:
			spd = 7.0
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
	if is_on_floor() and velocity.y < 0:
		velocity.y = 0
	velocity.y -= GRAV * delta
	move_and_slide()
	if face.length() > 0.1:
		pivot.rotation.y = lerp_angle(pivot.rotation.y, atan2(-face.x, -face.z), 1.0 - exp(-14.0 * delta))
	var hs := Vector2(velocity.x, velocity.z).length()
	_turn_dust = maxf(0.0, _turn_dust - delta)
	dust.emitting = is_on_floor() and (hs > 4.0 or _turn_dust > 0.0)
	if hold_target != null:
		hand_marker.global_position = (global_position + hold_target.global_position) * 0.5 + Vector3(0, minf(height, hold_target.height) * 0.42, 0)
	_animate()
