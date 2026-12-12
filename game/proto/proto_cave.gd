extends LevelBase
## المغارة التجريبية (الغرف 2 و5 و7 من docs/13-cave-level.md)، النسخة الثانية:
## بردي وسخام ومغرة، ومسك اليد، وخوف صخر من الظلمة، وكلام فوق الرؤوس بدل التلميحات.
## التحكم والأخوان والواجهة والرمي في levels/level_base.gd.

const CHASE_CAM := Vector3(-1.5, 3.6, 7.5)
const CAVE_CAM := Vector3(0, 9.0, 6.6)  # أعلى: زاوية ثلاثة أرباع مثل صورة المغارة
const STUCK_T := 20.0  # ثوانٍ بلا تقدم قبل أن يتكلم أحدهما بتلميح


# الغرفة 2
var plate_area: Area3D
var plate_vis: StaticBody3D
var door_a: Node3D
var lever_locked := false
var lever_mesh: MeshInstance3D
var door_a_open := false
# الغرفة 5
var mirrors := []  # [{body, plate, state, heavy}]
var beam_src := Vector3(13.0, 1.0, 3.0)
var beam_segs: Array[MeshInstance3D] = []
var beam_lines := []  # [[a, b]] أجزاء الشعاع المضيئة الآن
var eye: StaticBody3D
var eye_mat := StandardMaterial3D.new()
var door_b: Node3D
var solved := false
# الغرفة 7
var tiles: Array[StaticBody3D] = []
var tile_tweens: Array[Tween] = []
var chase_on := false
var chase_t := 0.0
var fallen := 0
var deaths := 0

var stage := 0
var stage_t := 0.0
var stage_hint := 0


func _intro() -> void:
	await dialog.play([
		["صخر", "غانم… تسمع؟"],
		["غانم", "أسمع أنفاسك. هدّها شوي."],
		["صخر", "لا… فوق. كأن أحد يمشي فوق السقف."],
		["غانم", "هذي المغارة تكذب بالأصوات. امسك يدي وامشِ."],
	])
	stage_t = 0.0


func _build_level() -> void:
	# المغارة مظلمة: الشعلة هي الضوء الحقيقي، والباقي أزرق بنفسجي خافت (مثل صورة المغارة)
	env.ambient_light_energy = 0.5
	env.ambient_light_color = Color("403555")
	fill.light_energy = 0.28
	var floor_c := Color(0.42, 0.38, 0.33)
	# الغرفتان A و B
	_box(Vector3(6, -0.25, 0), Vector3(12, 0.5, 10), Color.WHITE, true, "floor_a")
	_box(Vector3(18, -0.25, 0), Vector3(12, 0.5, 10), Color(0.92, 0.92, 0.95), true, "floor_b")
	_wall_z(-5.25, 0, 24)
	_wall_z(5.25, 0, 24, 3.0, false)  # الجدار الجنوبي غير مرئي كي لا يحجب الكاميرا
	_box(Vector3(12, 0.2, 5.25), Vector3(24, 0.4, 0.5), Color(0.3, 0.28, 0.26))  # حافة منخفضة تدل عليه
	_wall_x(-0.25, -5, 5)
	_wall_x(12, -5, -1)
	_wall_x(12, 1, 5)
	_wall_x(24, -5, -1)
	_wall_x(24, 1, 5)
	# الغرفة 2: زر الأرضية والباب والرافعة
	plate_vis = _box(Vector3(6, 0.03, -3), Vector3(1.4, 0.06, 1.4), Color(0.75, 0.6, 0.25))
	var pq := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = Vector2(1.4, 1.4)
	pq.mesh = qm
	var pqm := StandardMaterial3D.new()
	pqm.albedo_texture = load("res://assets/tex/plate.png")
	pqm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	pqm.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
	pq.material_override = pqm
	pq.rotation_degrees.x = -90
	pq.position.y = 0.032
	plate_vis.add_child(pq)
	plate_vis.get_child(0).disabled = true
	plate_area = Area3D.new()
	plate_area.position = Vector3(6, 0.6, -3)
	var pcs := CollisionShape3D.new()
	var psh := BoxShape3D.new()
	psh.size = Vector3(1.3, 1.2, 1.3)
	pcs.shape = psh
	plate_area.add_child(pcs)
	level.add_child(plate_area)
	door_a = _box(Vector3(12, 1.5, 0), Vector3(0.4, 3, 2), Color(0.55, 0.42, 0.25))
	var lever := _box(Vector3(14.5, 0.5, -4.6), Vector3(0.4, 1.0, 0.3), Color(0.3, 0.3, 0.32))
	lever_mesh = MeshInstance3D.new()
	var lm := BoxMesh.new()
	lm.size = Vector3(0.12, 0.8, 0.12)
	lever_mesh.mesh = lm
	lever_mesh.material_override = _mat(Color(0.8, 0.6, 0.2), 0.4)
	lever_mesh.position = Vector3(0, 0.7, 0.1)
	lever_mesh.rotation_degrees.x = -35
	lever.add_child(lever_mesh)
	# الغرفة 5: المرايا، والكوة لا يدخلها إلا صخر
	_wall_x(15.5, -5, -1.5)
	_box(Vector3(15.95, 1.5, -1.5), Vector3(0.9, 3, 0.4), Color(0.36, 0.33, 0.3))
	_box(Vector3(18.05, 1.5, -1.5), Vector3(0.9, 3, 0.4), Color(0.36, 0.33, 0.3))
	_box(Vector3(17.0, 2.45, -1.5), Vector3(1.2, 1.7, 0.4), Color(0.36, 0.33, 0.3))  # عتبة فوق الفتحة (ارتفاعها 1.6: صخر 1.5 يمر، غانم 1.8 لا)
	_box(Vector3(18.5, 0.3, -3.25), Vector3(0.4, 0.6, 3.5), Color(0.3, 0.28, 0.26))  # جدار منخفض: الشعاع يمر فوقه
	var src := _box(beam_src - Vector3(0.6, 0, 0), Vector3(0.5, 0.5, 0.5), Color(1, 0.85, 0.4))
	src.get_child(1).material_override = _mat(Color(1, 0.8, 0.4), 1.2)
	var sl := OmniLight3D.new()
	sl.light_color = Color(1, 0.85, 0.5)
	sl.light_energy = 1.5
	sl.omni_range = 4
	src.add_child(sl)
	_add_mirror(Vector3(17, 0, 3), 1, true)
	_add_mirror(Vector3(17, 0, -3.2), 1, false)
	eye = _box(Vector3(23.65, 1.0, -3.2), Vector3(0.2, 0.7, 0.7), Color(0.4, 0.3, 0.15))
	eye.get_child(1).material_override = eye_mat
	eye_mat.albedo_color = Color(0.35, 0.28, 0.15)
	door_b = _box(Vector3(24, 1.5, 0), Vector3(0.4, 3, 2), Color(0.55, 0.42, 0.25))
	for i in 6:
		var seg := MeshInstance3D.new()
		seg.mesh = BoxMesh.new()
		var bmat := StandardMaterial3D.new()  # شعاع شمس دافئ: لا أبيض محروق
		bmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		bmat.albedo_color = Color(1.0, 0.78, 0.32)
		bmat.emission_enabled = true
		bmat.emission = Color(1.0, 0.6, 0.15)
		bmat.emission_energy_multiplier = 0.9
		seg.material_override = bmat
		seg.visible = false
		level.add_child(seg)
		beam_segs.append(seg)
	# الغرفة 7: ممر ينهار
	for i in 12:
		var t := _box(Vector3(25 + i * 2, -0.25, 0), Vector3(1.96, 0.5, 4), Color(0.85, 0.82, 0.8) if i % 2 else Color.WHITE, true, "floor_b")
		tiles.append(t)
	_wall_z(-2.25, 24, 50)
	_wall_z(2.25, 24, 50, 3.0, false)
	_box(Vector3(37, 0.2, 2.25), Vector3(26, 0.4, 0.5), Color(0.3, 0.28, 0.26))
	_box(Vector3(50.5, -0.25, 0), Vector3(5, 0.5, 4), Color.WHITE, true, "floor_a")
	_decorate()
	_wall_x(53.25, -2, 2)


func _add_mirror(pos: Vector3, state: int, heavy: bool) -> void:
	var body := _box(pos + Vector3(0, 0.3, 0), Vector3(0.7, 0.6, 0.7), Color(0.45, 0.4, 0.34))
	var plate := MeshInstance3D.new()
	var pm := BoxMesh.new()
	pm.size = Vector3(1.1, 1.0, 0.08)
	plate.mesh = pm
	var mm := StandardMaterial3D.new()
	mm.albedo_color = Color(0.7, 0.8, 0.9)
	mm.metallic = 1.0
	mm.roughness = 0.15
	mm.emission_enabled = true
	mm.emission = Color(0.35, 0.45, 0.6)
	mm.emission_energy_multiplier = 0.5
	plate.material_override = mm
	var frame := MeshInstance3D.new()
	var fmh := BoxMesh.new()
	fmh.size = Vector3(1.25, 1.15, 0.06)
	frame.mesh = fmh
	frame.material_override = _mat(Color(0.6, 0.38, 0.14))
	frame.position.z = -0.03
	plate.add_child(frame)
	plate.position.y = 0.75
	body.add_child(plate)
	var m := {"body": body, "plate": plate, "state": state, "heavy": heavy}
	mirrors.append(m)
	_orient(m)


func _orient(m: Dictionary) -> void:
	m.plate.rotation.y = deg_to_rad(45.0 + 90.0 * m.state)


func _decorate() -> void:
	# مجامر برونزية بلهب يرتعش: هي مصدر الضوء الدافئ مثل الصورة المرجعية
	for p in [Vector3(4.1, 0, -3.0), Vector3(7.9, 0, -3.0), Vector3(12.8, 0, 4.4), Vector3(23.2, 0, -4.4), Vector3(49.5, 0, -1.4)]:
		_brazier(p)
	# تماثيل الفراعنة تحرس الجدار الشمالي (أكبر من غانم بمرة ونصف، مثل الصورة المرجعية)
	for x in [2.6, 9.4]:
		_statue("res://assets/models/statue_seated.glb", Vector3(x, 0, -4.2), 2.7)
	_statue("res://assets/models/statue_seated.glb", Vector3(21.0, 0, 4.1), 2.7, 180)
	# أعمدة ساقطة وحطام
	for p in [Vector3(4.0, 0, 3.6), Vector3(9.5, 0, 2.8), Vector3(20.5, 0, 3.8)]:
		var col := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = 0.38
		cm.bottom_radius = 0.42
		cm.height = 1.1
		col.mesh = cm
		col.material_override = _tex_mat("wall_bricks", Color(0.95, 0.9, 0.85))
		col.position = p + Vector3(0, 0.55, 0)
		level.add_child(col)
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for i in 14:
		var r := MeshInstance3D.new()
		var bm := BoxMesh.new()
		var k := rng.randf_range(0.15, 0.4)
		bm.size = Vector3(k, k * 0.7, k * rng.randf_range(0.8, 1.4))
		r.mesh = bm
		r.material_override = _tex_mat("rock", Color(1.2, 1.1, 1.0))
		r.position = Vector3(rng.randf_range(0.5, 23.5), k * 0.3, rng.randf_range(-4.6, 4.6))
		r.rotation = Vector3(rng.randf_range(-0.3, 0.3), rng.randf(), 0)
		level.add_child(r)


func _interactables() -> Array:
	var list := []
	if not lever_locked:
		list.append({"pos": Vector3(14.5, 0, -4.3), "label": "اسحب", "id": "lever"})
	for i in mirrors.size():
		list.append({"pos": mirrors[i].body.position, "label": "دوّر", "id": "mirror%d" % i})
	return list


func _nearest() -> Dictionary:
	var best := {}
	var bd := 1.5
	for it in _interactables():
		var d := Vector2(it.pos.x - active.position.x, it.pos.z - active.position.z).length()
		if d < bd:
			bd = d
			best = it
	return best


func _interact() -> void:
	var it := _nearest()
	if it.is_empty():
		return
	if it.id == "lever":
		if not lever_locked:
			lever_locked = true
			var tw := create_tween()
			tw.tween_property(lever_mesh, "rotation_degrees:x", 45.0, 0.12).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			tw.tween_property(lever_mesh, "rotation_degrees:x", 35.0, 0.15)
			_play("crack", 0.8)
			shake = maxf(shake, 0.35)
			_say(ghanim if active == ghanim else sakhr, "ثبت. تعال يا صخر" if active == ghanim else "ثبت! غانم تعال", "lever")
	else:
		var m: Dictionary = mirrors[int(it.id.substr(6))]
		if m.heavy and active == sakhr:
			_say(sakhr, "ثقيلة… ما تتحرك لي", "heavy", true)
			var tw := create_tween()  # يحاول: المرآة ترتج قليلاً ولا تدور
			tw.tween_property(m.plate, "rotation:y", m.plate.rotation.y + 0.06, 0.05)
			tw.tween_property(m.plate, "rotation:y", m.plate.rotation.y - 0.04, 0.07)
			tw.tween_property(m.plate, "rotation:y", m.plate.rotation.y, 0.06)
			return
		m.state = (m.state + 1) % 4
		var target := deg_to_rad(45.0 + 90.0 * m.state)
		var cur: float = m.plate.rotation.y
		while target < cur - 0.01:
			target += TAU
		create_tween().tween_property(m.plate, "rotation:y", target, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		_play("turn")


func _cur_stage() -> int:
	if solved:
		return 3
	if lever_locked:
		return 2
	if door_a_open:
		return 1
	return 0


func _update_stage(delta: float) -> void:
	var s := _cur_stage()
	if s != stage:
		stage = s
		stage_t = 0.0
		stage_hint = 0
	if dialog.active:
		return
	stage_t += delta
	if stage_t < STUCK_T * (1 + stage_hint):
		return
	var hints := {
		0: [[ghanim, "البلاطة تبي ثقل. واحد يوقف عليها… والثاني يعدّي"], [sakhr, "أنا خفيف… بس يمكن أكفي؟ خلني أجرّب"]],
		1: [[ghanim, "لو نزل صخر بيتسكّر… لازم شي يثبّته من الجهة الثانية"], [sakhr, "شفت شي يشبه الذراع ورا الباب"]],
		2: [[sakhr, "النور يرتد من المراية… لو ندوّرها يمكن يوصل للعين"], [ghanim, "الكبيرة لي. والصغيرة ورا الفتحة… هذي لك يا صخر"]],
		3: [[ghanim, "الباب مفتوح. يلّا قبل لا يغيّر رأيه"]],
	}
	var list: Array = hints[s]
	if stage_hint < list.size():
		var h: Array = list[stage_hint]
		_say(h[0], h[1], "", true)
	stage_hint += 1


func _update_room2() -> void:
	var pressed := false
	for b in plate_area.get_overlapping_bodies():
		if b is Brother:
			pressed = true
	var want := pressed or lever_locked
	if want != door_a_open:
		door_a_open = want
		var tw := create_tween()
		tw.tween_property(door_a, "position:y", -1.6 if want else 1.5, 0.9 if want else 0.35).set_trans(Tween.TRANS_SINE if want else Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
		_play("door", 1.0 if want else 1.3)
		shake = maxf(shake, 0.3 if want else 0.45)
		if want and not lever_locked:
			_say(sakhr if sakhr.position.distance_to(plate_area.position) < 1.5 else ghanim, "انفتح! بس لا تطوّل… الظلمة هنا تخوّف", "plate_ok")
		elif not want:
			_say(ghanim, "يسكّر لو نزلت. لازم شي يثبّته", "door_closed")
	if plate_vis and pressed != plate_vis.get_meta("down", false):  # البلاطة تنزل حين يُضغط عليها
		plate_vis.set_meta("down", pressed)
		create_tween().tween_property(plate_vis, "position:y", -0.02 if pressed else 0.03, 0.08)
		_play("plate", 1.0 if pressed else 1.4, -6)
	if not door_a_open and active.position.x > 9.5 and active.position.x < 12:
		_say(sakhr, "الباب ما يتحرك… بس شوف البلاطة اللي تلمع", "door_locked")
	if lever_locked and active.position.x > 13 and _other().position.x > 12.5:
		_say(sakhr, "شوف النور اللي داخل من الشق! والعين اللي على الجدار… كأنها تنتظره", "mirror_room")
	if lever_locked and active == ghanim and _flat(ghanim.position - Vector3(17, 0, -1.2)) < 1.3:
		_say(sakhr, "الفتحة صغيرة… أنا أدخل، بس ضوّي لي", "alcove")


func _trace_beam() -> void:
	var p := beam_src
	var d := Vector3(1, 0, 0)
	var space := world.get_world_3d().direct_space_state
	var exclude: Array[RID] = []
	for m in mirrors:
		exclude.append(m.body.get_rid())
	var hit_eye := false
	var n := 0
	beam_lines.clear()
	for bounce in 6:
		var best_t := INF
		var best_m = null
		for m in mirrors:
			var c: Vector3 = m.body.position
			c.y = p.y
			var t := (c - p).dot(d)
			if t > 0.2 and (p + d * t).distance_to(c) < 0.35 and t < best_t:
				best_t = t
				best_m = m
		var q := PhysicsRayQueryParameters3D.create(p, p + d * 40.0)
		q.exclude = exclude
		var hit := space.intersect_ray(q)
		var wall_t := 40.0
		if hit:
			wall_t = p.distance_to(hit.position)
		var end_t: float = min(best_t, wall_t)
		_seg(n, p, p + d * end_t)
		beam_lines.append([p, p + d * end_t])
		n += 1
		if best_m != null and best_t < wall_t:
			p = p + d * best_t
			var a := deg_to_rad(45.0 + 90.0 * best_m.state)
			var nn := Vector3(sin(a), 0, cos(a))
			d = (d - 2.0 * d.dot(nn) * nn).normalized()
		else:
			hit_eye = hit and hit.collider == eye
			if hit and hit.collider is Brother:
				var who: Brother = hit.collider
				_say(who, "أنا واقف بطريق النور…" if who == ghanim else "النور علي! أبعد؟", "blocked")
			break
	for i in range(n, beam_segs.size()):
		beam_segs[i].visible = false
	if hit_eye != solved:
		solved = hit_eye
		eye_mat.albedo_color = Color(1, 0.8, 0.3) if solved else Color(0.35, 0.28, 0.15)
		eye_mat.emission_enabled = solved
		eye_mat.emission = Color(1, 0.7, 0.2)
		eye_mat.emission_energy_multiplier = 3.0
		create_tween().tween_property(door_b, "position:y", -1.6 if solved else 1.5, 0.9).set_trans(Tween.TRANS_SINE)
		_play("door", 0.85)
		_play("rumble", 1.0, -8)
		shake = maxf(shake, 0.4)
		if solved:
			_say(sakhr, "العين انفتحت!", "solved")


func _seg(i: int, a: Vector3, b: Vector3) -> void:
	var s := beam_segs[i]
	s.visible = true
	var len := a.distance_to(b)
	(s.mesh as BoxMesh).size = Vector3(0.05, 0.05, len)
	s.position = (a + b) / 2.0
	if len > 0.01:
		s.look_at_from_position(s.position, b, Vector3.UP)


func _update_chase(delta: float) -> void:
	if not chase_on and active.position.x > 26.5 and solved:
		chase_on = true
		chase_t = -0.6
		ghanim.chase_boost = true
		sakhr.chase_boost = true
		if not holding:
			_other().follow_target = active
		_say(ghanim, "الأرض! اركض يا صخر! اركض!", "chase", true)
		_play("rumble", 0.9, 0)
		shake = 0.9
	if chase_on:
		chase_t += delta
		var should := int(chase_t / 0.36)
		while fallen < min(should, tiles.size()):
			_drop(tiles[fallen])
			fallen += 1
			shake = maxf(shake, 0.4)
			_play("crack", randf_range(0.8, 1.2), -6)
		for b in [ghanim, sakhr]:
			if b.position.y < -4.0:
				_restart_chase()
				return
		if active.position.x > 49.5 and _other().position.x > 48.5:
			_finish()


func _drop(t: StaticBody3D) -> void:
	var tw := create_tween()
	tile_tweens.append(tw)
	tw.tween_property(t, "position:y", t.position.y - 0.12, 0.15).set_trans(Tween.TRANS_BOUNCE)  # ترتجف قبل أن تسقط
	tw.tween_callback(func(): t.get_child(0).disabled = true)
	tw.tween_property(t, "position:y", -20.0, 1.2).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)


func _restart_chase() -> void:
	print("CHASE_FALL g=", ghanim.position, " s=", sakhr.position, " fallen=", fallen, " t=", chase_t)
	deaths += 1
	chase_on = false
	fallen = 0
	for tw in tile_tweens:
		tw.kill()
	tile_tweens.clear()
	for i in tiles.size():
		var t := tiles[i]
		t.position = Vector3(25 + i * 2, -0.25, 0)
		t.get_child(0).disabled = false
	ghanim.position = Vector3(25.5, 0.2, -0.8)
	sakhr.position = Vector3(25.0, 0.2, 0.8)
	ghanim.velocity = Vector3.ZERO
	sakhr.velocity = Vector3.ZERO
	var lines := ["مرة ثانية… لا تتوقف", "ادفع للآخر! لا توقف ولا تلتفت", "صخر… أنا وراك. اركض"]
	_say(ghanim, lines[mini(deaths - 1, lines.size() - 1)], "", true)


func _finish() -> void:
	finished = true
	hud.set_action("")
	_end_scene.call_deferred()


func _end_scene() -> void:
	await get_tree().create_timer(0.6).timeout
	await dialog.play([
		["", "غانم ينزلق على حافة الانهيار… ويد صغيرة تقبض على معصمه."],
		["صخر", "مسكتك!"],
		["غانم", "…من متى صرت أنت اللي يمسك؟"],
	])
	var card := Px.nine("papyrus", 16)
	Hud.pin(card, Vector2(0.5, 0.5), Vector2(-130, -32), Vector2(260, 64))
	card.modulate.a = 0
	add_child(card)
	var l := Px.label("ــ نهاية المغارة التجريبية ــ", 18, Px.OCHRE, "ruqaa")
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.size = Vector2(260, 64)
	card.add_child(l)
	create_tween().tween_property(card, "modulate:a", 1.0, 0.8)


# ---------- ما تخصّصه هذه المرحلة من الأساس ----------

func _level_start() -> void:
	if not OS.has_feature("no_intro") and not Engine.has_meta("skip_intro"):
		_intro.call_deferred()


func _level_context() -> Dictionary:
	var it := _nearest()
	if not it.is_empty():
		return {"verb": it.label, "id": "interact"}
	if chase_on:
		return {"id": "none"}
	return {}


func _level_action(id: String) -> void:
	if id == "interact":
		_interact()


func _level_physics(delta: float) -> void:
	_update_room2()
	_trace_beam()
	_update_chase(delta)
	_update_stage(delta)


func _level_lit(p: Vector3) -> bool:
	for ln in beam_lines:
		var a: Vector3 = ln[0]
		var b: Vector3 = ln[1]
		var ab := Vector2(b.x - a.x, b.z - a.z)
		var ap := Vector2(p.x - a.x, p.z - a.z)
		var t := clampf(ap.dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
		if (ap - ab * t).length() < 1.6:
			return true
	return false


func _fear_paused() -> bool:
	return chase_on


func _cam_offset() -> Vector3:
	return CHASE_CAM if active and active.position.x > 24.5 else CAVE_CAM


func _cam_bias() -> Vector3:
	return Vector3(2.5, 0, 0) if active.position.x > 24.5 else Vector3.ZERO


func _cam_lead_k() -> float:
	return 0.18 if active.position.x > 24.5 else 0.32


func _palette() -> String:
	return "res://render/palette_cave.png"
