extends SceneTree
# صور من الفصل الأول: الخروج فجراً، المشي، المخيّم ظهراً، الرعي، الغروب.
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/ch1/"
var g: Node

func _shot(n: String) -> void:
	await process_frame
	await RenderingServer.frame_post_draw
	var img := get_root().get_texture().get_image()
	img.save_png(OUT + n + ".png")
	print("SHOT ", n)

func _wait(sec: float) -> void:
	await create_timer(sec).timeout

func _talk() -> void:
	for i in 40:
		if not g.dialog.active:
			return
		g.dialog.advance()
		await _wait(0.03)

func _init() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	Engine.set_meta("no_chapter_jump", true)
	g = load("res://levels/ch1_desert.tscn").instantiate()
	get_root().add_child(g)
	await _wait(2.2)
	await _shot("a_dawn_dialog")
	await _talk()
	g.stick_vec = Vector2(1, 0.1)
	await _wait(1.2)
	await _shot("b_walk_dawn")
	g.stick_vec = Vector2.ZERO
	g.ghanim.position = Vector3(30, 0.1, 3)
	g.sakhr.position = Vector3(29, 0.1, 4)
	g._sky("noon", 0.1)
	await _wait(1.0)
	await _shot("c_walk_noon")
	g.ghanim.position = g.CAMP + Vector3(-6, 0.1, 0)
	await _wait(1.5)
	await _shot("d_camp_dialog")
	for k in 6:
		await _talk()
		await _wait(0.8)
		if g.phase == "herd":
			break
	await _wait(1.0)
	await _shot("e_herd_start")
	g.stick_vec = Vector2(0.7, -0.2)
	await _wait(1.2)
	g.stick_vec = Vector2.ZERO
	g._switch()
	await _wait(2.0)
	await _shot("f_herd_mid")
	g.herd_left = 20.0
	g._sky("sunset", 0.5)
	await _wait(1.5)
	await _shot("g_herd_sunset")
	quit()
