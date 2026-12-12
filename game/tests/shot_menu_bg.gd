extends SceneTree
# يلتقط خلفية قائمة البداية من داخل اللعبة نفسها (بلا واجهة).
func _init() -> void:
	Engine.set_meta("skip_intro", true)
	var g = load("res://proto/proto_cave.tscn").instantiate()
	get_root().add_child(g)
	await create_timer(0.3).timeout
	for c in g.get_children():
		if c is Control and not (c is SubViewportContainer):
			c.visible = false
	g.set_physics_process(false)
	g.hud.visible = false
	g.ghanim.position = Vector3(2.2, 0.05, -2.6)
	g.sakhr.position = Vector3(3.0, 0.05, -2.0)
	g.sakhr.position = Vector3(2.9, 0.05, -2.2)
	g._hold(true)
	g.ghanim.pivot.rotation.y = deg_to_rad(-150)
	g.sakhr.pivot.rotation.y = deg_to_rad(-170)
	g.cam.position = Vector3(5.2, 3.2, 3.6)
	g.cam.look_at(Vector3(2.0, 1.0, -3.4))
	await create_timer(1.0).timeout
	for c in g.get_children():
		if c is Control and not (c is SubViewportContainer):
			c.visible = false
	await RenderingServer.frame_post_draw
	var img := get_root().get_texture().get_image()
	img.save_png("res://assets/ui/menu_bg.png")
	img.resize(1920, 1080, Image.INTERPOLATE_NEAREST)
	img.save_png("/tmp/claude-0/s/477002524337/scratchpad/shots/menu_bg.png")
	print("MENU_BG ok")
	quit()
