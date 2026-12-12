extends SceneTree
# مختبر البكسل: الأخوان بطريقة التحويل الصحيحة (كاميرا متعامدة + كثافة ثابتة + حدود من العمق)
# بزاوية اللعبة العلوية، بثلاثة مستويات تقريب، وأربع جهات، وعدة حركات.
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/pix/"
var sv: SubViewport
var cam: Camera3D

func _init() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	var cont := SubViewportContainer.new()
	cont.stretch = true
	cont.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	cont.size = Vector2(640, 360)
	get_root().add_child(cont)
	sv = SubViewport.new()
	sv.msaa_3d = Viewport.MSAA_DISABLED
	cont.add_child(sv)
	var w := Node3D.new()
	sv.add_child(w)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("e8d3a8")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("8da0c8")
	env.ambient_light_energy = 0.75
	var we := WorldEnvironment.new()
	we.environment = env
	w.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color("ffe6c0")
	sun.light_energy = 1.25
	sun.shadow_enabled = true
	sun.rotation_degrees = Vector3(-52, -38, 0)
	w.add_child(sun)
	var fl := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(40, 40)
	fl.mesh = pm
	var fm := StandardMaterial3D.new()
	fm.albedo_color = Color("c9a46c")
	fm.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
	fl.material_override = fm
	w.add_child(fl)
	for p in [Vector3(-2.2, 0, -1.5), Vector3(2.0, 0, -2.0)]:  # كتل للمقياس
		var bx := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(1.2, 1.0, 1.2)
		bx.mesh = bm
		var m := StandardMaterial3D.new()
		m.albedo_color = Color("b9895a")
		m.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
		bx.material_override = m
		bx.position = p + Vector3(0, 0.5, 0)
		w.add_child(bx)
	cam = Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.far = 200
	w.add_child(cam)
	var post := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(2, 2)
	post.mesh = q
	post.extra_cull_margin = 16384.0
	var sm := ShaderMaterial.new()
	sm.shader = load("res://render/pixel_outline.gdshader")
	sm.render_priority = 120
	post.material_override = sm
	cam.add_child(post)
	var bros := []
	for i in 2:
		var b := Brother.new()
		b.setup(["ghanim", "sakhr"][i], [1.8, 1.5][i], Color.WHITE)
		b.set_model(["res://assets/models/ghanim_v4.glb", "res://assets/models/sakhr_v4.glb"][i], [1.8, 1.5][i])
		b.set_physics_process(false)
		w.add_child(b)
		bros.append(b)
	for i in 4:
		await process_frame
	if OS.get_cmdline_user_args().has("nopost"):
		post.visible = false
	if OS.get_cmdline_user_args().has("noshadow"):
		sun.shadow_enabled = false
	if OS.get_cmdline_user_args().has("persp"):
		cam.projection = Camera3D.PROJECTION_PERSPECTIVE
	# 1) ثلاثة مستويات تقريب بزاوية اللعبة (بكسل لكل متر)
	for ppm in [72, 48, 30]:
		_pose(bros, "idle", 0.4, 200.0)
		_aim(0.0, ppm)
		await _shot("zoom_%d" % ppm)
	# 2) الكاميرا تلف حولهما
	for k in 4:
		_pose(bros, "idle", 0.4, 200.0)
		_aim(k * 90.0 + 20.0, 56)
		await _shot("yaw_%d" % k)
	# 3) الحركات
	var anims := ["walk", "run", "jump", "throw", "ready", "carry_walk"]
	var times := [0.25, 0.2, 0.5, 0.3, 0.3, 0.3]
	for k in anims.size():
		_pose(bros, anims[k], times[k], 245.0)
		_aim(0.0, 56)
		await _shot("pose_" + anims[k])
	quit()

func _pose(bros: Array, a: String, t: float, yaw: float) -> void:
	for i in 2:
		bros[i].position = Vector3(-0.6 + i * 1.2, 0, 0)
		bros[i].pivot.rotation_degrees.y = yaw
		bros[i].anim.play(a)
		bros[i].anim.seek(t * bros[i].anim.current_animation_length, true)

func _aim(yaw_deg: float, ppm: float) -> void:
	var off := Vector3(0, 9.0, 9.5).rotated(Vector3.UP, deg_to_rad(yaw_deg))
	cam.position = Vector3(0, 0.8, 0) + off
	cam.look_at(Vector3(0, 0.8, 0), Vector3.UP)
	cam.size = 360.0 / ppm

func _shot(n: String) -> void:
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	var img := sv.get_texture().get_image()
	img.resize(img.get_width() * 2, img.get_height() * 2, Image.INTERPOLATE_NEAREST)
	img.save_png(OUT + n + ".png")
	print("SHOT ", n)
