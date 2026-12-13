extends SceneTree
## المقدمة بالمشي الحقيقي (العصا، بلا نقل): الأحجام والفتحات والجري قابلة للعب فعلاً.
var fails := 0
var s
func check(ok, m): print(("PASS " if ok else "FAIL ") + m); fails += 0 if ok else 1
func walk_to(b, x: float, z: float, timeout := 12.0, run := false) -> bool:
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < timeout * 1000.0:
		var d := Vector2(x - b.position.x, z - b.position.z)
		if d.length() < 0.5:
			s.stick_vec = Vector2.ZERO
			return true
		s.stick_vec = d.normalized()
		s.touch_run = run
		if s.dialog.active:
			s.dialog.advance()
		await physics_frame
	s.stick_vec = Vector2.ZERO
	print("  .. stuck ", b.who, " at ", b.position.snapped(Vector3.ONE * 0.01), " want ", Vector2(x, z), " active=", s.active.who, " vel=", b.velocity.snapped(Vector3.ONE * 0.01))
	return false
func _init() -> void:
	Engine.set_meta("skip_intro", true)
	Engine.set_meta("no_chapter_jump", true)
	s = load("res://levels/ch0_cave.tscn").instantiate()
	get_root().add_child(s)
	await create_timer(1.0).timeout
	check(await walk_to(s.ghanim, 12.5, -0.9), "غانم يمشي من الغرفة للقوس")
	check(not await walk_to(s.ghanim, 16.0, -0.9, 3.0), "غانم لا يعدّي من القوس الواطي")
	await walk_to(s.ghanim, 11.5, 1.2, 4.0)
	s._switch()
	await create_timer(0.3).timeout
	check(await walk_to(s.sakhr, 12.8, -0.9) and await walk_to(s.sakhr, 15.2, -0.9), "صخر يعدّي القوس")
	check(await walk_to(s.sakhr, 15.3, 0.9), "صخر يوصل للركام")
	s._action()
	await create_timer(0.8).timeout
	s._switch()
	await create_timer(0.3).timeout
	check(await walk_to(s.ghanim, 13.0, 1.1) and await walk_to(s.ghanim, 16.0, 1.1), "غانم يعدّي من باب الركام")
	check(await walk_to(s.ghanim, 30.5, -0.5, 15.0), "غانم يمشي الممر")
	check(not await walk_to(s.ghanim, 32.0, -4.0, 3.0), "غانم لا يدخل غرفة الرافعة")
	await walk_to(s.ghanim, 29.0, 1.0, 4.0)
	s._switch()
	await create_timer(0.3).timeout
	check(await walk_to(s.sakhr, 32.0, -1.0, 10.0) and await walk_to(s.sakhr, 32.0, -4.6, 10.0), "صخر يدخل غرفة الرافعة")
	s._action()
	await create_timer(1.8).timeout
	check(s.lever_done, "الرافعة")
	s._switch()
	await create_timer(0.3).timeout
	check(await walk_to(s.ghanim, 45.0, 0.5, 15.0), "غانم يعدّي البوابة")
	await walk_to(s.ghanim, 56.6, 0.0, 15.0)
	var t0 := Time.get_ticks_msec()
	while s.phase != "chase" and Time.get_ticks_msec() - t0 < 20000:
		if s.phase == "catch":
			s._action()
		if s.dialog.active:
			s.dialog.advance()
		await create_timer(0.1).timeout
	check(s.phase == "chase", "البلاطة وصخر يمسك")
	await create_timer(0.3).timeout
	var ok: bool = await walk_to(s.ghanim, s.EXIT.x - 2, 0.0, 14.0, true)
	t0 = Time.get_ticks_msec()
	while not s.finished and Time.get_ticks_msec() - t0 < 8000:
		await create_timer(0.1).timeout
	check(s.finished, "الجري للفجر بالمشي الحقيقي (وصل=%s)" % ok)
	print("CH0WALK_DONE fails=", fails)
	quit()
