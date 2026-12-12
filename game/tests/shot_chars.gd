extends SceneTree
# مختبر الشخصيات: الأخوان من عدة زوايا وفي عدة حركات، بإضاءة اللعبة نفسها.
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/char/"
var sv: SubViewport

func _init() -> void:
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
	env.background_color = Color(0.05, 0.04, 0.07)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.25, 0.27, 0.42)
	env.ambient_light_energy = 1.1
	var we := WorldEnvironment.new()
	we.environment = env
	w.add_child(we)
	var fill := DirectionalLight3D.new()
	fill.light_color = Color(0.55, 0.62, 1.0)
	fill.light_energy = 0.45
	fill.rotation_degrees = Vector3(-38, 15, 0)
	w.add_child(fill)
	var torch := OmniLight3D.new()
	torch.light_color = Color(1, 0.62, 0.3)
	torch.light_energy = 2.6
	torch.omni_range = 9
	torch.position = Vector3(1.5, 2.2, 2.5)
	w.add_child(torch)
	var fl := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(30, 30)
	fl.mesh = pm
	var fm := StandardMaterial3D.new()
	fm.albedo_color = Color(0.45, 0.36, 0.28)
	fl.material_override = fm
	w.add_child(fl)
	var cam := Camera3D.new()
	cam.fov = 30
	w.add_child(cam)
	var anims := ["idle", "walk", "run", "jump", "throw", "ready", "carry_walk", "push"]
	var times := [0.4, 0.25, 0.2, 0.5, 0.25, 0.3, 0.3, 0.4]
	var bros := []
	for i in 2:
		var b := Brother.new()
		b.setup(["ghanim", "sakhr"][i], [1.8, 1.2][i], Color.WHITE)
		b.set_model(["res://assets/models/ghanim_v4.glb", "res://assets/models/sakhr_v4.glb"][i], [1.8, 1.2][i])
		b.set_physics_process(false)
		w.add_child(b)
		bros.append(b)
	# لقطة 1: زوايا (أمام، ثلاثة أرباع، جانب، خلف) بكاميرا قريبة
	var yaws := [0.0, 35.0, 90.0, 180.0]
	for k in yaws.size():
		for i in 2:
			bros[i].position = Vector3(-0.5 + i * 0.9, 0, 0)
			bros[i].pivot.rotation_degrees.y = 180 + yaws[k]
			bros[i].anim.play("idle")
			bros[i].anim.seek(0.4, true)
		cam.position = Vector3(0, 1.6, 4.2)
		cam.look_at(Vector3(0, 0.85, 0))
		await _shot("angle_%d" % k)
	# لقطة 2: الحركات بزاوية اللعبة الحقيقية
	cam.fov = 38
	for k in anims.size():
		for i in 2:
			bros[i].position = Vector3(-0.5 + i * 0.9, 0, 0)
			bros[i].pivot.rotation_degrees.y = 180 + 50
			bros[i].anim.play(anims[k])
			bros[i].anim.seek(times[k] * bros[i].anim.current_animation_length, true)
		cam.position = Vector3(0, 4.4, 5.2)
		cam.look_at(Vector3(0, 0.8, 0))
		await _shot("pose_" + anims[k])
	quit()

func _shot(n: String) -> void:
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	var img := sv.get_texture().get_image()
	img.resize(img.get_width() * 2, img.get_height() * 2, Image.INTERPOLATE_NEAREST)
	img.save_png(OUT + n + ".png")
	print("SHOT ", n)
