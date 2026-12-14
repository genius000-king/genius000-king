extends Control
## قائمة البداية بأسلوب اللعبة: لقطة المغارة خلفية حيّة (غبار يطير، ضوء شعلة يرتجف)،
## عنوان بكسل ذهبي على اليسار، وعمود ألواح حجرية على اليمين:
## تابع · لعبة جديدة · الفصول · الإعدادات · طريقة اللعب · خروج.

var col: VBoxContainer
var _page: Control
var _glow: ColorRect
var t := 0.0


func _game() -> Node:
	return LevelBase.game_node(get_tree())


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var mu := get_node_or_null("/root/Music")
	if mu != null:
		mu.play("menu", 1.0)
	var g := _game()
	var has: bool = g != null and g.has_save() and g.load_game()
	# الخلفية
	var bg := TextureRect.new()
	bg.texture = load("res://assets/ui/menu_bg.png")
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	bg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	_glow = ColorRect.new()  # ضوء شعلة يرتجف فوق المشهد
	_glow.color = Color(1.0, 0.55, 0.2, 0.0)
	_glow.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_glow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var gm := CanvasItemMaterial.new()
	gm.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_glow.material = gm
	add_child(_glow)
	var shade := TextureRect.new()  # تظليل من اليمين: الألواح تُقرأ
	var grad := GradientTexture2D.new()
	grad.gradient = Gradient.new()
	grad.gradient.set_color(0, Color(0.02, 0.015, 0.03, 0.0))
	grad.gradient.set_color(1, Color(0.02, 0.015, 0.03, 0.78))
	grad.fill_from = Vector2(0.35, 0)
	grad.fill_to = Vector2(1, 0)
	shade.texture = grad
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shade)
	_dust()
	_title()
	# عمود الألواح
	col = VBoxContainer.new()
	col.add_theme_constant_override("separation", 6)
	col.set_anchors_preset(Control.PRESET_CENTER_RIGHT)
	add_child(col)
	var items := []
	if has and (g.chapter != "cave" or int(g.stats.get("reached", 0)) > 0):
		var ch: Dictionary = g.CHAPTERS[g.index_of(g.chapter)]
		items.append(["تابع · " + ch.title, func(): g.continue_game()])
	items.append(["لعبة جديدة", _new_game])
	items.append(["الفصول", _chapters])
	items.append(["الإعدادات", _settings])
	items.append(["طريقة اللعب", _howto])
	if not OS.has_feature("web"):
		items.append(["خروج", func(): get_tree().quit()])
	for it in items:
		var b := PixButton.new(it[0])
		b.pressed.connect(it[1])
		col.add_child(b)
	await get_tree().process_frame
	col.position = Vector2(size.x - col.size.x - 28, (size.y - col.size.y) / 2 + 6)
	col.get_child(0).grab_focus()
	resized.connect(func(): col.position = Vector2(size.x - col.size.x - 28, (size.y - col.size.y) / 2 + 6))


## عنوان بكسل حقيقي: يُكتب صغيراً في SubViewport ثم يُكبَّر ×3 بلا تنعيم، بذهب وظل
func _title() -> void:
	var sv := SubViewport.new()
	sv.size = Vector2i(150, 52)
	sv.transparent_bg = true
	sv.render_target_update_mode = SubViewport.UPDATE_ONCE
	add_child(sv)
	for k in 2:
		var l := Label.new()
		l.text = "الرصد"
		l.add_theme_font_override("font", Px.font("title"))
		l.add_theme_font_size_override("font_size", 38)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.size = Vector2(150, 52)
		l.position = Vector2(2, 2) if k == 0 else Vector2.ZERO
		if k == 0:
			l.add_theme_color_override("font_color", Color(0.1, 0.05, 0.03))
		else:
			l.add_theme_color_override("font_color", Color(0.98, 0.78, 0.3))
			l.add_theme_color_override("font_outline_color", Color(0.25, 0.12, 0.05))
			l.add_theme_constant_override("outline_size", 4)
		sv.add_child(l)
	var tr := TextureRect.new()
	tr.texture = sv.get_texture()
	tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.size = Vector2(450, 156)
	tr.position = Vector2(22, 48)
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(tr)
	var sub := Px.label("غانم وصخر · حكاية من مصر", 15, Color(0.95, 0.85, 0.65), "kufi", 4)
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub.position = Vector2(22, 196)
	sub.size = Vector2(450, 24)
	add_child(sub)
	var ank := TextureRect.new()
	ank.texture = Px.tex("ankh")
	ank.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	ank.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	ank.size = Vector2(18, 26)
	ank.position = Vector2(238, 226)
	ank.name = "ankh"
	add_child(ank)


func _dust() -> void:
	var p := CPUParticles2D.new()
	p.amount = 40
	p.lifetime = 9.0
	p.preprocess = 9.0
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	p.emission_rect_extents = Vector2(420, 200)
	p.position = Vector2(400, 180)
	p.direction = Vector2(1, -0.3)
	p.spread = 60
	p.gravity = Vector2.ZERO
	p.initial_velocity_min = 3
	p.initial_velocity_max = 10
	p.scale_amount_min = 1.0
	p.scale_amount_max = 2.0
	p.color = Color(1, 0.88, 0.6, 0.5)
	add_child(p)


func _process(delta: float) -> void:
	t += delta
	_glow.color.a = 0.05 + 0.03 * sin(t * 7.0) * sin(t * 2.3)
	var a := get_node_or_null("ankh")
	if a:
		a.position.y = 226 + roundf(sin(t * 2.5) * 2.0)


func _open(page: Array, back_focus: Control = null) -> void:
	_close_page()
	_page = page[0]
	var box: VBoxContainer = page[1]
	var back := PixButton.new("رجوع", true)
	back.pressed.connect(func():
		_close_page()
		if back_focus:
			back_focus.grab_focus())
	# «رجوع» راكب على الحافة السفلية للورقة، ما ياكل من مساحة المحتوى
	var pap: Control = page[2]
	back.min_w = 140.0
	back.position = Vector2(pap.size.x / 2 - 70, pap.size.y - 30)
	pap.add_child(back)
	add_child(_page)
	_page.modulate.a = 0.0
	create_tween().tween_property(_page, "modulate:a", 1.0, 0.18)
	back.call_deferred("grab_focus")


func _close_page() -> void:
	if _page != null:
		_page.queue_free()
		_page = null


func _new_game() -> void:
	var g := _game()
	if g.has_save() and int(g.stats.get("reached", 0)) > 0:
		var pg := PixUI.page("لعبة جديدة؟", 360, 170)
		pg[1].add_child(PixUI.text("التقدّم الحالي ينمسح ونبدأ من المقدمة.", 15))
		var yes := PixButton.new("ابدأ من جديد", true)
		yes.pressed.connect(func(): _start(g))
		var row := HBoxContainer.new()
		row.alignment = BoxContainer.ALIGNMENT_CENTER
		row.add_child(yes)
		pg[1].add_child(row)
		_open(pg, col.get_child(0))
		return
	# أول مرة: صفحة «طريقة اللعب» قبل البداية، وزر «يلا نبدأ» على حافتها
	var pg := PixUI.page("قبل ما تبدأ", 600, 326)
	pg[1].add_theme_constant_override("separation", 4)
	PixUI.howto_into(pg[1], 548)
	_open(pg, col.get_child(0))
	var go := PixButton.new("يلا نبدأ", true)
	go.min_w = 160.0
	go.position = Vector2(600 - 190, 326 - 30)
	go.pressed.connect(func(): _start(g))
	pg[2].add_child(go)
	go.call_deferred("grab_focus")


func _start(g: Node) -> void:
	var fade := ColorRect.new()
	fade.color = Color(0.02, 0.01, 0.03, 0)
	fade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(fade)
	var tw := create_tween()
	tw.tween_property(fade, "color:a", 1.0, 0.5)
	tw.tween_callback(func(): g.new_game())


func _chapters() -> void:
	var g := _game()
	var pg := PixUI.page("الفصول", 540, 320)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 6)
	var reached := int(g.stats.get("reached", 0)) if g.flags.get("finished", false) == false else 99
	var chs: Array = g.CHAPTERS
	for i in chs.size():
		var ch: Dictionary = chs[i]
		var b := PixButton.new("%s · %s" % [ch.num, ch.title], true)
		b.min_w = 240.0
		var open := i <= reached
		b.disabled = not open
		if not open:
			b.icon = load("res://assets/ui3/lock.png")
		else:
			var id: String = ch.id
			b.pressed.connect(func(): g.goto_chapter(id))
		grid.add_child(b)
	# الشبكة من اليمين لليسار
	grid.layout_direction = Control.LAYOUT_DIRECTION_RTL
	pg[1].add_child(grid)
	_open(pg, col.get_child(col.get_child_count() - 4) if col.get_child_count() >= 4 else null)


func _settings() -> void:
	var pg := PixUI.page("الإعدادات", 440, 300)
	PixUI.settings_into(pg[1], get_tree())
	_open(pg)


func _howto() -> void:
	var pg := PixUI.page("طريقة اللعب", 600, 326)
	pg[1].add_theme_constant_override("separation", 4)
	PixUI.howto_into(pg[1], 548)
	_open(pg)


func _unhandled_input(e: InputEvent) -> void:
	if _page != null and (e.is_action_pressed("ui_cancel") or (e is InputEventKey and e.pressed and e.keycode == KEY_ESCAPE)):
		_close_page()
		col.get_child(0).grab_focus()
