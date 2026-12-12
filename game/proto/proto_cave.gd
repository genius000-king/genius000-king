extends Control
## النموذج الرمادي للمغارة (الغرف 2 و5 و7 من docs/13-cave-level.md).
## مكعبات بلا رسم: الهدف أن نعرف هل اللعب ممتع قبل أي فن.
## تحكم: أسهم/WASD، Shift جري، E فعل، Q تبديل، C نادِ أخاك. وعلى الجوال: عصا يسار وأزرار يمين.

const EXPLORE_CAM := Vector3(0, 7.2, 8.6)
const CHASE_CAM := Vector3(-1.5, 3.6, 7.5)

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
var prompt: NinePatchRect
var hint_box: NinePatchRect
var dialog: PixelDialog
var stick_base: TextureRect
var stick_knob: TextureRect
var stick_vec := Vector2.ZERO
var touch_run := false
var shown_hints := {}
var flames: Array[OmniLight3D] = []
var time := 0.0


func _ready() -> void:
	_build_view()
	_build_level()
	_build_ui()
	ghanim.setup("ghanim", 1.8, Color(0.75, 0.45, 0.25))
	sakhr.setup("sakhr", 1.05, Color(0.9, 0.88, 0.8))
	ghanim.set_model("res://assets/models/ghanim.glb")
	if ResourceLoader.exists("res://assets/models/sakhr.glb"):
		sakhr.set_model("res://assets/models/sakhr.glb")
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
	if not OS.has_feature("no_intro") and not Engine.has_meta("skip_intro"):
		_intro.call_deferred()
	else:
		_hint("start", "الباب قدّام مقفل… شوف البلاطة اللي على الأرض.")


func _intro() -> void:
	await dialog.play([
		["صخر", "غانم… تسمع؟ كأن أحد يمشي فوقنا."],
		["غانم", "هذا صدى خطواتنا بس. امسك طرف ثوبي ولا تبعد."],
		["صخر", "الباب اللي قدّام مقفل. وفيه بلاطة غريبة على الأرض."],
	])
	_hint("start", "البلاطة تفتح الباب ما دام أحد واقف عليها. بدّل للأخ الثاني وخلّه ينتظر فوقها.")


# ---------- البناء ----------

func _build_view() -> void:
	var svc := SubViewportContainer.new()
	svc.stretch = true
	svc.stretch_shrink = 1  # الشاشة كلها 640×360 تُكبَّر ×3: كل بكسل ثلاثي الأبعاد = بكسل فن
	svc.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	svc.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(svc)
	var sv := SubViewport.new()
	sv.msaa_3d = Viewport.MSAA_DISABLED
	svc.add_child(sv)
	sv.add_child(world)
	world.add_child(level)
	cam.fov = 38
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
	var fill := DirectionalLight3D.new()  # ضوء تعبئة بارد من جهة الكاميرا: يُظهر الوجوه والتماثيل
	fill.light_color = Color(0.55, 0.62, 1.0)
	fill.light_energy = 0.45
	fill.rotation_degrees = Vector3(-38, 15, 0)
	world.add_child(fill)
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


func _tex_mat(tex: String, tint := Color.WHITE) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = load("res://assets/tex/%s.png" % tex)
	m.albedo_color = tint
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST_WITH_MIPMAPS
	m.uv1_triplanar = true
	m.uv1_world_triplanar = true
	m.uv1_scale = Vector3(0.5, 0.5, 0.5)  # النسيج 64 بكسل = مترين → 32 بكسل لكل متر
	m.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
	m.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	return m


func _box(pos: Vector3, size: Vector3, c: Color, visible_mesh := true, tex := "") -> StaticBody3D:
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
		if tex == "":  # لا صناديق رمادية: كل كتلة حجر منقوش بلون قريب من لونها
			var k: float = maxf(c.r, maxf(c.g, c.b))
			mi.material_override = _tex_mat("wall_bricks", Color(c.r / k, c.g / k, c.b / k).lerp(Color.WHITE, 0.5))
		else:
			mi.material_override = _tex_mat(tex, c)
		b.add_child(mi)
	level.add_child(b)
	return b


func _wall_x(x: float, z0: float, z1: float, h := 2.2) -> void:  # جدار عرضي عند x
	_box(Vector3(x, h / 2, (z0 + z1) / 2), Vector3(0.5, h, z1 - z0), Color.WHITE, true, "wall_bricks")


func _wall_z(z: float, x0: float, x1: float, h := 2.2, vis := true) -> void:  # جدار طولي عند z
	_box(Vector3((x0 + x1) / 2, h / 2, z), Vector3(x1 - x0, h, 0.5), Color.WHITE, vis, "wall_glyphs" if z < 0 else "wall_bricks")


func _build_level() -> void:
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
	var plate_vis := _box(Vector3(6, 0.03, -3), Vector3(1.4, 0.06, 1.4), Color(0.75, 0.6, 0.25))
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


func _build_ui() -> void:
	# تلميح أعلى الشاشة داخل إطار حجري صغير
	hint_box = Px.nine("frame_dialog", 12)
	hint_box.set_anchors_preset(Control.PRESET_CENTER_TOP)
	hint_box.size = Vector2(400, 40)
	hint_box.position = Vector2(-200, 6)
	add_child(hint_box)
	hint = Px.label("", 11, Px.CREAM)
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	hint.position = Vector2(12, 4)
	hint.size = Vector2(376, 32)
	hint_box.add_child(hint)
	# من تتحكم فيه: لافتة ذهبية أعلى اليمين
	var plate := Px.nine("frame_name", 6, false)
	plate.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	plate.size = Vector2(64, 18)
	plate.position = Vector2(-70, 8)
	add_child(plate)
	who_label = Px.label("", 11, Px.GOLD, "kufi", 3)
	who_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	who_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	who_label.size = plate.size
	plate.add_child(who_label)
	# تلميح التفاعل فوق الشيء نفسه: يد + فعل
	prompt = Px.nine("frame_name", 6, false)
	prompt.size = Vector2(90, 18)
	var pl := Px.label("", 11, Px.CREAM, "kufi", 3)
	pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	pl.set_anchors_preset(Control.PRESET_FULL_RECT)
	pl.offset_left = 18
	prompt.add_child(pl)
	var hi := TextureRect.new()
	hi.texture = Px.tex("icon_hand")
	hi.position = Vector2(2, 1)
	prompt.add_child(hi)
	prompt.visible = false
	add_child(prompt)
	# عصا التحكم: تظهر حيث يلمس الإبهام في النصف الأيسر
	stick_base = TextureRect.new()
	stick_base.texture = Px.tex("stick_base")
	stick_base.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stick_base.modulate.a = 0.55
	stick_base.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	stick_base.position = Vector2(26, -96)
	add_child(stick_base)
	stick_knob = TextureRect.new()
	stick_knob.texture = Px.tex("stick_knob")
	stick_knob.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stick_knob.position = Vector2(19, 19)
	stick_base.add_child(stick_knob)
	# الأزرار: «فعل» الكبير في الزاوية، والبقية حوله كقوس تحت الإبهام الأيمن
	var pad := Control.new()
	pad.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	pad.position = Vector2(-150, -136)
	pad.name = "Pad"
	pad.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(pad)
	var act := Px.round_button("hand", "فعل")
	act.scale = Vector2(1.5, 1.5)
	act.position = Vector2(88, 50)
	act.pressed.connect(_interact)
	pad.add_child(act)
	var sw := Px.round_button("swap", "بدّل")
	sw.position = Vector2(40, 74)
	sw.pressed.connect(_switch)
	pad.add_child(sw)
	var cl := Px.round_button("call", "تعال")
	cl.position = Vector2(92, 2)
	cl.pressed.connect(_call)
	pad.add_child(cl)
	var rb := Px.round_button("run", "جري")
	rb.position = Vector2(40, 22)
	rb.button_down.connect(func(): touch_run = true)
	rb.button_up.connect(func(): touch_run = false)
	pad.add_child(rb)
	dialog = PixelDialog.new()
	add_child(dialog)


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


## تمثال حجري من مجسم 3D: يُقاس ويُحجَّم للطول المطلوب، بحجر رملي متدرج وحدود داكنة.
func _statue(path: String, p: Vector3, h: float, yaw_deg := 0.0) -> void:
	if not ResourceLoader.exists(path):
		return
	var root := Node3D.new()
	var m: Node3D = load(path).instantiate()
	root.add_child(m)
	var aabb := AABB()
	var first := true
	for mi in m.find_children("*", "MeshInstance3D", true, false):
		var bb: AABB = (mi as MeshInstance3D).get_aabb()
		aabb = bb if first else aabb.merge(bb)
		first = false
		var stone := StandardMaterial3D.new()
		stone.albedo_color = Color("b08f66")
		stone.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
		stone.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
		var ol := ShaderMaterial.new()
		ol.shader = Shader.new()
		ol.shader.code = Brother.OUTLINE_SHADER.replace("0.022", "0.012")
		stone.next_pass = ol
		(mi as MeshInstance3D).material_override = stone
	var k := h / aabb.size.y
	m.scale = Vector3(k, k, k)
	m.position = Vector3(-aabb.get_center().x * k, -aabb.position.y * k, -aabb.get_center().z * k)
	root.position = p
	root.rotation_degrees.y = yaw_deg
	level.add_child(root)
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(aabb.size.x * k * 0.8, h, aabb.size.z * k * 0.8)
	cs.shape = bs
	cs.position.y = h / 2
	body.add_child(cs)
	root.add_child(body)


func _brazier(p: Vector3) -> void:
	var stand := MeshInstance3D.new()
	var sm := CylinderMesh.new()
	sm.top_radius = 0.06
	sm.bottom_radius = 0.12
	sm.height = 1.0
	stand.mesh = sm
	stand.material_override = _mat(Color(0.35, 0.22, 0.12))
	stand.position = p + Vector3(0, 0.5, 0)
	level.add_child(stand)
	var bowl := MeshInstance3D.new()
	var bm := CylinderMesh.new()
	bm.top_radius = 0.3
	bm.bottom_radius = 0.14
	bm.height = 0.2
	bowl.mesh = bm
	bowl.material_override = _mat(Color(0.55, 0.36, 0.16))
	bowl.position = p + Vector3(0, 1.08, 0)
	level.add_child(bowl)
	var fire := CPUParticles3D.new()
	fire.amount = 18
	fire.lifetime = 0.6
	fire.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	fire.emission_sphere_radius = 0.12
	fire.direction = Vector3.UP
	fire.spread = 12
	fire.gravity = Vector3(0, 1.5, 0)
	fire.initial_velocity_min = 0.4
	fire.initial_velocity_max = 0.9
	fire.scale_amount_min = 0.6
	fire.scale_amount_max = 1.0
	var q := BoxMesh.new()
	q.size = Vector3(0.09, 0.09, 0.09)
	var fm := StandardMaterial3D.new()
	fm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	fm.vertex_color_use_as_albedo = true
	q.material = fm
	fire.mesh = q
	var g := Gradient.new()
	g.set_color(0, Color(1.0, 0.95, 0.5))
	g.set_color(1, Color(0.9, 0.25, 0.05, 0.0))
	g.add_point(0.4, Color(1.0, 0.55, 0.15))
	fire.color_ramp = g
	fire.position = p + Vector3(0, 1.2, 0)
	level.add_child(fire)
	var l := OmniLight3D.new()
	l.light_color = Color(1.0, 0.6, 0.28)
	l.light_energy = 1.6
	l.omni_range = 5.5
	l.shadow_enabled = true
	l.position = p + Vector3(0, 1.5, 0)
	l.set_meta("flicker", true)
	level.add_child(l)
	flames.append(l)


# ---------- اللعب ----------

func _set_active(b: Brother) -> void:
	if active:
		active.active = false
		active.running = false
		active.input_dir = Vector2.ZERO
	active = b
	b.active = true
	b.follow_target = null
	who_label.text = "غانم" if b == ghanim else "صخر"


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
	if dialog.active:
		if e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_E, KEY_SPACE, KEY_ENTER]:
			dialog.advance()
		return
	if e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_E, KEY_SPACE:
				_interact()
			KEY_Q, KEY_TAB:
				_switch()
			KEY_C:
				_call()
	if e is InputEventScreenTouch:
		if e.pressed and e.position.x < get_viewport_rect().size.x * 0.45:
			set_meta("stick_origin", e.position)
			stick_base.global_position = e.position - Vector2(32, 32)
			set_meta("stick_id", e.index)
		elif not e.pressed and get_meta("stick_id", -1) == e.index:
			set_meta("stick_id", -1)
			stick_vec = Vector2.ZERO
	if e is InputEventScreenDrag and get_meta("stick_id", -1) == e.index:
		stick_vec = ((e.position - get_meta("stick_origin")) / 24.0).limit_length(1.0)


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
			hint.text = "الباب ثبت مفتوح. الحين نادِ صخر (زر «تعال»)."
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
	if dialog.active:
		dir = Vector2.ZERO
	active.input_dir = dir.limit_length(1.0)
	active.running = Input.is_key_pressed(KEY_SHIFT) or touch_run
	_update_room2()
	_trace_beam()
	_update_chase(delta)
	_update_camera(delta)
	time += delta
	for i in flames.size():
		flames[i].light_energy = 1.5 + 0.25 * sin(time * 9.0 + i * 1.7) + 0.15 * sin(time * 23.0 + i)
	hint_box.visible = hint.text != "" and not dialog.active
	get_node("Pad").visible = not dialog.active
	stick_base.visible = not dialog.active
	stick_knob.position = Vector2(19, 19) + stick_vec * 20.0
	stick_base.modulate.a = 0.85 if stick_vec.length() > 0.05 else 0.55
	var it := _nearest()
	if it.is_empty():
		prompt.visible = false
	else:
		prompt.visible = true
		prompt.get_child(0).text = it.label
		prompt.size.x = Px.font().get_string_size(it.label, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x + 34
		prompt.position = cam.get_viewport().get_camera_3d().unproject_position(it.pos + Vector3(0, 2.0, 0)) - Vector2(prompt.size.x / 2.0, 0)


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
			_hint("plate_ok", "انفتح! بس لو نزل صخر من الزر بيتسكّر… بدّل لغانم وادخل.")
	if not pressed and not lever_locked and active.position.x < 6:
		if Vector2(active.position.x - 6, active.position.z + 3).length() < 3:
			_hint("plate", "خل صخر يوقف على الزر: اضغط «بدّل»، امشِ به للبلاطة، ثم بدّل لغانم.")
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
		hint.text = "الأرض تنهار! اركض! (اضغط «جري»)"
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
	hint.text = "غانم ينزلق على الحافة… وصخر يمسك يده.\n— نهاية المغارة التجريبية —"


func _update_camera(delta: float) -> void:
	var off := CHASE_CAM if (active.position.x > 24.5) else EXPLORE_CAM
	var look := active.position + Vector3(2.5 if active.position.x > 24.5 else 0.0, 0.8, 0)
	var target := active.position + off
	cam.position = cam.position.lerp(target, 1.0 - exp(-4.0 * delta))
	if shake > 0:
		shake -= delta
		cam.position += Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * 0.08
	cam.look_at(cam.position - off + (look - active.position), Vector3.UP)
