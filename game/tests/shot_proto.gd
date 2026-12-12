extends SceneTree
# صور حقيقية من داخل اللعبة: حوار البداية، ثم المشي، ثم الغرفة الثانية.
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/shots_lr/"
var g: Node

func _shot(n: String) -> void:
	await process_frame
	await RenderingServer.frame_post_draw
	var img := get_root().get_texture().get_image()
	img.resize(img.get_width() * 3, img.get_height() * 3, Image.INTERPOLATE_NEAREST)
	img.save_png(OUT + n + ".png")
	print("SHOT ", n)

func _wait(sec: float) -> void:
	await create_timer(sec).timeout

func _init() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	g = load("res://proto/proto_cave.tscn").instantiate()
	get_root().add_child(g)
	await _wait(1.6)
	await _shot("a_dialog")
	for i in 30:
		if not g.dialog.active:
			break
		g.dialog.advance()
		await _wait(0.05)
	await _wait(0.4)
	g.stick_vec = Vector2(0.5, 1.0)
	await _wait(0.9)
	await _shot("b_walk")
	g.touch_run = true
	g.stick_vec = Vector2(1, 0.4)
	await _wait(0.5)
	await _shot("c_run")
	g.touch_run = false
	g.stick_vec = Vector2.ZERO
	g.ghanim.position = Vector3(16, 0.1, 1.5)
	g.sakhr.position = Vector3(15, 0.1, 2.5)
	await _wait(1.2)
	await _shot("d_room2")
	quit()
