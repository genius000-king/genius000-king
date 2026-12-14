class_name TouchPad
extends Control
## أزرار اللمس: ظاهرة دائماً، كل زر عليه أيقونة واسمه تحته، وتقبل عدة أصابع معاً
## (إبهام على العصا وإبهام على الفعل في نفس اللحظة).
## يسار: عصا ثابتة المكان تنتقل تحت الإبهام إذا لمستَ قربها. يمين: الفعل (كبير)، اقفز، جري (مطوّل)، بدّل.

signal action
signal jump
signal swap
signal pause
signal grab
signal map

var stick := Vector2.ZERO
var run_held := false
var verb := ""
var grab_mode := ""          # "" لا شيء قريب، "grab" خذ، "throw" ارمِ
var other_face: Texture2D
var _stick_id := -1
var _stick_c := Vector2.ZERO
var _btn_ids := {}            # إصبع ← زر
var _pressed := {}            # زر ← true
var _t := 0.0
var is_blocked := Callable()  # وقت الحوار: لمسة أي مكان = التالي (العصا لا تبتلعها)

const R_STICK := 46.0


func _rs() -> float:
	return R_STICK * sc

const ART := 2.0  # كل بكسل رسم = 2 بكسل واجهة (بلا تنعيم)
const BTNS := {
	# الاسم: [الإزاحة من الزاوية اليمنى السفلى، نصف القطر]
	"action": [Vector2(-70, -98), 38.0],
	"jump": [Vector2(-160, -58), 30.0],
	"grab": [Vector2(-152, -150), 30.0],
	"swap": [Vector2(-62, -196), 28.0],
	"run": [Vector2(-236, -46), 26.0],
}
const ORDER := ["action", "jump", "grab", "swap", "run", "map", "pause"]
var _tex := {}
var sc := 1.0      # حجم الأزرار من الإعدادات
var alpha := 1.0   # وضوح الأزرار من الإعدادات


func apply_settings(scale_: float, alpha_: float) -> void:
	sc = scale_
	alpha = clampf(alpha_, 0.3, 1.0)
	queue_redraw()


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	for n in ["action", "jump", "grab", "throw", "swap", "run", "map", "pause"]:
		for v in ["", "_on"]:
			_tex[n + v] = load("res://assets/ui3/btn_%s%s.png" % [n, v])
	_tex["stick_base"] = load("res://assets/ui3/stick_base.png")
	_tex["stick_knob"] = load("res://assets/ui3/stick_knob.png")
	var st := get_node_or_null("/root/Settings")
	if st:
		apply_settings(st.pad_scale, st.pad_alpha)


func _rest() -> Vector2:
	return Vector2(92 * sc, size.y - 96 * sc)


func _btn_center(n: String) -> Vector2:
	if n == "pause":
		return Vector2(28, 28)
	if n == "map":
		return Vector2(size.x - 34, 34)
	var o: Vector2 = BTNS[n][0] * sc
	return Vector2(size.x + o.x, size.y + o.y)


func _btn_r(n: String) -> float:
	if n == "pause":
		return 22.0
	if n == "map":
		return 28.0
	return BTNS[n][1] * sc


func _hit(p: Vector2) -> String:
	for n in ORDER:
		if (n == "action" and verb == "") or (n == "grab" and grab_mode == ""):
			continue
		if p.distance_to(_btn_center(n)) < _btn_r(n) + 10.0:
			return n
	return ""


## هل اللمسة على أزرار اللوحة أو منطقة العصا؟ (المستوى لا يعاملها كسحب كاميرا)
func owns(p: Vector2) -> bool:
	return visible and (_hit(p) != "" or p.x < size.x * 0.42)


func _input(e: InputEvent) -> void:
	if not visible:
		return
	var p := Vector2.ZERO
	var idx := 0
	var down := false
	var up := false
	if e is InputEventScreenTouch:
		p = e.position
		idx = e.index
		down = e.pressed
		up = not e.pressed
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and not DisplayServer.is_touchscreen_available():
		p = e.position
		idx = 99
		down = e.pressed
		up = not e.pressed
	elif e is InputEventScreenDrag and e.index == _stick_id:
		_drag(e.position)
		return
	elif e is InputEventMouseMotion and _stick_id == 99:
		_drag(e.position)
		return
	else:
		return
	p = get_global_transform_with_canvas().affine_inverse() * p
	if down and is_blocked.is_valid() and is_blocked.call():
		_stick_id = -1
		stick = Vector2.ZERO
		if _hit(p) == "pause":
			_fire("pause")
			get_viewport().set_input_as_handled()
		return
	if down:
		var n := _hit(p)
		if n != "":
			_btn_ids[idx] = n
			_pressed[n] = true
			_fire(n)
			get_viewport().set_input_as_handled()
		elif p.x < size.x * 0.42 and _stick_id == -1:
			_stick_id = idx
			_stick_c = p if p.distance_to(_rest()) > _rs() * 0.6 else _rest()
			_drag_local(p)
			get_viewport().set_input_as_handled()
	elif up:
		if _btn_ids.has(idx):
			var n: String = _btn_ids[idx]
			_pressed.erase(n)
			_btn_ids.erase(idx)
			if n == "run":
				run_held = false
		if idx == _stick_id:
			_stick_id = -1
			stick = Vector2.ZERO
	queue_redraw()


func _drag(screen_p: Vector2) -> void:
	_drag_local(get_global_transform_with_canvas().affine_inverse() * screen_p)


func _drag_local(p: Vector2) -> void:
	var v := p - _stick_c
	if v.length() > _rs():  # العصا تلحق الإبهام إذا تجاوز حدها
		_stick_c = p - v.normalized() * _rs()
		v = p - _stick_c
	stick = (v / (_rs() * 0.85)).limit_length(1.0)
	queue_redraw()


func _fire(n: String) -> void:
	match n:
		"action":
			action.emit()
		"jump":
			jump.emit()
		"swap":
			swap.emit()
		"run":
			run_held = true
		"pause":
			pause.emit()
		"grab":
			grab.emit()
		"map":
			map.emit()


func _process(delta: float) -> void:
	_t += delta
	if visible:
		queue_redraw()


func _draw() -> void:
	if is_blocked.is_valid() and is_blocked.call():
		return
	# العصا: حلقة حجر بإطار ذهب، والمقبض قرص ذهب
	var c := _stick_c if _stick_id != -1 else _rest()
	var a := 0.9 if _stick_id != -1 else 0.7
	_art("stick_base", c, a)
	_art("stick_knob", c + stick * _rs() * 0.85, 1.0)
	_caption(c + Vector2(0, 58 * sc), "تحرّك")
	for n in ORDER:
		var bc := _btn_center(n)
		var r := _btn_r(n)
		var dim: bool = (n == "action" and verb == "") or (n == "grab" and grab_mode == "")
		var key: String = n
		if n == "grab" and grab_mode == "throw":
			key = "throw"
		var on: bool = _pressed.has(n)
		var lift := 0.0
		if n == "action" and not dim:  # الفعل المتاح ينبض قليلاً: هنا شيء تسويه
			lift = roundf(sin(_t * 5.0) * 1.0)
		_art(key + ("_on" if on else ""), bc + Vector2(0, lift), 0.4 if dim else 1.0)
		if n == "swap" and other_face:
			var fs := Vector2(26, 29) * sc
			draw_texture_rect(other_face, Rect2(bc - fs * 0.5 + Vector2(0, 1), fs), false, Color(1, 1, 1, alpha))
		var cap := ""
		match n:
			"action":
				cap = verb
			"jump":
				cap = "اقفز"
			"grab":
				cap = "ارمِ" if grab_mode == "throw" else ("امسك" if grab_mode == "grab" else "")
			"swap":
				cap = "بدّل"
			"run":
				cap = "جري"
			"map":
				cap = "الخريطة"
		if cap != "":
			_caption(bc + Vector2(0, r + 9), cap, 15 if n == "action" else 12)


func _art(key: String, center: Vector2, a: float) -> void:
	var t: Texture2D = _tex.get(key)
	if t == null:
		return
	var sz := (t.get_size() * ART * sc).round()
	draw_texture_rect(t, Rect2((center - sz * 0.5).round(), sz), false, Color(1, 1, 1, a * alpha))


func _caption(at: Vector2, text: String, px := 13) -> void:
	var f := Px.font("kufi")
	var w := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var p := at + Vector2(-w / 2, px * 0.35)
	draw_string_outline(f, p, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, 5, Color(0.04, 0.03, 0.06, 0.95 * alpha))
	draw_string(f, p, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color(0.98, 0.92, 0.75, alpha))
