extends SceneTree
# مقطع v2: يمسكان الأيدي ويمشيان، ثم يفلت، ويركض صخر للبلاطة فينفتح الباب.
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/clip2/"
var n := 0
var g: Node

func _grab(count: int) -> void:
	for i in count:
		await create_timer(0.08).timeout
		await RenderingServer.frame_post_draw
		get_root().get_texture().get_image().save_png(OUT + "f%03d.png" % n)
		n += 1

func _init() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	Engine.set_meta("skip_intro", true)
	g = load("res://proto/proto_cave.tscn").instantiate()
	get_root().add_child(g)
	g.sakhr.position = Vector3(3, 0.1, 1.0)
	await create_timer(0.6).timeout
	await _grab(6)
	g._action()  # امسك يده
	g.stick_vec = Vector2(0.9, -0.5)
	await _grab(22)
	g.stick_vec = Vector2.ZERO
	await _grab(4)
	g._action()  # اترك يده
	g._switch()
	var to: Vector3 = Vector3(6, 0, -3) - g.sakhr.position
	g.stick_vec = Vector2(to.x, to.z).normalized()
	for i in 30:
		await _grab(1)
		var d: Vector3 = Vector3(6, 0, -3) - g.sakhr.position
		if Vector2(d.x, d.z).length() < 0.3:
			g.stick_vec = Vector2.ZERO
		else:
			g.stick_vec = Vector2(d.x, d.z).normalized()
	g.stick_vec = Vector2.ZERO
	await _grab(16)
	print("CLIP ", n)
	quit()
