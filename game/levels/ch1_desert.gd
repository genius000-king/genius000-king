extends LevelBase
## الفصل الأول «الفراغ» (docs/17 الفصل 1 + docs/18 §٤):
## خروج من شق الجبل فجراً ← مشي في الفراغ نحو الدخان ← مخيّم عم مرزوق (C03 الماء) ←
## مهمة «الغنم قبل الهبّة»: واحد يمشي فيسوق، وواحد يقف فيصير جداراً ← الغروب (C04) والتمثال برضا صاحبه ← الليل.
## المحاور: x شرق، z جنوب. الساحة مركزها ARENA؛ إحداثيات القطيع محلية حولها.

const ARENA := Vector3(60, 0, 0)
const CAMP := Vector3(49, 0, 6)
const START := Vector3(-27, 0, 2)
const WALK_CAM := Vector3(0, 8.2, 7.4)
const HERD_CAM := Vector3(0, 7.7, 9.2)  # ميلان 40°
const HERD_TIME := 165.0
const NEED := 5
const SHEEP_N := 6
# أسوار الساحة (محلية): [a, b, ارتفاع، نوع]
const SEGS := [
	[Vector2(-6.5, -5), Vector2(-1, -5), 0.9, "stone"], [Vector2(1, -5), Vector2(6.5, -5), 0.9, "stone"],
	[Vector2(-6.5, 5), Vector2(6.5, 5), 0.9, "stone"],
	[Vector2(-6.5, -5), Vector2(-6.5, 5), 1.6, "stone"], [Vector2(6.5, -5), Vector2(6.5, 5), 1.2, "stone"],
	[Vector2(4.2, -1.8), Vector2(6.5, -1.8), 1.2, "rib"], [Vector2(4.2, 1.8), Vector2(6.5, 1.8), 1.2, "rib"],
	[Vector2(4.2, -1.8), Vector2(4.2, -1.0), 1.2, "rib"], [Vector2(4.2, 1.0), Vector2(4.2, 1.8), 1.2, "rib"],
	[Vector2(4.2, -1.0), Vector2(2.6, -5.0), 0.9, "stone"], [Vector2(4.2, 1.0), Vector2(2.6, 5.0), 0.9, "stone"],
]
const LURE := Vector2(0.5, -7.5)
const PENTA := [1.0, 1.125, 1.3333, 1.5, 1.7778, 2.0, 2.25]

var phase := "intro"
var K = null          # مكتبة القطع (levels/kit/kit.gd) إن وُجدت
var ground = null     # levels/kit/ground.gd إن وُجد
var sun: DirectionalLight3D
var fire_light: OmniLight3D
var marzouq: Node3D
var dog: Node3D
var flock: Flock
var sheep_nodes: Array[Node3D] = []
var sheep_mesh: Mesh
var still_t := {}
var herd_left := HERD_TIME
var gate_body: StaticBody3D
var gate_leaves: Array[Node3D] = []
var drift_mark: MeshInstance3D
var drift_i := -1
var ring_active: MeshInstance3D
var ring_wall: MeshInstance3D
var _pluck_n := 0
var _hint_t := 0.0
var _tries := 0
var _wind: AudioStreamPlayer
var _smoke_arrow: Control
var _switches_at_start := 0
var _switches := 0


# ---------- البناء ----------

func _palette() -> String:
	return "dawn"


func _ppm() -> float:
	return 24.0 if phase == "herd" else 40.0


func _cam_offset() -> Vector3:
	return HERD_CAM if phase == "herd" else WALK_CAM


func _cam_lead_k() -> float:
	return 0.0 if phase == "herd" else 0.45


func _fear_paused() -> bool:
	return true


func _spawn_points() -> Array:
	return [START + Vector3(0, 0.1, 0), START + Vector3(-1.2, 0.1, 1.0)]


func _build_level() -> void:
	if ResourceLoader.exists("res://levels/kit/kit.gd"):
		K = load("res://levels/kit/kit.gd")
	# الضوء: شمس حقيقية بظلال، والتعبئة الزرقاء تكاد تختفي نهاراً
	sun = DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 40.0
	world.add_child(sun)
	fill.light_energy = 0.12
	env.fog_density = 0.006
	_time_of_day("dawn", 0.0)
	_terrain()
	_scenery()
	_camp()
	_arena()
	_make_rings()


func _time_of_day(t: String, sec: float) -> void:
	var T := {
		"dawn": [Vector3(-14, 95, 0), Color("f2b8a2"), 0.85, Color("5d5878"), 0.75, Color("8a8aa8")],
		"noon": [Vector3(-62, 40, 0), Color("fff1d6"), 0.95, Color("8a86a0"), 0.55, Color("d8cdb8")],
		"sunset": [Vector3(-11, -80, 0), Color("ff9550"), 1.05, Color("6e4a68"), 0.6, Color("b07060")],
		"night": [Vector3(-40, -150, 0), Color("7d8cff"), 0.22, Color("262a55"), 0.55, Color("10122a")],
	}
	var d: Array = T[t]
	if sec <= 0.0:
		sun.rotation_degrees = d[0]
		sun.light_color = d[1]
		sun.light_energy = d[2]
		env.ambient_light_color = d[3]
		env.ambient_light_energy = d[4]
		env.fog_light_color = d[5]
		env.background_color = d[5]
		return
	var tw := create_tween().set_parallel().set_trans(Tween.TRANS_SINE)
	tw.tween_property(sun, "rotation_degrees", d[0], sec)
	tw.tween_property(sun, "light_color", d[1], sec)
	tw.tween_property(sun, "light_energy", d[2], sec)
	tw.tween_property(env, "ambient_light_color", d[3], sec)
	tw.tween_property(env, "ambient_light_energy", d[4], sec)
	tw.tween_property(env, "fog_light_color", d[5], sec)
	tw.tween_property(env, "background_color", d[5], sec)


func _sky(t: String, sec: float, lift := 1.0) -> void:
	set_palette(t, sec, lift)
	_time_of_day(t, sec)
	_amb_for_sky(t)


## الأرض: مولّد الفنان إن وُجد، وإلا سهل بسيط بكثبان بعيدة
func _terrain() -> void:
	var flats := [
		{"center": Vector2(ARENA.x, ARENA.z), "radius": 15.0, "y": 0.0},
		{"center": Vector2(CAMP.x, CAMP.z), "radius": 9.0, "y": 0.0},
		{"center": Vector2(START.x, START.z), "radius": 5.0, "y": 0.0},
		{"center": Vector2(54, -16), "radius": 5.0, "y": 0.0},
	]
	var path := PackedVector2Array([Vector2(START.x, START.z), Vector2(-10, 4), Vector2(10, 2), Vector2(30, 4), Vector2(44, 4)])
	var hoof := PackedVector2Array([Vector2(47, -3), Vector2(52, 0), Vector2(55, 2), Vector2(58, 3)])
	if ResourceLoader.exists("res://levels/kit/ground.gd"):
		var G = load("res://levels/kit/ground.gd")
		ground = G.new({"origin": Vector3(-45, 0, -40), "size": Vector2(130, 80), "cell": 1.0, "style": "dunes",
			"seed": 11, "amp": 2.4, "flats": flats, "paths": [path, hoof]})
		ground.build(level)
		return
	_box(Vector3(20, -0.25, 0), Vector3(140, 0.5, 80), Color("d0b384"))
	var lp := LowPoly.new(5)
	var rng := RandomNumberGenerator.new()
	rng.seed = 21
	for i in 26:  # كثبان منخفضة بعيدة عن الطريق
		var x := rng.randf_range(-40, 90)
		var z := rng.randf_range(-36, 36)
		if absf(z - 3.0) < 9.0 or Vector2(x - ARENA.x, z).length() < 16.0:
			continue
		lp.blob(Vector3(x, -0.6, z), Vector3(rng.randf_range(4, 9), rng.randf_range(1.0, 2.2), rng.randf_range(3, 6)), Color("e6cf9f"), 9, 4, 0.15, 0.03)
	level.add_child(lp.mesh(LowPoly.material()))


func _gy(x: float, z: float) -> float:
	return ground.height(x, z) if ground != null else 0.0


## يستدعي قطعة من مكتبة الفنان، وإلا البديل البسيط
func _kit(name: String, lp: LowPoly, args: Array) -> bool:
	if K != null and K.has_method(name):
		K.callv(name, [lp] + args)
		return true
	return false


func _scenery() -> void:
	var lp := LowPoly.new(9)
	# الجبل والشق الذي خرجا منه
	if not _kit("cliff_outcrop", lp, [Vector3(-33, 0, 2), PI / 2, 1.0, 3]):
		for i in 7:
			lp.blob(Vector3(-36 + (i % 2) * 1.5, 1.5 + i * 0.3, -8 + i * 3.0), Vector3(4, 3.5 + (i % 3), 3), Color("7e6a5a"), 7, 4, 0.3, 0.03)
	# فراغ مقصود: سنطة وحيدة، وصخور قليلة، وشجيرات يابسة (≥ 40% فراغ)
	if not _kit("acacia", lp, [Vector3(8, _gy(8, -7), -7), 0.6, 1.0, 1]):
		lp.cyl(Vector3(8, 0, -7), 2.2, 0.18, 0.1, Color("5b4b3d"))
		lp.blob(Vector3(8, 2.6, -7), Vector3(2.6, 0.45, 2.2), Color("6d7a52"), 8, 3, 0.2, 0.03)
	var rng := RandomNumberGenerator.new()
	rng.seed = 4
	for i in 14:
		var p := Vector3(rng.randf_range(-22, 40), 0, rng.randf_range(-14, 16))
		if absf(p.z - 3.0) < 2.5:
			continue
		p.y = _gy(p.x, p.z)
		if i % 3 == 0:
			if not _kit("rock_cluster", lp, [p, rng.randf() * TAU, 1.0, i, "s" if i % 2 else "m"]):
				lp.blob(p, Vector3(0.7, 0.45, 0.6), Color("a38c74"), 6, 3, 0.3, 0.03)
		elif not _kit("shrub", lp, [p, rng.randf() * TAU, 1.0, i]):
			lp.blob(p + Vector3(0, 0.2, 0), Vector3(0.45, 0.3, 0.45), Color("7d8a4c"), 6, 3, 0.35, 0.03)
	level.add_child(lp.mesh(LowPoly.material()))
	# الجبل جسم صلب
	_box(Vector3(-36, 2, 2), Vector3(4, 4, 30), Color.WHITE, false)


func _camp() -> void:
	var lp := LowPoly.new(13)
	var tent := CAMP + Vector3(-2, 0, 3.5)
	if not _kit("goat_tent", lp, [tent, -0.35, 1.0, 1]):
		lp.box(tent + Vector3(0, 0.8, 0), Vector3(6, 0.15, 4), Color("2c2441"), -0.35)
		for c in [Vector3(-2.8, 0, -1.8), Vector3(2.8, 0, -1.8), Vector3(-2.8, 0, 1.8), Vector3(2.8, 0, 1.8)]:
			lp.cyl(tent + Basis(Vector3.UP, -0.35) * c, 1.6, 0.05, 0.05, Color("5b4b3d"))
	_box(tent + Vector3(0, 0.8, 0), Vector3(5.6, 1.6, 3.6), Color.WHITE, false)
	var fire := CAMP + Vector3(1.5, 0, 0.5)
	if not _kit("fire_pit", lp, [fire, 0.0, 1.0, 2]):
		for i in 7:
			var a := TAU * i / 7.0
			lp.blob(fire + Vector3(cos(a) * 0.55, 0.1, sin(a) * 0.55), Vector3(0.18, 0.13, 0.16), Color("6b5a6a"), 5, 3, 0.2, 0.02)
	var well := CAMP + Vector3(-3, 0, -9)
	if not _kit("stone_well", lp, [well, 0.2, 1.0, 3]):
		lp.cyl(well, 0.8, 0.85, 0.85, Color("a38c74"), 9)
	_box(well + Vector3(0, 0.4, 0), Vector3(1.6, 0.8, 1.6), Color.WHITE, false)
	if not _kit("trough", lp, [well + Vector3(2.2, 0, 0.6), 0.1, 1.0, 4]):
		lp.box(well + Vector3(2.2, 0.25, 0.6), Vector3(1.8, 0.5, 0.6), Color("8a6f56"), 0.1)
	for j in 3:
		if not _kit("water_jar", lp, [tent + Vector3(3.4, 0, -1.2 + j * 0.5), 0.0, 1.0, j]):
			lp.cyl(tent + Vector3(3.4, 0, -1.2 + j * 0.5), 0.5, 0.18, 0.12, Color("b0916a"), 7)
	# العين شمالاً: ماء ونخلات (النخل حيث الماء فقط)
	var spring := Vector3(54, 0, -16)
	if not _kit("spring_pool", lp, [spring, 0.0, 1.0, 5]):
		lp.cyl(spring + Vector3(0, -0.05, 0), 0.12, 2.2, 2.3, Color("8a6f56"), 10)
	for k in 3:
		var pp := spring + Vector3(cos(k * 2.1) * 3.2, 0, sin(k * 2.1) * 2.6)
		if not _kit("date_palm", lp, [pp, k * 1.3, 1.0 + k * 0.1, k]):
			lp.cyl(pp, 4.5, 0.2, 0.14, Color("7e6a5a"))
			lp.blob(pp + Vector3(0, 4.6, 0), Vector3(1.8, 0.5, 1.8), Color("4a5a35"), 7, 3, 0.4, 0.03)
	var water := MeshInstance3D.new()
	var wm := CylinderMesh.new()
	wm.top_radius = 2.0
	wm.bottom_radius = 2.0
	wm.height = 0.05
	wm.radial_segments = 12
	water.mesh = wm
	water.position = spring + Vector3(0, 0.03, 0)
	water.material_override = _mat(Color("6f93ad"), 0.15)
	level.add_child(water)
	level.add_child(lp.mesh(LowPoly.material()))
	# النار: ضوء يرتجف ودخان عالٍ يُرى من بعيد
	fire_light = OmniLight3D.new()
	fire_light.light_color = Color(1, 0.6, 0.28)
	fire_light.light_energy = 0.6
	fire_light.omni_range = 7.0
	fire_light.position = fire + Vector3(0, 0.6, 0)
	level.add_child(fire_light)
	flames.append(fire_light)
	var flame := MeshInstance3D.new()
	var fm := CylinderMesh.new()
	fm.top_radius = 0.0
	fm.bottom_radius = 0.25
	fm.height = 0.55
	fm.radial_segments = 5
	flame.mesh = fm
	flame.position = fire + Vector3(0, 0.3, 0)
	flame.material_override = _mat(Color("e1a62c"), 2.0)
	level.add_child(flame)
	var smoke := CPUParticles3D.new()
	smoke.amount = 40
	smoke.lifetime = 7.0
	smoke.position = fire + Vector3(0, 0.6, 0)
	smoke.direction = Vector3(0.15, 1, 0)
	smoke.spread = 6.0
	smoke.initial_velocity_min = 1.1
	smoke.initial_velocity_max = 1.5
	smoke.gravity = Vector3(0.12, 0.05, 0)
	smoke.scale_amount_min = 0.5
	smoke.scale_amount_max = 1.2
	var sm := SphereMesh.new()
	sm.radius = 0.35
	sm.height = 0.7
	sm.radial_segments = 6
	sm.rings = 3
	smoke.mesh = sm
	var smat := StandardMaterial3D.new()
	smat.albedo_color = Color(0.7, 0.68, 0.72, 0.55)
	smat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	smat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	smoke.material_override = smat
	var curve := Curve.new()
	curve.add_point(Vector2(0, 0.5))
	curve.add_point(Vector2(1, 2.2))
	smoke.scale_amount_curve = curve
	level.add_child(smoke)
	# عم مرزوق وبَرق
	marzouq = _person({"robe": Color("4a3a55"), "head": "turban", "beard": true, "height": 1.7, "staff": true}, 7)
	marzouq.position = CAMP + Vector3(2.6, 0, -0.6)
	marzouq.rotation.y = PI * 0.75
	level.add_child(marzouq)
	dog = Node3D.new()
	var dlp := LowPoly.new(3)
	if not _kit("dog", dlp, [Vector3.ZERO, 0.0, 1.0, 1]):
		dlp.blob(Vector3(0, 0.3, 0), Vector3(0.45, 0.22, 0.2), Color("8a6f56"), 6, 3, 0.1, 0.02)
		dlp.blob(Vector3(0.45, 0.45, 0), Vector3(0.16, 0.14, 0.13), Color("7e6a5a"), 5, 3, 0.1, 0.02)
	dog.add_child(dlp.mesh(LowPoly.material()))
	dog.position = tent + Vector3(2.0, 0, 2.2)
	dog.rotation.y = 2.4
	level.add_child(dog)


func _person(look: Dictionary, seed_: int) -> Node3D:
	var n := Node3D.new()
	var lp := LowPoly.new(seed_)
	if not _kit("person", lp, [Vector3.ZERO, 0.0, 1.0, look]):
		var h: float = look.get("height", 1.7)
		lp.cyl(Vector3.ZERO, h * 0.8, 0.34, 0.2, look.get("robe", Color("4a3a55")), 7)
		lp.blob(Vector3(0, h * 0.86, 0), Vector3(0.14, 0.16, 0.14), Color("b0805c"), 6, 4, 0.05, 0.02)
		lp.blob(Vector3(0, h * 0.95, 0), Vector3(0.17, 0.09, 0.17), Color("f4e6c0"), 6, 3, 0.05, 0.02)
		if look.get("staff", false):
			lp.cyl(Vector3(0.32, 0, 0.1), h * 1.05, 0.03, 0.03, Color("5b4b3d"), 5)
	n.add_child(lp.mesh(LowPoly.material()))
	var col := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.32
	cap.height = 1.7
	cs.shape = cap
	cs.position.y = 0.85
	col.add_child(cs)
	n.add_child(col)
	return n


## سور على قطعة مستقيمة: جسم صلب + شكل
func _seg_wall(a: Vector3, b: Vector3, h: float, kind: String, lp: LowPoly) -> StaticBody3D:
	var d := b - a
	var len := Vector2(d.x, d.z).length()
	var yaw := atan2(-d.z, d.x)
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(len + 0.3, h, 0.36)
	cs.shape = bs
	body.add_child(cs)
	body.position = (a + b) * 0.5 + Vector3(0, h * 0.5, 0)
	body.rotation.y = yaw
	level.add_child(body)
	var done := false
	if kind == "rib":
		done = _kit("palm_rib_fence", lp, [a, b, h])
	else:
		done = _kit("dry_stone_wall", lp, [a, b, h, int(a.x * 7 + a.z * 3)])
	if not done:
		var n := int(ceil(len / 0.45))
		for i in n:
			var p := a.lerp(b, (i + 0.5) / n)
			if kind == "rib":
				lp.box(p + Vector3(0, h * 0.5, 0), Vector3(0.08, h, 0.08), Color("8a6f56"), yaw)
			else:
				lp.blob(p + Vector3(0, h * 0.35, 0), Vector3(0.3, h * 0.45, 0.24), Color("a38c74") if i % 3 else Color("8a6f56"), 6, 3, 0.25, 0.03)
				lp.blob(p + Vector3(0, h * 0.85, 0), Vector3(0.24, 0.16, 0.2), Color("c8b394"), 5, 3, 0.25, 0.03)
	return body


func _L(v: Vector2, y := 0.0) -> Vector3:
	return Vector3(ARENA.x + v.x, y, ARENA.z + v.y)


func _arena() -> void:
	var lp := LowPoly.new(17)
	for s in SEGS:
		_seg_wall(_L(s[0]), _L(s[1]), s[2], s[3], lp)
	# رقعة العشب خلف الثغرة: هي ما تجرّ النعاج
	for i in 9:
		var a := TAU * i / 9.0
		var p := _L(LURE + Vector2(cos(a), sin(a)) * (0.4 + (i % 3) * 0.5))
		if not _kit("shrub", lp, [p, a, 0.8, i]):
			lp.blob(p + Vector3(0, 0.15, 0), Vector3(0.4, 0.25, 0.4), Color("7d8a4c"), 6, 3, 0.3, 0.03)
	level.add_child(lp.mesh(LowPoly.material()))
	# البوابة: ورقتان تنغلقان (الجسم الصلب لا يعمل إلا بعد الإغلاق)
	gate_body = StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(0.3, 1.2, 2.0)
	cs.shape = bs
	cs.disabled = true
	gate_body.add_child(cs)
	gate_body.position = _L(Vector2(4.2, 0), 0.6)
	level.add_child(gate_body)
	for side in [-1.0, 1.0]:
		var hinge := Node3D.new()
		hinge.position = _L(Vector2(4.2, side * 1.0))
		var leaf := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.08, 1.0, 1.0)
		leaf.mesh = bm
		leaf.material_override = _mat(Color("7e6a5a"))
		leaf.position = Vector3(0, 0.55, -side * 0.5)
		hinge.add_child(leaf)
		hinge.rotation.y = side * 1.45  # مفتوحة للخارج
		level.add_child(hinge)
		gate_leaves.append(hinge)
	# النعاج
	var slp := LowPoly.new(23)
	if not _kit("sheep_mesh", slp, [Vector3.ZERO, 0.0, 1.0, false, 0]):
		slp.blob(Vector3(0, 0.45, 0), Vector3(0.45, 0.3, 0.3), Color("f4e6c0"), 7, 4, 0.12, 0.02)
		slp.blob(Vector3(0.42, 0.55, 0), Vector3(0.14, 0.13, 0.11), Color("4a3a55"), 5, 3, 0.05, 0.02)
		for lx in [-0.22, 0.22]:
			for lz in [-0.13, 0.13]:
				slp.box(Vector3(lx, 0.15, lz), Vector3(0.07, 0.3, 0.07), Color("4a3a55"))
	sheep_mesh = slp.st.commit()
	drift_mark = MeshInstance3D.new()
	var pm := PrismMesh.new()
	pm.size = Vector3(0.22, 0.3, 0.06)
	drift_mark.mesh = pm
	drift_mark.rotation.z = PI
	drift_mark.material_override = _mat(Color("e1a62c"), 1.6)
	drift_mark.visible = false
	level.add_child(drift_mark)


func _make_rings() -> void:
	for k in 2:
		var r := MeshInstance3D.new()
		var tm := TorusMesh.new()
		tm.rings = 24
		tm.ring_segments = 3
		r.mesh = tm
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = Color("f7e098") if k == 0 else Color("e1a62c")
		r.material_override = m
		r.scale = Vector3(1, 0.05, 1)
		r.visible = false
		r.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		level.add_child(r)
		if k == 0:
			tm.inner_radius = 0.42
			tm.outer_radius = 0.5
			ring_active = r
		else:
			tm.inner_radius = 0.9
			tm.outer_radius = 1.0
			ring_wall = r


func _start_audio() -> void:
	add_child(_sfx)
	ambience("amb_desert", 1.5)
	_wind = AudioStreamPlayer.new()
	_wind.stream = _loop(Px.sfx("wind"))
	_wind.volume_db = -12
	_wind.autoplay = true
	add_child(_wind)
	var f := AudioStreamPlayer3D.new()
	f.stream = _loop(Px.sfx("fire"))
	f.unit_size = 4.0
	f.volume_db = -8
	f.autoplay = true
	f.position = CAMP + Vector3(1.5, 0.8, 0.5)
	level.add_child(f)


func _music(cue: String, fade := 2.0) -> void:
	music(cue, fade)


func _sting(cue: String) -> void:
	sting(cue)


func _snd(n: String, pitch := 1.0, db := -6.0) -> void:
	var p := AudioStreamPlayer.new()
	p.stream = Px.sfx(n)
	p.pitch_scale = pitch
	p.volume_db = db
	add_child(p)
	p.play()
	p.finished.connect(p.queue_free)


func _npc_say(text: String) -> void:
	hud.bark(marzouq, 2.0, "مرزوق", text)


# ---------- القصة ----------

func _level_start() -> void:
	torch.visible = false  # النهار: الشعلة مطفأة في الحقيبة
	orbit_enabled = true
	_smoke_arrow = _make_arrow()
	add_child(_smoke_arrow)
	if Engine.has_meta("skip_intro"):
		phase = "walk"
		return
	_c02.call_deferred()


func _c02() -> void:
	_music("dawn_ney", 0.5)
	await get_tree().create_timer(1.2).timeout
	await dialog.play([
		["صخر", "(لاهثاً) اتنفّست… كنت فاكر مش هنطلع."],
		["غانم", "قلت لك هنطلع."],
		["", "الهاتف يرنّ. غانم يضعه على مكبّر الصوت."],
		["الأم", "غانم؟ يا ضنايا، صوتك مقطوع. إنتو فين؟"],
		["غانم", "في الصعيد يا ماما. شغل. بكرة أكلمك."],
		["الأم", "انتبه لأخوك يا غانم. ده لسه عيّل."],
		["صخر", "(بصوت عالٍ) أنا كبرت يا ماما!"],
		["الأم", "كبرت وإنت في عيني."],
		["غانم", "حاضر يمّه."],
	])
	phase = "walk"
	_music("desert_walk", 4.0)


func _update_walk(delta: float) -> void:
	var x := active.position.x
	if x > START.x + 10 and not said.has("w1"):
		_say(ghanim, "تعالَ. مش وقت الفرجة.", "w1")
	if x > -8 and pal_name == "dawn":
		_sky("noon", 22.0, 1.12)
	if x > 12 and not said.has("w2"):
		_say(sakhr, "شايف الدخان؟ في ناس.", "w2")
	if x > 28 and not said.has("w3"):
		_say(sakhr, "غانم… عطشان.", "w3")
	if _flat(active.position - CAMP) < 9.0 and phase == "walk":
		phase = "camp"
		_c03()
	_smoke_arrow.visible = phase == "walk" and _flat(active.position - CAMP) > 14.0


func _c03() -> void:
	_music("camp_day", 3.0)
	sakhr.follow_target = null
	active.input_dir = Vector2.ZERO
	for b in [ghanim, sakhr]:
		b.velocity = Vector3.ZERO
	ghanim.position = marzouq.position + Vector3(-1.6, 0.1, 0.7)
	sakhr.position = marzouq.position + Vector3(-1.3, 0.1, -0.8)
	dialog_focus = marzouq.position + Vector3(-0.9, 0.9, 0)
	await get_tree().create_timer(0.8).timeout
	await dialog.play([
		["", "صخر يسقط على ركبتيه. رجل عجوز يأتي بقُلّة ماء، وكلب يشمّ يده."],
		["مرزوق", "ولا كلمة. اشرب الأول."],
		["صخر", "الله يخليك يا عم."],
		["مرزوق", "ولد زي الورد. إنتو خارجين من الجبل ده؟ ما حدّش بيطلع منه."],
		["غانم", "ما معانا فلوس يا حاج. بس خد دي. تمن الميّة والضيافة."],
		["", "غانم يضع تمثالاً ذهبياً صغيراً في كفّ العجوز."],
		["مرزوق", "أنا بسقي الضيف ببلاش."],
		["غانم", "خدها. أنا مستعجل، وما بحبّش حد يشيل لي جميلة."],
		["مرزوق", "(يمسك التمثال) …ده وش عيّل."],
		["صخر", "أيوه يا عم. وش عيّل."],
		["مرزوق", "طيب. بس اعرفوا: العطية عندنا ما بترجعش."],
	])
	game.flags["gift_marzouq"] = true
	await get_tree().create_timer(0.4).timeout
	await dialog.play([
		["مرزوق", "الهبّة جاية مع المغرب. والغنم لسه برّه في الحوش."],
		["مرزوق", "عايز تشيل جميلة؟ دخّلوها الحظيرة قبل ما الشمس تغيب."],
		["غانم", "(لصخر) شغلانة نص ساعة. وبعدين نمشي."],
	])
	dialog_focus = null
	_begin_herd()


# ---------- مهمة الغنم ----------

func _begin_herd() -> void:
	var fade := ColorRect.new()
	fade.color = Color(0.03, 0.02, 0.04, 0)
	fade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(fade)
	var tw := create_tween()
	tw.tween_property(fade, "color:a", 1.0, 0.5)
	await tw.finished
	_setup_herd()
	await get_tree().create_timer(0.3).timeout
	var tw2 := create_tween()
	tw2.tween_property(fade, "color:a", 0.0, 0.6)
	tw2.tween_callback(fade.queue_free)
	await tw2.finished
	await dialog.play([
		["مرزوق", "الغنم بتهرب من اللي ماشي."],
		["مرزوق", "واللي واقف؟ تحسبه حيطة."],
		["مرزوق", "واحد يسوق، وواحد يقف عند الفتحة."],
	])
	phase = "herd"
	_music("mission_herding", 1.5)
	_switches_at_start = _switches


func _setup_herd() -> void:
	_tries += 1
	phase = "brief"
	orbit_enabled = false
	cam_yaw = 0.0
	cam_yaw_to = 0.0
	cam_zoom = 1.0
	cam_zoom_to = 1.0
	cam_fixed = ARENA + Vector3(0.3, 0.8, 0)
	_look = cam_fixed
	for b in [ghanim, sakhr]:
		b.follow_target = null
		b.goto_pos = null
		b.velocity = Vector3.ZERO
	ghanim.position = _L(Vector2(-5.5, 3.0), 0.1)
	sakhr.position = _L(Vector2(-5.0, -3.0), 0.1)
	_set_active(ghanim)
	marzouq.position = _L(Vector2(-2.5, 6.4))
	marzouq.rotation.y = 0.0
	dog.position = _L(Vector2(-3.4, 6.8))
	flock = Flock.new(17 + _tries)
	var fs := []
	for s in SEGS:
		fs.append([s[0], s[1]])
	flock.fences = fs
	flock.lures = [LURE]
	flock.lost_box = Rect2(-7.5, -6.5, 15.0, 13.0)
	flock.return_all = true
	flock.lost_return = 12.0
	flock.spawn(SHEEP_N, Vector2(-3.5, 0), 2.0)
	for n in sheep_nodes:
		n.queue_free()
	sheep_nodes.clear()
	for i in SHEEP_N:
		var n := MeshInstance3D.new()
		n.mesh = sheep_mesh
		n.material_override = LowPoly.material()
		level.add_child(n)
		sheep_nodes.append(n)
	_sync_sheep(0.0)
	herd_left = HERD_TIME
	_pluck_n = 0
	gate_body.get_child(0).disabled = true
	for i in gate_leaves.size():
		gate_leaves[i].rotation.y = (-1.0 if i == 0 else 1.0) * 1.45
	still_t = {ghanim: 1.0, sakhr: 1.0}
	hud.set_count(_count_text())
	hud.set_timer(herd_left)
	_sky("noon", 0.6)


func _count_text() -> String:
	return Hud.digits(flock.count_in_pen()) + "/" + Hud.digits(SHEEP_N)


func _bros() -> Array:
	var out := []
	for b in [ghanim, sakhr]:
		var sp := Vector2(b.velocity.x, b.velocity.z).length()
		out.append({"p": Vector2(b.position.x - ARENA.x, b.position.z - ARENA.z), "speed": sp, "still_t": still_t.get(b, 0.0), "who": b.who})
	return out


func _update_herd(delta: float) -> void:
	if dialog.active:
		return
	for b in [ghanim, sakhr]:
		var sp := Vector2(b.velocity.x, b.velocity.z).length()
		still_t[b] = 0.0 if sp >= Flock.MOVING_V else still_t.get(b, 0.0) + delta
	var ev := flock.step(delta, _bros())
	for e in ev:
		match e.e:
			"settled":
				_snd("pluck", PENTA[mini(_pluck_n, PENTA.size() - 1)], -4.0)
				_pluck_n += 1
				_snd("baa", randf_range(1.05, 1.25), -14.0)
			"lost":
				_snd("baa", 0.8, -8.0)
				_say(sakhr if active == ghanim else ghanim, "واحدة طلعت!", "lost%d" % flock.count_lost(), true)
			"back":
				_snd("baa", 1.1, -10.0)
				_npc_say("رجّعتها لكم. ركّزوا!")
			"panic":
				_snd("baa", 1.3, -4.0)
				_snd("baa", 1.15, -6.0)
				shake = 0.35
				_npc_say("على مهلكم! واحد بس يمشي!")
			"drift":
				drift_i = e.i
				_snd("baa", 1.2, -9.0)
				if not said.has("drift_hint"):
					said["drift_hint"] = true
					_npc_say("شوف اللي ماشية للفتحة! وقّف قدّامها!")
	_sync_sheep(delta)
	hud.set_count(_count_text())
	herd_left -= delta / maxf(Engine.time_scale, 0.01)
	hud.set_timer(maxf(herd_left, 0.0))
	# الشمس تنزل مع الساعة: الفجر الحقيقي للغروب هو الساعة نفسها
	if herd_left < HERD_TIME - 3.0 and pal_name == "noon":
		_sky("sunset", herd_left, 1.0)
	# تلميح بعد التعثر: لا تبديل خلال 25 ث ونعجة تتجه للفتحة
	_hint_t += delta
	if _hint_t > 25.0 and _switches == _switches_at_start and not said.has("sw_hint"):
		said["sw_hint"] = true
		_say(ghanim, "صخر! اقف عند الفتحة… (بدّل)", "", true)
	if herd_left <= 0.0:
		_herd_fail()
	elif herd_left < 15.0 and not said.has("late"):
		said["late"] = true
		_snd("bell", 0.8, -10.0)
		_npc_say("الشمس بتغيب!")
	_update_rings()


func _sync_sheep(delta: float) -> void:
	for i in flock.sheep.size():
		var s: Flock.Sheep = flock.sheep[i]
		var n := sheep_nodes[i]
		if s.state == "lost":
			n.visible = s.lost_t < 1.0
			n.scale = Vector3.ONE * maxf(0.05, 1.0 - s.lost_t)
			continue
		n.visible = true
		n.scale = Vector3.ONE
		var y := _gy(ARENA.x + s.p.x, s.p.y)
		var mv := s.v.length()
		var bob := absf(sin(flock.time * (9.0 + mv * 4.0) + i)) * minf(mv, 1.5) * 0.06
		n.position = _L(s.p, y + bob)
		if mv > 0.12:
			var want := atan2(-s.v.y, s.v.x)
			n.rotation.y = lerp_angle(n.rotation.y, want, minf(1.0, delta * 10.0))
	if drift_i >= 0 and drift_i < flock.sheep.size() and flock.sheep[drift_i].drift_t > 0.0 and flock.sheep[drift_i].state != "lost":
		drift_mark.visible = true
		drift_mark.position = sheep_nodes[drift_i].position + Vector3(0, 1.15 + 0.08 * sin(flock.time * 6.0), 0)
	else:
		drift_mark.visible = false


func _update_rings() -> void:
	var on := phase == "herd"
	ring_active.visible = on
	ring_wall.visible = on
	if not on:
		return
	ring_active.position = active.position + Vector3(0, 0.05, 0)
	var o := _other()
	var standing: bool = still_t.get(o, 0.0) >= Flock.WALL_DELAY
	ring_wall.visible = standing
	var rw: float = Flock.WALL[o.who]
	ring_wall.scale = Vector3(rw, 0.05, rw)
	ring_wall.position = o.position + Vector3(0, 0.05, 0)


func _gate_post() -> Vector3:
	return _L(Vector2(4.2, -1.5))


func _herd_win() -> void:
	phase = "won"
	finished = false
	gate_body.get_child(0).disabled = false
	_snd("gate", 1.0, -4.0)
	for i in gate_leaves.size():
		create_tween().tween_property(gate_leaves[i], "rotation:y", 0.0, 0.5).set_trans(Tween.TRANS_BACK)
	hud.set_timer(-1)
	hud.set_count("")
	ring_active.visible = false
	ring_wall.visible = false
	drift_mark.visible = false
	cam_fixed = null
	_sting("sting_win")
	var lost := flock.count_lost()
	var dt := HERD_TIME - herd_left
	var sw := _switches - _switches_at_start
	var stars := 1 + int(lost == 0) + int(lost == 0 and dt <= 120.0)
	game.flags["herd_stars"] = maxi(stars, int(game.flags.get("herd_stars", 0)))
	await get_tree().create_timer(1.2).timeout
	await _c04(stars, sw)


func _herd_fail() -> void:
	phase = "brief"
	_sting("sting_fail")
	hud.set_timer(-1)
	await dialog.play([
		["مرزوق", "الشمس غابت والغنم برّه."],
		["مرزوق", "يلا تاني. والمستعجل بيبعثر القطيع."],
	])
	said.erase("late")
	said.erase("sw_hint")
	_hint_t = 0.0
	_setup_herd()
	phase = "herd"


func _c04(stars: int, sw: int) -> void:
	_music("sunset_story", 2.0)
	for b in [ghanim, sakhr]:
		b.goto_pos = null
	marzouq.position = _L(Vector2(3.0, 6.2))
	marzouq.rotation.y = PI * 0.5
	ghanim.position = _L(Vector2(1.2, 6.3), 0.1)
	sakhr.position = _L(Vector2(2.0, 7.2), 0.1)
	dialog_focus = marzouq.position + Vector3(-0.8, 0.9, 0)
	await dialog.play([
		["", "القطيع في الحظيرة. ظلال طويلة، وغبار يتجمع على الأفق."],
		["مرزوق", "شاطرين. %s" % ["الصغير ده راعي بالفطرة." if sw >= 6 else "بس خلّوا الصغير يقف أكتر، الغنم بتحبه."]],
		["مرزوق", "تلات سنين. نفس الوقت. نفس الريح."],
		["صخر", "حد من أهلك يا عم؟"],
		["مرزوق", "حفيدي. عيد. تسع سنين. طلع يسوق الغنم لوحده وقال لي: أنا راجل. وجات الهبّة."],
		["", "صمت. الريح وحدها."],
		["مرزوق", "قلت يمكن ربنا بعت لي وشه في الدهب. بس ده مش عيد. ده عيّل بيدوّر على أبوه."],
		["غانم", "(بلا استعجال، لأول مرة) …آسف يا حاج."],
		["مرزوق", "ما تتأسفش. خد. اللي بيستنى حد ما ينفعش يمسك حد غيره."],
	])
	_sting("sting_statue")
	shake = 0.15
	game.statues += 1
	game.flags["consent_marzouq"] = true
	await dialog.play([
		["", "التمثال يدفأ في كفّ غانم. يد مرزوق ترتفع… كأن طفلاً مسّ خدّه."],
		["مرزوق", "ولو شفته، قل له: عم مرزوق بيسلّم عليك."],
		["غانم", "حاضر."],
		["مرزوق", "(لصخر) والعصا دي لك. الراعي الصغير ما يمشيش من غير عصاه."],
	])
	_sky("night", 7.0)
	fire_light.light_energy = 1.6
	torch.visible = true
	await get_tree().create_timer(3.0).timeout
	_music("night_camp", 3.0)
	await dialog.play([
		["", "ليلة الخيمة. بَرق يزمجر في الفراغ."],
		["صخر", "غانم… سامع؟ خطوات. خطوات عيّل صغير."],
		["غانم", "ده الحر لسه في دماغك. نام. الصبح فيه عربية على الطريق."],
		["صخر", "…لمّا رجعت الدهب للراجل، حسيت بحاجة؟"],
		["غانم", "حسيت إن الطقم ناقص واحد. نام يا صخر."],
	])
	finished = true
	await get_tree().create_timer(0.8).timeout
	if is_inside_tree() and not Engine.has_meta("no_chapter_jump"):
		game.next_chapter()


# ---------- ربط بالأساس ----------

func _level_context() -> Dictionary:
	if phase == "herd":
		if _flat(active.position - _gate_post()) < 1.6:
			if flock.count_in_pen() >= NEED:
				return {"verb": "اقفل الباب", "id": "gate"}
		return {"id": "none"}
	if phase != "walk":
		return {"id": "none"}
	return {}


func _level_action(id: String) -> void:
	if id == "gate" and phase == "herd":
		if not flock.gate_clear():
			_say(active, "استنى… واحدة على الباب", "", true)
			return
		flock.close_gate()
		_herd_win()


func _switch() -> void:
	if phase == "brief" or phase == "won":
		return
	var before := active
	super._switch()
	if active != before:
		_switches += 1
		game.stats.switches = int(game.stats.get("switches", 0)) + 1
		if phase == "herd":
			_snd("swap", 1.0, -12.0)


func _level_physics(delta: float) -> void:
	match phase:
		"walk":
			_update_walk(delta)
		"herd":
			_update_herd(delta)
	if marzouq and phase != "herd":
		marzouq.rotation.y = lerp_angle(marzouq.rotation.y, atan2(-(active.position.z - marzouq.position.z), active.position.x - marzouq.position.x) + PI / 2, delta * 2.0) if _flat(active.position - marzouq.position) < 6.0 else marzouq.rotation.y


## سهم صغير على حافة الشاشة نحو الدخان: الفراغ واسع والكاميرا قريبة
func _make_arrow() -> Control:
	var c := Control.new()
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.draw.connect(func():
		var to := CAMP - active.position
		var dir := Vector2(to.x, to.z * 0.65).normalized()
		var ctr := c.size * 0.5
		var r := Vector2(c.size.x * 0.44, c.size.y * 0.38)
		var p := ctr + Vector2(dir.x * r.x, dir.y * r.y)
		var pulse := 0.65 + 0.35 * sin(time * 3.0)
		for k in 3:
			c.draw_circle(p - dir * (6 + k * 7) + Vector2(0, -k * 4), 5.0 - k, Color(0.85, 0.82, 0.8, 0.5 * pulse))
		var n := dir.orthogonal()
		c.draw_colored_polygon(PackedVector2Array([p + dir * 9, p - dir * 3 + n * 6, p - dir * 3 - n * 6]), Color(0.97, 0.88, 0.6, 0.85 * pulse)))
	c.process_mode = Node.PROCESS_MODE_ALWAYS
	var t := Timer.new()
	t.wait_time = 0.05
	t.autostart = true
	t.timeout.connect(c.queue_redraw)
	c.add_child(t)
	return c


func _floor_tex() -> Array:
	return ["sand_01", 0.3]
