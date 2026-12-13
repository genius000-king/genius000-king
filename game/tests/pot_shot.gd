extends SceneTree
## الجرار: غانم يمشي لأقرب جرة، يشيلها، يرميها، تنكسر. صور + تحقق.
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/ui/"
var fails := 0
func check(ok, m): print(("PASS " if ok else "FAIL ") + m); fails += 0 if ok else 1
func _init() -> void:
	Engine.set_meta("show_touch", true)
	Engine.set_meta("no_chapter_jump", true)
	var ch: String = OS.get_cmdline_user_args()[0]
	var s = load("res://levels/%s.tscn" % ch).instantiate()
	get_root().add_child(s)
	await create_timer(2.0).timeout
	while s.dialog.active:
		s.dialog.advance()
		await create_timer(0.1).timeout
	check(s.pots.size() == 6, "%s: ست جرار (%d)" % [ch, s.pots.size()])
	var pot = s.pots[0]
	s.ghanim.position = pot.global_position + Vector3(0.6, 0.2, 0.3)
	await create_timer(0.6).timeout
	check(s._grab_mode() == "grab", "زر المسك يصحى قرب الجرة")
	await RenderingServer.frame_post_draw
	var img = get_root().get_texture().get_image()
	if img: img.save_png(OUT + ch + "_pot.png")
	s._grab()
	await create_timer(0.3).timeout
	check(s.ghanim.carrying == pot and s._grab_mode() == "throw", "شالها والزر صار ارمِ")
	s._grab()
	await create_timer(2.0).timeout
	check(pot.state == Throwable.State.LOST, "انكسرت الجرة")
	check(s.game.flags.get("scarabs", {}).size() == 1, "الجرة الأولى فيها جعران")
	print("POT_DONE fails=", fails)
	quit()
