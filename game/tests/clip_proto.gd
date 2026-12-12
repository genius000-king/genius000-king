extends SceneTree
# مقطع متحرك قصير من داخل اللعبة: غانم يمشي ثم يجري، وصخر يتبعه.
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/clip/"
func _init() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	Engine.set_meta("skip_intro", true)
	var g = load("res://proto/proto_cave.tscn").instantiate()
	get_root().add_child(g)
	await create_timer(0.5).timeout
	var plan := [[Vector2(1, -0.2), false, 20], [Vector2(0.3, 1), false, 16], [Vector2(-1, 0.2), true, 20], [Vector2(0, 0), false, 8]]
	var n := 0
	for step in plan:
		g.stick_vec = step[0]
		g.touch_run = step[1]
		for i in step[2]:
			await create_timer(0.08).timeout
			await RenderingServer.frame_post_draw
			get_root().get_texture().get_image().save_png(OUT + "f%03d.png" % n)
			n += 1
	print("CLIP ", n)
	quit()
