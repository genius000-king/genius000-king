extends SceneTree
## يمر على كل فصل مبني من البداية للنهاية (مع قلب الحوار آلياً وغش في المهام). لا أخطاء + ينتهي.
## godot --headless -s tests/chapters_test.gd [-- ch2_cairo ...]
var fails := 0
var s


func check(ok, msg: String) -> void:
	print(("PASS " if ok else "FAIL ") + msg)
	if not ok:
		fails += 1


func frames(n: int) -> void:
	for i in n:
		await process_frame


func secs(sec: float) -> void:
	await create_timer(sec).timeout


func until(cond: Callable, timeout := 20.0) -> void:
	var t0 := Time.get_ticks_msec()
	while not cond.call() and Time.get_ticks_msec() - t0 < timeout * 1000.0:
		await process_frame


func _talker() -> void:
	while true:
		await create_timer(0.05).timeout
		if s != null and is_instance_valid(s) and s.dialog.active:
			s.dialog.advance()
			s.dialog.advance()


func _init() -> void:
	Engine.set_meta("skip_intro", true)
	Engine.set_meta("no_chapter_jump", true)
	var names := ["ch2_cairo", "ch3_alex", "ch4_luxor", "ch5_aswan", "ch6_return", "ch7_chest", "ch8_home"]
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		names = args
	_talker()
	for n in names:
		var path := "res://levels/%s.tscn" % n
		if not ResourceLoader.exists(path):
			print("SKIP ", n)
			continue
		s = load(path).instantiate()
		root.add_child(s)
		await frames(10)
		await s._test_run(self)
		check(s.finished, n + ": انتهى الفصل")
		s.queue_free()
		await frames(5)
	print("CHAPTERS_DONE fails=%d" % fails)
	quit(1 if fails > 0 else 0)
