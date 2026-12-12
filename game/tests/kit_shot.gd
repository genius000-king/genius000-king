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
	if names.is_empty():
		names = lab.spots.keys()
	lab.apply_look("noon")
	for nm in names:
		if not lab.spots.has(nm):
			continue
		lab.look_at_spot(nm, 44.0)
		lab.place_ref(lab.spots[nm] + Vector3(-3.0, 0, 2.0))
		await _frames(25)
		await _save("%s_%s" % [tag, nm])
	print("STATS ", lab.stats)
	quit()
