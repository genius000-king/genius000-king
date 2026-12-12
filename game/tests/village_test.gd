extends SceneTree
# اختبار القرية بلا شاشة: سلسلة الجرار من أولها لآخرها (رمي عم عبده → مسك غانم → رمي عبر الترعة
# → مسك صخر → العربة)، والسقوط في الماء، والكاميرا المدارية، والحديث مع أهل القرية.
var g: Node
var fails := 0

func _check(ok: bool, msg: String) -> void:
	print(("PASS " if ok else "FAIL ") + msg)
	if not ok:
		fails += 1

func _wait(sec: float) -> void:
	await create_timer(sec).timeout

func _init() -> void:
	g = load("res://levels/village.tscn").instantiate()
	get_root().add_child(g)
	await _wait(0.6)
	for i in 6:
		g.dialog.advance()
		await _wait(0.05)
	await _wait(0.3)
	_check(not g.dialog.active, "الحوار الأول ينتهي")
	_check(g.npcs.size() >= 10, "أهل القرية وحيواناتها موجودون (%d)" % g.npcs.size())
	# الكاميرا المدارية: «فوق» في العصا يبقى «بعيداً عن الكاميرا» بعد الدوران
	g.cam_yaw = PI / 2
	g.cam_yaw_to = PI / 2
	var p0: Vector3 = g.ghanim.position
	g.stick_vec = Vector2(0, -1)
	await _wait(0.5)
	g.stick_vec = Vector2.ZERO
	var d: Vector3 = g.ghanim.position - p0
	var away := -Vector3(0, 11, 11).rotated(Vector3.UP, PI / 2)
	away.y = 0
	_check(Vector2(d.x, d.z).normalized().dot(Vector2(away.x, away.z).normalized()) > 0.9, "الحركة نسبةً للكاميرا بعد اللف 90°")
	g.cam_yaw = 0.0
	g.cam_yaw_to = 0.0
	# السلسلة
	g.ghanim.position = Vector3(6.6, 0.3, 6.0)
	g.sakhr.position = Vector3(0.4, 0.3, 6.0)
	g.sakhr.goto_pos = null
	await _wait(0.3)
	g._start_chain()
	g._pad_next = 0
	g.next_throw = 0.2
	await _wait(2.0)
	_check(g.ghanim.carrying != null, "غانم يمسك جرة عم عبده على البقعة")
	if g.ghanim.carrying:
		g.ghanim.pivot.rotation.y = PI / 2
		var t: Vector3 = g.throw_target(g.ghanim)
		print("  throw target ", t, " sakhr ", g.sakhr.position)
		g._throw(g.ghanim)
		for k in 16:
			await _wait(0.1)
			for it in g.items:
				if it.state == 2:
					print("  fly ", snapped(it.global_position, Vector3(0.01, 0.01, 0.01)), " v ", snapped(it.vel, Vector3(0.1, 0.1, 0.1)), " t ", snappedf(it.flight_t, 0.01))
		for it in g.items:
			print("  item state ", it.state, " pos ", it.global_position)
		_check(g.sakhr.carrying != null, "صخر يمسك الجرة عبر الترعة")
		g._switch()
		_check(g.active == g.sakhr, "التبديل لصخر")
		g.sakhr.position = g.cart_pos + Vector3(1.3, 0.3, 0)
		await _wait(0.3)
		_check(g._context().get("id", "") == "cart", "الفعل عند العربة: حطها")
		g._action()
		await _wait(0.2)
		_check(g.delivered == 1, "جرة في العربة (%d)" % g.delivered)
	# السقوط في الترعة يرجعك للضفة
	g.sakhr.position = Vector3(3.5, 0.5, 0.0)
	await _wait(1.2)
	_check(g.sakhr.position.y > -0.1, "من يقع في الترعة يرجع للضفة")
	# الكلام مع مسعر
	g.chain_on = false
	g.sakhr.position = g.mesar.position + Vector3(0, 0.3, 1.4)
	await _wait(0.3)
	var c: Dictionary = g._context()
	_check(c.get("id", "") == "talk", "كلّم مسعر متاح بقربه (%s)" % c.get("verb", ""))
	print("VILLAGE_DONE fails=", fails)
	quit(1 if fails > 0 else 0)
