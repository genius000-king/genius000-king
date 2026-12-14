class_name PixUI
## عُدّة الواجهة بنفس أسلوب اللعبة: صفحة بردي، عنوان بالرقعة، منزلق ذهبي، مربع اختيار،
## ولوحتا «الإعدادات» و«طريقة اللعب» تُستعملان في قائمة البداية وفي الإيقاف.

const CREAM := Color(0.98, 0.92, 0.74)
const INK := Color(0.22, 0.13, 0.07)
const OCHRE := Color(0.62, 0.2, 0.1)


## صفحة بردي في وسط الشاشة: ترجع [الصفحة، الحاوية العمودية للمحتوى]
static func page(title: String, w := 420.0, h := 300.0) -> Array:
	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_STOP
	var dim := ColorRect.new()
	dim.color = Color(0.02, 0.015, 0.03, 0.72)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(dim)
	var pap := Px.nine("papyrus", 16)
	pap.set_anchors_preset(Control.PRESET_CENTER)
	pap.position = Vector2(-w / 2, -h / 2)
	pap.size = Vector2(w, h)
	pap.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	root.add_child(pap)
	var t := Px.label(title, 26, OCHRE, "ruqaa")
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	t.position = Vector2(0, 8)
	t.size = Vector2(w, 34)
	pap.add_child(t)
	var br := TextureRect.new()
	br.texture = Px.tex("brush")
	br.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	br.position = Vector2(w / 2 - 40, 42)
	br.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pap.add_child(br)
	var box := VBoxContainer.new()
	box.position = Vector2(26, 58)
	box.size = Vector2(w - 52, h - 70)
	box.add_theme_constant_override("separation", 8)
	pap.add_child(box)
	return [root, box, pap]


static func text(s: String, px := 14, col := INK, font := "naskh") -> Label:
	var l := Px.label(s, px, col, font)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


## سطر إعداد: العنوان يمين بعرض ثابت، والأداة تملأ اليسار (ما يطلع شيء برا الورقة)
static func _row(label: String, ctl: Control) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	ctl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(ctl)
	var l := text(label, 15, INK, "kufi")
	l.autowrap_mode = TextServer.AUTOWRAP_OFF
	l.custom_minimum_size = Vector2(118, 30)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row.add_child(l)
	return row


## منزلق 0..1: يسحب باللمس أو الفأرة، ويتحرك بالأسهم
static func slider(label: String, value: float, on_change: Callable) -> Control:
	var s := _Slider.new()
	s.value = value
	s.on_change = on_change
	return _row(label, s)


static func check(label: String, value: bool, on_change: Callable) -> Control:
	var hb := HBoxContainer.new()
	hb.alignment = BoxContainer.ALIGNMENT_END
	var c := _Check.new()
	c.value = value
	c.on_change = on_change
	hb.add_child(c)
	return _row(label, hb)


## اختيار من عدة (أزرار صغيرة متجاورة، الأول على اليمين)
static func choice(label: String, opts: Array, idx: int, on_change: Callable) -> Control:
	var hb := HBoxContainer.new()
	hb.alignment = BoxContainer.ALIGNMENT_END
	hb.add_theme_constant_override("separation", 6)
	var btns: Array[PixButton] = []
	for i in opts.size():
		var b := PixButton.new(opts[opts.size() - 1 - i], true)
		b.min_w = 76.0
		btns.append(b)
		hb.add_child(b)
	var mark := func(sel: int):
		for k in btns.size():
			btns[k].modulate = Color(1, 1, 1, 1.0 if (opts.size() - 1 - k) == sel else 0.5)
	for k in btns.size():
		var real := opts.size() - 1 - k
		btns[k].pressed.connect(func():
			mark.call(real)
			on_change.call(real))
	mark.call(idx)
	return _row(label, hb)


static func settings_into(box: VBoxContainer, tree: SceneTree) -> void:
	var st := tree.root.get_node_or_null("Settings")
	if st == null:
		box.add_child(text("الإعدادات غير متاحة"))
		return
	box.add_child(slider("الموسيقى", st.music, func(v): st.music = v; st.apply(); st.save()))
	box.add_child(slider("المؤثرات", st.sfx, func(v): st.sfx = v; st.apply(); st.save()))
	var sizes := [0.85, 1.0, 1.2]
	box.add_child(choice("حجم الأزرار", ["صغير", "وسط", "كبير"], sizes.find(st.pad_scale) if sizes.has(st.pad_scale) else 1, func(i): st.pad_scale = sizes[i]; st.save()))
	box.add_child(slider("وضوح الأزرار", st.pad_alpha, func(v): st.pad_alpha = clampf(v, 0.3, 1.0); st.save()))
	box.add_child(check("اهتزاز الشاشة", st.shake, func(v): st.shake = v; st.save()))


## «طريقة اللعب»: كل زر بصورته وشرحه، في عمودين حتى تنقرأ كلها بدون تمرير
static func howto_into(box: VBoxContainer, width := 500.0) -> void:
	var rows := [
		["stick_knob", "تحرّك", "اسحب بإبهامك اليسار في أي مكان من النصف الأيسر."],
		["btn_action", "العنخ: الفعل", "يتغير حسب المكان: ولّع، اسحب، امسك يده… اسمه تحته."],
		["btn_grab", "امسك / ارمِ", "خذ الجرة أو الصندوق، والضغطة الثانية ترميه."],
		["btn_swap", "بدّل", "تنتقل للأخ الثاني. كل واحد يقدر على شيء ما يقدر عليه الثاني."],
		["btn_jump", "اقفز", "فوق الحفر والدرجات."],
		["btn_run", "جري", "اضغطه وأنت تتحرك."],
		["btn_map", "الخريطة", "وين مشيت ووين الهدف، وطريق منقّط يوصلك."],
		["btn_pause", "إيقاف", "الإعدادات، وإعادة الفصل، والرجوع للقائمة."],
	]
	var grid := GridContainer.new()
	grid.columns = 2
	grid.layout_direction = Control.LAYOUT_DIRECTION_RTL
	grid.add_theme_constant_override("h_separation", 14)
	grid.add_theme_constant_override("v_separation", 2)
	var cw := (width - 14.0) / 2.0
	for r in rows:
		var row := HBoxContainer.new()
		row.layout_direction = Control.LAYOUT_DIRECTION_LTR
		row.custom_minimum_size = Vector2(cw, 42)
		row.add_theme_constant_override("separation", 8)
		var col := VBoxContainer.new()
		col.add_theme_constant_override("separation", -3)
		col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		col.alignment = BoxContainer.ALIGNMENT_CENTER
		col.add_child(text(r[1], 14, OCHRE, "kufi"))
		var d := text(r[2], 11, INK, "naskh")
		d.custom_minimum_size.x = cw - 46
		col.add_child(d)
		row.add_child(col)
		var ic := TextureRect.new()
		ic.texture = load("res://assets/ui3/%s.png" % r[0])
		ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		ic.custom_minimum_size = Vector2(34, 34)
		ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(ic)
		grid.add_child(row)
	box.add_child(grid)
	var k := text("كيبورد: WASD تحرّك · E فعل · F امسك · Q بدّل · Space اقفز · Shift جري · M خريطة · Esc إيقاف", 10, Color(0.42, 0.3, 0.18), "kufi")
	k.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(k)


class _Slider extends Control:
	# نحتفظ بالصور كأعضاء: لو حُمّلت داخل _draw تنفك من الذاكرة وتُرسم بيضاء
	const TR := preload("res://assets/ui3/slider_track.png")
	const FL := preload("res://assets/ui3/slider_fill.png")
	const KN := preload("res://assets/ui3/stick_knob.png")
	var value := 0.5
	var on_change: Callable
	var _drag := false

	func _ready() -> void:
		custom_minimum_size = Vector2(150, 30)
		texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		focus_mode = Control.FOCUS_ALL
		mouse_filter = Control.MOUSE_FILTER_STOP

	func _set_from(x: float) -> void:
		value = clampf((x - 6.0) / (size.x - 12.0), 0.0, 1.0)
		queue_redraw()
		if on_change.is_valid():
			on_change.call(value)

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
			_drag = e.pressed
			if e.pressed:
				_set_from(e.position.x)
			accept_event()
		elif e is InputEventMouseMotion and _drag:
			_set_from(e.position.x)
			accept_event()
		elif e.is_action_pressed("ui_left") or e.is_action_pressed("ui_right"):
			value = clampf(value + (0.1 if e.is_action_pressed("ui_right") else -0.1), 0.0, 1.0)
			queue_redraw()
			on_change.call(value)
			accept_event()

	func _draw() -> void:
		var tr: Texture2D = TR
		var fl: Texture2D = FL
		var y := size.y / 2 - 6
		draw_texture_rect(tr, Rect2(Vector2(6, y), Vector2(size.x - 12, 12)), false)
		var w := (size.x - 12) * value
		if w > 2:
			draw_texture_rect_region(fl, Rect2(Vector2(6, y), Vector2(w, 12)), Rect2(Vector2.ZERO, Vector2(w / 2.0, 6)))
		var k: Texture2D = KN
		var c := Vector2(6 + w, size.y / 2)
		draw_texture_rect(k, Rect2((c - Vector2(11, 11)).round(), Vector2(22, 22)), false)
		if has_focus():
			draw_rect(Rect2(Vector2(0, 0), size), Color(0.95, 0.78, 0.3, 0.5), false, 1.0)


class _Check extends Control:
	const ON := preload("res://assets/ui3/check_on.png")
	const OFF := preload("res://assets/ui3/check_off.png")
	var value := false
	var on_change: Callable

	func _ready() -> void:
		custom_minimum_size = Vector2(30, 30)
		texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		focus_mode = Control.FOCUS_ALL
		mouse_filter = Control.MOUSE_FILTER_STOP

	func _gui_input(e: InputEvent) -> void:
		if (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT) or e.is_action_pressed("ui_accept"):
			value = not value
			queue_redraw()
			on_change.call(value)
			accept_event()

	func _draw() -> void:
		var t: Texture2D = ON if value else OFF
		draw_texture_rect(t, Rect2(Vector2(3, 3), Vector2(24, 24)), false)
