class_name PixButton
extends Control
## زر قائمة بكسل: لوح بازلت بإطار ذهب، يصير لازوردياً عند التحديد، وينضغط عند اللمس.
## يعمل بالفأرة واللمس (تحويل تلقائي) والكيبورد والذراع (focus).

signal pressed

var text := ""
var small := false
var disabled := false
var icon: Texture2D
var min_w := -1.0   # عرض أدنى مخصص (اللوح يتمدد من الوسط)
var _hot := false
var _down := false
var _tex := {}


func _init(t := "", sm := false) -> void:
	text = t
	small = sm


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	focus_mode = Control.FOCUS_ALL
	mouse_filter = Control.MOUSE_FILTER_STOP
	var pre := "plate_s_" if small else "plate_"
	for st in ["idle", "hot", "down"]:
		_tex[st] = load("res://assets/ui3/%s%s.png" % [pre, st])
	var base: Vector2 = _tex["idle"].get_size() * 2.0
	custom_minimum_size = Vector2(maxf(custom_minimum_size.x, base.x if min_w < 0 else min_w), base.y)
	size = Vector2(maxf(size.x, custom_minimum_size.x), custom_minimum_size.y)
	mouse_entered.connect(func(): _hot = true; queue_redraw())
	mouse_exited.connect(func(): _hot = false; _down = false; queue_redraw())
	focus_entered.connect(func(): queue_redraw(); _tick())
	focus_exited.connect(queue_redraw)


func _tick() -> void:
	var p := AudioStreamPlayer.new()
	p.stream = Px.sfx("step")
	p.pitch_scale = 1.7
	p.volume_db = -14
	add_child(p)
	p.play()
	p.finished.connect(p.queue_free)


func _gui_input(e: InputEvent) -> void:
	if disabled:
		return
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed:
			_down = true
			queue_redraw()
		elif _down:
			_down = false
			queue_redraw()
			_fire()
		accept_event()
	elif e.is_action_pressed("ui_accept"):
		_fire()
		accept_event()


func _fire() -> void:
	var p := AudioStreamPlayer.new()
	p.stream = Px.sfx("plate")
	p.pitch_scale = 1.5
	p.volume_db = -8
	add_child(p)
	p.play()
	p.finished.connect(p.queue_free)
	pressed.emit()


func _draw() -> void:
	var st := "down" if _down else ("hot" if (_hot or has_focus()) and not disabled else "idle")
	var t: Texture2D = _tex[st]
	var off := Vector2(0, 2) if _down else Vector2.ZERO
	_plate(t, off, Color(1, 1, 1, 0.45 if disabled else 1.0))
	var f := Px.font("kufi")
	var px := 13 if small else 16
	var tw := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var room := size.x - 28.0 - (icon.get_size().x * 2.0 + 6.0 if icon else 0.0)
	while tw > room and px > 9:
		px -= 1
		tw = f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var iw := 0.0
	if icon:
		iw = icon.get_size().x * 2.0 + 6.0
	var x0 := (size.x - tw - iw) / 2.0
	var y := size.y / 2.0 + px * 0.36 + off.y
	var col := Color(0.98, 0.92, 0.74) if st != "idle" else Color(0.86, 0.8, 0.66)
	if disabled:
		col.a = 0.5
	draw_string_outline(f, Vector2(x0, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, 4, Color(0.04, 0.03, 0.06, 0.9))
	draw_string(f, Vector2(x0, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, col)
	if icon:
		var isz := icon.get_size() * 2.0
		draw_texture_rect(icon, Rect2(Vector2(x0 + tw + 6, (size.y - isz.y) / 2 + off.y), isz), false, Color(1, 1, 1, 0.5 if disabled else 1.0))


## اللوح بثلاث قطع: طرفان ثابتان ووسط يتمدد، فالزر يأخذ أي عرض بدون تشويه
func _plate(t: Texture2D, off: Vector2, mod: Color) -> void:
	var ts := t.get_size()
	var cap := 12.0
	var h := ts.y * 2.0
	var w := size.x
	draw_texture_rect_region(t, Rect2(off, Vector2(cap * 2, h)), Rect2(0, 0, cap, ts.y), mod)
	# الوسط يتكرر (ما يتمطط) حتى تبقى البكسلات مربعة
	var seg := (ts.x - cap * 2) * 2.0
	var x := cap * 2
	while x < w - cap * 2 - 0.5:
		var sw := minf(seg, w - cap * 2 - x)
		draw_texture_rect_region(t, Rect2(off + Vector2(x, 0), Vector2(sw, h)), Rect2(cap, 0, sw / 2.0, ts.y), mod)
		x += sw
	draw_texture_rect_region(t, Rect2(off + Vector2(w - cap * 2, 0), Vector2(cap * 2, h)), Rect2(ts.x - cap, 0, cap, ts.y), mod)
