extends SceneTree
## صور من كل فصل أثناء مرور اختباره (للمراجعة البصرية).
## DISPLAY=:1 godot --rendering-driver opengl3 -s tests/shot_chapters.gd -- ch2_cairo ...
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/chs/"
var s
var cur := ""
var n_shot := 0
var fails := 0

func check(ok, msg: String) -> void:
	if not ok:
		fails += 1
		print("FAIL ", msg)

func frames(n: int) -> void:
	for i in n:
		await process_frame

func secs(sec: float) -> void:
	await create_timer(sec * 2.5).timeout

func until(cond: Callable, timeout := 20.0) -> void:
	var t0 := Time.get_ticks_msec()
	while not cond.call() and Time.get_ticks_msec() - t0 < timeout * 1000.0:
		await process_frame

func _talker() -> void:
	while true:
		await create_timer(0.9).timeout
		if s != null and is_instance_valid(s) and s.dialog.active:
			s.dialog.advance()
			s.dialog.advance()

func _shooter() -> void:
	while true:
		await create_timer(2.2).timeout
		if s == null or not is_instance_valid(s) or n_shot >= 9:
			continue
		await RenderingServer.frame_post_draw
		var img := get_root().get_texture().get_image()
		img.save_png(OUT + "%s_%02d.png" % [cur, n_shot])
		n_shot += 1

func _init() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	Engine.set_meta("skip_intro", true)
	Engine.set_meta("no_chapter_jump", true)
	var names := OS.get_cmdline_user_args()
	_talker()
	_shooter()
	for n in names:
		cur = n
		n_shot = 0
		s = load("res://levels/%s.tscn" % n).instantiate()
		get_root().add_child(s)
		await create_timer(2.0).timeout
		await s._test_run(self)
		await create_timer(1.0).timeout
		s.queue_free()
		s = null
		await process_frame
	print("SHOTS_DONE fails=", fails)
	quit()
