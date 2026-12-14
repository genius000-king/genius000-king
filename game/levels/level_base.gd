class_name LevelBase
extends Control
## أساس كل مرحلة: عالم ثلاثي الأبعاد بدقة 640×360، والأخوان، والتحكم، والواجهة، والصوت،
## ومسك اليد، والخوف من الظلمة، والقفز، والحمل والرمي والمسك.
##
## قلب اللعبة: التبديل السريع بين الأخوين. ترمي بأحدهما، والشيء في الهواء، فتنتقل للآخر
## وتركض به ليمسكه. لحظة التبديل والشيء طائر يتباطأ الزمن قليلاً (SLOWMO) كي تكون مهارة لا حظاً.
##
## المرحلة ترث هذا الملف وتعيد تعريف: _build_level، _spawn_points، _level_start،
## _level_context، _level_action، _level_physics، _level_lit، _cam_offset، _on_caught، _on_item_down.
##
## لوحة المفاتيح: أسهم/WASD، Shift جري، مسافة قفز، E الفعل، Q تبديل، C نداء.
## اللمس: يسار الشاشة عصا، ولمسة في اليمين = قفز، وبصمة اليد = الفعل، ووجه أخيك تحت إبهامك = تبديل.

const EXPLORE_CAM := Vector3(0, 7.2, 8.6)
const SLOWMO := 0.35
const PIX := 2  # كل بكسل فن = 2×2 من شاشة 640×360 (ثم ×3 على 1080p)
const LOW_H := 180.0
## المظهر الواقعي (قرار عبدالله): نسيج حقيقي CC0، دقة 640×360، بلا اختزال الألوان
static var real_look := true
const REAL := "res://assets/tex/real/"
const SLOW_REAL := 0.75  # ثوانٍ حقيقية يدوم فيها التباطؤ بعد التبديل

var world := Node3D.new()
var level := Node3D.new()
var cam := Camera3D.new()
var ghanim := Brother.new()
var sakhr := Brother.new()
var active: Brother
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
var flames: Array[OmniLight3D] = []
var brazier_pos: Array[Vector3] = []
var dialog_zoom := 0.72   # تقريب الكاميرا وقت الحوار
var box_plain := false
var torch_base := 2.5
var flame_base := 1.5
var torch: OmniLight3D
var time := 0.0
var _look := Vector3.ZERO
var _steps := {}
var _sfx := AudioStreamPlayer.new()
var _cam_snap := 0.0
# الحمل والرمي
var items: Array[Throwable] = []
var marker: MeshInstance3D
var _slow_left := 0.0
var catches := 0
var drops := 0
var env: Environment
var view3d: SubViewport
var pal_mat: ShaderMaterial
var pal_name := ""
var fill: DirectionalLight3D
# كاميرا مدارية: تلف 360° حول الأخ النشط وتقرّب/تبعّد. الحركة دائماً نسبةً للشاشة
var orbit_enabled := false
var cam_yaw := 0.0
var cam_yaw_to := 0.0
var cam_zoom := 1.0
var cam_zoom_to := 1.0
const ZOOM_MIN := 0.45
const ZOOM_MAX := 1.9
var cam_fixed = null    # Vector3: إطار ثابت (مهمة الرعي: الساحة كلها بلا تتبّع ولا تدوير)
var dialog_focus = null  # Vector3: مركز لقطة الحوار إن كان فيها شخص ثالث
var game: Node  # autoload «Game» (يُنشأ إن غاب، كما في اختبارات -s)
var _rdrag := {}  # لمسة يمين الشاشة: سحب = تدوير/تقريب، نقرة = قفز


static func game_node(tree: SceneTree) -> Node:
	var g := tree.root.get_node_or_null("Game")
	if g == null:
		g = load("res://core/game.gd").new()
		g.name = "Game"
		tree.root.add_child(g)
	return g


func _ready() -> void:
	game = game_node(get_tree())
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	Engine.time_scale = 1.0
	_build_view()
	_build_level()
	if real_look:
		_realify(level)
	_build_ui()
	_make_marker()
	ghanim.setup("ghanim", 1.8, Color(0.75, 0.45, 0.25))
	sakhr.setup("sakhr", 1.5, Color(0.9, 0.88, 0.8))
	if ResourceLoader.exists("res://assets/models/ghanim_v4.glb"):
		ghanim.set_model("res://assets/models/ghanim_v4.glb", 1.8)
		sakhr.set_model("res://assets/models/sakhr_v4.glb", 1.5)
	else:
		ghanim.set_model("res://assets/models/ghanim.glb")
		sakhr.set_model("res://assets/models/sakhr.glb")
	var sp := _spawn_points()
	ghanim.position = sp[0]
	sakhr.position = sp[1]
	world.add_child(ghanim)
	world.add_child(sakhr)
	nav = LevelNav.new()  # خريطة المشي: الأرض من الجدار (للأخ المنادى والسهم والخريطة)
	level.add_child(nav)
	nav.setup(level)
	ghanim.path_fn = nav.path
	sakhr.path_fn = nav.path
	_scatter_pots()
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
	for b in [ghanim, sakhr]:
		b.stuck.connect(func(): _say(b, "ما أقدر أعدّي من هنا… تعال خذني.", "", true))
	_set_active(ghanim)
	sakhr.follow_target = ghanim
	cam.position = ghanim.position + _cam_offset()
	_look = ghanim.position
	_start_audio()
	_level_start()


# ---------- المظهر الواقعي ----------

## أرضية المرحلة: [اسم النسيج، تكرار/م]
func _floor_tex() -> Array:
	return ["large_sandstone_blocks_01", 0.25]


func _real_mat(name: String, scale: float, detail := false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = load(REAL + name + ("_detail.png" if detail else "_diff.jpg"))
	m.normal_enabled = true
	m.normal_texture = load(REAL + name + "_nor_gl.jpg")
	m.normal_scale = 1.0 if detail else (0.3 if name == "sand_01" else 1.4)
	m.uv1_triplanar = true
	m.uv1_world_triplanar = true
	m.uv1_scale = Vector3.ONE * scale
	m.vertex_color_use_as_albedo = detail  # التفاصيل تضرب لون المجسم ولا تغيّر صبغته
	m.roughness = 0.95
	m.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	return m


## يمر على المشهد: الأرضيات الواسعة تأخذ نسيج الأرض، وكل مجسم ملوّن يأخذ حُبيبات جص/حجر فوق لونه
func _realify(root: Node) -> void:
	var ft := _floor_tex()
	var floor_m := _real_mat(ft[0], ft[1])
	var detail_m := _real_mat("clay_plaster", 0.6, true)
	var rock_m := _real_mat("dry_riverbed_rock", 0.5, true)
	_realify_node(root, floor_m, detail_m, rock_m)


func _realify_node(n: Node, floor_m: Material, detail_m: Material, rock_m: Material) -> void:
	if n is Brother or n.has_meta("keep_look"):
		return
	for c in n.get_children():
		_realify_node(c, floor_m, detail_m, rock_m)
	if not (n is MeshInstance3D) or n.mesh == null:
		return
	var bb: AABB = n.get_aabb()
	var mo = n.material_override
	if bb.size.x * bb.size.z > 20.0 and bb.size.y < maxf(1.2, 0.12 * sqrt(bb.size.x * bb.size.z)) and (mo == null or mo is StandardMaterial3D):
		n.material_override = floor_m
	elif mo is StandardMaterial3D and mo.vertex_color_use_as_albedo and mo.albedo_texture == null:
		n.material_override = rock_m if n.has_meta("rock") else detail_m
	elif mo is StandardMaterial3D and mo.albedo_texture == null and not mo.vertex_color_use_as_albedo and mo.emission_enabled == false:
		var dm: StandardMaterial3D = detail_m.duplicate()
		dm.vertex_color_use_as_albedo = false
		dm.albedo_color = mo.albedo_color
		n.material_override = dm


# ---------- ما تعيد المرحلة تعريفه ----------

func _build_level() -> void:
	pass


func _spawn_points() -> Array:
	return [Vector3(3, 0.1, 0), Vector3(2, 0.1, 1.5)]


func _level_start() -> void:
	pass


## يرجع {} إذا لا شيء، أو {"verb":..., "id":...}، أو {"id": "none"} لمنع أفعال الأساس.
func _level_context() -> Dictionary:
	return {}


func _level_action(_id: String) -> void:
	pass


func _level_physics(_delta: float) -> void:
	pass


func _level_lit(_p: Vector3) -> bool:
	return false


func _fear_paused() -> bool:
	return false


## لوحة المكان عند البداية: cave / dawn / noon / sunset / night (render/palette_*.png). فارغة = بلا لوحة.
func _palette() -> String:
	return ""


## انتقال الجو إلى لوحة أخرى خلال sec ثانية (خانةً بخانة، بلا قفزة)
func set_palette(name: String, sec := 4.0, eye_lift := 1.0) -> void:
	if pal_mat == null or name == pal_name:
		return
	var cur: Texture2D = pal_mat.get_shader_parameter("pal_b")
	var tv = pal_mat.get_shader_parameter("pal_t")
	var t: float = tv if tv != null else 0.0
	if t > 0.5:
		pal_mat.set_shader_parameter("pal_a", cur)
	pal_mat.set_shader_parameter("pal_b", load("res://render/palette_%s.png" % name))
	pal_mat.set_shader_parameter("pal_t", 0.0)
	pal_name = name
	var tw := create_tween().set_parallel()
	tw.tween_property(pal_mat, "shader_parameter/pal_t", 1.0, sec).set_trans(Tween.TRANS_SINE)
	if eye_lift != 1.0:  # تكيّف العين: سطوع زائد ثم يهدأ
		pal_mat.set_shader_parameter("lift", eye_lift)
		tw.tween_property(pal_mat, "shader_parameter/lift", 1.0, sec * 0.6).set_delay(sec * 0.4)


## بكسل لكل متر عند التقريب الافتراضي (غانم 1.8 م ≈ 45-50 بكسل في 180 سطراً)
func _ppm() -> float:
	return 44.0


func _cam_offset() -> Vector3:
	return EXPLORE_CAM


func _cam_bias() -> Vector3:
	return Vector3.ZERO


func _cam_lead_k() -> float:
	return 0.32


func _on_caught(_it: Throwable, _b: Brother) -> void:
	pass


func _on_item_down(_it: Throwable, _broke: bool) -> void:
	pass


func _amb_name() -> String:
	return "ambience"


# ---------- خلفية صوت المكان (تتبدّل مع الوقت والمكان) ----------
const AMB_DAY := {"ch0_cave": "amb_cave", "ch1_desert": "amb_desert", "ch2_cairo": "amb_market", "ch3_alex": "amb_market",
	"ch4_luxor": "amb_desert", "ch5_aswan": "amb_river", "ch6_return": "amb_night", "ch7_chest": "amb_temple", "ch8_home": "amb_market"}
const AMB_INDOOR := {"ch4_luxor": "amb_temple", "ch7_chest": "amb_temple"}
var _amb_p: AudioStreamPlayer
var _amb_night_now := false
var _fx: CPUParticles3D
var _fx_kind := ""
var _amb_cur := ""


func _chapter_id() -> String:
	return scene_file_path.get_file().get_basename()


## جزيئات الجو حول اللاعب: غبار في المغارة، ذرات في ضوء السوق، رمل يطير في الصحراء، يراعات بالليل
func ambient_fx(kind: String) -> void:
	if kind == _fx_kind:
		return
	_fx_kind = kind
	if _fx != null:
		var old := _fx
		old.emitting = false
		get_tree().create_timer(6.0).timeout.connect(old.queue_free)
		_fx = null
	if kind == "":
		return
	var p := CPUParticles3D.new()
	p.local_coords = false
	var q := QuadMesh.new()
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.vertex_color_use_as_albedo = true
	m.set_meta("keep_look", true)
	q.material = m
	p.mesh = q
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.gravity = Vector3.ZERO
	match kind:
		"dust":
			q.size = Vector2(0.05, 0.05)
			p.amount = 60
			p.lifetime = 7.0
			p.emission_box_extents = Vector3(9, 1.6, 6)
			p.direction = Vector3(0.3, 0.2, 0)
			p.spread = 180
			p.initial_velocity_min = 0.03
			p.initial_velocity_max = 0.12
			p.color = Color(1.0, 0.9, 0.7, 0.55)
		"motes":
			q.size = Vector2(0.06, 0.06)
			p.amount = 50
			p.lifetime = 6.0
			p.emission_box_extents = Vector3(10, 2.0, 7)
			p.direction = Vector3(1, 0.3, 0)
			p.spread = 120
			p.initial_velocity_min = 0.05
			p.initial_velocity_max = 0.2
			p.color = Color(1.0, 0.95, 0.8, 0.45)
		"sand":
			q.size = Vector2(0.22, 0.03)
			p.amount = 90
			p.lifetime = 2.2
			p.emission_box_extents = Vector3(12, 0.35, 8)
			p.direction = Vector3(1, 0.05, 0.2)
			p.spread = 8
			p.initial_velocity_min = 3.5
			p.initial_velocity_max = 6.0
			p.color = Color(0.95, 0.82, 0.58, 0.35)
		"fireflies":
			q.size = Vector2(0.07, 0.07)
			m.emission_enabled = true
			m.emission = Color(0.85, 1.0, 0.45)
			m.emission_energy_multiplier = 2.5
			p.amount = 24
			p.lifetime = 5.0
			p.emission_box_extents = Vector3(9, 1.2, 6)
			p.direction = Vector3(0, 1, 0)
			p.spread = 180
			p.initial_velocity_min = 0.1
			p.initial_velocity_max = 0.35
			p.color = Color(0.85, 1.0, 0.45, 0.9)
	var fade := Gradient.new()  # تظهر وتختفي بنعومة
	fade.set_color(0, Color(1, 1, 1, 0))
	fade.add_point(0.2, Color(1, 1, 1, 1))
	fade.add_point(0.8, Color(1, 1, 1, 1))
	fade.set_color(fade.get_point_count() - 1, Color(1, 1, 1, 0))
	p.color_ramp = fade
	p.position = Vector3(0, 1.0, 0)
	world.add_child(p)
	p.preprocess = p.lifetime
	_fx = p


func _amb_for_sky(t: String) -> void:
	var id := _chapter_id()
	var n: String = AMB_DAY.get(id, "amb_desert")
	_amb_night_now = t == "night"
	if t == "night":
		n = "amb_river" if id == "ch5_aswan" else "amb_night"
	elif t in ["cave", "indoor"]:
		n = AMB_INDOOR.get(id, "amb_cave")
	elif t == "dawn" and id in ["ch0_cave", "ch6_return", "ch7_chest"]:
		n = "amb_desert"
	elif t == "rain":
		n = "amb_river"
	ambience(n)


func ambience(n: String, fade := 2.5) -> void:
	if n == _amb_cur:
		return
	_amb_cur = n
	ambient_fx({"amb_cave": "dust", "amb_temple": "dust", "amb_market": "motes", "amb_desert": "sand", "amb_night": "fireflies", "amb_river": "fireflies" if _amb_night_now else "motes"}.get(n, ""))
	if _amb_p != null:
		var old := _amb_p
		var tw := create_tween()
		tw.tween_property(old, "volume_db", -50.0, fade)
		tw.tween_callback(old.queue_free)
		_amb_p = null
	if n == "" or not ResourceLoader.exists("res://assets/sfx/%s.wav" % n):
		return
	var p := AudioStreamPlayer.new()
	p.stream = _loop(Px.sfx(n))
	p.volume_db = -50.0
	add_child(p)
	p.play(randf() * 20.0)
	_amb_p = p
	create_tween().tween_property(p, "volume_db", -9.0, fade)


func _start_audio() -> void:
	add_child(_sfx)
	if _amb_name() != "":
		var amb := AudioStreamPlayer.new()
		amb.stream = _loop(Px.sfx(_amb_name()))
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
	# بكسل آرت حقيقي: العالم يُرسم في SubViewport ثابت 320×180 (نفس كثافة صورة المغارة)،
	# ثم مرور اللوحة في SubViewport ثانٍ بنفس الدقة (57 ألف بكسل فقط: خفيف على الجوال)،
	# ثم يُعرض مكبَّراً بلا تنعيم. الواجهة والنصوص فوقه تبقى 640×360 فتبقى العربية مقروءة.
	var low := Vector2i(640, 360) if real_look else Vector2i(int(640.0 / PIX), int(LOW_H))
	var sv := SubViewport.new()
	sv.size = low
	sv.msaa_3d = Viewport.MSAA_DISABLED
	sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(sv)
	view3d = sv
	var pv := SubViewport.new()
	pv.size = low
	pv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(pv)
	var tr := TextureRect.new()
	tr.texture = sv.get_texture()
	tr.size = Vector2(low)
	pal_mat = ShaderMaterial.new()
	pal_mat.shader = load("res://render/pixel_palette.gdshader")
	var pal := _palette()
	pal_mat.set_shader_parameter("enabled", pal != "" and not real_look)
	if pal != "":
		var pt: Texture2D = load("res://render/palette_%s.png" % pal)
		pal_mat.set_shader_parameter("pal_a", pt)
		pal_mat.set_shader_parameter("pal_b", pt)
		pal_name = pal
	tr.material = pal_mat
	pv.add_child(tr)
	var screen := TextureRect.new()
	screen.texture = pv.get_texture()
	screen.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	screen.stretch_mode = TextureRect.STRETCH_SCALE
	screen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	screen.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(screen)
	sv.add_child(world)
	world.add_child(level)
	cam.fov = 38
	# بكسل آرت من الكاميرا نفسها: كاميرا متعامدة (لا منظور)، كثافة ثابتة بكسل/متر، وحدود من العمق
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.near = 0.05
	cam.far = 220.0
	world.add_child(cam)
	var post := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(2, 2)
	post.mesh = q
	post.extra_cull_margin = 16384.0
	post.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var pm := ShaderMaterial.new()
	pm.shader = load("res://render/pixel_outline.gdshader")
	pm.render_priority = 120
	post.material_override = pm
	cam.add_child(post)
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.02, 0.02, 0.04)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.25, 0.27, 0.42)
	env.ambient_light_energy = 1.1
	env.glow_enabled = true
	env.fog_enabled = true
	env.fog_light_color = Color(0.05, 0.05, 0.09)
	env.fog_density = 0.02
	fill = DirectionalLight3D.new()  # ضوء تعبئة بارد من جهة الكاميرا: يُظهر الوجوه والتماثيل
	fill.light_color = Color(0.55, 0.62, 1.0)
	fill.light_energy = 0.45
	fill.rotation_degrees = Vector3(-38, 15, 0)
	world.add_child(fill)
	var we := WorldEnvironment.new()
	we.environment = env
	world.add_child(we)


func music(cue: String, fade := 2.0) -> void:
	var m := get_node_or_null("/root/Music")
	if m != null:
		if cue == "":
			m.stop(fade)
		else:
			m.play(cue, fade)


func sting(cue: String) -> void:
	var m := get_node_or_null("/root/Music")
	if m != null:
		m.stinger(cue)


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
	var k := _ppm() / 64.0  # بكسل النسيج = بكسل الشاشة بالضبط (كثافة الكاميرا نفسها)
	m.uv1_scale = Vector3(k, k, k)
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
		if tex == "" and box_plain:  # الفصول: لون مسطح يظلّله الضوء واللوحة (لا طوب مكرر)
			mi.material_override = _mat(c)
		elif tex == "":  # لا صناديق رمادية: كل كتلة حجر منقوش بلون قريب من لونها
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


func _build_ui() -> void:
	hud = Hud.new()
	hud.cam = cam
	add_child(hud)
	hud.action.connect(_action)
	hud.swap.connect(_switch)
	hud.pad.action.connect(func():
		if dialog.active:
			dialog.advance()
		else:
			_action())
	hud.pad.jump.connect(_jump)
	hud.pad.swap.connect(_switch)
	hud.pad.pause.connect(toggle_pause)
	hud.pad.grab.connect(_grab)
	hud.pad.map.connect(open_map)
	dialog = PapyrusDialog.new()
	add_child(dialog)
	hud.pad.is_blocked = func(): return dialog.active


# ---------- الإيقاف ----------
var _pause_layer: CanvasLayer
var nav: LevelNav
var explored := {}            # خلايا 2م مشيتوها (الخريطة تكشفها فقط)
var _explore_t := 0.0
var _map_layer: CanvasLayer


## زر المسك: خذ أقرب شيء، أو ارمِ اللي بيدك. إذا المكان له فعل مع اللي بيدك (حطّه…) فهو أولى.
func _grab() -> void:
	if finished or dialog.active:
		return
	if active.carrying != null:
		var lc := _level_context()
		if not lc.is_empty() and lc.get("id") != "none":
			_level_action(lc.get("id"))
		else:
			_throw(active)
	elif _nearest_item(active) != null:
		_pickup(active, _nearest_item(active))


## جرار مختومة موزعة على أرض المشي (بعيدة عن البداية وعن أشياء اللغز). بعضها فيه جعران ذهبي:
## سبب للمسك والرمي، وللاستكشاف (الخريطة تبين وين مشيت).
var pots_count := 6
var pots: Array[Throwable] = []


func _scatter_pots() -> void:
	if pots_count <= 0 or Engine.has_meta("no_pots"):
		return
	var map := nav.get_world_3d().navigation_map
	for _i in 120:  # الخادم يسجّل شبكة المشي بعد دورات فيزياء
		await get_tree().physics_frame
		if NavigationServer3D.map_get_iteration_id(map) > 0 and not nav.path(ghanim.position, ghanim.position + Vector3(1, 0, 0)).is_empty():
			break
	if not is_inside_tree():
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(scene_file_path)
	var start := ghanim.position
	var tries := 0
	while pots.size() < pots_count and tries < 300:
		tries += 1
		var p := NavigationServer3D.region_get_random_point(nav.get_rid(), 1, true)
		if p == Vector3.ZERO or _flat(p - start) < 7.0:
			continue
		var near := false
		for it in items:
			if _flat(it.position - p) < 4.0:
				near = true
				break
		if near or not _pot_ok(p):
			continue
		var pth := nav.path(start, p)  # لازم توصل لها مشياً من البداية
		if pth.is_empty() or pth[pth.size() - 1].distance_to(p) > 0.5 or absf(p.y - start.y) > 2.5:
			continue
		var it := _add_item("pot", p + Vector3(0, 0.02, 0))
		it.set_meta("scarab", pots.size() % 2 == 0)  # نصها فيها جعران
		it.set_meta("pot_id", "%s#%d" % [scene_file_path.get_file().get_basename(), pots.size()])
		pots.append(it)


## الفصل يستثني أماكن ألغازه من الجرار
func _pot_ok(_p: Vector3) -> bool:
	return true


func _pot_broke(it: Throwable) -> void:
	if not it.get_meta("scarab", false) or game == null:
		_say(active, ["فاضية.", "ولا شيء.", "تراب بس."][randi() % 3], "", true)
		return
	var found: Dictionary = game.flags.get("scarabs", {})
	found[it.get_meta("pot_id")] = true
	game.flags["scarabs"] = found
	_play("bell", 1.6, -4)
	_play("pluck", 1.2, -6)
	var g := MeshInstance3D.new()  # الجعران يطلع ويلمع
	var sm := SphereMesh.new()
	sm.radius = 0.12
	sm.height = 0.16
	g.mesh = sm
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("e8b33a")
	m.emission_enabled = true
	m.emission = Color("ffcc55")
	m.emission_energy_multiplier = 1.5
	g.material_override = m
	level.add_child(g)
	g.global_position = it.global_position + Vector3(0, 0.3, 0)
	var tw := create_tween()
	tw.tween_property(g, "global_position", it.global_position + Vector3(0, 1.6, 0), 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(g, "scale", Vector3.ZERO, 0.4)
	tw.tween_callback(g.queue_free)
	_say(active, "جعران ذهبي! (%d)" % found.size(), "", true)


func _grab_mode() -> String:
	if active.carrying != null:
		return "throw"
	return "grab" if _nearest_item(active) != null else ""


func _explore() -> void:
	for b in [ghanim, sakhr]:
		var c := Vector2i(floori(b.global_position.x / 2.0), floori(b.global_position.z / 2.0))
		for dz in range(-4, 5):
			for dx in range(-4, 5):
				if dx * dx + dz * dz <= 16:
					explored[c + Vector2i(dx, dz)] = true


## الخريطة: لقطة من فوق للمكان المستكشف + الطريق للهدف. اللعبة تتوقف وهي مفتوحة.
func open_map() -> void:
	if _map_layer != null:
		_close_map()
		return
	if finished or dialog.active or _pause_layer != null:
		return
	_explore()
	var gp = get("goal_pos")
	var route := PackedVector3Array()
	if gp != null and nav != null:
		route = nav.path(active.global_position, gp)
	var r := Rect2(Vector2(active.global_position.x, active.global_position.z), Vector2.ZERO)
	for c: Vector2i in explored:
		r = r.expand(Vector2(c) * 2.0).expand(Vector2(c + Vector2i.ONE) * 2.0)
	for p in route:
		r = r.expand(Vector2(p.x, p.z))
	if gp != null:
		r = r.expand(Vector2(gp.x, gp.z))
	r = r.grow(4.0)
	if r.size.x < r.size.y * 1.6:  # البردية عريضة: نوسع العرض
		r = r.grow_individual((r.size.y * 1.6 - r.size.x) / 2, 0, (r.size.y * 1.6 - r.size.x) / 2, 0)
	# بكسل لكل متر: 2 (نصف متر للبكسل) وإذا المكان كبير 1، ثم تكبير صحيح بلا تنعيم
	var ppm := 2.0 if r.size.x <= 260.0 else 1.0
	var img := MapRaster.build(nav.navigation_mesh, r, ppm, explored, active.global_position)
	var shot := ImageTexture.create_from_image(img)
	var mv := MapView.new()
	mv.tex = shot
	mv.ppm = ppm
	mv.pot_marks = pots.filter(func(it): return is_instance_valid(it) and it.state == Throwable.State.REST and explored.has(Vector2i(floori(it.global_position.x / 2.0), floori(it.global_position.z / 2.0)))).map(func(it): return it.global_position)
	mv.rect = r
	mv.goal = gp
	mv.route = route
	mv.title = get("_obj_label").text if get("_obj_label") != null else ""
	var o := _other()
	mv.marks = [{"pos": o.global_position, "face": Px.tex("face_" + o.who), "ring": false}, {"pos": active.global_position, "face": Px.tex("face_" + active.who), "ring": true}]
	mv.closed.connect(_close_map)
	_map_layer = CanvasLayer.new()
	_map_layer.layer = 70
	_map_layer.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(_map_layer)
	_map_layer.add_child(mv)
	get_tree().paused = true
	_play("turn", 1.3, -8)


func _close_map() -> void:
	if _map_layer != null:
		_map_layer.queue_free()
		_map_layer = null
		get_tree().paused = false


func toggle_pause() -> void:
	if _pause_layer != null:
		_pause_layer.queue_free()
		_pause_layer = null
		get_tree().paused = false
		_apply_settings()
		return
	get_tree().paused = true
	_pause_layer = CanvasLayer.new()
	_pause_layer.layer = 80
	_pause_layer.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(_pause_layer)
	_pause_main()


## صفحة الإيقاف بنفس أسلوب قائمة البداية: ورقة بردي وألواح بازلت بإطار ذهب
func _pause_main() -> void:
	for c in _pause_layer.get_children():
		c.queue_free()
	var pg := PixUI.page("متوقف", 300, 300)
	_pause_layer.add_child(pg[0])
	var box: VBoxContainer = pg[1]
	box.add_theme_constant_override("separation", 4)
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	var items := [
		["كمّل", toggle_pause],
		["الإعدادات", func(): _pause_sub("الإعدادات", 440, 300, func(bx): PixUI.settings_into(bx, get_tree()))],
		["طريقة اللعب", func(): _pause_sub("طريقة اللعب", 600, 326, func(bx): PixUI.howto_into(bx, 548))],
		["أعد الفصل من أوله", func():
			get_tree().paused = false
			get_tree().reload_current_scene()],
		["القائمة الرئيسية", func():
			get_tree().paused = false
			get_tree().change_scene_to_file("res://ui/main_menu.tscn")],
	]
	var first: PixButton
	for it in items:
		var b := PixButton.new(it[0], true)
		b.min_w = 220.0
		b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		b.pressed.connect(it[1])
		box.add_child(b)
		if first == null:
			first = b
	first.call_deferred("grab_focus")


func _pause_sub(title: String, w: float, h: float, fill: Callable) -> void:
	for c in _pause_layer.get_children():
		c.queue_free()
	var pg := PixUI.page(title, w, h)
	_pause_layer.add_child(pg[0])
	fill.call(pg[1])
	var pap: Control = pg[2]
	var back := PixButton.new("رجوع", true)
	back.min_w = 140.0
	back.position = Vector2(pap.size.x / 2 - 70, pap.size.y - 30)
	back.pressed.connect(func():
		_apply_settings()
		_pause_main())
	pap.add_child(back)
	back.call_deferred("grab_focus")


func _no_shake() -> bool:
	var st := get_node_or_null("/root/Settings")
	return st != null and not st.shake


## يطبق حجم الأزرار ووضوحها من الإعدادات على أزرار اللمس
func _apply_settings() -> void:
	var st := get_node_or_null("/root/Settings")
	if st == null or hud == null or hud.pad == null:
		return
	if hud.pad.has_method("apply_settings"):
		hud.pad.apply_settings(st.pad_scale, st.pad_alpha)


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


func _other() -> Brother:
	return sakhr if active == ghanim else ghanim


func _call() -> void:
	if holding:
		return
	_other().follow_target = active
	_say(active, "تعال يا صخر!" if active == ghanim else "غانم! تعال!", "call", true)


## الفعل حسب السياق: يقرره المكان لا اللاعب. هذا ما يجعل الزر واحداً.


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


## كلام قصير فوق الرأس لا يوقف اللعب. key يمنع التكرار (إلا إذا again).
func _say(b: Brother, text: String, key := "", again := false) -> void:
	if key != "" and said.has(key) and not again:
		return
	if key != "":
		said[key] = true
	hud.bark(b, b.height + 0.45, b.who, text)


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

# ---------- التحكم ----------

func _set_active(b: Brother) -> void:
	if active:
		active.active = false
		active.running = false
		active.input_dir = Vector2.ZERO
	active = b
	b.active = true
	b.follow_target = null
	b.goto_pos = null
	hud.set_active(b.who)
	if holding:  # اليدان تبقيان ممسوكتين: الآخر الآن هو الذي يلتصق
		_place_hold()


func _switch() -> void:
	if finished or dialog.active:
		return
	var prev := active
	_set_active(_other())
	if not holding:
		prev.follow_target = null  # ينتظر مكانه
	_cam_snap = 0.45
	_play("turn", 2.2, -14)
	if _flying().size() > 0:  # التبديل والشيء طائر: لحظة بطيئة تعطيك فرصة
		Engine.time_scale = SLOWMO
		_slow_left = SLOW_REAL


## الفعل حسب السياق: يقرره المكان لا اللاعب. هذا ما يجعل الزر واحداً.
func _context() -> Dictionary:
	if finished or dialog.active:
		return {}
	var lc := _level_context()
	if not lc.is_empty():
		return {} if lc.get("id") == "none" else lc
	if active.carrying != null:
		return {"verb": "ارمِ", "id": "throw"}
	if _nearest_item(active) != null:
		return {"verb": "خذ", "id": "pickup"}
	if _other().carrying != null:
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
		"throw":
			_throw(active)
		"pickup":
			_pickup(active, _nearest_item(active))
		"hold":
			_hold(true)
		"release":
			_hold(false)
		"call":
			_call()
		"":
			pass
		var other:
			_level_action(other)


func _jump() -> void:
	if finished or dialog.active or holding:
		return
	active.want_jump = true


func _unhandled_input(e: InputEvent) -> void:
	if (e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_ESCAPE, KEY_P]) or (e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_START):
		toggle_pause()
		return
	if dialog.active:
		if e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_E, KEY_SPACE, KEY_ENTER]:
			dialog.advance()
		return
	if e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_E, KEY_ENTER:
				_action()
			KEY_SPACE:
				_jump()
			KEY_Q, KEY_TAB:
				_switch()
			KEY_F, KEY_G:
				_grab()
			KEY_M:
				open_map()
			KEY_C:
				_call()
	if e is InputEventJoypadButton and e.pressed:
		match e.button_index:
			JOY_BUTTON_A:
				_jump()
			JOY_BUTTON_X:
				_action()
			JOY_BUTTON_LEFT_SHOULDER:
				_grab()
			JOY_BUTTON_BACK:
				open_map()
			JOY_BUTTON_RIGHT_SHOULDER, JOY_BUTTON_Y:
				_switch()
	# عصا عائمة يساراً: تولد حيث يلمس الإبهام وتلحقه إذا ابتعد. ولمسة يميناً = قفز
	if e is InputEventScreenTouch and hud.pad.visible:
		if e.pressed and not hud.pad.owns(e.position):
			_rdrag[e.index] = {"start": e.position, "moved": false, "t": Time.get_ticks_msec()}
		elif not e.pressed:
			_rdrag.erase(e.index)
	elif e is InputEventScreenTouch:
		var half: bool = e.position.x < get_viewport_rect().size.x * 0.55
		if e.pressed and half and get_meta("stick_id", -1) == -1:
			set_meta("stick_origin", e.position)
			set_meta("stick_id", e.index)
			hud.show_stick(e.position)
		elif e.pressed and not half and not hud.hit_button(e.position):
			if orbit_enabled:
				_rdrag[e.index] = {"start": e.position, "moved": false, "t": Time.get_ticks_msec()}
			else:
				_jump()
		elif not e.pressed and _rdrag.has(e.index):
			var d: Dictionary = _rdrag[e.index]
			_rdrag.erase(e.index)
			if not d["moved"] and Time.get_ticks_msec() - d["t"] < 350:
				_jump()
		elif not e.pressed and get_meta("stick_id", -1) == e.index:
			set_meta("stick_id", -1)
			stick_vec = Vector2.ZERO
			hud.hide_stick()
	if e is InputEventScreenDrag and _rdrag.has(e.index) and (orbit_enabled or not hud.pad.visible):
		var d: Dictionary = _rdrag[e.index]
		if (e.position - d["start"]).length() > 10.0:
			d["moved"] = true
		if d["moved"]:
			if _rdrag.size() >= 2:  # إصبعان: قرصة = تقريب
				var ids := _rdrag.keys()
				var other: Dictionary = _rdrag[ids[0] if ids[0] != e.index else ids[1]]
				var pos_o: Vector2 = other.get("pos", other["start"])
				var pos_d: Vector2 = d.get("pos", d["start"])
				var ep: Vector2 = e.position
				var before: float = (pos_o - pos_d).length()
				var after: float = (pos_o - ep).length()
				if before > 1.0:
					cam_zoom_to = clampf(cam_zoom_to * before / maxf(after, 1.0), ZOOM_MIN, ZOOM_MAX)
			else:
				var rel: Vector2 = e.relative
				cam_yaw_to -= rel.x * 0.012
				cam_zoom_to = clampf(cam_zoom_to * (1.0 + rel.y * 0.006), ZOOM_MIN, ZOOM_MAX)
		d["pos"] = e.position
	if orbit_enabled:
		_orbit_input(e)
	if e is InputEventScreenDrag and get_meta("stick_id", -1) == e.index:
		var o: Vector2 = get_meta("stick_origin")
		var v: Vector2 = e.position - o
		if v.length() > 30.0:
			o = e.position - v.normalized() * 30.0
			set_meta("stick_origin", o)
			hud.show_stick(o)
		stick_vec = ((e.position - o) / 26.0).limit_length(1.0)
		hud.set_knob(stick_vec)


func _orbit_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP:
			cam_zoom_to = clampf(cam_zoom_to * 0.9, ZOOM_MIN, ZOOM_MAX)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			cam_zoom_to = clampf(cam_zoom_to * 1.1, ZOOM_MIN, ZOOM_MAX)
	if e is InputEventMouseMotion and (e.button_mask & (MOUSE_BUTTON_MASK_RIGHT | MOUSE_BUTTON_MASK_MIDDLE)):
		cam_yaw_to -= e.relative.x * 0.01
	if e is InputEventMagnifyGesture:
		cam_zoom_to = clampf(cam_zoom_to / e.factor, ZOOM_MIN, ZOOM_MAX)
	if e is InputEventKey and e.pressed:
		match e.keycode:
			KEY_Z:
				cam_yaw_to += PI / 4
			KEY_X:
				cam_yaw_to -= PI / 4
			KEY_EQUAL, KEY_KP_ADD:
				cam_zoom_to = clampf(cam_zoom_to * 0.85, ZOOM_MIN, ZOOM_MAX)
			KEY_MINUS, KEY_KP_SUBTRACT:
				cam_zoom_to = clampf(cam_zoom_to * 1.15, ZOOM_MIN, ZOOM_MAX)


func _process(delta: float) -> void:
	# الكاميرا المدارية تُنعَّم بالزمن الحقيقي (لا تتأثر بالتباطؤ)
	if orbit_enabled:
		var rd := delta / maxf(Engine.time_scale, 0.01)
		var rs := Input.get_joy_axis(0, JOY_AXIS_RIGHT_X)
		if absf(rs) > 0.2:
			cam_yaw_to -= rs * 2.2 * rd
		var rz := Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y)
		if absf(rz) > 0.2:
			cam_zoom_to = clampf(cam_zoom_to * (1.0 + rz * 1.2 * rd), ZOOM_MIN, ZOOM_MAX)
		cam_yaw = lerpf(cam_yaw, cam_yaw_to, 1.0 - exp(-10.0 * rd))
		cam_zoom = lerpf(cam_zoom, cam_zoom_to, 1.0 - exp(-10.0 * rd))
	# يرجع الزمن لسرعته الطبيعية بنعومة (بالثواني الحقيقية لا ثواني اللعبة)
	if _slow_left > 0.0:
		_slow_left -= delta / maxf(Engine.time_scale, 0.01)
		var k := clampf(1.0 - _slow_left / SLOW_REAL, 0.0, 1.0)
		Engine.time_scale = lerpf(SLOWMO, 1.0, k * k)
		if _slow_left <= 0.0 or _flying().is_empty():
			_slow_left = 0.0
			Engine.time_scale = 1.0


func _physics_process(delta: float) -> void:
	if _fx != null and active != null:
		_fx.global_position = active.global_position + Vector3(0, 1.0, 0)
	_explore_t -= delta
	if _explore_t <= 0.0:
		_explore_t = 0.3
		_explore()
	if finished:
		_update_camera(delta)
		return
	var dir := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	dir += Vector2(float(Input.is_key_pressed(KEY_D)) - float(Input.is_key_pressed(KEY_A)), float(Input.is_key_pressed(KEY_S)) - float(Input.is_key_pressed(KEY_W)))
	if stick_vec.length() > 0.05:
		dir = stick_vec
	if hud.pad.visible and hud.pad.stick.length() > 0.05:
		dir = hud.pad.stick
	if dialog.active:
		dir = Vector2.ZERO
	dir = dir.limit_length(1.0)
	if orbit_enabled and absf(cam_yaw) > 0.0001:  # «فوق» في العصا = بعيداً عن الكاميرا مهما دارت
		var r := Vector3(dir.x, 0, dir.y).rotated(Vector3.UP, cam_yaw)
		dir = Vector2(r.x, r.z)
	active.input_dir = dir
	active.running = (Input.is_key_pressed(KEY_SHIFT) or touch_run or hud.pad.run_held or Input.is_joy_button_pressed(0, JOY_BUTTON_B)) and not holding
	active.speed_mult = (0.8 if holding else (0.85 if active.carrying != null else 1.0)) * active.carry_mult
	_update_items(delta)
	_level_physics(delta)
	_update_fear(delta)
	_update_ai()
	_update_camera(delta)
	_footsteps()
	time += delta
	for i in flames.size():
		flames[i].light_energy = flame_base + 0.25 * sin(time * 9.0 + i * 1.7) + 0.15 * sin(time * 23.0 + i)
	torch.light_energy = torch_base + 0.2 * sin(time * 11.0) + 0.1 * sin(time * 29.0)
	var cx := _context()
	if hud.pad.visible and cx.get("id", "") in ["pickup", "throw"]:
		cx = {}  # المسك والرمي لهم زرهم الخاص على اللمس
	hud.set_action(cx.get("verb", ""))
	hud.pad.grab_mode = _grab_mode()

	for k in hud.faces:  # في الحوار: لا شيء غير الكلام. ومع أزرار اللمس: وجه أخيك في زر «بدّل»
		hud.faces[k].visible = not dialog.active and (k == hud.active_who or not hud.pad.visible)
	hud.brush.visible = not hud.pad.visible and not dialog.active


## الأخ الذي لا تتحكم فيه ليس تمثالاً: يلتفت لأخيه، ويرفع يديه ويتبع بعينه أي شيء طائر نحوه.
func _update_ai() -> void:
	var fl := _flying()
	for b in [ghanim, sakhr]:
		var o: Brother = sakhr if b == ghanim else ghanim
		b.ready_pose = false
		b.look_at_pos = null
		b.scared = b == sakhr and fear > 2.0
		if fl.size() > 0 and b.carrying == null:
			var it: Throwable = fl[0]
			if it.thrower != b and _flat(b.global_position - it.land_point) < 3.5:
				b.ready_pose = true
				b.look_at_pos = it.global_position
				continue
		if not b.active and o.carrying == null:
			b.look_at_pos = o.global_position


# ---------- الحمل والرمي والمسك ----------

func _add_item(kind: String, pos: Vector3) -> Throwable:
	var it := Throwable.new()
	it.setup(kind)
	it.position = pos
	it.home = pos
	level.add_child(it)
	items.append(it)
	return it


func _flying() -> Array:
	return items.filter(func(it): return it.state == Throwable.State.FLYING)


func _nearest_item(b: Brother) -> Throwable:
	if b.carrying != null or holding:
		return null
	var best: Throwable = null
	var bd := 1.15
	for it in items:
		if it.state != Throwable.State.REST:
			continue
		var d := _flat(it.global_position - b.global_position)
		if d < bd and absf(it.global_position.y - b.global_position.y) < 1.4:
			bd = d
			best = it
	return best


func _pickup(b: Brother, it: Throwable) -> void:
	if it == null:
		return
	it.state = Throwable.State.CARRIED
	it.get_parent().remove_child(it)
	b.carry_anchor.add_child(it)
	it.position = Vector3(0, -0.2, 0)
	it.rotation = Vector3.ZERO
	b.carrying = it
	b.play_once("catch", 1.6)
	_play("plate", 1.6, -8)


## يحدد أين سيسقط الشيء: أمام الرامي بمسافة ثابتة (غانم أبعد)، ويجذبه قليلاً نحو أخيه
## إذا كان قريباً من مكان السقوط (مساعدة صغيرة، لا تصويب تلقائي).
func throw_target(b: Brother) -> Vector3:
	var fwd := -b.pivot.global_basis.z
	fwd.y = 0
	fwd = fwd.normalized()
	var dist := 6.0 if b == ghanim else 3.8
	var t := b.global_position + fwd * dist
	var o := _other_of(b)
	if o.carrying == null and _flat(o.global_position - t) < 1.4:
		t = o.global_position
	var space := world.get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(t + Vector3(0, 4, 0), t + Vector3(0, -12, 0))
	q.exclude = [ghanim.get_rid(), sakhr.get_rid()]
	var hit := space.intersect_ray(q)
	t.y = hit.position.y if hit else b.global_position.y - 6.0
	return t


func _other_of(b: Brother) -> Brother:
	return sakhr if b == ghanim else ghanim


func _throw(b: Brother) -> void:
	var it: Throwable = b.carrying
	if it == null:
		return
	var target := throw_target(b)
	b.play_once("throw", 1.7)
	b.carrying = null
	it.state = Throwable.State.FLYING  # محجوز: لا يأخذه أحد أثناء حركة الرمي
	it.thrower = b  # (خطأ قديم: كان يبقى اسم الرامي السابق، فيعيد الرامي مسك ما رماه في لحظة الحجز)
	it.flight_t = 0.0
	it.vel = Vector3.ZERO
	await get_tree().create_timer(0.16).timeout
	if not is_instance_valid(it):
		return
	var from := it.global_position
	it.get_parent().remove_child(it)
	level.add_child(it)
	it.global_position = from
	var T := 1.1 if b == ghanim else 0.85
	var catch_h := target + Vector3(0, 0.9, 0)  # يصل لارتفاع الصدر في اللحظة T
	it.vel = Throwable.launch_velocity(from, catch_h, T)
	it.spin = Vector3(randf_range(4, 8), randf_range(-3, 3), 0)
	it.thrower = b
	it.flight_t = 0.0
	it.land_point = target
	marker.global_position = target + Vector3(0, 0.03, 0)
	marker.visible = true
	_play("turn", 0.7, -6)
	var o := _other_of(b)
	if _flat(o.global_position - target) < 5.0:
		_say(o, ["علي! علي!", "جاية… جاية!", "شفتها!"][randi() % 3] if o == sakhr else ["لك يا صخر!", "خلها علي"][randi() % 2], "", true)


func _update_items(delta: float) -> void:
	var space := world.get_world_3d().direct_space_state
	for it in items:
		if it.state != Throwable.State.FLYING or it.thrower == null or it.get_parent() != level:
			continue  # ما زال في يد الرامي (لحظة الحجز قبل الإفلات)
		it.flight_t += delta
		var prev := it.global_position
		it.vel.y -= Throwable.GRAV * delta
		var nxt := prev + it.vel * delta
		it.rotation += it.spin * delta
		# المسك: من يقف تحته ويداه فارغتان. من تتحكم فيه يمسك من أبعد (مكافأة الحضور)
		for b in [ghanim, sakhr]:
			if b.carrying != null or (b == it.thrower and it.flight_t < 0.5):
				continue
			var r := 0.85 if b.active else 0.5
			var rel: Vector3 = nxt - b.global_position
			if Vector2(rel.x, rel.z).length() < r and rel.y > 0.2 and rel.y < b.height + 0.6 and it.vel.y < 0:
				_catch(it, b)
				break
		if it.state != Throwable.State.FLYING:
			continue
		var q := PhysicsRayQueryParameters3D.create(prev, nxt)
		q.exclude = [ghanim.get_rid(), sakhr.get_rid()]
		var hit := space.intersect_ray(q)
		if hit:
			it.global_position = hit.position
			_item_down(it, it.fragile)
		elif nxt.y < -5.0:
			_item_down(it, true)
		else:
			it.global_position = nxt
	marker.visible = _flying().size() > 0
	if marker.visible:
		var k := 1.0 + 0.12 * sin(time * 14.0)
		marker.scale = Vector3(k, 1, k)


func _catch(it: Throwable, b: Brother) -> void:
	it.state = Throwable.State.CARRIED
	it.get_parent().remove_child(it)
	b.carry_anchor.add_child(it)
	it.position = Vector3(0, -0.2, 0)
	it.rotation = Vector3.ZERO
	b.carrying = it
	b.play_once("catch", 1.3)
	catches += 1
	_play("plate", 1.2, -2)
	shake = maxf(shake, 0.18)
	_say(b, ["مسكتها!", "تمام!", "عندي!"][randi() % 3] if b == sakhr else ["زين.", "مسكت."][randi() % 2], "", true)
	_on_caught(it, b)


func _item_down(it: Throwable, broke: bool) -> void:
	drops += 1
	if broke and it.kind == "pot":
		it.state = Throwable.State.LOST
		_shatter(it.global_position, "jar")
		it.visible = false
		_play("crack", 1.1, -2)
		shake = maxf(shake, 0.12)
		_pot_broke(it)
		return
	if broke:
		it.state = Throwable.State.LOST
		_shatter(it.global_position, it.kind)
		it.visible = false
		_play("crack", 1.3 if it.kind == "jar" else 0.7, -2)
		_say(_other_of(it.thrower) if it.thrower is Brother else ghanim, ["لا!", "…طاحت", "آخ!"][randi() % 3], "", true)
	else:
		it.state = Throwable.State.REST
		it.rotation = Vector3(0, it.rotation.y, 0)
		_play("plate", 0.6, -4)
	_on_item_down(it, broke)


func _shatter(p: Vector3, kind: String) -> void:
	var cp := CPUParticles3D.new()
	cp.one_shot = true
	cp.amount = 16
	cp.lifetime = 0.8
	cp.explosiveness = 1.0
	cp.direction = Vector3.UP
	cp.spread = 70
	cp.initial_velocity_min = 2.0
	cp.initial_velocity_max = 4.0
	cp.gravity = Vector3(0, -14, 0)
	var q := BoxMesh.new()
	q.size = Vector3(0.07, 0.04, 0.07)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("a0532c") if kind == "jar" else Color("e0a93a")
	m.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
	q.material = m
	cp.mesh = q
	cp.position = p + Vector3(0, 0.1, 0)
	level.add_child(cp)
	cp.emitting = true
	get_tree().create_timer(1.2).timeout.connect(cp.queue_free)
	shake = maxf(shake, 0.3)


## إرجاع شيء لمكانه الأول (بعد كسره أو ضياعه).
func _respawn(it: Throwable) -> void:
	if it.get_parent() != level:
		it.get_parent().remove_child(it)
		level.add_child(it)
	it.position = it.home
	it.rotation = Vector3.ZERO
	it.visible = true
	it.state = Throwable.State.REST
	it.thrower = null


func _make_marker() -> void:
	# دائرة مغرة على الأرض: هنا سيسقط
	marker = MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = 0.38
	tm.outer_radius = 0.5
	tm.rings = 16
	tm.ring_segments = 4
	marker.mesh = tm
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color("cc5a36")
	marker.material_override = m
	marker.scale = Vector3(1, 0.15, 1)
	marker.visible = false
	level.add_child(marker)


# ---------- خوف صخر من الظلمة ----------

func _lit(p: Vector3) -> bool:
	for bp in brazier_pos:
		if _flat(p - bp) < 4.5:
			return true
	if _flat(p - ghanim.position) < 4.0:
		return true
	return _level_lit(p)


func _update_fear(delta: float) -> void:
	if _fear_paused() or dialog.active:
		fear = maxf(0.0, fear - delta * 3.0)
	elif holding or _lit(sakhr.position):
		fear = maxf(0.0, fear - delta * 2.0)
	else:
		fear = minf(6.0, fear + delta)
	hud.fear = fear if sakhr == active or fear > 2.0 else fear * 0.5
	sakhr.speed_mult = lerpf(1.0, 0.5, clampf((fear - 1.0) / 3.0, 0.0, 1.0)) if sakhr.active else 1.0
	var lines := ["غانم؟", "غانم… وينك؟!", "لا تخليني بالظلمة!"]
	var lvl := 0
	for th in [1.2, 3.0, 5.0]:
		if fear > th:
			lvl += 1
	if lvl > _fear_said:
		_say(sakhr, lines[lvl - 1], "fear%d" % lvl, true)
	_fear_said = lvl if lvl > _fear_said or fear < 0.3 else _fear_said
	if not sakhr.active and fear > 4.0 and sakhr.follow_target == null and not holding:
		sakhr.follow_target = ghanim
		_say(ghanim, "صخر؟ تعال عندي", "fear_run", true)


# ---------- الكاميرا ----------

func _update_camera(delta: float) -> void:
	var off := _cam_offset()
	if orbit_enabled:
		off = off.rotated(Vector3.UP, cam_yaw) * cam_zoom
	# النظر يسبق الحركة قليلاً: ترى إلى أين تمشي لا من أين أتيت
	var lead := Vector3(active.velocity.x, 0, active.velocity.z) * _cam_lead_k()
	var want := active.position + lead + _cam_bias() + Vector3(0, 0.8, 0)
	var fl := _flying()
	if fl.size() > 0:  # شيء طائر: الكاميرا تحاول أن ترى مكان سقوطه أيضاً
		want = want.lerp((fl[0] as Throwable).land_point + Vector3(0, 0.8, 0), 0.35)
	if cam_fixed != null:
		want = cam_fixed
	if dialog.active:
		want = (ghanim.position + sakhr.position) * 0.5 + Vector3(0, 0.9, 0)
		if dialog_focus != null:
			want = dialog_focus
		off = off * 0.72
	_cam_snap = maxf(0.0, _cam_snap - delta)
	var rate := 3.5 + (9.0 if _cam_snap > 0.0 else 0.0)
	_look = _look.lerp(want, 1.0 - exp(-rate * delta))
	var target := _look - Vector3(0, 0.8, 0) + off
	if orbit_enabled:  # المدار: الموضع يتبع النظر مباشرة كي لا ينحرف أثناء الدوران
		cam.position = target
	else:
		cam.position = cam.position.lerp(target, 1.0 - exp(-(rate + 0.5) * delta))
	cam.look_at(cam.position - off + Vector3(0, 0.8, 0), Vector3.UP)
	# كثافة ثابتة: عدد صحيح من البكسلات لكل متر (التقريب يغيّرها بخطوات صحيحة فلا تتمدد البكسلات)
	var zk := cam_zoom if orbit_enabled else 1.0
	if dialog.active:
		zk *= dialog_zoom
	var ppm := maxf(8.0, roundf(_ppm() / zk))
	cam.size = LOW_H / ppm
	if shake > 0 and _no_shake():
		shake = 0.0
	if shake > 0:
		var k := shake * shake
		cam.position += cam.global_basis.x * randf_range(-1, 1) * 0.22 * k + cam.global_basis.y * randf_range(-1, 1) * 0.22 * k
		shake = maxf(0.0, shake - delta * 1.6)
	# تثبيت على شبكة البكسل: الكاميرا تتحرك بخطوات بكسل كامل فلا «تسبح» البكسلات ولا ترتعش الحواف
	var tx := cam.size / float(view3d.size.y)
	var bs := cam.global_basis
	var lp := bs.inverse() * cam.position
	lp.x = roundf(lp.x / tx) * tx
	lp.y = roundf(lp.y / tx) * tx
	cam.position = bs * lp
