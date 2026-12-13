extends SceneTree
## صورة الأزرار والخريطة: -- <فصل> [x1,z1,x2,z2...] نقاط يمشيها غانم ليستكشف
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/ui/"
func _init() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	Engine.set_meta("show_touch", true)
	Engine.set_meta("no_chapter_jump", true)
	var args := OS.get_cmdline_user_args()
	var ch: String = args[0]
	var s = load("res://levels/%s.tscn" % ch).instantiate()
	get_root().add_child(s)
	await create_timer(2.0).timeout
	while s.dialog.active:
		s.dialog.advance()
		await create_timer(0.1).timeout
	for i in range(1, args.size(), 2):
		var p := Vector3(float(args[i]), s.ghanim.position.y + 0.3, float(args[i + 1]))
		s.ghanim.position = p
		await create_timer(0.4).timeout
		while s.dialog.active:
			s.dialog.advance()
			await create_timer(0.1).timeout
	await create_timer(1.0).timeout
	await RenderingServer.frame_post_draw
	get_root().get_texture().get_image().save_png(OUT + ch + "_pad.png")
	s.open_map()
	await create_timer(1.0).timeout
	await RenderingServer.frame_post_draw
	get_root().get_texture().get_image().save_png(OUT + ch + "_map.png")
	print("MAP_SHOT ok goal=", s.get("goal_pos"), " nav=", s.nav.bounds())
	quit()
