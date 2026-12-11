class_name DialogueBox
extends CanvasLayer
## صندوق الحوار: صورة المتكلم، اسمه، والنص يُكتب حرفاً حرفاً.
## الاستخدام: await dialogue.play([["صخر", "النص"], ["غانم", "النص"]])
## لمسة أو Enter: تُكمل السطر، ثم تنتقل للتالي.

signal finished

const CHARS_PER_SEC := 38.0
const PORTRAITS := {
	"غانم": preload("res://assets/portrait_ghanim.png"),
	"صخر": preload("res://assets/portrait_sakhr.png"),
}

var _lines: Array = []
var _i := 0
var _shown := 0.0
var active := false
var _panel: PanelContainer
var _portrait: TextureRect
var _name: Label
var _text: Label
var _hint: Label


func _ready() -> void:
	layer = 10
	_panel = PanelContainer.new()
	_panel.layout_direction = Control.LAYOUT_DIRECTION_RTL
	_panel.anchor_left = 0.0
	_panel.anchor_right = 1.0
	_panel.anchor_top = 1.0
	_panel.anchor_bottom = 1.0
	_panel.offset_left = 150
	_panel.offset_right = -150
	_panel.offset_top = -112
	_panel.offset_bottom = -10
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.05, 0.035, 0.07, 0.9)
	sb.border_color = Color(0.82, 0.62, 0.3)
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(3)
	sb.set_content_margin_all(8)
	_panel.add_theme_stylebox_override("panel", sb)
	add_child(_panel)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	_panel.add_child(row)
	_portrait = TextureRect.new()
	_portrait.custom_minimum_size = Vector2(80, 80)
	_portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	row.add_child(_portrait)
	var col := VBoxContainer.new()
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(col)
	_name = Label.new()
	_name.add_theme_color_override("font_color", Color(0.95, 0.74, 0.36))
	_name.add_theme_font_size_override("font_size", 15)
	col.add_child(_name)
	_text = Label.new()
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_text.add_theme_color_override("font_color", Color(0.93, 0.9, 0.84))
	_text.add_theme_font_size_override("font_size", 18)
	col.add_child(_text)
	_hint = Label.new()
	_hint.text = "▼"
	_hint.add_theme_color_override("font_color", Color(0.82, 0.62, 0.3))
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	col.add_child(_hint)
	_panel.hide()


func play(lines: Array) -> void:
	_lines = lines
	_i = 0
	active = true
	_panel.show()
	_show_line()
	await finished


func _show_line() -> void:
	var who: String = _lines[_i][0]
	_name.text = who
	_portrait.texture = PORTRAITS.get(who)
	_portrait.visible = _portrait.texture != null
	_text.text = _lines[_i][1]
	_shown = 0.0
	_text.visible_characters = 0


func _process(delta: float) -> void:
	if not active:
		return
	var total := _text.get_total_character_count()
	if _shown < total:
		_shown += CHARS_PER_SEC * delta
		_text.visible_characters = int(_shown)
	_hint.visible = _shown >= total and int(Time.get_ticks_msec() / 400) % 2 == 0


func advance() -> void:
	if not active:
		return
	if _shown < _text.get_total_character_count():
		_shown = _text.get_total_character_count()
		_text.visible_characters = -1
		return
	_i += 1
	if _i >= _lines.size():
		active = false
		_panel.hide()
		finished.emit()
	else:
		_show_line()


func _unhandled_input(e: InputEvent) -> void:
	if not active:
		return
	var tap: bool = e is InputEventScreenTouch and e.pressed
	if tap or e.is_action_pressed("ui_accept") or (e is InputEventKey and e.pressed and e.keycode == KEY_E):
		get_viewport().set_input_as_handled()
		advance()
