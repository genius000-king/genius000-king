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
var _hint: Label
var _skip: Control
var skippable := true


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
	_hint = Px.label("المس للمتابعة", 11, Color(0.45, 0.3, 0.18), "kufi")
	_hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_paper.add_child(_hint)
	# زر «تخطي» بكسل فوق يمين، في الشريط الأسود
	_skip = Control.new()
	_skip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_skip.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_skip.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_skip.position = Vector2(-86, 3)
	_skip.size = Vector2(80, 26)
	_skip.draw.connect(func():
		var t: Texture2D = load("res://assets/ui3/btn_run.png")
		_skip.draw_texture_rect(t, Rect2(Vector2(54, 0), Vector2(26, 26)), false)
		var f := Px.font("kufi")
		_skip.draw_string_outline(f, Vector2(4, 18), "تخطي", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, 4, Color(0.04, 0.03, 0.06))
		_skip.draw_string(f, Vector2(4, 18), "تخطي", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(0.98, 0.9, 0.7)))
	add_child(_skip)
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
	if _hint:
		_hint.position = Vector2(30, _paper.size.y - 22)


func play(lines: Array) -> void:
	_lines = lines
	_i = 0
	active = true
	visible = true
	mouse_filter = Control.MOUSE_FILTER_STOP  # لمسة في أي مكان = التالي
	_paper.modulate.a = 0.0  # الظهور يحسب في _process (لا يعتمد على Tween: مضمون يظهر)
	_skip.visible = skippable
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
		_close()
	else:
		_show_line()


func _close() -> void:
	active = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	finished.emit()


## تخطي المشهد كله
func skip() -> void:
	if not active:
		return
	_scribe.finish()
	_close()


func _process(delta: float) -> void:
	# الأشرطة والورقة تقترب من هدفها كل إطار: تظهر وتختفي حتى لو تعطلت أي حركة
	var bar_target := BAR_H if active else 0.0
	_top.size.y = move_toward(_top.size.y, bar_target, delta * 120.0)
	_top.size.x = size.x
	_bot.offset_top = -_top.size.y
	_paper.modulate.a = move_toward(_paper.modulate.a, 1.0 if active else 0.0, delta * 5.0)
	_skip.modulate.a = _paper.modulate.a
	if not active:
		if visible and _top.size.y <= 0.01 and _paper.modulate.a <= 0.01:
			visible = false
		return
	_t += delta
	var n := _scribe.step(delta)
	_text.visible_characters = -1 if _scribe.done() else n
	_next.visible = _scribe.done()
	_hint.visible = _scribe.done()
	_next.position.y = _paper.size.y - 20 + (1 if fmod(_t, 0.7) < 0.35 else 0)


## أي لمسة في أي مكان = التالي (مسار واحد: اللمس. الفأرة على الكمبيوتر تتحول للمس تلقائياً)
func _input(e: InputEvent) -> void:
	if not active:
		return
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT and e.pressed and not ProjectSettings.get_setting("input_devices/pointing/emulate_touch_from_mouse", false):
			_tap(e.position)
		return
	if e is InputEventScreenTouch and e.pressed:
		_tap(e.position)


func _tap(screen_p: Vector2) -> void:
	var p := get_global_transform_with_canvas().affine_inverse() * screen_p
	if p.x < 64 and p.y < 64:
		return  # زر الإيقاف
	get_viewport().set_input_as_handled()
	if _skip.visible and Rect2(_skip.position - Vector2(8, 4), _skip.size + Vector2(16, 12)).has_point(p):
		skip()
	else:
		advance()
