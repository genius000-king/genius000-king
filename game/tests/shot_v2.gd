extends SceneTree
# صور v2: الحوار، مسك اليد مع الفعل، كلام فوق الرأس، الخوف، المطاردة.
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/v2/"
var g: Node

func _shot(n: String) -> void:
	await process_frame
	await RenderingServer.frame_post_draw
	var img := get_root().get_texture().get_image()
	img.resize(img.get_width() * 2, img.get_height() * 2, Image.INTERPOLATE_NEAREST)
	img.save_png(OUT + n + ".png")
	print("SHOT ", n)

func _wait(sec: float) -> void:
	await create_timer(sec).timeout

func _init() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	g = load("res://proto/proto_cave.tscn").instantiate()
	get_root().add_child(g)
	await _wait(2.4)
	await _shot("a_dialog")
	g.dialog.advance(); await _wait(0.1)
	g.dialog.advance(); await _wait(1.8)
	await _shot("a2_dialog_sakhr")
	for i in 8:
		g.dialog.advance()
		await _wait(0.05)
	await _wait(0.6)
	# امسك يده
	g.sakhr.position = Vector3(3, 0.1, 1.0)
	await _wait(0.4)
	await _shot("b_hold_prompt")
	g._action()
	g.stick_vec = Vector2(1, -0.35)
	await _wait(1.3)
	await _shot("c_holding_walk")
	g.stick_vec = Vector2.ZERO
	g._action()
	# الباب: كلام فوق الرأس
	g.ghanim.position = Vector3(10.5, 0.1, 0.5)
	g.sakhr.position = Vector3(9.5, 0.1, 1.5)
	await _wait(1.6)
	await _shot("d_bark")
	# خوف صخر في الظلمة
	g._switch()
	g.ghanim.position = Vector3(10, 0.1, 3.5)
	g.sakhr.position = Vector3(1.0, 0.1, 4.2)
	await _wait(4.2)
	await _shot("e_fear")
	g._switch()
	# المرايا
	g.lever_locked = true
	g.ghanim.position = Vector3(17.6, 0.1, 1.6)
	g.sakhr.position = Vector3(19, 0.1, 2.5)
	await _wait(1.4)
	await _shot("f_mirror")
	quit()
