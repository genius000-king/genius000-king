extends SceneTree
## صورة الواجهة على 1080p: حوار + أزرار اللمس. -- <فصل>
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/ui/"
func _init() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	Engine.set_meta("show_touch", true)
	Engine.set_meta("no_chapter_jump", true)
	var ch: String = OS.get_cmdline_user_args()[0]
	var s = load("res://levels/%s.tscn" % ch).instantiate()
	get_root().add_child(s)
	await create_timer(3.0).timeout
	for i in 2:
		s.dialog.advance()
		await create_timer(0.8).timeout
	await RenderingServer.frame_post_draw
	get_root().get_texture().get_image().save_png(OUT + ch + "_dialog.png")
	while s.dialog.active:
		s.dialog.advance()
		await create_timer(0.1).timeout
	s.hud.pad.verb = "امسك يده"
	await create_timer(1.0).timeout
	await RenderingServer.frame_post_draw
	get_root().get_texture().get_image().save_png(OUT + ch + "_play.png")
	print("UI_SHOT ok")
	quit()
