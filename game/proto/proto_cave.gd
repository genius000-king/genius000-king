extends Control
## المغارة التجريبية (الغرف 2 و5 و7 من docs/13-cave-level.md)، النسخة الثانية:
## بردي وسخام ومغرة، ومسك اليد، وخوف صخر من الظلمة، وكلام فوق الرؤوس بدل التلميحات.
## لوحة المفاتيح: أسهم/WASD، Shift جري، E أو مسافة = الفعل، Q تبديل، C نادِ أخاك.
## اللمس: المس يسار الشاشة واسحب = عصا، بصمة اليد = الفعل، المس وجه أخيك = تبديل.

const EXPLORE_CAM := Vector3(0, 7.2, 8.6)
const CHASE_CAM := Vector3(-1.5, 3.6, 7.5)
const STUCK_T := 20.0  # ثوانٍ بلا تقدم قبل أن يتكلم أحدهما بتلميح

var world := Node3D.new()
var level := Node3D.new()
var cam := Camera3D.new()
var ghanim := Brother.new()
var sakhr := Brother.new()
var active: Brother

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
var finished := false
var shake := 0.0  # «صدمة» الكاميرا: تُربَّع قبل الاهتزاز فتخف بنعومة

var hud: Hud
var dialog: PapyrusDialog
var stick_vec := Vector2.ZERO
var touch_run := false
var holding := false
var fear := 0.0
var _fear_said := 0
var said := {}
var stage := 0
var stage_t := 0.0
var stage_hint := 0
var flames: Array[OmniLight3D] = []
var brazier_pos: Array[Vector3] = []
var torch: OmniLight3D
var time := 0.0
var _look := Vector3.ZERO
var _steps := {}
var _sfx := AudioStreamPlayer.new()


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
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
	torch = OmniLight3D.new()
	torch.light_color = Color(1, 0.62, 0.3)
	torch.light_energy = 2.6
	torch.omni_range = 8.0
	torch.shadow_enabled = true
	torch.position = Vector3(0.35, 1.7, -0.2)
	ghanim.add_child(torch)
	var glow := OmniLight3D.new()  # لمسة ضوء خافتة كي لا يختفي صخر تماماً
	glow.light_color = Color(0.6, 0.7, 1.0)
	glow.light_energy = 0.2
	glow.omni_range = 1.6
	glow.position.y = 1.0
	sakhr.add_child(glow)
	for b in [ghanim, sakhr]:
		var p := AudioStreamPlayer3D.new()
		p.stream = Px.sfx("step")
		p.unit_size = 14.0
		p.volume_db = -8.0 if b == ghanim else -11.0
		b.add_child(p)
		_steps[b] = {"player": p, "dist": 0.0}
	_set_active(ghanim)
	sakhr.follow_target = ghanim
	cam.position = ghanim.position + EXPLORE_CAM
	_look = ghanim.position
	_start_audio()
	if not OS.has_feature("no_intro") and not Engine.has_meta("skip_intro"):
		_intro.call_deferred()


func _intro() -> void:
	await dialog.play([
		["صخر", "غانم… تسمع؟"],
		["غانم", "أسمع أنفاسك. هدّها شوي."],
		["صخر", "لا… فوق. كأن أحد يمشي فوق السقف."],
		["غانم", "هذي المغارة تكذب بالأصوات. امسك يدي وامشِ."],
	])
	stage_t = 0.0


func _start_audio() -> void:
	add_child(_sfx)
	var amb := AudioStreamPlayer.new()
	amb.stream = _loop(Px.sfx("ambience"))
	amb.volume_db = -14
	amb.autoplay = true
	add_child(amb)
	for p in brazier_pos:
		var f := AudioStreamPlayer3D.new()
		f.stream = _loop(Px.sfx("fire"))
		f.unit_size = 3.0
		f.volume_db = -10
		f.autoplay = true
		f.position = p + Vector3(0, 1.2, 0)
		level.add_child(f)


func _loop(s: AudioStream) -> AudioStream:
	var w: AudioStreamWAV = (s as AudioStreamWAV).duplicate()
	w.loop_mode = AudioStreamWAV.LOOP_FORWARD
	w.loop_begin = 0
	w.loop_end = w.data.size() / 2  # 16-bit أحادي
	return w


func _play(name: String, pitch := 1.0, db := -4.0) -> void:
	var p := AudioStreamPlayer.new()
	p.stream = Px.sfx(name)
	p.pitch_scale = pitch * randf_range(0.95, 1.05)
	p.volume_db = db
	add_child(p)
	p.play()
	p.finished.connect(p.queue_free)


# ---------- البناء ----------

func _build_view() -> void:
	var svc := SubViewportContainer.new()
	svc.stretch = true
	svc.stretch_shrink = 1  # الشاشة كلها 640×360 تُكبَّر ×3: كل بكسل ثلاثي الأبعاد = بكسل فن
	svc.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	svc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	svc.mouse_filter = Control.MOUSE_FILTER_IGNORE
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
	_box(Vector3(17.0, 2.1, -1.5), Vector3(1.2, 1.8, 0.4), Color(0.36, 0.33, 0.3))  # عتبة فوق الفتحة (ارتفاعها 1.2)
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


func _build_ui() -> void:
	hud = Hud.new()
	hud.cam = cam
	add_child(hud)
	hud.action.connect(_action)
	hud.swap.connect(_switch)
	dialog = PapyrusDialog.new()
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
	brazier_pos.append(p)

# ---------- اللعب ----------

func _set_active(b: Brother) -> void:
	if active:
		active.active = false
		active.running = false
		active.input_dir = Vector2.ZERO
	active = b
	b.active = true
	b.follow_target = null
	hud.set_active(b.who)
	if holding:  # اليدان تبقيان ممسوكتين: الآخر الآن هو الذي يلتصق
		_place_hold()


func _other() -> Brother:
	return sakhr if active == ghanim else ghanim


func _switch() -> void:
	if finished or dialog.active:
		return
	var prev := active
	_set_active(_other())
	if not holding:
		prev.follow_target = null  # ينتظر مكانه


func _call() -> void:
	if holding:
		return
	_other().follow_target = active
	_say(active, "تعال يا صخر!" if active == ghanim else "غانم! تعال!", "call", true)


## الفعل حسب السياق: يقرره المكان لا اللاعب. هذا ما يجعل الزر واحداً.
func _context() -> Dictionary:
	if finished or dialog.active:
		return {}
	var it := _nearest()
	if not it.is_empty():
		return {"verb": it.label, "id": "interact"}
	if chase_on:
		return {}
	var d := _flat(active.position - _other().position)
	if holding:
		return {"verb": "اترك يده", "id": "release"}
	if d < 1.9 and absf(active.position.y - _other().position.y) < 0.5:
		return {"verb": "امسك يده", "id": "hold"}
	if d > 2.5 and _other().follow_target != active:
		return {"verb": "ناده", "id": "call"}
	return {}


func _action() -> void:
	var c := _context()
	match c.get("id", ""):
		"interact":
			_interact()
		"hold":
			_hold(true)
		"release":
			_hold(false)
		"call":
			_call()


func _hold(on: bool) -> void:
	holding = on
	var f := _other()
	if on:
		active.hold_target = f
		f.hold_target = active
		_place_hold()
		_play("turn", 1.6, -10)
		if fear > 1.5:
			_say(sakhr, "خلاص… ما راح أفلت", "hold_scared", true)
	else:
		active.hold_target = null
		f.hold_target = null
		f.follow_target = null
	active.set_holding(f, on)
	f.set_holding(active, on)


func _place_hold() -> void:
	var f := _other()
	f.follow_target = null
	var rel := f.global_position - active.global_position
	f.hold_side = 1.0 if rel.dot(active.pivot.global_basis.x) >= 0.0 else -1.0
	active.set_holding(f, true)
	f.set_holding(active, true)


func _flat(v: Vector3) -> float:
	return Vector2(v.x, v.z).length()


## كلام قصير فوق الرأس لا يوقف اللعب. key يمنع التكرار (إلا إذا again).
func _say(b: Brother, text: String, key := "", again := false) -> void:
	if key != "" and said.has(key) and not again:
		return
	if key != "":
		said[key] = true
	hud.bark(b, b.height + 0.45, b.who, text)


func _unhandled_input(e: InputEvent) -> void:
	if dialog.active:
		if e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_E, KEY_SPACE, KEY_ENTER]:
			dialog.advance()
		return
	if e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_E, KEY_SPACE:
				_action()
			KEY_Q, KEY_TAB:
				_switch()
			KEY_C:
				_call()
	# عصا عائمة: تولد حيث يلمس الإبهام، وتلحقه إذا ابتعد
	if e is InputEventScreenTouch:
		if e.pressed and e.position.x < get_viewport_rect().size.x * 0.55 and get_meta("stick_id", -1) == -1:
			set_meta("stick_origin", e.position)
			set_meta("stick_id", e.index)
			hud.show_stick(e.position)
		elif not e.pressed and get_meta("stick_id", -1) == e.index:
			set_meta("stick_id", -1)
			stick_vec = Vector2.ZERO
			hud.hide_stick()
	if e is InputEventScreenDrag and get_meta("stick_id", -1) == e.index:
		var o: Vector2 = get_meta("stick_origin")
		var v: Vector2 = e.position - o
		if v.length() > 30.0:
			o = e.position - v.normalized() * 30.0
			set_meta("stick_origin", o)
			hud.show_stick(o)
		stick_vec = ((e.position - o) / 26.0).limit_length(1.0)
		hud.set_knob(stick_vec)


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


func _physics_process(delta: float) -> void:
	if finished:
		_update_camera(delta)
		return
	var dir := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	dir += Vector2(float(Input.is_key_pressed(KEY_D)) - float(Input.is_key_pressed(KEY_A)), float(Input.is_key_pressed(KEY_S)) - float(Input.is_key_pressed(KEY_W)))
	if stick_vec.length() > 0.05:
		dir = stick_vec
	if dialog.active:
		dir = Vector2.ZERO
	active.input_dir = dir.limit_length(1.0)
	active.running = (Input.is_key_pressed(KEY_SHIFT) or touch_run) and not holding
	active.speed_mult = 0.8 if holding else 1.0  # مسك اليد أبطأ قليلاً: الصغير لا يجاري الكبير
	_update_room2()
	_trace_beam()
	_update_chase(delta)
	_update_fear(delta)
	_update_stage(delta)
	_update_camera(delta)
	_footsteps()
	time += delta
	for i in flames.size():
		flames[i].light_energy = 1.5 + 0.25 * sin(time * 9.0 + i * 1.7) + 0.15 * sin(time * 23.0 + i)
	torch.light_energy = 2.5 + 0.2 * sin(time * 11.0) + 0.1 * sin(time * 29.0)
	hud.set_action(_context().get("verb", ""))
	for f in hud.faces.values():  # في الحوار: لا شيء غير الكلام
		f.visible = not dialog.active
	hud.brush.visible = not dialog.active


func _footsteps() -> void:
	for b in [ghanim, sakhr]:
		var st: Dictionary = _steps[b]
		if not b.is_on_floor():
			continue
		st.dist += _flat(b.velocity) / Engine.physics_ticks_per_second
		var stride: float = 0.75 if b == ghanim else 0.48
		if st.dist > stride:
			st.dist = 0.0
			var p: AudioStreamPlayer3D = st.player
			p.pitch_scale = (0.85 if b == ghanim else 1.3) * randf_range(0.9, 1.1)
			p.play()


# ---------- خوف صخر من الظلمة ----------

func _lit(p: Vector3) -> bool:
	for bp in brazier_pos:
		if _flat(p - bp) < 4.5:
			return true
	if _flat(p - ghanim.position) < 4.0:
		return true
	for ln in beam_lines:
		var a: Vector3 = ln[0]
		var b: Vector3 = ln[1]
		var ab := Vector2(b.x - a.x, b.z - a.z)
		var ap := Vector2(p.x - a.x, p.z - a.z)
		var t := clampf(ap.dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
		if (ap - ab * t).length() < 1.6:
			return true
	return false


func _update_fear(delta: float) -> void:
	if chase_on or dialog.active:
		fear = maxf(0.0, fear - delta * 3.0)
	elif holding or _lit(sakhr.position):
		fear = maxf(0.0, fear - delta * 2.0)
	else:
		fear = minf(6.0, fear + delta)
	hud.fear = fear if sakhr == active or fear > 2.0 else fear * 0.5
	sakhr.speed_mult = lerpf(1.0, 0.5, clampf((fear - 1.0) / 3.0, 0.0, 1.0)) if sakhr.active else 1.0
	# كلامه يتصاعد مع الخوف، ثم يهدأ إذا عاد للضوء
	var lines := ["غانم؟", "غانم… وينك؟!", "لا تخليني بالظلمة!"]
	var lvl := 0
	for th in [1.2, 3.0, 5.0]:
		if fear > th:
			lvl += 1
	if lvl > _fear_said:
		_say(sakhr, lines[lvl - 1], "fear%d" % lvl, true)
	_fear_said = lvl if lvl > _fear_said or fear < 0.3 else _fear_said
	# إذا تُرك في الظلمة طويلاً وهو ليس من تتحكم فيه: يركض لأخيه
	if not sakhr.active and fear > 4.0 and sakhr.follow_target == null and not holding:
		sakhr.follow_target = ghanim
		_say(ghanim, "صخر؟ تعال عندي", "fear_run", true)


# ---------- التلميحات: كلام عند التعثر فقط ----------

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


func _update_camera(delta: float) -> void:
	var chase := active.position.x > 24.5
	var off := CHASE_CAM if chase else EXPLORE_CAM
	# النظر يسبق الحركة قليلاً: ترى إلى أين تمشي لا من أين أتيت
	var lead := Vector3(active.velocity.x, 0, active.velocity.z) * (0.18 if chase else 0.32)
	var want := active.position + lead + Vector3(2.5 if chase else 0.0, 0.8, 0)
	if dialog.active:  # الحوار: الكاميرا تقترب من الاثنين
		want = (ghanim.position + sakhr.position) * 0.5 + Vector3(0, 0.9, 0)
		off = off * 0.72
	_look = _look.lerp(want, 1.0 - exp(-3.5 * delta))
	var target := _look - Vector3(0, 0.8, 0) + off
	cam.position = cam.position.lerp(target, 1.0 - exp(-4.0 * delta))
	cam.look_at(cam.position - off + Vector3(0, 0.8, 0), Vector3.UP)
	if shake > 0:
		var k := shake * shake
		cam.position += Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * 0.22 * k
		cam.rotation.z = randf_range(-1, 1) * 0.02 * k
		shake = maxf(0.0, shake - delta * 1.6)
	else:
		cam.rotation.z = 0.0
