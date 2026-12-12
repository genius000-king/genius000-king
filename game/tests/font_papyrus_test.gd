extends SceneTree
# أي خط عربي يُقرأ أفضل بالحبر على البردي؟
func _init() -> void:
	var n := NinePatchRect.new(); n.texture = load("res://assets/ui2/papyrus.png")
	n.patch_margin_left = 16; n.patch_margin_right = 16; n.patch_margin_top = 16; n.patch_margin_bottom = 16
	n.axis_stretch_horizontal = NinePatchRect.AXIS_STRETCH_MODE_TILE_FIT
	n.axis_stretch_vertical = NinePatchRect.AXIS_STRETCH_MODE_TILE_FIT
	n.size = Vector2(640, 360); get_root().add_child(n)
	var specs := [["ArefRuqaa-Bold.ttf", 15], ["ArefRuqaa-Bold.ttf", 18], ["Amiri-Bold.ttf", 15], ["Amiri-Bold.ttf", 17], ["NotoNaskhArabic.ttf", 14], ["NotoKufiArabic.ttf", 13], ["Lalezar-Regular.ttf", 15], ["ReemKufi.ttf", 15]]
	var y := 14
	for sp in specs:
		var ff: FontFile = load("res://assets/fonts/" + sp[0]).duplicate()
		ff.antialiasing = TextServer.FONT_ANTIALIASING_NONE
		ff.hinting = TextServer.HINTING_NORMAL
		var fv := FontVariation.new(); fv.base_font = ff
		if sp[0].begins_with("Noto") or sp[0].begins_with("Reem"):
			fv.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 700}
		var l := Label.new()
		l.text = "صخر: غانم… تسمع؟ كأن أحد يمشي فوقنا.  (%s %d)" % [sp[0].get_basename(), sp[1]]
		l.add_theme_font_override("font", fv); l.add_theme_font_size_override("font_size", sp[1])
		l.add_theme_color_override("font_color", Color("1d1512"))
		l.text_direction = Control.TEXT_DIRECTION_RTL
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		l.position = Vector2(16, y); l.size = Vector2(608, sp[1] + 14)
		get_root().add_child(l)
		y += sp[1] + 24
	await create_timer(0.3).timeout
	await RenderingServer.frame_post_draw
	var img := get_root().get_texture().get_image()
	img.resize(1920, 1080, Image.INTERPOLATE_NEAREST)
	img.save_png("/tmp/claude-0/s/477002524337/scratchpad/ui/fonts_papyrus.png")
	print("FONTS ok")
	quit()
