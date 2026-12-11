extends Walker
## صخر: يمشي على أثر غانم نفسه (لا يقطع الزوايا)، ويبقى على مسافة قريبة منه.

@export var target_path: NodePath
const GAP := 62.0
var target: Walker
var trail: Array[Vector2] = []
var base_speed := 0.0


func _ready() -> void:
	super()
	target = get_node(target_path)
	base_speed = speed


func _physics_process(_delta: float) -> void:
	if trail.is_empty() or trail.back().distance_to(target.position) > 8.0:
		trail.append(target.position)
	var d := position.distance_to(target.position)
	var dir := Vector2.ZERO
	if d > GAP:
		while trail.size() > 1 and position.distance_to(trail[0]) < 8.0:
			trail.pop_front()
		dir = position.direction_to(trail[0] if trail.size() > 0 else target.position)
		speed = base_speed * (1.35 if d > GAP * 2.0 else 1.0)
	step(dir)
	if dir == Vector2.ZERO and target.velocity == Vector2.ZERO and d < GAP * 1.5:
		face_towards(target.position)
