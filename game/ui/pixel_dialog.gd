class_name PixelDialog
extends Control
## صندوق حوار بكسل: إطار حجري بزوايا ذهبية، صورة المتكلم في إطار ذهبي، لافتة الاسم، والنص يُكتب حرفاً حرفاً.
## await dialog.play([["غانم", "نص"], ["صخر", "نص"]])  — لمسة/E/Enter تكمل السطر ثم تنتقل.

signal finished

const CPS := 34.0
const NAMES := {"غانم": "ghanim", "صخر": "sakhr"}

var active := false
var _lines: Array = []
var _i := 0
var _shown := 0.0
var _box: NinePatchRect
var _port_frame: TextureRect
var _port: TextureRect
var _plate: NinePatchRect
var _name: Label
var _text: Label
var _arrow: TextureRect
var _t := 0.0


func _ready() -> void:
	set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	offset_top = -74
	offset_bottom = -8
	offset_left = 40
	offset_right = -40
	mouse_filter = Control.MOUSE_FILTER_STOP
	_box = Px.nine("frame_dialog", 12)
	_box.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_box)
	_port_frame = TextureRect.new()
	_port_frame.texture = Px.tex("frame_portrait")
	_port_frame.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_port_frame.position = Vector2(-2, -12)
	_port_frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_port = TextureRect.new()
	_port.position = Vector2(4, 4)
	_port.size = Vector2(56, 56)
	_port_frame.add_child(_port)
	add_child(_port_frame)
	_plate = Px.nine("frame_name", 6, false)
	add_child(_plate)
	_name = Px.label("", 11, Px.GOLD, "kufi", 3)
	_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_name.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_plate.add_child(_name)
	_text = Px.label("", 13, Px.CREAM)
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_text.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	add_child(_text)
	_arrow = TextureRect.new()
	_arrow.texture = Px.tex("next_arrow")
	_arrow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_arrow)
	visible = false
	resized.connect(_layout)
	_layout()


func _layout() -> void:
	_port_frame.position = Vector2(size.x - 70, -14)
	_plate.size = Vector2(70, 16)
	_plate.position = Vector2(size.x - 70 - _plate.size.x - 2, -8)
	_name.size = _plate.size
	_text.position = Vector2(14, 12)
	_text.size = Vector2(size.x - 70 - 22, size.y - 24)
	_arrow.position = Vector2(14, size.y - 14)


func play(lines: Array) -> void:
	_lines = lines
	_i = 0
	active = true
	visible = true
	_show_line()
	await finished


func _show_line() -> void:
	var who: String = _lines[_i][0]
	_name.text = who
	_plate.size.x = max(48, Px.font().get_string_size(who, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x + 20)
	_layout()
	var key: String = NAMES.get(who, "")
	_port_frame.visible = key != ""
	if key != "":
		_port.texture = load("res://assets/ui/portrait_%s.png" % key)
	_text.text = _lines[_i][1]
	_shown = 0.0
	_text.visible_characters = 0


func advance() -> void:
	if not active:
		return
	if _text.visible_characters != -1 and _text.visible_characters < _text.text.length():
		_text.visible_characters = -1
		_shown = 9999.0
		return
	_i += 1
	if _i >= _lines.size():
		active = false
		visible = false
		finished.emit()
	else:
		_show_line()


func _process(delta: float) -> void:
	if not active:
		return
	_t += delta
	_shown += delta * CPS
	if _text.visible_characters != -1:
		_text.visible_characters = int(_shown)
	var done := _text.visible_characters == -1 or _text.visible_characters >= _text.text.length()
	_arrow.visible = done
	_arrow.position.y = size.y - 14 + (1 if fmod(_t, 0.6) < 0.3 else 0)


func _gui_input(e: InputEvent) -> void:
	if (e is InputEventMouseButton and e.pressed) or (e is InputEventScreenTouch and e.pressed):
		advance()
		accept_event()
