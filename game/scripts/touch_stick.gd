extends Control
## عصا لمس بسيطة: المس النصف الأيسر من الشاشة واسحب.

@export var player_path: NodePath
var _origin := Vector2.ZERO
var _active := -1
var _vec := Vector2.ZERO
const RADIUS := 60.0

func _input(event: InputEvent) -> void:
	var player := get_node(player_path)
	if event is InputEventScreenTouch:
		var pos: Vector2 = event.position
		if event.pressed and _active == -1 and pos.x < 480:
			_active = event.index
			_origin = pos
		elif not event.pressed and event.index == _active:
			_active = -1
			_vec = Vector2.ZERO
	elif event is InputEventScreenDrag and event.index == _active:
		var pos: Vector2 = event.position
		_vec = ((pos - _origin) / RADIUS).limit_length(1.0)
	player.joystick = _vec
	queue_redraw()

func _draw() -> void:
	if _active != -1:
		draw_circle(_origin, RADIUS, Color(1, 1, 1, 0.12))
		draw_circle(_origin + _vec * RADIUS, 18, Color(1, 0.85, 0.4, 0.5))
