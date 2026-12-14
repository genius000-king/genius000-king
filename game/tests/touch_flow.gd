extends SceneTree
## كأنه جوال: لا كيبورد. لمسات حقيقية على الشاشة فقط. -- <فصل>
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/flow/"
func tap(p: Vector2) -> void:
	var e := InputEventScreenTouch.new()
	e.index = 0
	e.position = p
	e.pressed = true
	Input.parse_input_event(e)
	await process_frame
	var u := InputEventScreenTouch.new()
	u.index = 0
	u.position = p
	u.pressed = false
	Input.parse_input_event(u)
func _init() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	Engine.set_meta("show_touch", true)
	var ch: String = OS.get_cmdline_user_args()[0]
	var s = load("res://levels/%s.tscn" % ch).instantiate()
	get_root().add_child(s)
	var vs := Vector2(DisplayServer.window_get_size())
	for i in 34:
		await create_timer(1.0).timeout
		var st := "t=%d phase=%s dlg=%s box=%s pad=%s" % [i, s.get("phase"), s.dialog.active, s.dialog.visible, s.hud.pad.visible]
		print(st)
		if i % 6 == 0:
			await RenderingServer.frame_post_draw
			var img = get_root().get_texture().get_image()
			if img: img.save_png(OUT + "%s_%02d.png" % [ch, i])
		await tap(vs * Vector2(0.5, 0.6))
	print("FLOW_DONE")
	quit()
