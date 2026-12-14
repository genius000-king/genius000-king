extends SceneTree
## صور قائمة الإيقاف وصفحاتها، وأزرار اللمس بحجم «كبير»: -- <فصل>
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/menu/"
func snap(n: String) -> void:
	await create_timer(0.5).timeout
	await RenderingServer.frame_post_draw
	get_root().get_texture().get_image().save_png(OUT + n + ".png")
func _init() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	Engine.set_meta("show_touch", true)
	Engine.set_meta("no_chapter_jump", true)
	var ch: String = OS.get_cmdline_user_args()[0]
	var s = load("res://levels/%s.tscn" % ch).instantiate()
	get_root().add_child(s)
	await create_timer(2.0).timeout
	while s.dialog.active:
		s.dialog.advance()
		await create_timer(0.1).timeout
	s.toggle_pause()
	await snap("pause")
	var box: VBoxContainer = s._pause_layer.get_child(0).get_child(1).get_child(2)
	(box.get_child(1) as PixButton).pressed.emit()
	await snap("pause_settings")
	s.toggle_pause()
	await create_timer(0.3).timeout
	s.dialog.skip()
	await create_timer(1.0).timeout
	s.hud.pad.apply_settings(1.2, 0.6)
	await snap("pad_big")
	s.hud.pad.apply_settings(0.85, 1.0)
	await snap("pad_small")
	print("PAUSE_SHOT ok paused=", paused)
	quit()
