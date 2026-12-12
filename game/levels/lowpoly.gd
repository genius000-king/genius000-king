class_name LowPoly
extends RefCounted
## مجمّع مجسمات «لو-بولي»: كل قطع البيئة الثابتة (بيوت، نخيل، صخور، سياج…) تُدمج في مجسم واحد
## بألوان على الرؤوس وأوجه مسطحة. النتيجة: نداء رسم واحد للقرية كلها بدل مئات (سلاسة الجوال).
## كل وجه يأخذ لوناً قريباً من لون القطعة مع فرق بسيط عشوائي: نفس «الأوجه المتلونة» في صورة المزرعة.

var st := SurfaceTool.new()
var tris := 0
var rng := RandomNumberGenerator.new()
## تحويل حالي يُطبَّق على كل ما يُضاف (يبقى الهوية افتراضياً). push/pop يسمحان ببناء قطعة بإحداثيات محلية.
var cur := Transform3D.IDENTITY
var _stack: Array[Transform3D] = []


func _init(seed_ := 1) -> void:
	rng.seed = seed_
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)  # أوجه مسطحة


## يضيف شكلاً جاهزاً (صندوق، أسطوانة، كرة، منشور) بتحويل ولون. var_k = مقدار اختلاف لون الأوجه.
func put(prim: PrimitiveMesh, xf: Transform3D, c: Color, var_k := 0.06, jitter := 0.0) -> void:
	var arr := prim.get_mesh_arrays()
	var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
	if idx.is_empty():
		idx = PackedInt32Array(range(v.size()))
	for i in range(0, idx.size(), 3):
		var k := rng.randf_range(-var_k, var_k)
		var fc := Color(clampf(c.r + k, 0, 1), clampf(c.g + k, 0, 1), clampf(c.b + k * 0.8, 0, 1))
		st.set_color(fc)
		for j in [0, 1, 2]:
			var p: Vector3 = v[idx[i + j]]
			if jitter > 0.0:
				p += _noise3(p) * jitter
			st.add_vertex(cur * (xf * p))
		tris += 1


## تحويل محلي: كل ما يُضاف بعده يُزاح ويُدار (yaw) ويُحجَّم (s) حتى pop().
func push(p: Vector3, yaw := 0.0, s := 1.0) -> void:
	_stack.append(cur)
	cur = cur * Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3(s, s, s)), p)


func pop() -> void:
	if not _stack.is_empty():
		cur = _stack.pop_back()


func _fc(c: Color, var_k: float) -> Color:
	if var_k <= 0.0:
		return c
	var k := rng.randf_range(-var_k, var_k)
	return Color(clampf(c.r + k, 0, 1), clampf(c.g + k, 0, 1), clampf(c.b + k * 0.8, 0, 1))


## مثلث بلون واحد. الترتيب عكس عقارب الساعة كما يُرى من الخارج (قاعدة اليد اليمنى).
func tri(a: Vector3, b: Vector3, c: Vector3, col: Color) -> void:
	st.set_color(col)
	st.add_vertex(cur * a)
	st.add_vertex(cur * c)
	st.add_vertex(cur * b)
	tris += 1


## رباعي مسطح (a,b,c,d عكس عقارب الساعة من الخارج). إن لم يكن مسطحاً يُقسَّم لمثلثين.
func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color) -> void:
	tri(a, b, c, col)
	tri(a, c, d, col)


## يصل حلقات متتالية (كل حلقة PackedVector3Array بنفس العدد، باتجاه عقارب الساعة من الأعلى كما في lathe).
## cols: لون واحد أو Array ألوان لكل شريحة. close=false لقوس مفتوح (قبو، مظلة). inner (alpha>0) يضيف الوجه الداخلي.
func loft(rings: Array, cols, close := true, inner := Color(0, 0, 0, 0)) -> void:
	for i in rings.size() - 1:
		var ra: PackedVector3Array = rings[i]
		var rb: PackedVector3Array = rings[i + 1]
		var n := ra.size()
		var last := n if close else n - 1
		for j in last:
			var j2 := (j + 1) % n
			var c: Color = cols[i % cols.size()] if cols is Array else cols
			quad(ra[j2], ra[j], rb[j], rb[j2], c)
			if inner.a > 0.0:  # وجه داخلي (قماش مزدوج الوجه)
				quad(rb[j2], rb[j], ra[j], ra[j2], inner)


## مخرطة: profile = Array من Vector2(نصف القطر، الارتفاع) من أسفل لأعلى. squash يضغط x/z (بيضاوي).
## cols: لون أو Array ألوان لكل شريحة. cap يغلق القمة إن كان نصف قطرها > 0.
func lathe(pos: Vector3, profile: Array, seg: int, cols, squash := Vector2.ONE, cap := true, phase := 0.0) -> void:
	var rings: Array = []
	for pr in profile:
		var pv: Vector2 = pr
		var ring := PackedVector3Array()
		for j in seg:
			var a := phase + TAU * float(j) / seg
			ring.append(pos + Vector3(cos(a) * pv.x * squash.x, pv.y, sin(a) * pv.x * squash.y))
		rings.append(ring)
	loft(rings, cols)
	var top: Vector2 = profile[profile.size() - 1]
	if cap and top.x > 0.001:
		var cc: Color = cols[(profile.size() - 2) % cols.size()] if cols is Array else cols
		var tr: PackedVector3Array = rings[rings.size() - 1]
		var ctr := pos + Vector3(0, top.y, 0)
		for j in seg:
			tri(ctr, tr[(j + 1) % seg], tr[j], cc)


func _noise3(p: Vector3) -> Vector3:
	# إزاحة ثابتة لكل نقطة (نفس النقطة = نفس الإزاحة) كي لا تنفتح الشقوق بين الأوجه
	var h := sin(p.dot(Vector3(12.9898, 78.233, 37.719))) * 43758.5453
	var h2 := sin(p.dot(Vector3(39.346, 11.135, 83.155))) * 24634.6345
	var h3 := sin(p.dot(Vector3(73.156, 52.235, 9.151))) * 56445.2345
	return Vector3(fposmod(h, 1.0) - 0.5, fposmod(h2, 1.0) - 0.5, fposmod(h3, 1.0) - 0.5)


func box(pos: Vector3, size: Vector3, c: Color, yaw := 0.0, var_k := 0.05) -> void:
	var b := BoxMesh.new()
	b.size = size
	put(b, Transform3D(Basis(Vector3.UP, yaw), pos), c, var_k)


func cyl(pos: Vector3, h: float, r_bot: float, r_top: float, c: Color, seg := 6, xf_extra := Basis()) -> void:
	var m := CylinderMesh.new()
	m.height = h
	m.bottom_radius = r_bot
	m.top_radius = r_top
	m.radial_segments = seg
	m.rings = 0
	put(m, Transform3D(xf_extra, pos + xf_extra * Vector3(0, h / 2, 0)), c)


func blob(pos: Vector3, r: Vector3, c: Color, seg := 7, rings := 4, jitter := 0.25, var_k := 0.07) -> void:
	var m := SphereMesh.new()
	m.radius = 1.0
	m.height = 2.0
	m.radial_segments = seg
	m.rings = rings
	put(m, Transform3D(Basis.from_scale(r), pos), c, var_k, jitter)


func cone(pos: Vector3, h: float, r: float, c: Color, seg := 6) -> void:
	cyl(pos, h, r, 0.0, c, seg)


## شريحة مائلة (سعفة نخل، شراع، مظلة): صندوق رفيع يتجه من a إلى b.
func plank(a: Vector3, b: Vector3, width: float, thick: float, c: Color, roll := 0.0) -> void:
	var d := b - a
	var len_ := d.length()
	if len_ < 0.001:
		return
	var z := d / len_
	var x := z.cross(Vector3.UP)
	if x.length() < 0.01:
		x = Vector3.RIGHT
	x = x.normalized().rotated(z, roll)
	var y := z.cross(x).normalized()
	var bm := BoxMesh.new()
	bm.size = Vector3(width, thick, len_)
	put(bm, Transform3D(Basis(x, y, z), (a + b) * 0.5), c, 0.04)


func mesh(mat: Material) -> MeshInstance3D:
	st.generate_normals()
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = mat
	return mi


static func material() -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
	m.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	m.roughness = 1.0
	return m
