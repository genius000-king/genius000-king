class_name TouchPad
extends Control
## أزرار اللمس: ظاهرة دائماً، كل زر عليه أيقونة واسمه تحته، وتقبل عدة أصابع معاً
## (إبهام على العصا وإبهام على الفعل في نفس اللحظة).
## يسار: عصا ثابتة المكان تنتقل تحت الإبهام إذا لمستَ قربها. يمين: الفعل (كبير)، اقفز، جري (مطوّل)، بدّل.

signal action
signal jump
signal swap
signal pause

var stick := Vector2.ZERO
var run_held := false
var verb := ""
var other_face: Texture2D
var _stick_id := -1
var _stick_c := Vector2.ZERO
var _btn_ids := {}            # إصبع ← زر
var _pressed := {}            # زر ← true
var _t := 0.0
var is_blocked := Callable()  # وقت الحوار: لمسة أي مكان = التالي (العصا لا تبتلعها)

const R_STICK := 46.0
const BTNS := {
	# الاسم: [الإزاحة من الزاوية اليمنى السفلى، نصف القطر]
	"action": [Vector2(-80, -104), 38.0],
	"jump": [Vector2(-176, -72), 30.0],
	"run": [Vector2(-252, -62), 24.0],
	"swap": [Vector2(-162, -170), 26.0],
}


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _rest() -> Vector2:
	return Vector2(100, size.y - 104)


func _btn_center(n: String) -> Vector2:
	if n == "pause":
		return Vector2(30, 30)
	var o: Vector2 = BTNS[n][0]
	return Vector2(size.x + o.x, size.y + o.y)


func _btn_r(n: String) -> float:
	return 20.0 if n == "pause" else BTNS[n][1]


func _hit(p: Vector2) -> String:
	for n in ["action", "jump", "run", "swap", "pause"]:
		if n == "action" and verb == "":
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
			_stick_c = p if p.distance_to(_rest()) > R_STICK * 0.6 else _rest()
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
	if v.length() > R_STICK:  # العصا تلحق الإبهام إذا تجاوز حدها
		_stick_c = p - v.normalized() * R_STICK
		v = p - _stick_c
	stick = (v / (R_STICK * 0.85)).limit_length(1.0)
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


func _process(delta: float) -> void:
	_t += delta
	if visible:
		queue_redraw()


func _draw() -> void:
	if is_blocked.is_valid() and is_blocked.call():
		return
	# العصا
	var c := _stick_c if _stick_id != -1 else _rest()
	draw_circle(c, R_STICK, Color(0.05, 0.04, 0.07, 0.42))
	draw_arc(c, R_STICK, 0, TAU, 48, Color(0.93, 0.78, 0.42, 0.8), 2.5, true)
	for k in 4:  # أسهم صغيرة على الحافة: هذي عصا تحريك
		var a := k * PI / 2
		var d := Vector2.from_angle(a)
		var tip := c + d * (R_STICK - 6)
		draw_colored_polygon(PackedVector2Array([tip, tip - d * 7 + d.orthogonal() * 5, tip - d * 7 - d.orthogonal() * 5]), Color(0.93, 0.78, 0.42, 0.7))
	var kp := c + stick * R_STICK * 0.85
	draw_circle(kp, 20.0, Color(0.95, 0.86, 0.62, 0.85))
	draw_arc(kp, 20.0, 0, TAU, 32, Color(0.25, 0.16, 0.1, 0.9), 2.0, true)
	_caption(c + Vector2(0, R_STICK + 12), "تحرّك")
	# الأزرار
	for n in ["action", "jump", "run", "swap", "pause"]:
		var bc := _btn_center(n)
		var r := _btn_r(n)
		var on: bool = _pressed.has(n)
		var dim: bool = n == "action" and verb == ""
		var fill := Color(0.05, 0.04, 0.07, 0.3 if dim else 0.55)
		if on:
			fill = Color(0.55, 0.32, 0.12, 0.8)
		var pulse: float = 1.0 + (0.05 * sin(_t * 6.0) if n == "action" and not dim else 0.0)
		draw_circle(bc, r * pulse, fill)
		draw_arc(bc, r * pulse, 0, TAU, 48, Color(0.93, 0.78, 0.42, 0.35 if dim else 0.95), 3.0 if n == "action" else 2.5, true)
		var ink := Color(0.97, 0.9, 0.72, 0.4 if dim else 1.0)
		match n:
			"action":
				var h := Px.tex("hand")
				if h:
					var s := r * 1.1
					draw_texture_rect(h, Rect2(bc - Vector2(s, s * 1.15) * 0.5, Vector2(s, s * 1.15)), false, Color(1, 1, 1, 0.35 if dim else 1.0))
				_caption(bc + Vector2(0, r + 12), verb if verb != "" else "—", 15)
			"jump":
				for k in 2:
					var y := bc.y + 6 - k * 9
					draw_polyline(PackedVector2Array([Vector2(bc.x - 10, y + 6), Vector2(bc.x, y - 4), Vector2(bc.x + 10, y + 6)]), ink, 3.0, true)
				_caption(bc + Vector2(0, r + 11), "اقفز")
			"run":
				for k in 2:
					var x := bc.x - 7 + k * 8
					draw_polyline(PackedVector2Array([Vector2(x - 4, bc.y - 8), Vector2(x + 4, bc.y), Vector2(x - 4, bc.y + 8)]), ink, 3.0, true)
				_caption(bc + Vector2(0, r + 11), "جري")
			"swap":
				if other_face:
					draw_texture_rect(other_face, Rect2(bc - Vector2(18, 20), Vector2(36, 40)), false)
				_caption(bc + Vector2(0, r + 11), "بدّل")
			"pause":
				draw_rect(Rect2(bc + Vector2(-7, -8), Vector2(5, 16)), ink)
				draw_rect(Rect2(bc + Vector2(2, -8), Vector2(5, 16)), ink)


func _caption(at: Vector2, text: String, px := 13) -> void:
	var f := Px.font("kufi")
	var w := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var p := at + Vector2(-w / 2, px * 0.35)
	draw_string_outline(f, p, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, 5, Color(0.04, 0.03, 0.06, 0.95))
	draw_string(f, p, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color(0.98, 0.92, 0.75))
