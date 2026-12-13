class_name PapyrusDialog
extends Control
## الحوار المهم: أشرطة سينمائية سوداء، وشريط بردي ممزق، والاسم بالمغرة الحمراء بخط الرقعة
## (كما كتب الكتبة المصريون العناوين بالأحمر)، والكلام بالحبر الأسود، وصورة المتكلم بالحبر على قصاصة.
## await dialog.play([["غانم", "نص"], ["صخر", "نص"]])

signal finished

const FACES := {"غانم": "face_ghanim", "صخر": "face_sakhr"}
const BAR_H := 30.0
const TEXT_PX := 19
const MAX_W := 580.0

var active := false
var _lines: Array = []
var _i := 0
var _scribe := Scribe.new()
var _top: ColorRect
var _bot: ColorRect
var _paper: NinePatchRect
var _face: TextureRect
var _name: Label
var _text: Label
var _next: TextureRect
var _blip := AudioStreamPlayer.new()
var _t := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_top = ColorRect.new()
	_top.color = Color(0.02, 0.015, 0.03)
	_top.anchor_right = 1.0
	add_child(_top)
	_bot = ColorRect.new()
	_bot.color = _top.color
	_bot.anchor_top = 1.0
	_bot.anchor_right = 1.0
	_bot.anchor_bottom = 1.0
	add_child(_bot)
	_paper = Px.nine("papyrus", 16)
	Hud.pin(_paper, Vector2(0.5, 1), Vector2(-230, -84), Vector2(460, 74))
	add_child(_paper)
	_face = TextureRect.new()
	_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_face.rotation_degrees = 3.0
	_paper.add_child(_face)
	_name = Px.label("", 22, Px.OCHRE, "ruqaa")
	_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_paper.add_child(_name)
	_text = Px.label("", TEXT_PX, Px.INK_C, "naskh")
	_text.add_theme_constant_override("line_spacing", -4)
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_text.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	_paper.add_child(_text)
	_next = TextureRect.new()
	_next.texture = Px.tex("ankh")
	_next.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_paper.add_child(_next)
	_blip.volume_db = -6
	add_child(_blip)
	_paper.resized.connect(_layout)
	visible = false
	_layout()


func _layout() -> void:
	var w := _paper.size.x
	_face.position = Vector2(w - 34, -22)
	_name.position = Vector2(16, -2)
	_name.size = Vector2(w - 56, 32)
	_text.position = Vector2(20, 30)
	_text.size = Vector2(w - 64, _paper.size.y - 34)
	_next.position = Vector2(14, _paper.size.y - 20)


func play(lines: Array) -> void:
	_lines = lines
	_i = 0
	active = true
	visible = true
	mouse_filter = Control.MOUSE_FILTER_STOP  # لمسة في أي مكان = التالي
	_paper.modulate.a = 0.0
	var tw := create_tween().set_parallel()
	tw.tween_property(_top, "size:y", BAR_H, 0.35).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(_bot, "offset_top", -BAR_H, 0.35).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(_paper, "modulate:a", 1.0, 0.25).set_delay(0.15)
	_show_line()
	await finished


func _show_line() -> void:
	var who: String = _lines[_i][0]
	_name.text = who
	_face.visible = FACES.has(who)
	if _face.visible:
		_face.texture = Px.tex(FACES[who])
	_text.text = _lines[_i][1]
	# الورقة على مقاس الكلام: سطر قصير = قصاصة قصيرة
	var tw_ := Px.font("naskh").get_string_size(_text.text, HORIZONTAL_ALIGNMENT_LEFT, -1, TEXT_PX).x
	var w := clampf(tw_ + 90, 240, MAX_W)
	var lines := ceili(tw_ * 1.08 / (w - 64))
	var h := 42.0 + lines * 30.0
	Hud.pin(_paper, Vector2(0.5, 1), Vector2(-w / 2, -h - 10), Vector2(w, h))
	_layout()
	_text.visible_characters = 0
	_scribe.start(_text.text, who, _blip)
	# الورقة ترتجف قليلاً مع كل سطر جديد، كأن يداً وضعتها
	_paper.pivot_offset = _paper.size / 2
	_paper.rotation_degrees = randf_range(-0.6, 0.6)


func advance() -> void:
	if not active:
		return
	if not _scribe.done():
		_scribe.finish()
		_text.visible_characters = -1
		return
	_i += 1
	if _i >= _lines.size():
		active = false
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		var tw := create_tween().set_parallel()
		tw.tween_property(_top, "size:y", 0.0, 0.3)
		tw.tween_property(_bot, "offset_top", 0.0, 0.3)
		tw.tween_property(_paper, "modulate:a", 0.0, 0.2)
		tw.chain().tween_callback(func(): visible = false)
		finished.emit()
	else:
		_show_line()


func _process(delta: float) -> void:
	if not active:
		return
	_t += delta
	var n := _scribe.step(delta)
	_text.visible_characters = -1 if _scribe.done() else n
	_next.visible = _scribe.done()
	_next.position.y = _paper.size.y - 20 + (1 if fmod(_t, 0.7) < 0.35 else 0)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		advance()
