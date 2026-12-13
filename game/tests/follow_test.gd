extends SceneTree
## الأخ التابع يلف حول جدار على أثر أخيه (لا يعلق)، ويخبر إذا فعلاً ما يقدر يعدّي.
var fails := 0
func check(ok, m): print(("PASS " if ok else "FAIL ") + m); fails += 0 if ok else 1
func _init() -> void:
	Engine.set_meta("no_chapter_jump", true)
	var s = load("res://levels/ch6_return.tscn").instantiate()
	get_root().add_child(s)
	await create_timer(1.5).timeout
	s.set_solo(false)
	s.zones.clear()
	var g = s.ghanim
	var k = s.sakhr
	var P := func(x, z): return Vector3(x, s.gy(x, z) + 0.15, z)
	s._box(P.call(-20, 2) + Vector3(0, 1, 0), Vector3(0.6, 2.4, 9), Color.WHITE)  # جدار بينهما
	g.position = P.call(-22, 2)
	k.position = P.call(-23, 2)
	k.follow_target = g
	await create_timer(0.5).timeout
	# غانم يلف حول الجدار (أثره يُسجَّل)
	var path := [Vector2(-22, 2), Vector2(-22, 8), Vector2(-18, 8), Vector2(-18, 2)]
	for i in path.size() - 1:
		var a: Vector2 = path[i]
		var b: Vector2 = path[i + 1]
		for t in 20:
			var p: Vector2 = a.lerp(b, t / 20.0)
			g.position = P.call(p.x, p.y)
			await create_timer(0.08).timeout
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 9000 and Vector2(k.position.x - g.position.x, k.position.z - g.position.z).length() > 2.2:
		await process_frame
	var d := Vector2(k.position.x - g.position.x, k.position.z - g.position.z).length()
	check(d < 2.2, "صخر لف حول الجدار ووصل (المسافة %.1f)" % d)
	# جدار جديد بلا أثر لغانم: خريطة المشي تلف حوله (الأرض من الجدار)
	s._box(P.call(-15, 2) + Vector3(0, 1.5, 0), Vector3(0.6, 3, 8), Color.WHITE)
	k.position = P.call(-17, 2)
	g.position = P.call(-13, 2)
	g.trail.clear()
	k.follow_target = g
	t0 = Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 12000 and Vector2(k.position.x - g.position.x, k.position.z - g.position.z).length() > 2.2:
		await process_frame
	d = Vector2(k.position.x - g.position.x, k.position.z - g.position.z).length()
	check(d < 2.2, "خريطة المشي: صخر لف حول جدار ما مر عليه غانم (المسافة %.1f)" % d)
	# جدار مغلق تماماً: لازم يوقف ويخبر
	var said := [false]
	k.stuck.connect(func(): said[0] = true)
	k.position = P.call(-11, 2)
	g.position = P.call(-7, 2)
	s._box(P.call(-9, 2) + Vector3(0, 1.5, 0), Vector3(0.6, 3, 600), Color.WHITE)
	g.trail.clear()
	k.follow_target = g
	t0 = Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 8000 and not said[0]:
		await process_frame
	check(said[0] and k.follow_target == null, "الطريق مسدود: صخر يوقف ويقول")
	print("FOLLOW_DONE fails=", fails)
	quit()
