extends Control
## النموذج الرمادي للمغارة (الغرف 2 و5 و7 من docs/13-cave-level.md).
## مكعبات بلا رسم: الهدف أن نعرف هل اللعب ممتع قبل أي فن.
## تحكم: أسهم/WASD، Shift جري، E فعل، Q تبديل، C نادِ أخاك. وعلى الجوال: عصا يسار وأزرار يمين.

const EXPLORE_CAM := Vector3(0, 13.0, 9.0)
const CHASE_CAM := Vector3(-1.5, 4.0, 9.0)

var world := Node3D.new()
var level := Node3D.new()
var cam := Camera3D.new()
var ghanim := Brother.new()
var sakhr := Brother.new()
var active: Brother

# الغرفة 2
var plate_area: Area3D
var door_a: Node3D
var lever_locked := false
var lever_mesh: MeshInstance3D
var door_a_open := false
# الغرفة 5
var mirrors := []  # [{body, plate, state, heavy}]
var beam_src := Vector3(13.0, 1.0, 3.0)
var beam_segs: Array[MeshInstance3D] = []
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
var finished := false
var shake := 0.0

var hint: Label
var who_label: Label
var prompt: Label
var stick_vec := Vector2.ZERO
var touch_run := false
var shown_hints := {}


func _ready() -> void:
	_build_view()
	_build_level()
	_build_ui()
	ghanim.setup("ghanim", 1.8, Color(0.75, 0.45, 0.25))
	sakhr.setup("sakhr", 1.05, Color(0.9, 0.88, 0.8))
	ghanim.position = Vector3(3, 0.1, 0)
	sakhr.position = Vector3(2, 0.1, 1.5)
	world.add_child(ghanim)
	world.add_child(sakhr)
	var torch := OmniLight3D.new()
	torch.light_color = Color(1, 0.62, 0.3)
	torch.light_energy = 2.6
	torch.omni_range = 8.0
	torch.shadow_enabled = true
	torch.position = Vector3(0.35, 1.7, -0.2)
	ghanim.add_child(torch)
	var glow := OmniLight3D.new()
	glow.light_color = Color(0.6, 0.7, 1.0)
	glow.light_energy = 0.35
	glow.omni_range = 2.5
	glow.position.y = 1.0
	sakhr.add_child(glow)
	_set_active(ghanim)
	sakhr.follow_target = ghanim
	cam.position = ghanim.position + EXPLORE_CAM
	_hint("start", "صخر يمشي وراك. الباب قدّام مقفل… شوف الزر اللي على الأرض.")


# ---------- البناء ----------

func _build_view() -> void:
	var svc := SubViewportContainer.new()
	svc.stretch = true
	svc.stretch_shrink = 2  # يُرسم المشهد بنصف الدقة ثم يُكبَّر: بكسلات حادة
	svc.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	svc.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(svc)
	var sv := SubViewport.new()
	sv.msaa_3d = Viewport.MSAA_DISABLED
	svc.add_child(sv)
	sv.add_child(world)
	world.add_child(level)
	cam.fov = 40
	world.add_child(cam)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.02, 0.02, 0.04)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.25, 0.27, 0.42)
	env.ambient_light_energy = 1.1
	env.glow_enabled = true
	env.fog_enabled = true
	env.fog_light_color = Color(0.05, 0.05, 0.09)
	env.fog_density = 0.02
	var we := WorldEnvironment.new()
	we.environment = env
	world.add_child(we)


func _mat(c: Color, emit := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	if emit > 0.0:
		m.emission_enabled = true
		m.emission = c
		m.emission_energy_multiplier = emit
	return m


func _box(pos: Vector3, size: Vector3, c: Color, visible_mesh := true) -> StaticBody3D:
	var b := StaticBody3D.new()
	b.position = pos
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = size
	cs.shape = sh
	b.add_child(cs)
	if visible_mesh:
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = size
		mi.mesh = bm
		mi.material_override = _mat(c)
		b.add_child(mi)
	level.add_child(b)
	return b


func _wall_x(x: float, z0: float, z1: float, h := 2.2) -> void:  # جدار عرضي عند x
	_box(Vector3(x, h / 2, (z0 + z1) / 2), Vector3(0.5, h, z1 - z0), Color(0.36, 0.33, 0.3))


func _wall_z(z: float, x0: float, x1: float, h := 2.2, vis := true) -> void:  # جدار طولي عند z
	_box(Vector3((x0 + x1) / 2, h / 2, z), Vector3(x1 - x0, h, 0.5), Color(0.36, 0.33, 0.3), vis)


func _build_level() -> void:
	var floor_c := Color(0.42, 0.38, 0.33)
	# الغرفتان A و B
	_box(Vector3(6, -0.25, 0), Vector3(12, 0.5, 10), floor_c)
	_box(Vector3(18, -0.25, 0), Vector3(12, 0.5, 10), floor_c.darkened(0.08))
	_wall_z(-5.25, 0, 24)
	_wall_z(5.25, 0, 24, 3.0, false)  # الجدار الجنوبي غير مرئي كي لا يحجب الكاميرا
	_box(Vector3(12, 0.2, 5.25), Vector3(24, 0.4, 0.5), Color(0.3, 0.28, 0.26))  # حافة منخفضة تدل عليه
	_wall_x(-0.25, -5, 5)
	_wall_x(12, -5, -1)
	_wall_x(12, 1, 5)
	_wall_x(24, -5, -1)
	_wall_x(24, 1, 5)
	# الغرفة 2: زر الأرضية والباب والرافعة
	var plate_vis := _box(Vector3(6, 0.03, -3), Vector3(1.4, 0.06, 1.4), Color(0.75, 0.6, 0.25))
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
	_box(Vector3(17.0, 2.1, -1.5), Vector3(1.2, 1.8, 0.4), Color(0.36, 0.33, 0.3))  # عتبة فوق الفتحة (ارتفاعها 1.2)
	_box(Vector3(18.5, 0.3, -3.25), Vector3(0.4, 0.6, 3.5), Color(0.3, 0.28, 0.26))  # جدار منخفض: الشعاع يمر فوقه
	var src := _box(beam_src - Vector3(0.6, 0, 0), Vector3(0.5, 0.5, 0.5), Color(1, 0.85, 0.4))
	src.get_child(1).material_override = _mat(Color(1, 0.85, 0.4), 3.0)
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
		seg.material_override = _mat(Color(1, 0.9, 0.5), 4.0)
		seg.visible = false
		level.add_child(seg)
		beam_segs.append(seg)
	# الغرفة 7: ممر ينهار
	for i in 12:
		var t := _box(Vector3(25 + i * 2, -0.25, 0), Vector3(1.96, 0.5, 4), floor_c.darkened(0.15 if i % 2 else 0.05))
		tiles.append(t)
	_wall_z(-2.25, 24, 50)
	_wall_z(2.25, 24, 50, 3.0, false)
	_box(Vector3(37, 0.2, 2.25), Vector3(26, 0.4, 0.5), Color(0.3, 0.28, 0.26))
	_box(Vector3(50.5, -0.25, 0), Vector3(5, 0.5, 4), floor_c)
	_wall_x(53.25, -2, 2)


func _add_mirror(pos: Vector3, state: int, heavy: bool) -> void:
	var body := _box(pos + Vector3(0, 0.3, 0), Vector3(0.7, 0.6, 0.7), Color(0.45, 0.4, 0.34))
	var plate := MeshInstance3D.new()
	var pm := BoxMesh.new()
	pm.size = Vector3(1.1, 1.0, 0.08)
	plate.mesh = pm
	plate.material_override = _mat(Color(0.75, 0.85, 0.95), 0.6)
	plate.position.y = 0.75
	body.add_child(plate)
	var m := {"body": body, "plate": plate, "state": state, "heavy": heavy}
	mirrors.append(m)
	_orient(m)


func _orient(m: Dictionary) -> void:
	m.plate.rotation.y = deg_to_rad(45.0 + 90.0 * m.state)


func _build_ui() -> void:
	var font_size := 20
	hint = Label.new()
	hint.set_anchors_preset(Control.PRESET_TOP_WIDE)
	hint.offset_top = 10
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	hint.add_theme_font_size_override("font_size", font_size)
	hint.add_theme_color_override("font_color", Color(0.95, 0.85, 0.6))
	hint.add_theme_color_override("font_outline_color", Color.BLACK)
	hint.add_theme_constant_override("outline_size", 6)
	add_child(hint)
	who_label = Label.new()
	who_label.position = Vector2(16, 60)
	who_label.add_theme_font_size_override("font_size", 18)
	who_label.add_theme_color_override("font_outline_color", Color.BLACK)
	who_label.add_theme_constant_override("outline_size", 5)
	add_child(who_label)
	prompt = Label.new()
	prompt.add_theme_font_size_override("font_size", 18)
	prompt.add_theme_color_override("font_color", Color(1, 1, 1))
	prompt.add_theme_color_override("font_outline_color", Color.BLACK)
	prompt.add_theme_constant_override("outline_size", 6)
	add_child(prompt)
	var y := 540 - 70
	for spec in [["فعل", "_interact"], ["بدّل", "_switch"], ["تعال", "_call"]]:
		var b := Button.new()
		b.text = spec[0]
		b.add_theme_font_size_override("font_size", 18)
		b.size = Vector2(90, 54)
		b.position = Vector2(960 - 105, y)
		b.pressed.connect(Callable(self, spec[1]))
		b.focus_mode = Control.FOCUS_NONE
		add_child(b)
		y -= 64
	var rb := Button.new()
	rb.text = "جري"
	rb.add_theme_font_size_override("font_size", 18)
	rb.size = Vector2(90, 54)
	rb.position = Vector2(960 - 210, 540 - 70)
	rb.focus_mode = Control.FOCUS_NONE
	rb.button_down.connect(func(): touch_run = true)
	rb.button_up.connect(func(): touch_run = false)
	add_child(rb)


# ---------- اللعب ----------

func _set_active(b: Brother) -> void:
	if active:
		active.active = false
		active.running = false
		active.input_dir = Vector2.ZERO
	active = b
	b.active = true
	b.follow_target = null
	who_label.text = "تتحكم الآن في: " + ("غانم" if b == ghanim else "صخر")


func _other() -> Brother:
	return sakhr if active == ghanim else ghanim


func _switch() -> void:
	if finished:
		return
	var prev := active
	_set_active(_other())
	prev.follow_target = null  # ينتظر مكانه
	if active == sakhr:
		_hint("switch", "صخر صغير: يمر من الفتحات الضيقة. وغانم واقف ينتظرك.")


func _call() -> void:
	_other().follow_target = active


func _hint(key: String, text: String) -> void:
	if shown_hints.has(key):
		return
	shown_hints[key] = true
	hint.text = text


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_E, KEY_SPACE:
				_interact()
			KEY_Q, KEY_TAB:
				_switch()
			KEY_C:
				_call()
	if e is InputEventScreenTouch:
		if e.pressed and e.position.x < 480:
			set_meta("stick_origin", e.position)
			set_meta("stick_id", e.index)
		elif not e.pressed and get_meta("stick_id", -1) == e.index:
			set_meta("stick_id", -1)
			stick_vec = Vector2.ZERO
	if e is InputEventScreenDrag and get_meta("stick_id", -1) == e.index:
		stick_vec = ((e.position - get_meta("stick_origin")) / 60.0).limit_length(1.0)


func _interactables() -> Array:
	var list := [{"pos": Vector3(14.5, 0, -4.3), "label": "اسحب الرافعة", "id": "lever"}]
	for i in mirrors.size():
		list.append({"pos": mirrors[i].body.position, "label": "دوّر المرآة", "id": "mirror%d" % i})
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
			lever_mesh.rotation_degrees.x = 35
			hint.text = "الباب ثبت مفتوح. الحين نادِ صخر (C أو زر «تعال»)."
	else:
		var m: Dictionary = mirrors[int(it.id.substr(6))]
		if m.heavy and active == sakhr:
			hint.text = "صخر: «ثقيل علي… خل غانم يدوّره.»"
			return
		m.state = (m.state + 1) % 4
		_orient(m)


func _physics_process(delta: float) -> void:
	if finished:
		return
	var dir := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	dir += Vector2(float(Input.is_key_pressed(KEY_D)) - float(Input.is_key_pressed(KEY_A)), float(Input.is_key_pressed(KEY_S)) - float(Input.is_key_pressed(KEY_W)))
	if stick_vec.length() > 0.2:
		dir = stick_vec
	active.input_dir = dir.limit_length(1.0)
	active.running = Input.is_key_pressed(KEY_SHIFT) or touch_run
	_update_room2()
	_trace_beam()
	_update_chase(delta)
	_update_camera(delta)
	var it := _nearest()
	if it.is_empty():
		prompt.visible = false
	else:
		prompt.visible = true
		prompt.text = "[E] " + it.label
		prompt.position = cam.get_viewport().get_camera_3d().unproject_position(it.pos + Vector3(0, 2.2, 0)) * 2.0 - Vector2(50, 0)


func _update_room2() -> void:
	var pressed := false
	for b in plate_area.get_overlapping_bodies():
		if b is Brother:
			pressed = true
	var want := pressed or lever_locked
	if want != door_a_open:
		door_a_open = want
		create_tween().tween_property(door_a, "position:y", -1.6 if want else 1.5, 0.5)
		if want and not lever_locked:
			_hint("plate_ok", "انفتح! بس لو نزل صخر من الزر بيتسكّر… بدّل لغانم (Q) وادخل.")
	if not pressed and not lever_locked and active.position.x < 6:
		if Vector2(active.position.x - 6, active.position.z + 3).length() < 3:
			_hint("plate", "خل صخر يوقف على الزر: بدّل له (Q) وامشِ للزر، ثم بدّل لغانم.")
	if ghanim.position.x > 12.5 and not lever_locked:
		_hint("lever", "إذا نزل صخر بيتسكّر الباب… دوّر على رافعة تثبّته.")
	if lever_locked and active.position.x > 13 and sakhr.position.x > 12.5:
		_hint("mirrors", "شعاع الشمس… وجّهه بالمرايا لعين الصقر على الجدار. المرآة الكبيرة ثقيلة، والثانية ورا فتحة ضيقة.")


func _trace_beam() -> void:
	var p := beam_src
	var d := Vector3(1, 0, 0)
	var space := world.get_world_3d().direct_space_state
	var exclude: Array[RID] = []
	for m in mirrors:
		exclude.append(m.body.get_rid())
	var hit_eye := false
	var n := 0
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
		n += 1
		if best_m != null and best_t < wall_t:
			p = p + d * best_t
			var a := deg_to_rad(45.0 + 90.0 * best_m.state)
			var nn := Vector3(sin(a), 0, cos(a))
			d = (d - 2.0 * d.dot(nn) * nn).normalized()
		else:
			hit_eye = hit and hit.collider == eye
			if hit and hit.collider is Brother:
				_hint("blocked", "الشعاع واقف على " + ("صخر" if hit.collider == sakhr else "غانم") + "… ابعد عن طريقه.")
			break
	for i in range(n, beam_segs.size()):
		beam_segs[i].visible = false
	if hit_eye != solved:
		solved = hit_eye
		eye_mat.albedo_color = Color(1, 0.8, 0.3) if solved else Color(0.35, 0.28, 0.15)
		eye_mat.emission_enabled = solved
		eye_mat.emission = Color(1, 0.7, 0.2)
		eye_mat.emission_energy_multiplier = 3.0
		create_tween().tween_property(door_b, "position:y", -1.6 if solved else 1.5, 0.6)
		if solved:
			hint.text = "عين الصقر انفتحت! الباب الأخير مفتوح."


func _seg(i: int, a: Vector3, b: Vector3) -> void:
	var s := beam_segs[i]
	s.visible = true
	var len := a.distance_to(b)
	(s.mesh as BoxMesh).size = Vector3(0.08, 0.08, len)
	s.position = (a + b) / 2.0
	if len > 0.01:
		s.look_at_from_position(s.position, b, Vector3.UP)


func _update_chase(delta: float) -> void:
	if not chase_on and active.position.x > 26.5 and solved:
		chase_on = true
		chase_t = -0.6
		ghanim.chase_boost = true
		sakhr.chase_boost = true
		_other().follow_target = active
		hint.text = "الأرض تنهار! اركض! (Shift أو زر «جري»)"
		shake = 0.4
	if chase_on:
		chase_t += delta
		var should := int(chase_t / 0.36)
		while fallen < min(should, tiles.size()):
			_drop(tiles[fallen])
			fallen += 1
			shake = 0.25
		for b in [ghanim, sakhr]:
			if b.position.y < -4.0:
				_restart_chase()
				return
		if active.position.x > 49.5 and _other().position.x > 48.5:
			_finish()


func _drop(t: StaticBody3D) -> void:
	var tw := create_tween()
	tile_tweens.append(tw)
	tw.tween_interval(0.15)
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
	hint.text = "طحت! جرّب مرة ثانية… والجري لازم من أول خطوة. (محاولة %d)" % (deaths + 1)


func _finish() -> void:
	finished = true
	hint.text = "غانم ينزلق على الحافة… وصخر يمسك يده.\n— نهاية النموذج الرمادي —"


func _update_camera(delta: float) -> void:
	var off := CHASE_CAM if (active.position.x > 24.5) else EXPLORE_CAM
	var look := active.position + Vector3(2.5 if active.position.x > 24.5 else 0.0, 0.8, 0)
	var target := active.position + off
	cam.position = cam.position.lerp(target, 1.0 - exp(-4.0 * delta))
	if shake > 0:
		shake -= delta
		cam.position += Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * 0.08
	cam.look_at(cam.position - off + (look - active.position), Vector3.UP)
