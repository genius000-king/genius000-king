extends SceneTree
## يرسم لوحات الاختيار (الألوان، والخطوط، والحوار، والتحكم، وقائمة البداية) داخل Godot
## نفسه، كي يظهر الخط العربي كما سيظهر في اللعبة تماماً. للعرض فقط.
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/mock/%s.png"
const GOLD := Color(0.93, 0.72, 0.36)
const INK := Color(0.05, 0.035, 0.07)
var F := {}
var canvas: Control


func _font(file: String, wght := 0) -> Font:
	var f: FontFile = load("res://assets/fonts/" + file)
	if wght == 0:
		return f
	var v := FontVariation.new()
	v.base_font = f
	v.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): wght}
	return v


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(OUT.get_base_dir())
	F = {
		"naskh": _font("NotoNaskhArabic.ttf"), "naskh_b": _font("NotoNaskhArabic.ttf", 700),
		"amiri": _font("Amiri-Regular.ttf"), "amiri_b": _font("Amiri-Bold.ttf"),
		"ruqaa": _font("ArefRuqaa-Bold.ttf"), "reem": _font("ReemKufi.ttf", 700),
		"kufi": _font("NotoKufiArabic.ttf"), "kufi_b": _font("NotoKufiArabic.ttf", 700),
		"lalezar": _font("Lalezar-Regular.ttf"),
	}
	for m in ["palettes", "fonts", "dialog_A", "dialog_B", "dialog_C", "sizes",
			"controls_A", "controls_B", "controls_C", "menu_A", "menu_B", "menu_C"]:
		canvas = Control.new()
		canvas.size = Vector2(960, 540)
		root.add_child(canvas)
		call("_m_" + m)
		for i in 4:
			await process_frame
		root.get_viewport().get_texture().get_image().save_png(OUT % m)
		canvas.queue_free()
		await process_frame
	print("MOCKS_OK")
	quit()


# ---------- أدوات ----------

func _tex(path: String, rect: Rect2, mod := Color.WHITE) -> TextureRect:
	var t := TextureRect.new()
	t.texture = load(path)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_SCALE
	t.position = rect.position
	t.size = rect.size
	t.modulate = mod
	t.clip_contents = true
	canvas.add_child(t)
	return t


func _rect(r: Rect2, c: Color) -> ColorRect:
	var cr := ColorRect.new()
	cr.position = r.position
	cr.size = r.size
	cr.color = c
	canvas.add_child(cr)
	return cr


func _panel(r: Rect2, bg: Color, border := Color(0, 0, 0, 0), bw := 0, radius := 0) -> Panel:
	var p := Panel.new()
	p.position = r.position
	p.size = r.size
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(bw)
	sb.set_corner_radius_all(radius)
	p.add_theme_stylebox_override("panel", sb)
	canvas.add_child(p)
	return p


func _label(text: String, font: String, size: int, r: Rect2, col := Color.WHITE,
		align := HORIZONTAL_ALIGNMENT_CENTER, outline := 0, valign := VERTICAL_ALIGNMENT_CENTER) -> Label:
	var l := Label.new()
	l.text = text
	l.position = r.position
	l.size = r.size
	l.horizontal_alignment = align
	l.vertical_alignment = valign
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.text_direction = Control.TEXT_DIRECTION_RTL
	l.add_theme_font_override("font", F[font])
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	if outline > 0:
		l.add_theme_constant_override("outline_size", outline)
		l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	canvas.add_child(l)
	return l


func _tag(letter: String, caption: String) -> void:
	_panel(Rect2(10, 10, 46, 46), GOLD, Color(0, 0, 0), 2, 23)
	_label(letter, "kufi_b", 24, Rect2(10, 8, 46, 46), INK)
	_panel(Rect2(62, 14, 10 + caption.length() * 11, 38), Color(0, 0, 0, 0.72), Color(0, 0, 0, 0), 0, 6)
	_label(caption, "kufi_b", 17, Rect2(66, 14, caption.length() * 11, 38), Color.WHITE)


func _circle(c: Vector2, r: float, bg: Color, border := Color(0, 0, 0, 0), bw := 0) -> Panel:
	return _panel(Rect2(c - Vector2(r, r), Vector2(r * 2, r * 2)), bg, border, bw, int(r))


func _button(c: Vector2, r: float, text: String, size := 16, strong := false) -> void:
	_circle(c, r, Color(0.08, 0.06, 0.1, 0.62 if not strong else 0.8), GOLD if strong else Color(1, 1, 1, 0.45), 2)
	_label(text, "kufi_b", size, Rect2(c.x - r, c.y - r, r * 2, r * 2), GOLD if strong else Color.WHITE)


func _line(points: PackedVector2Array, col: Color, w := 2.0) -> void:
	var l := Line2D.new()
	l.points = points
	l.default_color = col
	l.width = w
	canvas.add_child(l)


# ---------- 1. الألوان ----------

func _m_palettes() -> void:
	_rect(Rect2(0, 0, 960, 540), Color(0.04, 0.035, 0.05))
	_label("الألوان: اختر واحدة", "kufi_b", 24, Rect2(0, 8, 960, 40), GOLD)
	var opts := [
		["A", "ليل وذهب", "نيلي الليل، وذهب الصندوق، ونار المشاعل. غامض وفخم",
			["0b0a1e", "2a2550", "5a5048", "a08860", "e0a83c", "ff8a30", "141016", "6e1418"]],
		["B", "رمل ونحاس", "دافئ مثل الصحراء والبرديات. مغامرة أكثر من رعب",
			["1a120b", "3a2a1c", "6b5034", "b08a5a", "e8c88a", "c86a32", "3a8a8a", "6e1418"]],
		["C", "رماد ودم", "باهت وبارد، والأحمر وحده يصرخ. رعب صريح",
			["050508", "1c1c24", "3a3a44", "70707a", "c8c0b0", "8a1018", "4a0a10", "3a4a6a"]],
	]
	for i in 3:
		var x := 18 + i * 314
		var o: Array = opts[i]
		_tex("res://mock/grade_%s.png" % o[0], Rect2(x, 56, 300, 169))
		_panel(Rect2(x, 56, 300, 169), Color(0, 0, 0, 0), GOLD, 2, 0)
		_label(["أ", "ب", "ج"][i] + "  " + o[1], "kufi_b", 22, Rect2(x, 232, 300, 34), GOLD)
		_label(o[2], "naskh", 15, Rect2(x + 8, 266, 284, 52), Color(0.9, 0.87, 0.8))
		for j in 8:
			_rect(Rect2(x + (j % 4) * 75, 330 + (j / 4) * 75, 72, 72), Color.html(o[3][j]))
	_label("الألوان الثمانية تحت كل صورة هي «لوحة» اللعبة: كل شيء يُلوَّن منها", "naskh", 15, Rect2(0, 488, 960, 40), Color(0.75, 0.72, 0.68))


# ---------- 2. الخطوط ----------

func _m_fonts() -> void:
	_rect(Rect2(0, 0, 960, 540), Color(0.04, 0.035, 0.05))
	_label("خط العنوان (الشعار)", "kufi_b", 20, Rect2(0, 4, 960, 34), GOLD)
	var titles := [["ruqaa", "أ  رقعة"], ["amiri_b", "ب  أميري"], ["reem", "ج  كوفي ريم"], ["lalezar", "د  لاله‌زار"]]
	for i in 4:
		var r := Rect2(16 + (i % 2) * 468, 40 + (i / 2) * 150, 460, 142)
		_panel(r, Color(0.08, 0.06, 0.1), Color(0.3, 0.24, 0.16), 1, 4)
		_label("الرَّصَد", titles[i][0], 64, Rect2(r.position.x, r.position.y + 8, r.size.x, 100), GOLD, HORIZONTAL_ALIGNMENT_CENTER, 6)
		_label(titles[i][1], "kufi", 14, Rect2(r.position.x, r.position.y + 106, r.size.x, 30), Color(0.7, 0.66, 0.6))
	_label("خط الحوار", "kufi_b", 20, Rect2(0, 340, 960, 34), GOLD)
	var bodies := [["naskh", "أ  نسخ"], ["amiri", "ب  أميري"], ["kufi", "ج  كوفي"]]
	for i in 3:
		var r := Rect2(16 + i * 312, 378, 304, 150)
		_panel(r, Color(0.08, 0.06, 0.1), Color(0.3, 0.24, 0.16), 1, 4)
		_label("غانم… تسمع؟ كأن أحد يمشي فوقنا.", bodies[i][0], 21, Rect2(r.position.x + 10, r.position.y + 10, r.size.x - 20, 96), Color(0.93, 0.9, 0.84))
		_label(bodies[i][1], "kufi", 14, Rect2(r.position.x, r.position.y + 112, r.size.x, 30), Color(0.7, 0.66, 0.6))


# ---------- 3. الحوار ----------

func _dialog_box(r: Rect2, name: String, text: String, size: int, portrait := true) -> void:
	_panel(r, Color(0.05, 0.035, 0.07, 0.9), GOLD, 2, 3)
	var tx := r.position.x + 14
	var tw := r.size.x - 28
	if portrait:
		var pr := Rect2(r.end.x - 96, r.position.y + 10, 84, 84)
		_tex("res://assets/portrait_sakhr.png", pr)
		_panel(pr, Color(0, 0, 0, 0), GOLD, 1, 0)
		tw -= 96
	_label(name, "kufi_b", size - 4, Rect2(tx, r.position.y + 6, tw, 28), GOLD, HORIZONTAL_ALIGNMENT_RIGHT)
	_label(text, "naskh", size, Rect2(tx, r.position.y + 32, tw, r.size.y - 40), Color(0.93, 0.9, 0.84), HORIZONTAL_ALIGNMENT_RIGHT, 0, VERTICAL_ALIGNMENT_TOP)


func _m_dialog_A() -> void:
	_tex("res://mock/bg_ref.png", Rect2(0, 0, 960, 540))
	_dialog_box(Rect2(150, 424, 660, 108), "صخر", "غانم… تسمع؟ كأن أحد يمشي فوقنا.", 20)
	_tag("أ", "صندوق أسفل الشاشة مع صورة المتكلم")


func _m_dialog_B() -> void:
	_tex("res://mock/bg_ref.png", Rect2(0, 0, 960, 540))
	var r := Rect2(410, 178, 250, 64)
	_panel(r, Color(0.96, 0.93, 0.86, 0.96), INK, 2, 10)
	_line(PackedVector2Array([Vector2(440, 241), Vector2(432, 262), Vector2(462, 241)]), INK, 2)
	_label("تسمع؟ كأن أحد يمشي فوقنا.", "naskh_b", 17, Rect2(r.position.x + 8, r.position.y + 4, r.size.x - 16, r.size.y - 8), INK)
	_panel(Rect2(200, 222, 170, 40), Color(0.96, 0.93, 0.86, 0.96), INK, 2, 10)
	_label("…الريح بس.", "naskh_b", 17, Rect2(200, 222, 170, 40), INK)
	_tag("ب", "فقاعة فوق رأس المتكلم (مثل Eastward)")


func _m_dialog_C() -> void:
	_tex("res://mock/bg_ref.png", Rect2(0, 0, 960, 540))
	_rect(Rect2(0, 0, 960, 62), Color.BLACK)
	_rect(Rect2(0, 470, 960, 70), Color.BLACK)
	_label("صخر", "kufi_b", 16, Rect2(0, 470, 960, 26), GOLD)
	_label("غانم… تسمع؟ كأن أحد يمشي فوقنا.", "naskh", 21, Rect2(0, 494, 960, 40), Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 4)
	_tag("ج", "سينمائي: أشرطة سوداء وترجمة")


func _m_sizes() -> void:
	_tex("res://mock/bg_ref.png", Rect2(0, 0, 960, 540), Color(0.45, 0.45, 0.5))
	_label("حجم خط الحوار (على شاشة جوال عادي)", "kufi_b", 20, Rect2(0, 8, 960, 34), GOLD, HORIZONTAL_ALIGNMENT_CENTER, 5)
	var sz := [[16, "أ  صغير"], [20, "ب  متوسط"], [25, "ج  كبير"]]
	for i in 3:
		var r := Rect2(150, 54 + i * 160, 660, 92 + i * 12)
		_dialog_box(r, "صخر", "غانم… تسمع؟ كأن أحد يمشي فوقنا. والنار، شوفها، ليش منحنية صوب الصندوق؟", sz[i][0])
		_label(sz[i][1], "kufi_b", 18, Rect2(16, r.position.y, 120, r.size.y), Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 5)


# ---------- 4. التحكم ----------

func _stone_bar(x: float, y: float) -> void:
	_label("التحجّر", "kufi_b", 14, Rect2(x, y - 2, 70, 24), Color(0.85, 0.82, 0.78), HORIZONTAL_ALIGNMENT_RIGHT, 4)
	_panel(Rect2(x - 150, y + 4, 140, 12), Color(0.1, 0.1, 0.12, 0.8), Color(0.6, 0.6, 0.6), 1, 2)
	_rect(Rect2(x - 148, y + 6, 46, 8), Color(0.62, 0.6, 0.56))


func _m_controls_A() -> void:
	_tex("res://mock/bg_ref.png", Rect2(0, 0, 960, 540))
	_circle(Vector2(130, 430), 70, Color(1, 1, 1, 0.08), Color(1, 1, 1, 0.35), 2)
	_circle(Vector2(150, 418), 30, Color(1, 1, 1, 0.3), Color(1, 1, 1, 0.6), 2)
	_button(Vector2(850, 440), 38, "فعل", 17, true)
	_button(Vector2(770, 470), 32, "جري")
	_button(Vector2(860, 356), 32, "تخفّى", 14)
	_button(Vector2(778, 392), 30, "بدّل", 14)
	_button(Vector2(924, 30), 22, "ǁ", 16)
	_stone_bar(890, 62)
	_tag("أ", "كلاسيكي: عصا ثابتة وأربعة أزرار")


func _m_controls_B() -> void:
	_tex("res://mock/bg_ref.png", Rect2(0, 0, 960, 540))
	# التحجّر يظهر على أطراف الشاشة كتشققات حجرية بدل شريط
	for s in [[Vector2(0, 540), Vector2(60, 470), Vector2(40, 430), Vector2(110, 380)], [Vector2(0, 0), Vector2(70, 50), Vector2(50, 90)], [Vector2(960, 540), Vector2(900, 480), Vector2(930, 450)]]:
		_line(PackedVector2Array(s), Color(0.75, 0.73, 0.7, 0.7), 3)
	_circle(Vector2(150, 420), 56, Color(1, 1, 1, 0.05), Color(1, 1, 1, 0.22), 2)
	_label("المس واسحب للمشي", "kufi", 13, Rect2(70, 480, 160, 26), Color(1, 1, 1, 0.6), HORIZONTAL_ALIGNMENT_CENTER, 3)
	_button(Vector2(852, 430), 52, "ادفع", 20, true)
	_button(Vector2(748, 470), 30, "جري", 14)
	# صورة الأخ: المسها للتبديل
	_tex("res://assets/portrait_sakhr.png", Rect2(870, 18, 64, 64))
	_panel(Rect2(870, 18, 64, 64), Color(0, 0, 0, 0), GOLD, 2, 0)
	_label("المس للتبديل", "kufi", 11, Rect2(850, 84, 104, 20), Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 3)
	_panel(Rect2(520, 250, 60, 28), Color(0.05, 0.035, 0.07, 0.8), GOLD, 1, 14)
	_label("ادفع", "kufi_b", 13, Rect2(520, 250, 60, 28), GOLD)
	_tag("ب", "بسيط: زر واحد يتغير حسب الموقف (أنصح به)")


func _m_controls_C() -> void:
	_tex("res://mock/bg_ref.png", Rect2(0, 0, 960, 540))
	var dots := PackedVector2Array()
	for i in 9:
		var t := i / 8.0
		_circle(Vector2(370, 440).lerp(Vector2(620, 390), t) + Vector2(0, -sin(t * PI) * 30), 3, Color(1, 0.85, 0.4, 0.8))
	_circle(Vector2(620, 392), 18, Color(1, 0.85, 0.4, 0.15), GOLD, 2)
	_circle(Vector2(820, 120), 16, Color(0.05, 0.035, 0.07, 0.85), GOLD, 2)
	_label("!", "kufi_b", 18, Rect2(804, 104, 32, 32), GOLD)
	_label("المس مكاناً ليمشي إليه، والمس الأشياء للتفاعل", "kufi", 14, Rect2(0, 500, 960, 28), Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 4)
	_stone_bar(890, 30)
	_tag("ج", "المس للمشي، بلا أزرار")


# ---------- 5. قائمة البداية ----------

func _menu_items(x: float, y: float, w: float, items: Array, font: String, size: int, gap: float, align := HORIZONTAL_ALIGNMENT_CENTER) -> void:
	for i in items.size():
		var sel := i == 0
		var col := GOLD if sel else Color(0.86, 0.82, 0.76)
		_label(("◆  " + items[i] + "  ◆") if sel else items[i], font, size, Rect2(x, y + i * gap, w, gap), col, align, 4)


func _m_menu_A() -> void:
	_tex("res://mock/bg_empty.png", Rect2(0, 0, 960, 540), Color(0.55, 0.52, 0.62))
	_rect(Rect2(0, 0, 960, 540), Color(0, 0, 0, 0.25))
	_label("الرَّصَد", "ruqaa", 92, Rect2(0, 40, 960, 130), GOLD, HORIZONTAL_ALIGNMENT_CENTER, 10)
	_label("مَن فتح فقد وَرِث", "amiri", 22, Rect2(0, 160, 960, 40), Color(0.85, 0.8, 0.7), HORIZONTAL_ALIGNMENT_CENTER, 5)
	_menu_items(330, 270, 300, ["ابدأ", "تابِع", "الإعدادات", "خروج"], "kufi_b", 22, 50)
	_tag("أ", "المغارة خلفك والعنوان فوق")


func _m_menu_B() -> void:
	_rect(Rect2(0, 0, 960, 540), Color(0.015, 0.012, 0.02))
	_tex("res://mock/chest_glow.png", Rect2(90, 168, 320, 264))
	_label("الرَّصَد", "amiri_b", 84, Rect2(500, 90, 420, 120), GOLD, HORIZONTAL_ALIGNMENT_RIGHT, 8)
	_menu_items(560, 230, 360, ["ابدأ", "تابِع", "الإعدادات", "خروج"], "amiri_b", 26, 52, HORIZONTAL_ALIGNMENT_RIGHT)
	_tag("ب", "ظلام كامل والصندوق وحده يلمع")


func _m_menu_C() -> void:
	var wall := _tex("res://mock/bg_empty.png", Rect2(0, 0, 960, 540), Color(0.6, 0.55, 0.5))
	var at := AtlasTexture.new()
	at.atlas = load("res://mock/bg_empty.png")
	at.region = Rect2(90, 70, 260, 146)
	wall.texture = at
	wall.stretch_mode = TextureRect.STRETCH_SCALE
	_rect(Rect2(0, 0, 960, 540), Color(0.05, 0.03, 0.02, 0.45))
	# عنوان محفور: ظل فاتح تحت نص داكن
	_label("الرَّصَد", "reem", 96, Rect2(2, 92, 960, 140), Color(0.9, 0.75, 0.5, 0.55))
	_label("الرَّصَد", "reem", 96, Rect2(0, 88, 960, 140), Color(0.12, 0.08, 0.05))
	_label("مَن فتح فقد وَرِث… ومَن أخذ غصباً", "amiri", 22, Rect2(0, 230, 960, 40), Color(0.95, 0.85, 0.65), HORIZONTAL_ALIGNMENT_CENTER, 5)
	var items := ["خروج", "الإعدادات", "تابِع", "ابدأ"]
	for i in 4:
		var sel := i == 3
		_panel(Rect2(120 + i * 185, 420, 160, 54), Color(0.05, 0.035, 0.07, 0.8 if sel else 0.55), GOLD if sel else Color(0.5, 0.45, 0.4), 2, 4)
		_label(items[i], "kufi_b", 20, Rect2(120 + i * 185, 420, 160, 54), GOLD if sel else Color(0.85, 0.82, 0.76))
	_tag("ج", "نقش على جدار المغارة")
