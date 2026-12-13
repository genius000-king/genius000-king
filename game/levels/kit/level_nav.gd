class_name LevelNav
extends NavigationRegion3D
## خريطة المشي: تُخبز من أجسام التصادم الثابتة في المستوى، فتعرف اللعبة أين الأرض وأين الجدار.
## يستعملها: الأخ المنادى (يلف حول العوائق بدل ما يحك فيها)، سهم الاتجاه، ورسم الطريق في الخريطة.
## إذا تغيّر المكان (ركام انزاح، بوابة انفتحت) تُعاد الخبزة تلقائياً.

const CELL := 0.2
const CELL_H := 0.1
var root: Node3D
var _sig := 0
var _check_t := 0.0
var _baking := false
var baked := false


func setup(level_root: Node3D) -> void:
	root = level_root
	var nm := NavigationMesh.new()
	nm.cell_size = CELL
	nm.cell_height = CELL_H
	nm.agent_radius = 0.4
	nm.agent_height = 1.4
	nm.agent_max_climb = 0.3
	nm.agent_max_slope = 40.0
	nm.region_min_size = 4.0
	nm.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS
	nm.geometry_source_geometry_mode = NavigationMesh.SOURCE_GEOMETRY_ROOT_NODE_CHILDREN
	navigation_mesh = nm
	var map := get_world_3d().navigation_map
	NavigationServer3D.map_set_cell_size(map, CELL)
	NavigationServer3D.map_set_cell_height(map, CELL_H)
	_sig = _signature()
	rebake(false)


## بصمة رخيصة للأجسام الثابتة: عددها ومواضعها. تتغير = أعد الخبز.
func _signature() -> int:
	var h := 0
	for b in _statics(root):
		var p: Vector3 = b.global_position
		h = hash([h, int(p.x * 10), int(p.y * 10), int(p.z * 10)])
	return h


func _statics(n: Node, out: Array = []) -> Array:
	for c in n.get_children():
		if c is StaticBody3D:
			out.append(c)
		_statics(c, out)
	return out


func rebake(async := true) -> void:
	if _baking or root == null:
		return
	var src := NavigationMeshSourceGeometryData3D.new()
	NavigationServer3D.parse_source_geometry_data(navigation_mesh, src, root)
	if async:
		_baking = true
		NavigationServer3D.bake_from_source_geometry_data_async(navigation_mesh, src, func():
			_baking = false
			navigation_mesh = navigation_mesh  # يدفع الشبكة الجديدة للخادم
			baked = true)
	else:
		NavigationServer3D.bake_from_source_geometry_data(navigation_mesh, src)
		navigation_mesh = navigation_mesh
		baked = true


func _physics_process(delta: float) -> void:
	_check_t -= delta
	if _check_t > 0.0 or root == null:
		return
	_check_t = 2.0
	var s := _signature()
	if s != _sig:
		_sig = s
		rebake(true)


## أقصر طريق مشي بين نقطتين (فارغ إذا ما فيه شبكة بعد)
func path(from: Vector3, to: Vector3) -> PackedVector3Array:
	if not baked:
		return PackedVector3Array()
	var map := get_world_3d().navigation_map
	if NavigationServer3D.map_get_iteration_id(map) == 0:
		return PackedVector3Array()
	return NavigationServer3D.map_get_path(map, from, to, true)


## أقرب نقطة مشي لنقطة ما
func snap(p: Vector3) -> Vector3:
	var map := get_world_3d().navigation_map
	return NavigationServer3D.map_get_closest_point(map, p)


## حدود الأرض الممشية (للخريطة)
func bounds() -> AABB:
	var v := navigation_mesh.get_vertices()
	if v.is_empty():
		return AABB()
	var a := AABB(v[0], Vector3.ZERO)
	for p in v:
		a = a.expand(p)
	return a
