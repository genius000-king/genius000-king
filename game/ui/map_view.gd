class_name MapView
extends Control
## خريطة على بردية: صورة من فوق للمكان (حبر بني)، تنكشف فقط الأماكن اللي مشيتوا فيها،
## وعليها: وجه الأخوين، علامة الهدف، وطريق منقّط من مكانك للهدف (يلف حول الجدران).

signal closed

var tex: Texture2D        # لقطة من فوق
var mask: Texture2D       # المستكشف (أبيض)
var rect := Rect2()       # حدود العالم على المحورين x,z
var marks := []           # [{pos, face, ring}]
var goal = null           # Vector3
var route := PackedVector3Array()
var title := ""
var _t := 0.0
var _img_rect := Rect2()
var _mat: ShaderMaterial

const SHADER := """
shader_type canvas_item;
uniform sampler2D mask_tex : filter_linear;
uniform vec4 paper : source_color = vec4(0.86, 0.74, 0.52, 1.0);
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float l = dot(c.rgb, vec3(0.3, 0.59, 0.11));
	vec3 sep = mix(vec3(0.22, 0.13, 0.07), vec3(0.97, 0.88, 0.66), clamp(l * 1.5, 0.0, 1.0));
	vec3 ink = mix(sep, c.rgb, 0.35);
	float m = texture(mask_tex, UV).r;
	m = smoothstep(0.15, 0.6, m);
	// حافة المستكشف مهزوزة مثل حبر على ورق
	COLOR = vec4(mix(paper.rgb * 0.92, ink, m), 1.0);
}
"""


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	process_mode = Node.PROCESS_MODE_ALWAYS
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_mat = ShaderMaterial.new()
	_mat.shader = Shader.new()
	_mat.shader.code = SHADER
	_mat.set_shader_parameter("mask_tex", mask)
	var img := TextureRect.new()
	img.texture = tex
	img.material = _mat
	img.stretch_mode = TextureRect.STRETCH_SCALE
	img.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	img.mouse_filter = Control.MOUSE_FILTER_IGNORE
	img.name = "img"
	add_child(img)
	var over := Control.new()  # فوق الصورة: الطريق والهدف والوجوه
	over.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	over.mouse_filter = Control.MOUSE_FILTER_IGNORE
	over.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	over.name = "over"
	over.draw.connect(func(): _draw_over(over))
	add_child(over)
	_layout()
	resized.connect(_layout)


func _layout() -> void:
	var img: TextureRect = get_node_or_null("img")
	if img == null or rect.size.x <= 0:
		return
	var box := Rect2(Vector2(40, 58), size - Vector2(80, 124))
	var k := minf(box.size.x / rect.size.x, box.size.y / rect.size.y)
	var s := rect.size * k
	_img_rect = Rect2(box.position + (box.size - s) * 0.5, s).abs()
	_img_rect.position = _img_rect.position.round()
	img.position = _img_rect.position
	img.size = _img_rect.size


func _w2m(p: Vector3) -> Vector2:
	var u := (p.x - rect.position.x) / rect.size.x
	var v := (p.z - rect.position.y) / rect.size.y
	return _img_rect.position + Vector2(u, v) * _img_rect.size


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()
	$over.queue_redraw()


func _gui_input(e: InputEvent) -> void:
	if (e is InputEventScreenTouch and e.pressed) or (e is InputEventMouseButton and e.pressed):
		accept_event()
		closed.emit()


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_M, KEY_ESCAPE, KEY_E, KEY_SPACE, KEY_ENTER]:
		get_viewport().set_input_as_handled()
		closed.emit()
	elif e is InputEventJoypadButton and e.pressed and e.button_index in [JOY_BUTTON_BACK, JOY_BUTTON_B, JOY_BUTTON_A, JOY_BUTTON_START]:
		get_viewport().set_input_as_handled()
		closed.emit()


func _draw() -> void:
	# خلفية: ظلمة ثم بردية كبيرة
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.015, 0.03, 0.82))
	var pap := Px.tex("papyrus")
	var pr := _img_rect.grow(22)
	pr.position.y -= 26
	pr.size.y += 26 + 6
	if pap:
		draw_texture_rect(pap, pr, false)
	# العنوان
	var f := Px.font("ruqaa")
	var tw := f.get_string_size("الخريطة", HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x
	draw_string(f, Vector2(pr.get_center().x - tw / 2, pr.position.y + 26), "الخريطة", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color(0.3, 0.16, 0.08))


func _draw_over(c: Control) -> void:
	# الطريق: نقاط حبر حمراء تمشي نحو الهدف
	if route.size() > 1:
		var acc := 0.0
		var phase := fmod(_t * 14.0, 9.0)
		for k in range(route.size() - 1):
			var a := _w2m(route[k])
			var b := _w2m(route[k + 1])
			var L := a.distance_to(b)
			var d := 9.0 - fmod(acc + 9.0 - phase, 9.0)
			while d < L:
				var p := a.lerp(b, d / L)
				c.draw_rect(Rect2(p.round() - Vector2(1.5, 1.5), Vector2(3, 3)), Color(0.62, 0.12, 0.08))
				d += 9.0
			acc += L
	# الهدف
	if goal != null:
		var g := _w2m(goal)
		var pulse := 1.0 + 0.15 * sin(_t * 5.0)
		c.draw_arc(g, 9.0 * pulse, 0, TAU, 20, Color(0.62, 0.12, 0.08), 2.0)
		var ank := Px.tex("ankh")
		if ank:
			c.draw_texture_rect(ank, Rect2(g - Vector2(9, 13), Vector2(18, 26)), false)
	# الأخوان
	for m in marks:
		var p := _w2m(m.pos)
		if m.ring:
			c.draw_circle(p, 13.0, Color(0.95, 0.78, 0.3))
		c.draw_circle(p, 11.0, Color(0.18, 0.11, 0.07))
		if m.face:
			c.draw_texture_rect(m.face, Rect2(p - Vector2(10, 11), Vector2(20, 22)), false)
	# الهدف المكتوب + تلميح الإغلاق
	var nf := Px.font("naskh")
	if title != "":
		var w := nf.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x
		var tp := Vector2(size.x / 2 - w / 2, size.y - 18)
		c.draw_string_outline(nf, tp, title, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, 5, Color(0.04, 0.03, 0.06))
		c.draw_string(nf, tp, title, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color(0.98, 0.9, 0.7))
	var hint := "المس أي مكان للرجوع"
	var hw := Px.font("kufi").get_string_size(hint, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x
	c.draw_string(Px.font("kufi"), Vector2(size.x - hw - 14, 22), hint, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color(0.9, 0.82, 0.62, 0.8))
