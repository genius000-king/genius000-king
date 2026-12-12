extends SceneTree
# لقطات القرية: المنظر العلوي، التقريب والتبعيد، الدوران، الأخوان عن قرب، وسلسلة الجرار.
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/vil/"
var g: Node

func _shot(n: String) -> void:
	await process_frame
	await RenderingServer.frame_post_draw
	var img := get_root().get_texture().get_image()
	img.resize(img.get_width() * 2, img.get_height() * 2, Image.INTERPOLATE_NEAREST)
	img.save_png(OUT + n + ".png")
	print("SHOT ", n)

func _wait(sec: float) -> void:
	await create_timer(sec).timeout

func _cam(yaw: float, zoom: float) -> void:
	g.cam_yaw_to = yaw
	g.cam_zoom_to = zoom
	g.cam_yaw = yaw
	g.cam_zoom = zoom

func _init() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	g = load("res://levels/village.tscn").instantiate()
	get_root().add_child(g)
	await _wait(1.5)
	await _shot("0_intro")
	for i in 6:
		g.dialog.advance()
		await _wait(0.08)
	await _wait(0.6)
	_cam(0.0, 0.7)
	await _wait(0.5)
	await _shot("1_default")
	_cam(0.0, 1.85)
	await _wait(0.4)
	await _shot("2_far")
	_cam(2.3, 1.4)
	await _wait(0.4)
	await _shot("3_rotated")
	# الأخوان عن قرب يواجهان الكاميرا (للمقارنة مع صورة المغارة الأصلية)
	g.sakhr.goto_pos = null
	g.ghanim.position = Vector3(-7.0, 0.2, -1.8)
	g.sakhr.position = Vector3(-5.9, 0.2, -1.6)
	_cam(0.25, 0.45)
	await _wait(0.6)
	g.ghanim.pivot.rotation.y = PI + 0.25 - 0.3
	g.sakhr.pivot.rotation.y = PI + 0.25 + 0.35
	await _wait(0.1)
	await _shot("4_close")
	_cam(-0.6, 0.45)
	g.ghanim.pivot.rotation.y = 0.5
	g.sakhr.pivot.rotation.y = 0.3
	await _wait(0.3)
	await _shot("5_close_b")
	# سلسلة الجرار
	g.ghanim.position = Vector3(6.6, 0.3, 6.0)
	g.sakhr.position = Vector3(0.4, 0.3, 6.0)
	g._pad_next = 0
	_cam(0.0, 1.0)
	g._start_chain()
	g._pad_next = 0
	g.next_throw = 0.5
	await _wait(1.3)
	await _shot("6_chain_flying")
	await _wait(1.0)
	await _shot("7_chain_caught")
	if g.ghanim.carrying:
		g.ghanim.pivot.rotation.y = PI / 2  # يواجه الغرب
		g._throw(g.ghanim)
		await _wait(0.2)
		g._switch()
		await _wait(0.35)
		await _shot("8_switch_slowmo")
	await _wait(2.0)
	print("CHAIN sakhr_carry=", g.sakhr.carrying != null, " delivered=", g.delivered, " broken=", g.broken)
	quit()
