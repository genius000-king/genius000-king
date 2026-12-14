extends SceneTree
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/flow/"
func _init() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	Engine.set_meta("show_touch", true)
	var s = load("res://levels/ch0_cave.tscn").instantiate()
	get_root().add_child(s)
	for i in [1, 3, 6, 10]:
		await create_timer(1.0 if i == 1 else 2.0).timeout
		await RenderingServer.frame_post_draw
		get_root().get_texture().get_image().save_png(OUT + "phone_%02d.png" % i)
		print("t=", i, " dlg=", s.dialog.active, " vis=", s.dialog.visible, " pos=", s.dialog.position, " size=", s.dialog.size, " hud=", s.hud.visible)
	quit()
