extends Control
## قائمة البداية: لقطة حقيقية من المغارة، والخيارات داخل خراطيش فرعونية، وعين حورس تشير للمختار.

const ITEMS := [["ابدأ", "start"], ["تابِع", "continue"], ["الإعدادات", "settings"], ["خروج", "quit"]]
var sel := 0
var rows: Array[NinePatchRect] = []
var labels: Array[Label] = []
var eye: TextureRect
var note: Label
var t := 0.0


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var bg := TextureRect.new()
	bg.texture = load("res://assets/ui/menu_bg.png")
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	# ظلام يزداد نحو اليمين حيث القائمة
	# ظلام يزداد نحو اليمين حيث القائمة: شرائح بكسل بدل تدرّج ناعم
	for k in 24:
		var strip := ColorRect.new()
		strip.color = Color(0.03, 0.02, 0.07, clampf((k - 8) / 14.0, 0.0, 1.0) * 0.85)
		strip.anchor_left = k / 24.0
		strip.anchor_right = (k + 1) / 24.0
		strip.anchor_bottom = 1.0
		strip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(strip)
	var col := Control.new()
	col.set_anchors_preset(Control.PRESET_CENTER_RIGHT)
	col.position = Vector2(-206, -110)
	add_child(col)
	var emblem := TextureRect.new()
	emblem.texture = Px.tex("cursor_eye")
	emblem.scale = Vector2(3, 3)
	emblem.position = Vector2(52, 0)
	col.add_child(emblem)
	var nm := Px.label("ــ اسم اللعبة لم يُختر بعد ــ", 10, Px.DIM, "kufi", 3)
	nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	nm.position = Vector2(0, 46)
	nm.size = Vector2(170, 14)
	col.add_child(nm)
	for i in ITEMS.size():
		var r := Px.nine("cartouche_off", 10, false)
		r.size = Vector2(150, 26)
		r.position = Vector2(10, 70 + i * 32)
		r.mouse_filter = Control.MOUSE_FILTER_STOP
		r.gui_input.connect(_on_row_input.bind(i))
		r.mouse_entered.connect(func(): _select(i))
		col.add_child(r)
		var l := Px.label(ITEMS[i][0], 13, Px.CREAM, "kufi", 3)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l.size = r.size
		r.add_child(l)
		rows.append(r)
		labels.append(l)
	eye = TextureRect.new()
	eye.texture = Px.tex("cursor_eye")
	eye.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_child(eye)
	note = Px.label("", 10, Px.GOLD, "kufi", 3)
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	note.position = Vector2(0, 202)
	note.size = Vector2(170, 14)
	col.add_child(note)
	_select(0)


func _select(i: int) -> void:
	sel = i
	for k in rows.size():
		rows[k].texture = Px.tex("cartouche_on" if k == i else "cartouche_off")
		labels[k].add_theme_color_override("font_color", Px.GOLD if k == i else Px.CREAM)
	eye.position = Vector2(rows[i].position.x + rows[i].size.x + 4, rows[i].position.y + 7)


func _process(delta: float) -> void:
	t += delta
	eye.position.x = rows[sel].position.x + rows[sel].size.x + 4 + (1 if fmod(t, 0.8) < 0.4 else 0)


func _on_row_input(e: InputEvent, i: int) -> void:
	if (e is InputEventMouseButton and e.pressed) or (e is InputEventScreenTouch and e.pressed):
		_select(i)
		_activate()


func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("ui_down"):
		_select((sel + 1) % rows.size())
	elif e.is_action_pressed("ui_up"):
		_select((sel - 1 + rows.size()) % rows.size())
	elif e.is_action_pressed("ui_accept"):
		_activate()


func _activate() -> void:
	match ITEMS[sel][1]:
		"start":
			get_tree().change_scene_to_file("res://proto/proto_cave.tscn")
		"continue":
			note.text = "ما فيه حفظ للحين"
		"settings":
			note.text = "الإعدادات: قريباً"
		"quit":
			get_tree().quit()
