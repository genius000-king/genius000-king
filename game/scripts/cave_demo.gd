extends Node2D
## مشهد المغارة التجريبي: أرضية المشي، نقاط التفاعل، الحوار، وارتعاش الضوء.

## حدود الأرضية التي تقف عليها الأقدام (بإحداثيات الخلفية 960×540)
const FLOOR := [
	Vector2(60, 470), Vector2(140, 447), Vector2(215, 402), Vector2(272, 392), Vector2(290, 340),
	Vector2(292, 300), Vector2(380, 298), Vector2(430, 282), Vector2(520, 268), Vector2(585, 236),
	Vector2(660, 200), Vector2(720, 178), Vector2(790, 172), Vector2(832, 200), Vector2(826, 238),
	Vector2(770, 250), Vector2(700, 244), Vector2(632, 262), Vector2(604, 300), Vector2(598, 398),
	Vector2(578, 448), Vector2(540, 482), Vector2(505, 532), Vector2(40, 532),
]

## نقاط التفاعل: مكان، نصف قطر، وحوار
var hotspots := [
	{"pos": Vector2(330, 308), "r": 60.0, "done": false, "lines": [
		["غانم", "«من فتح فقد ورث»… شوف يا صخر، حتى الفراعنة كانوا يحبون الورث."],
		["صخر", "والسطر اللي تحته؟"],
		["غانم", "مغطّى بالتراب. أكيد مو مهم."],
	]},
	{"pos": Vector2(790, 196), "r": 64.0, "done": false, "end": true, "lines": [
		["صخر", "غانم… تسمع؟ كأن أحد يمشي فوقنا."],
		["غانم", "هذي الريح في الشقوق. امسك المشعل زين."],
		["صخر", "النار… شوفها. ليش منحنية صوب الصندوق؟"],
		["غانم", "لأن الصندوق يبينا نفتحه."],
	]},
]

var noise := FastNoiseLite.new()
var busy := false
@onready var ghanim: Walker = $World/Ghanim
@onready var sakhr: Walker = $World/Sakhr
@onready var dialogue: DialogueBox = $Dialogue
@onready var act_btn: Button = $UI/Act
@onready var fade: ColorRect = $UI/Fade


func _ready() -> void:
	var tex := GradientTexture2D.new()
	tex.width = 256
	tex.height = 256
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(1.0, 0.5)
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	tex.gradient = g
	$World/Ghanim/Torch.texture = tex
	$ChestGlow.texture = tex
	$Smoke.texture = tex
	var poly := PackedVector2Array(FLOOR)
	ghanim.walk_polygon = poly
	sakhr.walk_polygon = poly
	act_btn.pressed.connect(_interact)
	act_btn.hide()
	await get_tree().create_timer(0.6).timeout
	await _talk([
		["صخر", "الخريطة صدقت… ما توقعت إن مِسعَر يبيع شي صحيح."],
		["غانم", "مِسعَر يكذب في كل شي إلا في الفلوس. يلا، الصندوق قدّامنا."],
	])


func _process(_delta: float) -> void:
	var t := Time.get_ticks_msec() / 1000.0
	$World/Ghanim/Torch.energy = 1.15 + noise.get_noise_1d(t * 90.0) * 0.25
	$ChestGlow.energy = 0.9 + sin(t * 1.7) * 0.15
	act_btn.visible = not busy and _near() != null


func _near():
	for h in hotspots:
		if not h.done and ghanim.position.distance_to(h.pos) < h.r:
			return h
	return null


func _unhandled_input(e: InputEvent) -> void:
	if busy:
		return
	if e.is_action_pressed("ui_accept") or (e is InputEventKey and e.pressed and e.keycode == KEY_E):
		_interact()


func _interact() -> void:
	var h = _near()
	if h == null or busy:
		return
	h.done = true
	ghanim.face_towards(h.pos)
	await _talk(h.lines)
	if h.get("end", false):
		await _ending_card()


func _talk(lines: Array) -> void:
	busy = true
	ghanim.locked = true
	await dialogue.play(lines)
	ghanim.locked = false
	busy = false


func _ending_card() -> void:
	busy = true
	ghanim.locked = true
	var tw := create_tween()
	tw.tween_property(fade, "color:a", 1.0, 1.6)
	await tw.finished
	$UI/Fade/Card.show()
