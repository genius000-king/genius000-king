extends Walker
## غانم: يتحكم فيه اللاعب (لوحة مفاتيح، يد تحكم، أو عصا لمس) ويحمل المشعل.

var joystick := Vector2.ZERO  # تضبطه عصا اللمس
var locked := false  # أثناء الحوار والمشاهد

@onready var torch: PointLight2D = $Torch
@onready var flame: CPUParticles2D = $Flame


func _physics_process(_delta: float) -> void:
	var dir := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	if joystick.length() > 0.2:
		dir = joystick
	if locked:
		dir = Vector2.ZERO
	step(dir)
	_place_torch()


func _place_torch() -> void:
	var p := Vector2(30, -70)
	match facing:
		"up":
			p = Vector2(-28, -74)
		"side":
			p = Vector2(-34 if anim.flip_h else 34, -76)
	flame.position = p
	flame.show_behind_parent = facing == "up"
	torch.position = p
