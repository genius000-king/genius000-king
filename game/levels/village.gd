extends LevelBase
## «نجع الرصد»: قرية على ترعة بجانب النيل، من فوق، تدور حولها 360° وتقرّب وتبعّد.
## عالم شبه مفتوح صغير: القرية والساحة ودكان مِسعَر غرباً، الترعة في الوسط، الحقول وكوخ عم عبده شرقاً،
## والنيل بفلوكته على الطرف، والجبل بمدخل المغارة في الغرب.
##
## التحدي «سلسلة الجرار» (قلب اللعبة: موازنة شخصيتين في نفس اللحظة):
##   عم عبده يرمي جرة كل بضع ثوانٍ إلى واحدة من ثلاث بقع عند غانم (البقعة تتوهج قبلها).
##   غانم يمسكها ويرميها عبر الترعة (الجسر مكسور) → صخر يمسكها ويركض بها للعربة → ترجع لغانم
##   قبل أن تنزل الجرة التالية. السلسلة لا تتوقف: إذا انشغلت بأخ، انكسرت عند الآخر.

const W_X0 := -28
const W_X1 := 26
const W_Z0 := -20
const W_Z1 := 18
const CANAL_X := 3.5
const CANAL_HW := 1.6
const RIVER_X := 19.5
const WATER_Y := -0.32

var houses: Array[Rect2] = []   # مستطيلات البيوت على الأرض (للمشي والتجول)
var npcs: Array[Villager] = []
var abdu: Villager
var mesar: Villager
var wheel: Node3D
var boat: Node3D
var cart_pos := Vector3(-2.2, 0, 6.0)
var cart_jars: Array[Node3D] = []
var cart_root: Node3D
var pads := [Vector3(6.6, 0, 6.0), Vector3(7.3, 0, 3.7), Vector3(7.3, 0, 8.3)]
var pad_marks: Array[MeshInstance3D] = []
var cave_door := Vector3(-19.6, 0, -3.0)

# حالة التحدي
var chain_on := false
var chain_done := false
var chain_total := 8
var chain_sent := 0
var delivered := 0
var broken := 0
var max_broken := 3
var next_throw := 0.0
var interval := 6.0
var _pad_next := -1
var _safe := {}
var coins := 0


func _ready() -> void:
	orbit_enabled = true
	cam_zoom = 0.7
	cam_zoom_to = 0.7
	super._ready()


# ---------------------------------------------------------------- الأرض
func height_at(x: float, z: float) -> float:
	var h := 0.0
	# الترعة
	var dc := absf(x - CANAL_X)
	if dc < CANAL_HW + 1.0:
		h = -1.0 * clampf((CANAL_HW + 1.0 - dc) / 1.0, 0.0, 1.0)
	# النيل (يتعرج قليلاً)
	var rx := RIVER_X + 1.2 * sin(z * 0.12)
	if x > rx - 2.0:
		h = minf(h, -1.4 * clampf((x - (rx - 2.0)) / 1.6, 0.0, 1.0))
	# الجبل غرباً: منحدر حاد ثم هضبة
	if x < -19.0:
		h = maxf(h, clampf((-19.0 - x) * 1.6, 0.0, 4.2) + 0.25 * sin(z * 0.9) * clampf(-19.5 - x, 0.0, 1.0))
	# تموج خفيف للأرض
	if h == 0.0:
		h = 0.06 * sin(x * 0.7 + z * 0.3) * cos(z * 0.55)
	return h


func walkable(p: Vector3) -> bool:
	if height_at(p.x, p.z) < -0.05 or p.x < W_X0 + 1 or p.x > W_X1 - 1 or p.z < W_Z0 + 1 or p.z > W_Z1 - 1:
		return false
	for r in houses:
		if r.grow(0.3).has_point(Vector2(p.x, p.z)):
			return false
	return true


func _ground_color(x: float, z: float, h: float) -> Color:
	var n := 0.5 + 0.5 * sin(x * 1.7 + cos(z * 1.3) * 2.0)
	if h < -0.45:
		return Color("8a7650")  # قاع
	if h < -0.02:
		return Color("cdb07a")  # ضفة رملية
	if x < -19.0:
		return Color("d6b27a").lerp(Color("c49a62"), n * 0.5) if h < 3.8 else Color("dcbc86")
	# طرق ترابية
	if _on_path(x, z):
		return Color("c8a06a")
	# ساحة القرية وما حول البيوت
	if Vector2(x + 9, z).length() < 6.5 or (x < -2.0 and x > -19 and absf(z) < 13 and n > 0.72):
		return Color("c9a46c").lerp(Color("bf9860"), n)
	# حقول شرق الترعة
	if x > 6.0 and x < 17.0 and z > -17 and z < 16:
		var fx := int(floor((x - 6.0) / 3.7))
		var fz := int(floor((z + 17.0) / 5.5))
		var f := (fx * 3 + fz * 5) % 4
		var edge := fposmod(x - 6.0, 3.7) < 0.35 or fposmod(z + 17.0, 5.5) < 0.35
		if edge:
			return Color("8a6a44")  # حدود الحقل (جسور طينية)
		return [Color("5f9440"), Color("d4b05a"), Color("8fb35e"), Color("9a7448")][f]
	return Color("86a95a").lerp(Color("769c4c"), n)


func _on_path(x: float, z: float) -> bool:
	var segs := [[Vector2(-9, 0), Vector2(-2, 6)], [Vector2(-9, 0), Vector2(1, -9)], [Vector2(6, -9), Vector2(7.5, 14)],
			[Vector2(-9, 0), Vector2(-19, -3)], [Vector2(7.5, 6), Vector2(16, 6)]]
	var p := Vector2(x, z)
	for s in segs:
		var a: Vector2 = s[0]
		var b: Vector2 = s[1]
		var t := clampf((p - a).dot(b - a) / (b - a).length_squared(), 0.0, 1.0)
		if (a + (b - a) * t).distance_to(p) < 0.85:
			return true
	return false


func _build_terrain() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	var nx := W_X1 - W_X0
	var nz := W_Z1 - W_Z0
	for iz in nz:
		for ix in nx:
			var x0 := float(W_X0 + ix)
			var z0 := float(W_Z0 + iz)
			var p := [Vector3(x0, height_at(x0, z0), z0), Vector3(x0 + 1, height_at(x0 + 1, z0), z0),
					Vector3(x0 + 1, height_at(x0 + 1, z0 + 1), z0 + 1), Vector3(x0, height_at(x0, z0 + 1), z0 + 1)]
			# لون واحد لكل مربع (لا مثلثات متعرجة على حدود الحقول والطرق)
			var qc: Vector3 = (p[0] + p[1] + p[2] + p[3]) / 4.0
			var col := _ground_color(qc.x, qc.z, minf(minf(p[0].y, p[1].y), minf(p[2].y, p[3].y)) * 0.5 + qc.y * 0.5)
			for tri in [[0, 1, 2], [0, 2, 3]]:
				st.set_color(col)
				for k in tri:
					st.add_vertex(p[k])
	st.generate_normals()
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = LowPoly.material()
	level.add_child(mi)
	# تصادم: خريطة ارتفاع (أرخص بكثير من شبكة مثلثات)
	var hs := HeightMapShape3D.new()
	hs.map_width = nx + 1
	hs.map_depth = nz + 1
	var data := PackedFloat32Array()
	for iz in nz + 1:
		for ix in nx + 1:
			data.append(height_at(W_X0 + ix, W_Z0 + iz))
	hs.map_data = data
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	cs.shape = hs
	body.add_child(cs)
	body.position = Vector3((W_X0 + W_X1) * 0.5, 0, (W_Z0 + W_Z1) * 0.5)
	level.add_child(body)


func _build_water() -> void:
	var mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(W_X1 - W_X0, W_Z1 - W_Z0)
	mi.mesh = pm
	mi.position = Vector3((W_X0 + W_X1) * 0.5, WATER_Y, (W_Z0 + W_Z1) * 0.5)
	var sm := ShaderMaterial.new()
	sm.shader = Shader.new()
	# ماء معتم (لا شفافية = أرخص على الجوال، ويعمل مع حدود العمق): لون + خطوط تيار تلمع ببكسلات
	sm.shader.code = """
shader_type spatial;
render_mode specular_disabled, diffuse_toon;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float flow = wp.z * 0.35 + TIME * 0.25 + sin(wp.x * 0.9 + TIME * 0.5) * 0.35;
	float streak = step(0.93, fract(flow)) * step(0.4, fract(wp.x * 0.37 + sin(wp.z * 0.5)));
	vec3 deep = vec3(0.13, 0.42, 0.58);
	vec3 shallow = vec3(0.28, 0.62, 0.70);
	vec3 c = mix(deep, shallow, 0.5 + 0.5 * sin(wp.x * 0.25 + wp.z * 0.15));
	ALBEDO = mix(c, vec3(0.75, 0.9, 0.92), streak * 0.7);
	ROUGHNESS = 1.0;
}
"""
	mi.material_override = sm
	level.add_child(mi)


# ---------------------------------------------------------------- القطع
func _house(lp: LowPoly, c: Vector3, size: Vector3, yaw: float, wall: Color, door: Color, dome := false, stairs := true) -> void:
	var b := Basis(Vector3.UP, yaw)
	var y0 := height_at(c.x, c.z)
	var base := Vector3(c.x, y0, c.z)
	lp.box(base + Vector3(0, size.y / 2, 0), size, wall, yaw, 0.025)
	# حافة السطح (سترة) وكتل طين أعلى الجدار
	var top := base + Vector3(0, size.y, 0)
	for k in 4:
		var side := Vector3([0, 0, 1, -1][k], 0, [1, -1, 0, 0][k])
		var len_: float = size.x if k < 2 else size.z
		var off: Vector3 = b * Vector3(side.x * (size.x / 2 - 0.08), 0.15, side.z * (size.z / 2 - 0.08))
		var sz := Vector3(len_, 0.3, 0.16) if k < 2 else Vector3(0.16, 0.3, len_)
		lp.box(top + off, sz, wall.lightened(0.06), yaw, 0.03)
	# جذوع النخل البارزة (المرَق) تحت السطح
	for i in int(size.x / 0.7):
		var px := -size.x / 2 + 0.35 + i * 0.7
		lp.box(base + b * Vector3(px, size.y - 0.25, -size.z / 2 - 0.12), Vector3(0.1, 0.1, 0.3), Color("6b4a2e"), yaw)
	# الباب والنوافذ على الواجهة (-Z المحلي)
	var front := base + b * Vector3(0, 0, -size.z / 2 - 0.03)
	lp.box(front + b * Vector3(-size.x * 0.18, 0.85, 0), Vector3(0.8, 1.7, 0.08), door, yaw, 0.02)
	lp.box(front + b * Vector3(-size.x * 0.18, 1.78, -0.02), Vector3(1.0, 0.14, 0.12), Color("6b4a2e"), yaw)
	for wx in [size.x * 0.22]:
		lp.box(front + b * Vector3(wx, 1.6, 0), Vector3(0.5, 0.45, 0.08), Color("2b2420"), yaw, 0.0)
		lp.box(front + b * Vector3(wx, 1.36, -0.03), Vector3(0.62, 0.08, 0.12), wall.lightened(0.12), yaw)
	# سلّم خارجي للسطح
	if stairs:
		for st_i in 6:
			var hs := (st_i + 1) * size.y / 6.0
			lp.box(base + b * Vector3(size.x / 2 + 0.45, hs / 2, -size.z / 2 + 0.4 + st_i * 0.42), Vector3(0.9, hs, 0.42), wall.darkened(0.05), yaw, 0.02)
	# على السطح: حزم حطب/جريد، فرن، قبة أحياناً
	lp.box(top + b * Vector3(size.x * 0.2, 0.2, size.z * 0.15), Vector3(1.0, 0.35, 0.6), Color("c9a54e"), yaw + 0.3, 0.08)
	if dome:
		lp.blob(top + b * Vector3(-size.x * 0.2, 0.0, 0), Vector3(0.9, 0.8, 0.9), wall.lightened(0.08), 10, 5, 0.0, 0.02)
	else:
		lp.cyl(top + b * Vector3(-size.x * 0.25, 0, -size.z * 0.1), 0.55, 0.32, 0.22, Color("9a5a36"), 7)
	# مصطبة أمام الباب
	lp.box(front + b * Vector3(size.x * 0.22, 0.2, -0.35), Vector3(1.3, 0.4, 0.55), wall.darkened(0.08), yaw)
	var r := Rect2(c.x - size.x / 2, c.z - size.z / 2, size.x, size.z)
	if absf(sin(yaw)) > 0.7:
		r = Rect2(c.x - size.z / 2, c.z - size.x / 2, size.z, size.x)
	houses.append(r)
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size + Vector3(0.1, 0, 0.1)
	cs.shape = bs
	body.add_child(cs)
	body.transform = Transform3D(b, base + Vector3(0, size.y / 2, 0))
	level.add_child(body)


func _palm(lp: LowPoly, p: Vector3, h := 4.5, lean := 0.0) -> void:
	var y0 := height_at(p.x, p.z)
	var dir := Vector3(cos(lean), 0, sin(lean))
	var seg := 6
	var prev := Vector3(p.x, y0, p.z)
	for i in seg:
		var t := float(i + 1) / seg
		var nxt := Vector3(p.x, y0, p.z) + dir * (0.6 * t * t) + Vector3(0, h * t, 0)
		var c := Color("7a5a3a") if i % 2 == 0 else Color("8c6a45")
		var r0 := 0.2 - 0.07 * float(i) / seg
		lp.plank(prev, nxt + (nxt - prev).normalized() * 0.05, r0 * 2.0, r0 * 2.0, c, float(i) * 0.4)
		prev = nxt
	var top := prev
	var n := 9
	for i in n:
		var a := TAU * i / n + p.x
		var out := Vector3(cos(a), 0, sin(a))
		var mid := top + out * 1.0 + Vector3(0, 0.35, 0)
		var tip := top + out * 2.0 + Vector3(0, -0.55, 0)
		var gc: Color = [Color("4d7f3e"), Color("5b8f45"), Color("42703a")][i % 3]
		lp.plank(top, mid, 0.42, 0.06, gc, 0.25)
		lp.plank(mid, tip, 0.34, 0.05, gc.darkened(0.08), -0.2)
	lp.blob(top + Vector3(0, -0.25, 0), Vector3(0.28, 0.3, 0.28), Color("b8662a"), 6, 3, 0.15)


func _tree(lp: LowPoly, p: Vector3, s := 1.0) -> void:  # جمّيزة/سنط: تاج دائري أوجه
	var y0 := height_at(p.x, p.z)
	lp.cyl(Vector3(p.x, y0, p.z), 1.6 * s, 0.22 * s, 0.16 * s, Color("6b4c30"), 6)
	var cols := [Color("557f3f"), Color("62904a"), Color("48723a")]
	for k in 5:
		var off := Vector3(randf_range(-0.8, 0.8), randf_range(0.0, 0.6), randf_range(-0.8, 0.8)) * s
		lp.blob(Vector3(p.x, y0 + 2.2 * s, p.z) + off, Vector3(1.0, 0.75, 1.0) * s * randf_range(0.8, 1.15), cols[k % 3], 7, 4, 0.25)


func _bush(lp: LowPoly, p: Vector3, s := 1.0, c := Color("5f8a43")) -> void:
	lp.blob(Vector3(p.x, height_at(p.x, p.z) + 0.25 * s, p.z), Vector3(0.6, 0.45, 0.6) * s, c, 6, 3, 0.25)


func _reeds(lp: LowPoly, p: Vector3) -> void:
	for k in 6:
		var o := Vector3(randf_range(-0.4, 0.4), 0, randf_range(-0.4, 0.4))
		var b := Vector3(p.x, height_at(p.x, p.z), p.z) + o
		lp.plank(b, b + Vector3(randf_range(-0.2, 0.2), randf_range(0.9, 1.5), randf_range(-0.2, 0.2)), 0.06, 0.06, Color("6f9a3a"))


func _rock(lp: LowPoly, p: Vector3, s := 1.0) -> void:
	lp.blob(Vector3(p.x, height_at(p.x, p.z) + 0.2 * s, p.z), Vector3(0.6, 0.4, 0.5) * s, Color("a89a86"), 6, 3, 0.35)


func _build_level() -> void:
	# ضوء النهار الدافئ (نفس روح صورة المزرعة): شمس مائلة بظل، ومحيط سماوي بارد
	env.background_color = Color("e7d2a4")
	env.ambient_light_color = Color("9fb3d6")
	env.ambient_light_energy = 0.6
	env.adjustment_enabled = true
	env.adjustment_saturation = 0.9
	env.adjustment_contrast = 1.05
	env.fog_enabled = false
	env.glow_enabled = false
	fill.light_color = Color("ffe9c8")
	fill.light_energy = 0.95
	fill.rotation_degrees = Vector3(-55, -35, 0)
	fill.shadow_enabled = true
	fill.directional_shadow_max_distance = 60.0
	_build_terrain()
	_build_water()
	var lp := LowPoly.new(42)
	seed(42)
	# ---- القرية ----
	var mud := Color("d7b48a")
	var white := Color("e2d6bd")
	var blue := Color("94b4c0")
	var ochre := Color("d99a52")
	_house(lp, Vector3(-15, 0, -5.5), Vector3(5, 3.2, 4), 0.0, mud, Color("3e6f8a"), false, true)
	_house(lp, Vector3(-16, 0, 2.5), Vector3(4, 2.8, 4.6), PI / 2, white, Color("8a3e3e"), true, false)
	_house(lp, Vector3(-14, 0, 9.5), Vector3(5, 3.0, 4), PI, ochre, Color("2f5f4a"), false, true)
	_house(lp, Vector3(-7.5, 0, 10.5), Vector3(4, 2.6, 3.6), PI, blue, Color("c9a03a"), false, false)
	_house(lp, Vector3(-6.5, 0, -8.5), Vector3(4.6, 3.0, 4), 0.0, white, Color("3e6f8a"), true, true)
	_house(lp, Vector3(-12.5, 0, -13), Vector3(5, 3.4, 4), 0.0, mud, Color("6b3e2e"), false, true)
	_house(lp, Vector3(-21.5, 0, 7), Vector3(3.6, 2.6, 4), PI / 2, ochre, Color("3e6f8a"), false, false)
	# برج الحمام
	var tp := Vector3(-19, height_at(-19, 12), 12)
	lp.cyl(tp, 4.6, 1.3, 0.8, white, 10)
	for ring in 3:
		for k in 10:
			var a := TAU * k / 10.0 + ring * 0.3
			var rr := 1.25 - ring * 0.14
			var y := 1.8 + ring * 0.9
			lp.cyl(tp + Vector3(cos(a) * rr, y, sin(a) * rr), 0.28, 0.09, 0.09, Color("9a5a36"), 5, Basis(Vector3(-sin(a), 0, cos(a)), PI / 2))
	lp.blob(tp + Vector3(0, 4.6, 0), Vector3(0.85, 0.7, 0.85), white.lightened(0.05), 10, 5, 0.0)
	houses.append(Rect2(-20.4, 10.6, 2.8, 2.8))
	# البئر في الساحة
	var wp := Vector3(-9, height_at(-9, 0), 0)
	lp.cyl(wp, 0.7, 0.75, 0.75, Color("b8a88c"), 10)
	lp.cyl(wp + Vector3(0, 0.7, 0), 0.06, 0.6, 0.6, Color("31404a"), 10)
	for sx in [-1, 1]:
		lp.box(wp + Vector3(0.6 * sx, 1.25, 0), Vector3(0.12, 1.1, 0.12), Color("6b4a2e"))
	lp.box(wp + Vector3(0, 1.8, 0), Vector3(1.4, 0.12, 0.12), Color("6b4a2e"))
	houses.append(Rect2(-9.8, -0.8, 1.6, 1.6))
	# دكان مِسعَر: مظلة مخططة وجرار وسجادة
	var sp := Vector3(-9.5, height_at(-9.5, -5), -5)
	for sx in [-1.3, 1.3]:
		for sz in [-0.8, 0.8]:
			lp.box(sp + Vector3(sx, 1.1, sz), Vector3(0.1, 2.2, 0.1), Color("6b4a2e"))
	for k in 6:
		lp.box(sp + Vector3(-1.4 + k * 0.47 + 0.235, 2.25, 0), Vector3(0.47, 0.06, 1.9), Color("b23a2e") if k % 2 == 0 else Color("efe3c6"))
	lp.box(sp + Vector3(0, 0.45, 0.4), Vector3(2.4, 0.9, 0.6), Color("8a5a36"))
	lp.box(sp + Vector3(0, 0.02, 1.4), Vector3(2.2, 0.04, 1.2), Color("7a2e4a"))
	for k in 4:
		lp.cyl(sp + Vector3(-0.9 + k * 0.6, 0.9, 0.35), 0.35, 0.14, 0.1, Color("a0532c"), 6)
	houses.append(Rect2(-10.9, -5.9, 2.8, 1.2))
	# ---- الترعة: جسر سليم بعيد، وجسر مكسور عند العربة، وساقية تدور ----
	var bz := -9.0
	for k in 9:
		lp.box(Vector3(CANAL_X - 2.4 + k * 0.6, 0.12, bz), Vector3(0.55, 0.12, 1.8), Color("9a6a3e").darkened(0.05 * (k % 2)))
	for sx in [-1, 1]:
		lp.box(Vector3(CANAL_X, 0.5, bz + 0.9 * sx), Vector3(5.4, 0.08, 0.08), Color("6b4a2e"))
		for k in 4:
			lp.box(Vector3(CANAL_X - 2.2 + k * 1.45, 0.3, bz + 0.9 * sx), Vector3(0.1, 0.6, 0.1), Color("6b4a2e"))
	var bridge := StaticBody3D.new()
	var bcs := CollisionShape3D.new()
	var bbs := BoxShape3D.new()
	bbs.size = Vector3(5.6, 0.3, 1.8)
	bcs.shape = bbs
	bridge.add_child(bcs)
	bridge.position = Vector3(CANAL_X, 0.03, bz)
	level.add_child(bridge)
	# الجسر المكسور: دعامتان وألواح مائلة في الماء
	for sx in [-1, 1]:
		lp.box(Vector3(CANAL_X + 2.1 * sx, 0.0, 6.0), Vector3(0.6, 0.5, 1.6), Color("8a6a44"))
	lp.plank(Vector3(CANAL_X - 1.9, 0.1, 5.6), Vector3(CANAL_X - 0.2, -0.5, 5.4), 0.5, 0.08, Color("9a6a3e"))
	lp.plank(Vector3(CANAL_X + 1.9, 0.1, 6.4), Vector3(CANAL_X + 0.6, -0.45, 6.7), 0.5, 0.08, Color("9a6a3e"))
	# ---- الحقول: قمح طويل وبرسيم ----
	for k in 40:
		var x := randf_range(6.5, 16.5)
		var z := randf_range(-16, 15)
		if absf(z - 6.0) < 3.6 and x < 11:
			continue
		var g := _ground_color(x, z, 0.0)
		if g == Color("d4b05a"):
			lp.cone(Vector3(x, height_at(x, z), z), 0.7, 0.25, Color("d9a838"), 5)
		elif g == Color("5f9440"):
			lp.blob(Vector3(x, height_at(x, z) + 0.1, z), Vector3(0.35, 0.18, 0.35), Color("4f9a34"), 5, 2, 0.2)
	# كوخ عم عبده ورف الجرار
	var sh := Vector3(11.5, height_at(11.5, 6), 6)
	for sx in [-1.2, 1.2]:
		for sz in [-1.0, 1.0]:
			lp.box(sh + Vector3(sx, 1.0, sz), Vector3(0.12, 2.0, 0.12), Color("6b4a2e"))
	lp.box(sh + Vector3(0, 2.05, 0), Vector3(2.9, 0.18, 2.5), Color("c9a54e"), 0.0, 0.1)
	for k in 5:
		lp.cyl(sh + Vector3(-0.8 + k * 0.4, 0.0, 0.6), 0.45, 0.16, 0.12, Color("a0532c"), 6)
	houses.append(Rect2(10.2, 5.0, 2.6, 2.0))
	# ---- النيل: ضفة بالبوص، ومرسى ----
	for k in 10:
		var z := -18.0 + k * 3.8
		var rx := RIVER_X + 1.2 * sin(z * 0.12) - 2.2
		_reeds(lp, Vector3(rx + randf_range(-0.3, 0.3), 0, z + randf_range(-1, 1)))
	for k in 6:
		_reeds(lp, Vector3(CANAL_X + [-2.3, 2.3][k % 2], 0, -15 + k * 5.5))
	for k in 6:
		lp.box(Vector3(RIVER_X - 1.0 + k * 0.6, 0.05, -3.0), Vector3(0.55, 0.1, 1.4), Color("8f633a").darkened(0.04 * (k % 2)))
	# ---- النخيل والأشجار ----
	var palms := [Vector3(-3, 0, -3), Vector3(-1.5, 0, 2.5), Vector3(-2.5, 0, 12), Vector3(0.5, 0, -14), Vector3(6.2, 0, -4),
			Vector3(6.0, 0, 12.5), Vector3(-11, 0, 5), Vector3(-17.5, 0, -9.5), Vector3(-23, 0, -1), Vector3(17, 0, -10),
			Vector3(16.5, 0, 1), Vector3(17.2, 0, 11), Vector3(-4, 0, -14.5), Vector3(-24, 0, 13), Vector3(13, 0, -15),
			Vector3(0.5, 0, 9.5), Vector3(-19.5, 0, 3.5)]
	for i in palms.size():
		_palm(lp, palms[i], randf_range(3.8, 5.2), randf() * TAU)
	for p in [Vector3(-4, 0, 5.5), Vector3(-22, 0, -12), Vector3(14, 0, 14), Vector3(-1, 0, -17)]:
		_tree(lp, p, randf_range(0.9, 1.2))
	for k in 22:
		var p := Vector3(randf_range(-18, 17), 0, randf_range(-18, 16))
		if walkable(p) and absf(p.x - CANAL_X) > 3 and not (p.x > 6 and p.x < 17):
			_bush(lp, p, randf_range(0.6, 1.1))
	for k in 14:
		_rock(lp, Vector3(randf_range(-27, -18.5), 0, randf_range(-19, 17)), randf_range(0.6, 1.6))
	# ---- مدخل المغارة في الجبل ----
	var cd := cave_door
	var cy := height_at(cd.x - 1.2, cd.z)
	for sz in [-1, 1]:
		lp.box(Vector3(cd.x - 0.7, cy + 1.2, cd.z + 1.1 * sz), Vector3(0.7, 2.4 + 2.0, 0.6), Color("b39a76"))
	lp.box(Vector3(cd.x - 0.7, cy + 3.0, cd.z), Vector3(0.8, 0.6, 2.9), Color("a38a66"))
	lp.box(Vector3(cd.x - 1.0, cy + 1.0, cd.z), Vector3(0.5, 2.6, 1.6), Color("140f12"), 0.0, 0.0)
	level.add_child(lp.mesh(LowPoly.material()))
	print("VILLAGE tris ", lp.tris)
	# ---- أشياء تتحرك: الساقية والفلوكة والعربة ----
	_build_wheel()
	_build_boat()
	_build_cart()
	_build_pads()
	_spawn_people()


func _build_wheel() -> void:
	wheel = Node3D.new()
	var lp := LowPoly.new(5)
	for k in 8:
		var a := TAU * k / 8.0
		lp.plank(Vector3.ZERO, Vector3(0, cos(a), sin(a)) * 1.3, 0.12, 0.12, Color("7a5434"))
		lp.box(Vector3(0, cos(a), sin(a)) * 1.3, Vector3(0.3, 0.25, 0.25), Color("a0532c"))
	lp.cyl(Vector3(-0.2, 0, 0), 0.4, 0.15, 0.15, Color("5a3e26"), 6, Basis(Vector3.FORWARD, PI / 2))
	wheel.add_child(lp.mesh(LowPoly.material()))
	wheel.position = Vector3(CANAL_X - 0.6, 0.2, -2.5)
	level.add_child(wheel)
	var lp2 := LowPoly.new(6)
	for sz in [-0.4, 0.4]:
		lp2.box(Vector3(CANAL_X - 2.0, 0.6, -2.5 + sz), Vector3(0.2, 1.4, 0.2), Color("6b4a2e"))
	lp2.box(Vector3(CANAL_X - 1.5, 1.25, -2.5), Vector3(1.2, 0.15, 0.15), Color("6b4a2e"))
	level.add_child(lp2.mesh(LowPoly.material()))


func _build_boat() -> void:
	boat = Node3D.new()
	var lp := LowPoly.new(9)
	lp.box(Vector3(0, 0.2, 0), Vector3(1.4, 0.5, 4.2), Color("7a4e2e"))
	lp.box(Vector3(0, 0.48, 0), Vector3(1.2, 0.08, 3.9), Color("b98a56"))
	lp.box(Vector3(0, 0.3, -2.2), Vector3(0.6, 0.4, 0.5), Color("7a4e2e"))
	lp.cyl(Vector3(0, 0.4, -0.6), 4.8, 0.07, 0.05, Color("5a3e26"), 5)
	# الشراع المثلث المائل (علامة الفلوكة)
	var st := SurfaceTool.new()
	lp.plank(Vector3(0, 0.9, 1.6), Vector3(0, 5.6, -1.8), 0.06, 0.06, Color("5a3e26"))
	boat.add_child(lp.mesh(LowPoly.material()))
	var sail := MeshInstance3D.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for v in [Vector3(0, 0.95, 1.5), Vector3(0, 5.5, -1.7), Vector3(0, 1.0, -0.6)]:
		st.set_color(Color("f3ead6"))
		st.add_vertex(v)
	st.generate_normals()
	sail.mesh = st.commit()
	var sm := LowPoly.material()
	sm.cull_mode = BaseMaterial3D.CULL_DISABLED
	sail.material_override = sm
	boat.add_child(sail)
	boat.position = Vector3(RIVER_X + 2.5, WATER_Y - 0.15, -8)
	level.add_child(boat)


func _build_cart() -> void:
	cart_root = Node3D.new()
	var lp := LowPoly.new(11)
	lp.box(Vector3(0, 0.75, 0), Vector3(1.4, 0.12, 2.0), Color("9a6a3e"))
	for sx in [-1, 1]:
		lp.box(Vector3(0.7 * sx, 0.95, 0), Vector3(0.08, 0.35, 2.0), Color("7a5434"))
		lp.cyl(Vector3(0.78 * sx, 0.45, 0), 0.1, 0.45, 0.45, Color("5a3e26"), 10, Basis(Vector3.FORWARD, PI / 2))
	lp.plank(Vector3(0, 0.75, -1.0), Vector3(0, 0.6, -2.4), 0.1, 0.1, Color("7a5434"))
	cart_root.add_child(lp.mesh(LowPoly.material()))
	cart_root.position = cart_pos + Vector3(0, height_at(cart_pos.x, cart_pos.z), 0)
	level.add_child(cart_root)
	houses.append(Rect2(cart_pos.x - 0.8, cart_pos.z - 1.1, 1.6, 2.2))
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(1.5, 1.0, 2.1)
	cs.shape = bs
	body.add_child(cs)
	body.position = cart_root.position + Vector3(0, 0.5, 0)
	level.add_child(body)


func _build_pads() -> void:
	# ثلاث بقع عند غانم: البقعة التي سترمي عليها عم عبده تتوهج قبل الرمي
	for p in pads:
		var m := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = 0.55
		cm.bottom_radius = 0.55
		cm.height = 0.04
		cm.radial_segments = 12
		m.mesh = cm
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_color = Color("b48a52")
		m.material_override = mat
		m.position = p + Vector3(0, height_at(p.x, p.z) + 0.03, 0)
		level.add_child(m)
		pad_marks.append(m)


func _spawn_people() -> void:
	abdu = _npc("man", "عم عبده", Vector3(12.6, 0, 4.6), {"robe": Color("7d6a4e"), "wrap": Color("efe8d8")})
	abdu.roam = 0.6
	abdu.greet = {"ghanim": "يا غانم! تعال، عندي شغلة لك", "sakhr": "أهلاً يا صخر… نادِ أخوك"}
	mesar = _npc("merchant", "مِسعَر", Vector3(-9.5, 0, -3.6), {"robe": Color("2e3a5a"), "wrap": Color("d8c08a"), "skin": Color("a86f48")})
	mesar.roam = 0.4
	mesar.greet = {"ghanim": "ابن الرصّاد… سمعت إنكم تدورون شي قديم؟", "sakhr": "يا ولد، أبوك كان يبيع لي"}
	var um: Villager = _npc("woman", "أم سيد", Vector3(-12, 0, 3), {"robe": Color("2b2a33"), "wrap": Color("2b2a33")})
	um.greet = {"ghanim": "الله يحفظكم يا ولاد", "sakhr": "صخر! كبرت يا ولد"}
	var k1: Villager = _npc("kid", "حمادة", Vector3(-7, 0, 4), {"robe": Color("c95a3a")})
	k1.speed = 2.2
	k1.roam = 5.0
	k1.greet = {"ghanim": "غانم! ارمِ لي شي!", "sakhr": "تعال نلعب يا صخر!"}
	var fish: Villager = _npc("man", "صياد", Vector3(RIVER_X - 1.5, 0, -1.2), {"robe": Color("5a7a6a")})
	fish.roam = 0.5
	fish.greet = {"ghanim": "النيل هادي اليوم", "sakhr": "تبغى تشوف السمكة؟"}
	for k in 6:
		_npc("chicken", "", Vector3(-6 + randf_range(-3, 3), 0, -1 + randf_range(-3, 3)), {})
	var bf: Villager = _npc("buffalo", "", Vector3(15.5, 0, -6), {})
	bf.rotation.y = 0.8
	var dk: Villager = _npc("donkey", "", cart_pos + Vector3(0, 0, -3.2), {})
	dk.roam = 0.5


func _npc(kind: String, name_: String, p: Vector3, cols: Dictionary) -> Villager:
	var v := Villager.new()
	v.npc_name = name_
	v.build(kind, cols)
	v.level = self
	v.position = Vector3(p.x, height_at(p.x, p.z), p.z)
	level.add_child(v)
	npcs.append(v)
	return v


func npc_say(v: Villager, text: String) -> void:
	hud.bark(v, 1.9 if v.kind != "kid" else 1.4, "npc_" + v.npc_name, text)


# ---------------------------------------------------------------- إطار المرحلة
func _spawn_points() -> Array:
	return [Vector3(-6, 0.2, 2), Vector3(-6.5, 0.2, 3.5)]


func _cam_offset() -> Vector3:
	return Vector3(0, 11.0, 11.0)


func _fear_paused() -> bool:
	return true  # نهار: لا خوف من الظلمة


func _level_start() -> void:
	torch.visible = false
	sakhr.follow_target = null
	for b in [ghanim, sakhr]:
		_safe[b] = b.position
		b.walk_guard = func(p: Vector3) -> bool: return height_at(p.x, p.z) > -0.12
	await dialog.play([
		["غانم", "النجع ما تغيّر. نفس البيوت، نفس الحمام فوق البرج."],
		["صخر", "عم عبده يأشّر لك من ورا الترعة… والجسر مكسور!"],
		["غانم", "روح للعربية عند الجسر المكسور. أنا أمرّ من الجسر الثاني."],
	])
	sakhr.goto_pos = Vector3(0.4, 0, 6.0)
	sakhr.goto_speed = 3.2
	hud.set_count("")


func _level_context() -> Dictionary:
	if chain_on and active.carrying != null and active == sakhr and _flat(active.position - cart_pos) < 2.2:
		return {"verb": "حطها بالعربية", "id": "cart"}
	if active.carrying != null:
		return {}
	for v in npcs:
		if v.npc_name != "" and _flat(active.position - v.position) < 2.0:
			if v == abdu and (chain_on or chain_done):
				continue
			return {"verb": "كلّم " + v.npc_name, "id": "talk", "npc": v}
	if _flat(active.position - cave_door) < 2.4:
		return {"verb": "ادخل المغارة", "id": "cave"}
	return {}


func _level_action(id: String) -> void:
	match id:
		"cart":
			_put_in_cart(active)
		"talk":
			var c := _context()
			var v: Villager = c.get("npc")
			if v:
				_talk(v)
		"cave":
			finished = true
			var fade := ColorRect.new()
			fade.color = Color(0.02, 0.01, 0.03, 0)
			fade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
			add_child(fade)
			var tw := create_tween()
			tw.tween_property(fade, "color:a", 1.0, 0.6)
			tw.tween_callback(func(): get_tree().change_scene_to_file("res://proto/proto_cave.tscn"))


func _talk(v: Villager) -> void:
	v.busy = true
	if v == abdu:
		await dialog.play([
			["عم عبده", "يا غانم، المحصول لازم يوصل العربية قبل الضهر، والجسر انكسر امبارح."],
			["عم عبده", "أنا أرمي لك الجرار من هنا، وانت ارميها لصخر عبر الترعة، وهو يحطها بالعربية."],
			["غانم", "ولو طاحت؟"],
			["عم عبده", "تنكسر. ثلاث جرار مكسورة وأوقف الشغل. وشوف البقعة اللي تنوّر: هناك بترمي."],
			["صخر", "يعني لازم تنط بيني وبينك بسرعة… تمام!"],
		])
		_start_chain()
	elif v == mesar:
		await dialog.play([
			["مِسعَر", "أبوكم الرصّاد الله يرحمه كان يجيب لي أشياء من الجبل… أشياء ذهبية."],
			["مِسعَر", "لو لقيتوا تمثال، أنا أدفع أكثر من أي أحد بالقاهرة."],
			["غانم", "وإذا بعناك… تبيعه لمين؟"],
			["مِسعَر", "(يبتسم) هذا شغلي يا ابني."],
		])
	else:
		await dialog.play([[v.npc_name, (v.greet.values()[0] if v.greet.size() > 0 else "…")]])
	v.busy = false


# ---------------------------------------------------------------- سلسلة الجرار
func _start_chain() -> void:
	chain_on = true
	chain_sent = 0
	delivered = 0
	broken = 0
	interval = 6.5
	next_throw = 3.0
	for j in cart_jars:
		j.queue_free()
	cart_jars.clear()
	_update_count()
	_pick_pad()
	_say(ghanim, "يلا يا صخر، جاهز؟", "", true)


func _update_count() -> void:
	var t := "%s/%s" % [Hud.digits(delivered), Hud.digits(chain_total)]
	if broken > 0:
		t += "  ✕" + Hud.digits(broken)
	hud.set_count(t)


func _pick_pad() -> void:
	var opts := [0, 1, 2]
	if _pad_next >= 0:
		opts.erase(_pad_next)
	_pad_next = opts[randi() % opts.size()]


func _npc_throw() -> void:
	var it := _add_item("jar", abdu.position + Vector3(0, 1.4, 0))
	var target: Vector3 = pads[_pad_next]
	target.y = height_at(target.x, target.z)
	var T := 1.35
	it.state = Throwable.State.FLYING
	it.vel = Throwable.launch_velocity(it.position, target + Vector3(0, 0.9, 0), T)
	it.spin = Vector3(randf_range(4, 8), randf_range(-3, 3), 0)
	it.thrower = abdu
	it.flight_t = 0.0
	it.land_point = target
	it.home = Vector3(99, -50, 99)
	marker.global_position = target + Vector3(0, 0.05, 0)
	marker.visible = true
	_play("turn", 0.8, -8)
	chain_sent += 1
	_pick_pad()


func _put_in_cart(b: Brother) -> void:
	var it: Throwable = b.carrying
	if it == null:
		return
	b.carrying = null
	it.get_parent().remove_child(it)
	cart_root.add_child(it)
	var n := cart_jars.size()
	it.position = Vector3(-0.35 + (n % 3) * 0.35, 0.82, -0.6 + (n / 3) * 0.55)
	it.rotation = Vector3.ZERO
	it.state = Throwable.State.LOST  # لم يعد يُلتقط
	cart_jars.append(it)
	items.erase(it)
	delivered += 1
	b.play_once("catch", 1.4)
	_play("plate", 1.0, -4)
	_update_count()
	_say(b, ["واحدة!", "تمام!", "زين!"][randi() % 3], "", true)


func _on_item_down(it: Throwable, broke: bool) -> void:
	if chain_on and it.kind == "jar":
		if broke or it.global_position.y < WATER_Y + 0.1:
			broken += 1
			it.visible = false
			it.state = Throwable.State.LOST
			items.erase(it)
			_update_count()
			if broken >= max_broken:
				_chain_end(false)


func _level_physics(delta: float) -> void:
	if wheel:
		wheel.rotation.x += delta * 0.6
	if boat:
		boat.position.z = -8.0 + sin(time * 0.05) * 7.0
		boat.rotation.z = sin(time * 0.9) * 0.03
	# الماء: من يقع في الترعة يرجع لآخر مكان آمن (برشّة)
	for b in [ghanim, sakhr]:
		if b.is_on_floor() and b.position.y > -0.08 and walkable(b.position):
			_safe[b] = b.position
		elif b.position.y < WATER_Y - 0.1:
			_splash(b.position)
			b.position = _safe.get(b, Vector3(-6, 0.3, 2)) + Vector3(0, 0.3, 0)
			b.velocity = Vector3.ZERO
			_say(b, "برد! الموية برد!" if b == sakhr else "…مبلول.", "", true)
	# العربة والبقع
	for i in pad_marks.size():
		var on := chain_on and i == _pad_next and next_throw < 2.5
		var mat: StandardMaterial3D = pad_marks[i].material_override
		mat.albedo_color = Color("f0c060").lerp(Color("cc5a36"), 0.5 + 0.5 * sin(time * 12.0)) if on else Color("b48a52")
	if not chain_on:
		return
	next_throw -= delta
	if next_throw <= 0.0 and chain_sent < chain_total:
		_npc_throw()
		interval = maxf(4.2, interval - 0.3)  # تتسارع
		next_throw = interval
	# جرة تاهت بعيداً: تُحسب مكسورة
	for it in items.duplicate():
		if it.state == Throwable.State.REST and it.kind == "jar" and it.global_position.y < WATER_Y + 0.1:
			_on_item_down(it, true)
	if delivered + broken >= chain_total and chain_sent >= chain_total:
		var pending := false
		for it in items:
			if it.state != Throwable.State.LOST:
				pending = true
		if not pending and (ghanim.carrying == null and sakhr.carrying == null):
			_chain_end(delivered >= chain_total - max_broken + 1)


func _splash(p: Vector3) -> void:
	var cp := CPUParticles3D.new()
	cp.one_shot = true
	cp.amount = 18
	cp.lifetime = 0.7
	cp.explosiveness = 1.0
	cp.direction = Vector3.UP
	cp.spread = 35
	cp.initial_velocity_min = 2.5
	cp.initial_velocity_max = 4.5
	cp.gravity = Vector3(0, -12, 0)
	var q := BoxMesh.new()
	q.size = Vector3(0.08, 0.08, 0.08)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color("d8f0f4")
	q.material = m
	cp.mesh = q
	cp.position = Vector3(p.x, WATER_Y, p.z)
	level.add_child(cp)
	cp.emitting = true
	get_tree().create_timer(1.0).timeout.connect(cp.queue_free)
	_play("crack", 0.5, -6)


func _chain_end(win: bool) -> void:
	if not chain_on:
		return
	chain_on = false
	for it in items.duplicate():
		if it.kind == "jar" and it.state != Throwable.State.CARRIED:
			it.queue_free()
			items.erase(it)
	if win:
		chain_done = true
		var pay := 10 + delivered * 5 - broken * 5
		coins += pay
		Engine.set_meta("coins", coins)
		hud.set_count("◈ " + Hud.digits(coins))
		await dialog.play([
			["عم عبده", "ما شاء الله! %s جرار وصلت. خذوا %s قرش." % [Hud.digits(delivered), Hud.digits(pay)]],
			["صخر", "غانم… نشتري فيها حبل للمغارة؟"],
			["غانم", "نشتري فيها حبل، ونرجع للجبل."],
		])
	else:
		await dialog.play([
			["عم عبده", "يا ساتر… ثلاث جرار راحت. نعيدها من الأول؟"],
			["غانم", "مرة ثانية. هالمرة ما تطيح ولا وحدة."],
		])
		for b in [ghanim, sakhr]:
			if b.carrying:
				var it: Throwable = b.carrying
				b.carrying = null
				it.queue_free()
				items.erase(it)
		_start_chain()
