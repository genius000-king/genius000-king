extends SceneTree
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/menu/"
func shot(n: String) -> void:
	await create_timer(0.6).timeout
	await RenderingServer.frame_post_draw
	get_root().get_texture().get_image().save_png(OUT + n + ".png")
func _init() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	var m = load("res://ui/main_menu.tscn").instantiate()
	get_root().add_child(m)
	await create_timer(0.8).timeout
	await shot("main")
	m._settings()
	await shot("settings")
	m._howto()
	await shot("howto")
	m._chapters()
	await shot("chapters")
	print("MENU_SHOT ok")
	quit()
