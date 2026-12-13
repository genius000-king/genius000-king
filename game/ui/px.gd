class_name Px
## أدوات واجهة البكسل: خط عربي حاد بلا تنعيم، وإطارات 9-slice، وأزرار دائرية بأيقونات.
## الشاشة المنطقية 640×360 وكل بكسل فيها = 3 بكسلات على شاشة 1080p.

const UI := "res://assets/ui/"
const GOLD := Color("ecc05a")
const CREAM := Color("f2e6c8")
const INK := Color("0b0a1e")
const DIM := Color("8f8070")
const INK_C := Color("1d1512")
const OCHRE := Color("a83a22")
const PAPER := Color("ead6ac")

static var _fonts := {}


## خط بكسل: kufi (الحوار والأزرار) أو lalezar (العناوين). بلا تنعيم كي تبقى الحروف بكسلات صريحة.
static func font(kind := "kufi") -> Font:
	if _fonts.has(kind):
		return _fonts[kind]
	# الكلام (lalezar/naskh) صار بخط النسخ الواضح: Lalezar خط عناوين ثقيل لا يُقرأ في الجمل
	var path: String = {"kufi": "NotoKufiArabic.ttf", "lalezar": "NotoNaskhArabic.ttf", "naskh": "NotoNaskhArabic.ttf", "ruqaa": "ArefRuqaa-Bold.ttf", "title": "Lalezar-Regular.ttf"}[kind]
	var ff: FontFile = load("res://assets/fonts/" + path).duplicate()
	ff.antialiasing = TextServer.FONT_ANTIALIASING_GRAY
	ff.hinting = TextServer.HINTING_LIGHT
	ff.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_AUTO
	ff.oversampling = 2.0
	var fv := FontVariation.new()
	fv.base_font = ff
	var wght := TextServerManager.get_primary_interface().name_to_tag("wght")
	if kind == "kufi":
		fv.variation_opentype = {wght: 700}
	elif kind in ["lalezar", "naskh"]:
		fv.variation_opentype = {wght: 600}
	_fonts[kind] = fv
	return fv


static func label(text: String, size := 13, color := CREAM, kind := "kufi", outline := 0) -> Label:
	var l := Label.new()
	l.text = text
	l.text_direction = Control.TEXT_DIRECTION_RTL
	l.add_theme_font_override("font", font(kind))
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	if outline > 0:
		l.add_theme_color_override("font_outline_color", INK)
		l.add_theme_constant_override("outline_size", outline)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


static func rich(size := 13) -> RichTextLabel:
	var r := RichTextLabel.new()
	r.bbcode_enabled = true
	r.fit_content = false
	r.scroll_active = false
	r.text_direction = Control.TEXT_DIRECTION_RTL
	r.add_theme_font_override("normal_font", font("kufi"))
	r.add_theme_font_size_override("normal_font_size", size)
	r.add_theme_color_override("default_color", CREAM)
	r.add_theme_constant_override("line_separation", 2)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r


static func tex(name: String) -> Texture2D:
	if ResourceLoader.exists("res://assets/ui2/" + name + ".png"):
		return load("res://assets/ui2/" + name + ".png")
	return load(UI + name + ".png")


static func sfx(name: String) -> AudioStream:
	var st: AudioStreamWAV = load("res://assets/sfx/%s.wav" % name)
	return st


static func nine(name: String, margin: int, tile := true) -> NinePatchRect:
	var n := NinePatchRect.new()
	n.texture = tex(name)
	n.patch_margin_left = margin
	n.patch_margin_right = margin
	n.patch_margin_top = margin
	n.patch_margin_bottom = margin
	if tile:
		n.axis_stretch_horizontal = NinePatchRect.AXIS_STRETCH_MODE_TILE_FIT
		n.axis_stretch_vertical = NinePatchRect.AXIS_STRETCH_MODE_TILE_FIT
	n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return n


## زر دائري حجري بإطار ذهبي، أيقونته تنخفض بكسلاً عند الضغط.
static func round_button(icon: String, caption: String) -> TextureButton:
	var b := TextureButton.new()
	b.texture_normal = tex("btn_round")
	b.texture_pressed = tex("btn_round_pressed")
	b.focus_mode = Control.FOCUS_NONE
	b.size = Vector2(34, 34)
	var ic := TextureRect.new()
	ic.texture = tex("icon_" + icon)
	ic.position = Vector2(9, 8)
	ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(ic)
	b.button_down.connect(func(): ic.position.y = 9)
	b.button_up.connect(func(): ic.position.y = 8)
	var cap := label(caption, 10, CREAM, "kufi", 3)
	cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cap.size = Vector2(50, 16)
	cap.position = Vector2(-8, 32)
	b.add_child(cap)
	return b
