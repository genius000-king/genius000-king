extends SceneTree
## يصوّر صالة العرض: لقطات لكل قطعة تحت لوحات مختلفة. التشغيل بشاشة:
##   cd game && DISPLAY=:1 timeout 300 godot --rendering-driver opengl3 -s tests/kit_shot.gd [-- tag views...]
const OUT := "/home/user/genius000-king/scratchpad/kit/"
var lab: Node


func _frames(n: int) -> void:
	for i in n:
		await process_frame


func _save(nm: String) -> void:
	await _frames(3)
	await RenderingServer.frame_post_draw
	var img: Image = lab.final_viewport().get_texture().get_image()
	img.resize(img.get_width() * 3, img.get_height() * 3, Image.INTERPOLATE_NEAREST)
	img.save_png(OUT + nm + ".png")
	print("SHOT ", nm)


func _initialize() -> void:
	if DisplayServer.get_name() == "headless":
		print("kit_shot: needs a display (DISPLAY=:1); skipping in headless")
		quit()
		return
	DirAccess.make_dir_recursive_absolute(OUT)
	Engine.set_meta("skip_intro", true)
	lab = load("res://tests/kit_lab.gd").new()
	lab.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(lab)
	await _frames(10)
	var args := OS.get_cmdline_user_args()
	var tag: String = args[0] if args.size() > 0 else "v1"
	var names: Array = []
	for a in args.slice(1):
		names.append(a)
	if names.is_empty() and not tag.begins_with("looks") and not tag.begins_with("wide"):
		names = lab.spots.keys()
	lab.apply_look("noon")
	for nm in names:
		if not lab.spots.has(nm):
			continue
		lab.look_at_spot(nm, 44.0)
		lab.place_ref(lab.spots[nm] + Vector3(-3.0, 0, 2.0))
		await _frames(25)
		await _save("%s_%s" % [tag, nm])
	if tag.begins_with("looks"):
		for lk in ["dawn", "noon", "sunset", "night"]:
			lab.apply_look(lk)
			for nm2 in ["camp_west", "camp_tents", "camp_fire"]:
				lab.look_at_spot(nm2, 40.0, Vector3(0, 8.0, 7.0))
				lab.place_ref(lab.spots[nm2] + Vector3(-2.0, 0, 2.0))
				await _frames(20)
				await _save("%s_%s_%s" % [tag, lk, nm2])
	if tag.begins_with("wide"):
		for lk in ["dawn", "noon"]:
			lab.apply_look(lk)
			lab.look_at_spot("camp_tents", 22.0, Vector3(0, 9.0, 7.0), 0.0)
			lab.view_t += Vector3(4, 0, 0)
			lab.place_ref(lab.spots["camp_fire"] + Vector3(-1.5, 0, 1.5))
			await _frames(20)
			await _save("%s_%s_camp" % [tag, lk])
			lab.look_at_spot("camp_flock", 33.0, Vector3(0, 8.0, 7.0), 0.5)
			await _frames(20)
			await _save("%s_%s_flock" % [tag, lk])
	print("STATS ", lab.stats)
	quit()
