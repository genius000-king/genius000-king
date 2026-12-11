extends SceneTree
## يلتقط صوراً من المشهد التجريبي: حوار البداية، المشي، المرور خلف العمود، وحوار الصندوق.
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/shot_%d.png"

func _snap(i: int) -> void:
	root.get_viewport().get_texture().get_image().save_png(OUT % i)

func _frames(n: int) -> void:
	for f in n:
		await process_frame

func _initialize() -> void:
	var scene: Node = load("res://scenes/cave_demo.tscn").instantiate()
	root.add_child(scene)
	var g = scene.get_node("World/Ghanim")
	var d = scene.get_node("Dialogue")
	await _frames(110)
	_snap(0)  # حوار البداية
	while d.active:
		d.advance(); d.advance()
		await _frames(2)
	for m in [Vector2(1, -0.6), Vector2(1, -0.2), Vector2(0.3, -1)]:
		g.joystick = m
		await _frames(45)
	g.joystick = Vector2.ZERO
	await _frames(20)
	_snap(1)  # بعد المشي: صخر يلحق
	g.position = Vector2(556, 400)  # خلف العمود
	await _frames(40)
	_snap(2)
	g.position = Vector2(780, 200)
	await _frames(40)
	scene._interact()
	await _frames(90)
	_snap(3)  # حوار الصندوق
	print("SHOTS_OK pos=", g.position, " sakhr=", scene.get_node("World/Sakhr").position)
	quit()
