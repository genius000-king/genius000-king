class_name Hud
extends Control
## واجهة اللعب كلها، وأقل ما يمكن:
## - عصا طباشير تظهر تحت الإبهام فقط.
## - بصمة يد بالمغرة تظهر فقط إذا فيه شيء تسويه، وتحتها الفعل نفسه («اسحب»، «امسك يده»…).
## - وجه من تتحكم فيه أعلى اليمين، ووجه أخيك تحت إبهامك بجانب البصمة: المسه = تبديل فوري
##   (التبديل السريع هو قلب اللعبة، فلا بد أن يكون تحت الإبهام لا في زاوية بعيدة).
## - ساعة رملية ومحصّلة على قصاصات أعلى الشاشة في التحديات المؤقتة.
## - ظلام مُنقّط حول الشاشة يزداد مع خوف صخر.
## - فقاعات كلام فوق الرؤوس لا توقف اللعب.

signal action
signal swap

var cam: Camera3D
var ring: TextureRect
var knob: TextureRect
var hand_btn: TextureButton
var verb: Label
var verb_scrap: NinePatchRect
var faces := {}
var brush: TextureRect
var vignette: ColorRect
var barks := Control.new()
var _bubbles := {}
var _verb_now := ""
var fear := 0.0
var _t := 0.0
var active_who := "ghanim"
var timer_scrap: NinePatchRect
var timer_lbl: Label
var count_scrap: NinePatchRect
var count_lbl: Label
var pad: TouchPad


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	vignette = ColorRect.new()
	var vm := ShaderMaterial.new()
	vm.shader = Shader.new()
	vm.shader.code = VIGNETTE
	vignette.material = vm
	vignette.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vignette.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(vignette)
	barks.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	barks.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(barks)
	ring = TextureRect.new()
	ring.texture = Px.tex("chalk_ring")
	ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ring.visible = false
	add_child(ring)
	knob = TextureRect.new()
	knob.texture = Px.tex("chalk_knob")
	knob.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ring.add_child(knob)
	# بصمة اليد: أسفل اليمين، تحت الإبهام
	hand_btn = TextureButton.new()
	hand_btn.texture_normal = Px.tex("hand")
	hand_btn.texture_pressed = Px.tex("hand_pressed")
	hand_btn.focus_mode = Control.FOCUS_NONE
	Hud.pin(hand_btn, Vector2(1, 1), Vector2(-92, -96), Vector2(40, 46))
	hand_btn.pivot_offset = Vector2(20, 23)
	hand_btn.scale = Vector2(1.5, 1.5)
	hand_btn.modulate.a = 0.0
	hand_btn.pressed.connect(func(): action.emit())
	add_child(hand_btn)
	verb_scrap = Px.nine("scrap", 8)
	verb_scrap.rotation_degrees = -3
	verb_scrap.modulate.a = 0.0
	add_child(verb_scrap)
	verb = Px.label("", 16, Px.INK_C, "lalezar")
	verb.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	verb.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	verb_scrap.add_child(verb)
	# وجها الأخوين: أعلى اليمين (اتجاه القراءة العربية يبدأ من هنا)
	for who in ["ghanim", "sakhr"]:
		var b := TextureButton.new()
		b.texture_normal = Px.tex("face_" + who)
		b.focus_mode = Control.FOCUS_NONE
		Hud.pin(b, Vector2(1, 0), Vector2(-50, 8), Vector2(40, 44))
		b.pivot_offset = Vector2(20, 22)
		b.pressed.connect(_on_face.bind(who))
		add_child(b)
		faces[who] = b
	brush = TextureRect.new()
	brush.texture = Px.tex("brush")
	brush.mouse_filter = Control.MOUSE_FILTER_IGNORE
	Hud.pin(brush, Vector2(1, 0), Vector2(-52, 54), Vector2(80, 8))
	brush.scale = Vector2(0.55, 1)
	add_child(brush)
	# ساعة التحدي ومحصّلته (مخفيتان حتى تطلبهما المرحلة)
	timer_scrap = Px.nine("scrap", 8)
	Hud.pin(timer_scrap, Vector2(0.5, 0), Vector2(-34, 6), Vector2(68, 30))
	timer_scrap.visible = false
	add_child(timer_scrap)
	timer_lbl = Px.label("", 20, Px.INK_C, "lalezar")
	timer_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	timer_lbl.size = Vector2(68, 30)
	timer_lbl.position.y = -1
	timer_scrap.add_child(timer_lbl)
	count_scrap = Px.nine("scrap", 8)
	Hud.pin(count_scrap, Vector2(0, 0), Vector2(10, 8), Vector2(70, 28))
	count_scrap.rotation_degrees = 2
	count_scrap.visible = false
	add_child(count_scrap)
	count_lbl = Px.label("", 16, Px.OCHRE, "lalezar")
	count_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	count_lbl.size = Vector2(70, 28)
	count_scrap.add_child(count_lbl)
	pad = TouchPad.new()
	pad.visible = DisplayServer.is_touchscreen_available() or OS.has_feature("mobile") or Engine.has_meta("show_touch")
	add_child(pad)
	if pad.visible:  # اللوحة تحل محل البصمة العائمة ووجه الأخ السفلي
		hand_btn.visible = false
		verb_scrap.visible = false
	set_active("ghanim")


static func digits(n: int) -> String:
	var out := ""
	for ch in str(n):
		out += "٠١٢٣٤٥٦٧٨٩"[int(ch)] if ch.is_valid_int() else ch
	return out


func set_timer(sec: float) -> void:
	timer_scrap.visible = sec >= 0.0
	if sec < 0.0:
		return
	var s := int(ceil(sec))
	timer_lbl.text = digits(s / 60) + ":" + digits(s % 60).lpad(2, "٠")
	var hurry := sec < 10.0
	timer_lbl.add_theme_color_override("font_color", Px.OCHRE if hurry else Px.INK_C)
	timer_scrap.rotation_degrees = randf_range(-2, 2) if hurry and fmod(_t, 1.0) < 0.15 else 0.0


func set_count(text: String) -> void:
	count_scrap.visible = text != ""
	count_lbl.text = text


## هل هذه النقطة فوق زر؟ (كي لا تُحسب لمسة الزر قفزة)
func hit_button(p: Vector2) -> bool:
	for c in [hand_btn, faces["ghanim"], faces["sakhr"]]:
		if c.visible and c.mouse_filter != Control.MOUSE_FILTER_IGNORE and c.get_global_rect().grow(10).has_point(p):
			return true
	return false


## يثبّت عنصراً على نقطة من الشاشة (0..1) بإزاحة بالبكسل: لا يتأثر بحجم الشاشة.
static func pin(c: Control, anchor: Vector2, off: Vector2, size: Vector2) -> void:
	c.anchor_left = anchor.x
	c.anchor_right = anchor.x
	c.anchor_top = anchor.y
	c.anchor_bottom = anchor.y
	c.offset_left = off.x
	c.offset_top = off.y
	c.offset_right = off.x + size.x
	c.offset_bottom = off.y + size.y


const VIGNETTE := """
shader_type canvas_item;
// الظلمة تزحف من الحواف للداخل كلما زاد الخوف، منقّطة بنمط Bayer بكسلاً بكسلاً (لا شفافية).
uniform float strength = 0.0;
void fragment() {
	vec2 q = (UV - 0.5) * vec2(2.0, 1.6);
	float d = length(q);
	float edge = mix(1.35, 0.35, strength);
	float v = smoothstep(edge, edge + 0.55, d);
	ivec2 p = ivec2(mod(FRAGCOORD.xy, 4.0));
	int b[16] = int[](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
	float th = (float(b[p.y * 4 + p.x]) + 0.5) / 16.0;
	COLOR = vec4(0.02, 0.01, 0.04, v > th ? 1.0 : 0.0);
}
"""


func set_active(who: String) -> void:
	active_who = who
	var other := "sakhr" if who == "ghanim" else "ghanim"
	var fa: TextureButton = faces[who]
	var fo: TextureButton = faces[other]
	Hud.pin(fa, Vector2(1, 0), Vector2(-50, 8), Vector2(40, 44))
	fa.rotation_degrees = -2
	fa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	Hud.pin(fo, Vector2(1, 1), Vector2(-166, -62), Vector2(40, 44))
	fo.rotation_degrees = 4
	fo.mouse_filter = Control.MOUSE_FILTER_STOP
	fa.visible = true
	if pad:
		pad.other_face = Px.tex("face_" + other)
		fo.visible = not pad.visible
	Hud.pin(brush, Vector2(1, 0), Vector2(-52, 54), Vector2(80, 8))
	# نبضة صغيرة: تؤكد أن التبديل حصل
	fa.scale = Vector2(1.25, 1.25)
	create_tween().tween_property(fa, "scale", Vector2.ONE, 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _on_face(who: String) -> void:
	if who != active_who:
		swap.emit()


func set_action(v: String) -> void:
	if pad:
		pad.verb = v
	if v == _verb_now:
		return
	_verb_now = v
	verb.text = v
	var tw := create_tween().set_parallel()
	tw.tween_property(hand_btn, "modulate:a", 1.0 if v != "" else 0.0, 0.15)
	tw.tween_property(verb_scrap, "modulate:a", 1.0 if v != "" else 0.0, 0.15)
	if v != "":  # القصاصة على مقاس الكلمة، يسار البصمة
		var w := Px.font("lalezar").get_string_size(v, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 22
		Hud.pin(verb_scrap, Vector2(1, 1), Vector2(-72 - w / 2, -132), Vector2(w, 28))
		verb.position = Vector2(0, 1)
		verb.size = Vector2(w, 26)
	hand_btn.mouse_filter = Control.MOUSE_FILTER_STOP if v != "" else Control.MOUSE_FILTER_IGNORE
	if v != "":  # «نبضة» عند الظهور تلفت العين
		hand_btn.scale = Vector2(1.8, 1.8)
		tw.tween_property(hand_btn, "scale", Vector2(1.5, 1.5), 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func show_stick(at: Vector2) -> void:
	ring.position = at - Vector2(30, 30)
	ring.visible = true
	knob.position = Vector2(19, 19)


func set_knob(v: Vector2) -> void:
	knob.position = Vector2(19, 19) + v * 20.0


func hide_stick() -> void:
	ring.visible = false


## فقاعة كلام فوق رأس شخص: تتبعه، وتُكتب بإيقاع، ثم تختفي.
func bark(target: Node3D, head: float, who: String, text: String) -> void:
	if _bubbles.has(who) and is_instance_valid(_bubbles[who]):
		_bubbles[who].queue_free()
	var b := Control.new()
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var bg := Px.nine("bubble", 9, false)
	b.add_child(bg)
	var tail := TextureRect.new()
	tail.texture = Px.tex("bubble_tail")
	b.add_child(tail)
	var l := Px.label(text, 15, Px.INK_C, "naskh")
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var w := minf(Px.font("lalezar").get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x + 6, 230)
	l.size = Vector2(w, 10)
	bg.add_child(l)
	b.set_meta("label", l)
	b.set_meta("target", target)
	b.set_meta("head", head)
	b.set_meta("life", 1.6 + text.length() * 0.06)
	var sc := Scribe.new()
	var pl := AudioStreamPlayer.new()
	pl.volume_db = -12
	b.add_child(pl)
	sc.start(text, {"ghanim": "غانم", "sakhr": "صخر"}.get(who, ""), pl)
	b.set_meta("scribe", sc)
	l.visible_characters = 0
	barks.add_child(b)
	_bubbles[who] = b
	await get_tree().process_frame
	if not is_instance_valid(b):
		return
	var lines := maxi(1, l.get_line_count())
	bg.size = Vector2(w + 18, lines * 24 + 12)
	l.position = Vector2(9, 3)
	l.size = Vector2(w, lines * 24)
	tail.position = Vector2(bg.size.x / 2 - 4, bg.size.y - 2)
	b.size = bg.size


func _process(delta: float) -> void:
	_t += delta
	(vignette.material as ShaderMaterial).set_shader_parameter("strength", clampf(fear / 5.0, 0.0, 0.85))
	var fs: TextureButton = faces["sakhr"]
	if fear > 1.0:  # وجه صخر يرتجف
		fs.pivot_offset = Vector2(20 + randf_range(-1, 1), 22 + randf_range(-1, 1))
	for b in barks.get_children():
		var life: float = b.get_meta("life") - delta
		b.set_meta("life", life)
		var sc: Scribe = b.get_meta("scribe")
		var l: Label = b.get_meta("label")
		var n := sc.step(delta)
		l.visible_characters = -1 if sc.done() else n
		var tg: Node3D = b.get_meta("target")
		if cam and is_instance_valid(tg):
			var p := cam.unproject_position(tg.global_position + Vector3(0, b.get_meta("head"), 0))
			b.position = (p - Vector2(b.size.x / 2, b.size.y + 6)).round()
		b.modulate.a = clampf(life * 3.0, 0.0, 1.0)
		if life <= 0:
			b.queue_free()
	# فقاعتان متداخلتان: الأحدث تُرفع فوق الأقدم كي لا يغطي كلام كلاماً
	var list := barks.get_children()
	for i in list.size():
		for j in i:
			var a: Control = list[j]
			var c: Control = list[i]
			if Rect2(a.position, a.size).grow(2).intersects(Rect2(c.position, c.size)):
				c.position.y = a.position.y - c.size.y - 4
