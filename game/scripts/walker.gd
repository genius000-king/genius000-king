class_name Walker
extends CharacterBody2D
## أساس أي شخصية تمشي: يبني الرسوم من ورقة 4×4 (أسفل، أعلى، جانب، وقوف)،
## ويمنع الخروج من أرضية المشي، ويختار الحركة المناسبة لاتجاه السير.

@export var sheet: Texture2D
@export var speed := 120.0

var walk_polygon := PackedVector2Array()
var facing := "down"
@onready var anim: AnimatedSprite2D = $Anim


func _ready() -> void:
	var fw := sheet.get_width() / 4
	var fh := sheet.get_height() / 4
	anim.offset = Vector2(0, -fh / 2.0)
	var frames := SpriteFrames.new()
	frames.remove_animation("default")
	var rows := {"down": 0, "up": 1, "side": 2}
	for n in rows:
		_add(frames, "walk_" + n, rows[n], [0, 1, 2, 3], 7.0, fw, fh)
	_add(frames, "idle_down", 3, [0, 1, 2, 3], 3.0, fw, fh)
	_add(frames, "idle_up", 1, [0], 1.0, fw, fh)
	_add(frames, "idle_side", 2, [0], 1.0, fw, fh)
	anim.sprite_frames = frames
	anim.play("idle_down")


func _add(frames: SpriteFrames, a: String, row: int, cols: Array, fps: float, fw: int, fh: int) -> void:
	frames.add_animation(a)
	frames.set_animation_speed(a, fps)
	for c in cols:
		var t := AtlasTexture.new()
		t.atlas = sheet
		t.region = Rect2(c * fw, row * fh, fw, fh)
		frames.add_frame(a, t)


## يحرّك الشخصية باتجاه dir (طوله حتى 1) مع الانزلاق على حدود الأرضية.
func step(dir: Vector2) -> void:
	var from := position
	velocity = dir.limit_length(1.0) * speed
	move_and_slide()
	if walk_polygon.size() > 2 and not Geometry2D.is_point_in_polygon(position, walk_polygon):
		for c in [Vector2(position.x, from.y), Vector2(from.x, position.y), from]:
			if Geometry2D.is_point_in_polygon(c, walk_polygon):
				position = c
				break
	animate(position - from)


func animate(moved: Vector2) -> void:
	if moved.length() > 0.3:
		if absf(moved.x) > absf(moved.y) * 1.2:
			facing = "side"
			anim.flip_h = moved.x < 0
		else:
			facing = "down" if moved.y > 0 else "up"
		anim.play("walk_" + facing)
	else:
		anim.play("idle_" + facing)


func face_towards(p: Vector2) -> void:
	var d := p - position
	if absf(d.x) > absf(d.y):
		facing = "side"
		anim.flip_h = d.x < 0
	else:
		facing = "down" if d.y > 0 else "up"
	anim.play("idle_" + facing)
