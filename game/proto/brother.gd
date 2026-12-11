class_name Brother
extends CharacterBody3D
## أخ في النموذج الرمادي: كبسولة بطول مختلف. يتحكم فيه اللاعب، أو يتبع أخاه، أو ينتظر مكانه.

const GRAV := 18.0
var who := "ghanim"
var height := 1.8
var walk := 3.6
var run := 6.2
var active := false
var follow_target: Brother = null
var input_dir := Vector2.ZERO
var running := false
var chase_boost := false
var pivot := Node3D.new()


func setup(name_: String, h: float, color: Color) -> void:
	who = name_
	height = h
	var col := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.32
	cap.height = h
	col.shape = cap
	col.position.y = h / 2.0
	add_child(col)
	add_child(pivot)
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	var body := MeshInstance3D.new()
	var cm := CapsuleMesh.new()
	cm.radius = 0.32
	cm.height = h
	body.mesh = cm
	body.position.y = h / 2.0
	body.material_override = m
	pivot.add_child(body)
	var nose := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.18, 0.14, 0.3)
	nose.mesh = bm
	nose.position = Vector3(0, h * 0.82, -0.34)
	var nm := StandardMaterial3D.new()
	nm.albedo_color = color.darkened(0.5)
	nose.material_override = nm
	pivot.add_child(nose)


func _physics_process(delta: float) -> void:
	var dir := Vector3.ZERO
	var spd := walk
	if active:
		dir = Vector3(input_dir.x, 0, input_dir.y)
		spd = run if running else walk
	elif follow_target:
		var to := follow_target.global_position - global_position
		to.y = 0
		if to.length() > 1.5:
			dir = to.normalized()
			spd = run if (to.length() > 3.5 or follow_target.velocity.length() > walk + 0.5) else walk
	if chase_boost and not active:
		spd = 7.0
	if dir.length() > 1.0:
		dir = dir.normalized()
	velocity.x = dir.x * spd
	velocity.z = dir.z * spd
	if is_on_floor() and velocity.y < 0:
		velocity.y = 0
	velocity.y -= GRAV * delta
	move_and_slide()
	if dir.length() > 0.1:
		pivot.rotation.y = lerp_angle(pivot.rotation.y, atan2(-dir.x, -dir.z), 0.25)
