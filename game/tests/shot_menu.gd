extends SceneTree
func _init() -> void:
	var m = load("res://ui/main_menu.tscn").instantiate()
	get_root().add_child(m)
	await create_timer(0.5).timeout
	await RenderingServer.frame_post_draw
	var img := get_root().get_texture().get_image()
	img.resize(img.get_width() * 3, img.get_height() * 3, Image.INTERPOLATE_NEAREST)
	img.save_png("/tmp/claude-0/s/477002524337/scratchpad/shots/menu.png")
	print("MENU ok")
	quit()
