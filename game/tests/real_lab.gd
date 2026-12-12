extends SceneTree
## تجربة: نفس المشهد بأربع نسخ — الحالي / نسيج حقيقي CC0 / + دقة مضاعفة / + بلا لوحة.
## DISPLAY=:1 godot --rendering-driver opengl3 -s tests/real_lab.gd -- ch4_luxor A
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/real/"
const R := "res://assets/tex/real/"

func _mat(name: String, scale: float, keep_vc := true) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = load(R + name + "_diff.jpg")
	m.normal_enabled = true
	m.normal_texture = load(R + name + "_nor_gl.jpg")
	m.normal_scale = 1.4
	m.uv1_triplanar = true
	m.uv1_world_triplanar = true
	m.uv1_scale = Vector3.ONE * scale
	m.vertex_color_use_as_albedo = keep_vc
	m.roughness = 0.95
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	return m

func _dress(n: Node, floor_m: Material, wall_m: Material) -> void:
	for c in n.get_children():
		_dress(c, floor_m, wall_m)
	if n is MeshInstance3D and n.mesh != null:
		var bb: AABB = n.get_aabb()
		var flat: bool = bb.size.y < 1.2 and bb.size.x * bb.size.z > 20.0
		var mo = n.material_override
		if flat:
			n.material_override = floor_m
		elif mo is StandardMaterial3D and mo.vertex_color_use_as_albedo:
			n.material_override = wall_m

func _init() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	Engine.set_meta("skip_intro", true)
	Engine.set_meta("no_chapter_jump", true)
	var a := OS.get_cmdline_user_args()
	var ch: String = a[0]
	var v: String = a[1]
	var s = load("res://levels/%s.tscn" % ch).instantiate()
	get_root().add_child(s)
	await create_timer(1.5).timeout
	if ch == "ch2_cairo":
		s.ghanim.position = Vector3(8, 0.1, 0)
	while s.dialog.active:
		s.dialog.advance()
		await create_timer(0.05).timeout
	if v != "A":
		var fl := {"ch4_luxor": ["large_sandstone_blocks_01", 0.25], "ch2_cairo": ["cobblestone_floor_08", 0.4], "ch1_desert": ["aerial_sand", 0.12], "ch6_return": ["aerial_sand", 0.12]}
		var f: Array = fl.get(ch, ["aerial_sand", 0.15])
		_dress(s.level, _mat(f[0], f[1], true), _mat("clay_plaster", 0.5, true))
	if v in ["C", "D"]:
		s.view3d.size = Vector2i(640, 360)
		for c in s.get_children():
			if c is SubViewport and c != s.view3d:
				c.size = Vector2i(640, 360)
				c.get_child(0).size = Vector2(640, 360)
	if v == "D":
		s.pal_mat.set_shader_parameter("enabled", false)
	await create_timer(2.5).timeout
	await RenderingServer.frame_post_draw
	get_root().get_texture().get_image().save_png(OUT + "%s_%s.png" % [ch, v])
	print("LAB ", ch, " ", v)
	quit()
