extends SceneTree
# اختبار: أي خط عربي يبقى واضحاً كبكسل آرت (بدون تنعيم) على شاشة 640×360
func _init() -> void:
	DisplayServer.window_set_size(Vector2i(640, 360))
	get_root().size = Vector2i(640, 360)
	var bg := ColorRect.new(); bg.color = Color("141228"); bg.size = Vector2(640, 360); get_root().add_child(bg)
	var fonts := ["NotoKufiArabic.ttf", "NotoNaskhArabic.ttf", "ReemKufi.ttf", "Lalezar-Regular.ttf", "Amiri-Bold.ttf", "ArefRuqaa-Bold.ttf"]
	var y := 2
	for f in fonts:
		var ff: FontFile = load("res://assets/fonts/" + f).duplicate()
		ff.antialiasing = TextServer.FONT_ANTIALIASING_NONE
		ff.hinting = TextServer.HINTING_NORMAL
		ff.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
		ff.oversampling = 1.0
		var fv := FontVariation.new(); fv.base_font = ff
		if f.begins_with("Noto") or f.begins_with("Reem"):
			fv.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 700}
		var x := 630
		for sz in [11, 13, 16, 20]:
			var l := Label.new()
			l.text = "غانم: تسمع؟ كأن أحد يمشي فوقنا"
			l.add_theme_font_override("font", fv); l.add_theme_font_size_override("font_size", sz)
			l.add_theme_color_override("font_color", Color("f2e6c8"))
			l.text_direction = Control.TEXT_DIRECTION_RTL
			l.position = Vector2(4, y); l.size = Vector2(632, sz + 10)
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			get_root().add_child(l)
			y += sz + 2
		var t := Label.new(); t.text = f; t.position = Vector2(4, y - 14); t.add_theme_font_size_override("font_size", 8); get_root().add_child(t)
	await process_frame; await process_frame; await process_frame
	var img := get_root().get_texture().get_image()
	img.resize(img.get_width() * 2, img.get_height() * 2, Image.INTERPOLATE_NEAREST)
	img.save_png("/tmp/claude-0/s/477002524337/scratchpad/ui/fonts_px.png")
	quit()
