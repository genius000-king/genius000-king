extends Control
## قائمة البداية: لقطة حقيقية من المغارة، وعلى يمينها ورقة بردي ممزقة مكتوب عليها بالحبر.
## المختار تحته ضربة فرشاة بالمغرة وعنخ صغير يتمايل. لا خراطيش ذهبية ولا أزرار لامعة.
## خياران فقط: لا نعرض «تابع» و«إعدادات» قبل أن يعملا فعلاً.

var ITEMS := [["ابدأ", "start"], ["خروج", "quit"]]
var sel := 0
var labels: Array[Label] = []
var strokes: Array[TextureRect] = []
var ankh: TextureRect
var sheet: NinePatchRect
var t := 0.0


func _ready() -> void:
	var mu := get_node_or_null("/root/Music")
	if mu != null:
		mu.play("menu", 1.0)
	if LevelBase.game_node(get_tree()).has_save() and LevelBase.game_node(get_tree()).load_game() and LevelBase.game_node(get_tree()).chapter != "cave":
		ITEMS = [["تابع", "continue"], ["من البداية", "start"], ["خروج", "quit"]]
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var bg := TextureRect.new()
	bg.texture = load("res://assets/ui/menu_bg.png")
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	sheet = Px.nine("papyrus", 16)
	Hud.pin(sheet, Vector2(1, 0.5), Vector2(-226, -100), Vector2(190, 196))
	sheet.pivot_offset = Vector2(95, 98)
	sheet.rotation_degrees = -2.5
	add_child(sheet)
	var title := Px.label("اسمها لم يُكتب بعد", 20, Px.OCHRE, "ruqaa")
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.position = Vector2(0, 16)
	title.size = Vector2(190, 30)
	sheet.add_child(title)
	var sub := Px.label("غانم وصخر · المغارة الأولى", 12, Px.INK_C, "lalezar")
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub.modulate.a = 0.7
	sub.position = Vector2(0, 48)
	sub.size = Vector2(190, 18)
	sheet.add_child(sub)
	for i in ITEMS.size():
		var y := 86 + i * 44
		var st := TextureRect.new()
		st.texture = Px.tex("brush")
		st.mouse_filter = Control.MOUSE_FILTER_IGNORE
		st.position = Vector2(55, y + 26)
		sheet.add_child(st)
		strokes.append(st)
		var l := Px.label(ITEMS[i][0], 24, Px.INK_C, "lalezar")
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.position = Vector2(20, y)
		l.size = Vector2(150, 34)
		l.mouse_filter = Control.MOUSE_FILTER_STOP
		l.gui_input.connect(_on_row_input.bind(i))
		l.mouse_entered.connect(func(): _select(i))
		sheet.add_child(l)
		labels.append(l)
	ankh = TextureRect.new()
	ankh.texture = Px.tex("ankh")
	ankh.scale = Vector2(2, 2)
	ankh.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sheet.add_child(ankh)
	var music := AudioStreamPlayer.new()
	var amb: AudioStreamWAV = (Px.sfx("ambience") as AudioStreamWAV).duplicate()
	amb.loop_mode = AudioStreamWAV.LOOP_FORWARD
	amb.loop_end = amb.data.size() / 2
	music.stream = amb
	music.volume_db = -12
	music.autoplay = true
	add_child(music)
	_select(0)


func _select(i: int) -> void:
	if i != sel:
		var p := AudioStreamPlayer.new()
		p.stream = Px.sfx("step")
		p.pitch_scale = 1.6
		p.volume_db = -10
		add_child(p)
		p.play()
		p.finished.connect(p.queue_free)
	sel = i
	for k in labels.size():
		strokes[k].visible = k == i
		labels[k].modulate.a = 1.0 if k == i else 0.55


func _process(delta: float) -> void:
	t += delta
	var l := labels[sel]
	ankh.position = Vector2(l.position.x + 128, l.position.y + 4 + roundf(sin(t * 3.0) * 1.5))


func _on_row_input(e: InputEvent, i: int) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		_select(i)
		_activate()


func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("ui_down"):
		_select((sel + 1) % labels.size())
	elif e.is_action_pressed("ui_up"):
		_select((sel - 1 + labels.size()) % labels.size())
	elif e.is_action_pressed("ui_accept"):
		_activate()


func _activate() -> void:
	match ITEMS[sel][1]:
		"start":
			var fade := ColorRect.new()
			fade.color = Color(0.02, 0.01, 0.03, 0)
			fade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
			add_child(fade)
			var tw := create_tween()
			tw.tween_property(fade, "color:a", 1.0, 0.5)
			tw.tween_callback(func(): LevelBase.game_node(get_tree()).new_game())
		"continue":
			LevelBase.game_node(get_tree()).continue_game()
		"quit":
			get_tree().quit()
