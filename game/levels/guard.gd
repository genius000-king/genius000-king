class_name Guard
extends Node3D
## حارس بدورية ومخروط نظر مرسوم على الأرض (يصفرّ ثم يحمرّ حين يلمحك).
## يرى بخط نظر حقيقي (الجدران تحجب). يمكن إلهاؤه بصوت: يمشي للمكان ويتفرج ثم يرجع لدوريته.
## الأمام = محور x المحلي (نفس اتجاه النعاج: rotation.y = atan2(-dz, dx)).

var path: Array[Vector3] = []
var speed := 1.5
var wait_at := 1.6
var fov := deg_to_rad(64.0)
var sight := 6.0
var alert := 0.0
var _i := 0
var _wait := 0.0
var _distract = null
var _distract_t := 0.0
var _look_turn := 0.0
var cone: MeshInstance3D
var _cone_mat: StandardMaterial3D
var heading := 0.0


func setup(body: Node3D, pts: Array, sight_ := 6.0, fov_deg := 64.0) -> void:
	for p in pts:
		path.append(p)
	position = path[0]
	sight = sight_
	fov = deg_to_rad(fov_deg)
	if body.get_parent():
		body.get_parent().remove_child(body)
	body.position = Vector3.ZERO
	body.rotation = Vector3(0, PI / 2, 0)
	add_child(body)
	cone = MeshInstance3D.new()
	var am := ArrayMesh.new()
	var v := PackedVector3Array()
	var n := 10
	for i in n:
		var a0 := -fov / 2 + fov * i / n
		var a1 := -fov / 2 + fov * (i + 1) / n
		v.append(Vector3.ZERO)
		v.append(Vector3(cos(a1), 0, -sin(a1)) * sight)
		v.append(Vector3(cos(a0), 0, -sin(a0)) * sight)
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	cone.mesh = am
	_cone_mat = StandardMaterial3D.new()
	_cone_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_cone_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_cone_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	_cone_mat.albedo_color = Color(1, 0.85, 0.4, 0.28)
	cone.material_override = _cone_mat
	cone.position.y = 0.06
	cone.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(cone)


func distract(p: Vector3, sec := 5.0) -> void:
	_distract = p
	_distract_t = sec


func is_distracted() -> bool:
	return _distract != null


func _face(dir: Vector3, delta: float, rate := 5.0) -> void:
	if Vector2(dir.x, dir.z).length() < 0.01:
		return
	var want := atan2(-dir.z, dir.x)
	heading = lerp_angle(heading, want, minf(1.0, delta * rate))
	rotation.y = heading


## يرجع الأخ الذي انكشف (alert بلغ 1)، أو null
func tick(delta: float, targets: Array) -> Node3D:
	var goal: Vector3
	if _distract != null:
		goal = _distract
		var to: Vector3 = goal - position
		to.y = 0
		if to.length() > 1.2:
			position += to.normalized() * speed * 1.3 * delta
			_face(to, delta)
		else:
			_distract_t -= delta
			_look_turn += delta
			heading += sin(_look_turn * 1.6) * delta * 1.2
			rotation.y = heading
			if _distract_t <= 0.0:
				_distract = null
	elif path.size() > 1:
		goal = path[_i]
		var to := goal - position
		to.y = 0
		if to.length() > 0.15:
			position += to.normalized() * minf(speed * delta, to.length())
			_face(to, delta)
		else:
			_wait += delta
			if _wait >= wait_at:
				_wait = 0.0
				_i = (_i + 1) % path.size()
	# النظر
	var seen: Node3D = null
	var fwd := Vector3(cos(heading), 0, -sin(heading))
	for b in targets:
		if not b.visible:
			continue
		var to: Vector3 = b.global_position - global_position
		to.y = 0
		var d := to.length()
		if d > sight or d < 0.01:
			continue
		if fwd.angle_to(to / d) > fov / 2:
			continue
		var space := get_world_3d().direct_space_state
		var q := PhysicsRayQueryParameters3D.create(global_position + Vector3(0, 1.5, 0), b.global_position + Vector3(0, 1.0, 0))
		var hit := space.intersect_ray(q)
		if hit.is_empty() or hit.collider == b:
			seen = b
			break
	if seen:
		var d2: float = Vector2(seen.global_position.x - global_position.x, seen.global_position.z - global_position.z).length()
		alert = minf(1.0, alert + delta * (1.0 + 2.0 * (1.0 - d2 / sight)) * 1.3)
	else:
		alert = maxf(0.0, alert - delta * 0.6)
	_cone_mat.albedo_color = Color(1, 0.85, 0.4, 0.28).lerp(Color(1, 0.25, 0.2, 0.5), alert)
	return seen if alert >= 1.0 else null


func reset_alert() -> void:
	alert = 0.0
	_distract = null
	_i = 0
	_wait = 0.0
	if path.size() > 0:
		position = path[0]
