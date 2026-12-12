class_name Kit
extends RefCounted
## مكتبة دعائم لو-بولي مصنوعة يدوياً. كل دالة تضيف هندسة إلى LowPoly معطى:
##   Kit.NAME(lp, p, yaw := 0.0, s := 1.0, seed := 0, ...)
## p = نقطة القاعدة (الأرض)، yaw = دوران حول Y بالراديان، s = مقياس منتظم.
## الاتجاه الافتراضي: «واجهة» القطعة تنظر نحو +z (نحو الكاميرا عند yaw=0).
## الألوان مختارة لتقع على أدوار اللوحة بعد التكميم (3–4 درجات لكل مادة: وجه علوي، جانب، ظل).

# درجات لوحة الظهر (palette_noon) كألوان أساس: السطح العلوي المضاء يقع عليها تقريباً، والجوانب (≈55%) تنزل درجة.
const N_SH := [Color("0b0a12"), Color("231d30"), Color("4a3a55"), Color("6b5a6a")]
const N_GROUND := [Color("8a6f56"), Color("b0916a"), Color("d0b384"), Color("e6cf9f"), Color("f4e6c0")]
const N_ROCK := [Color("5a4a42"), Color("7e6a5a"), Color("a38c74"), Color("c8b394")]

const WOOD := Color("905b2f")
const WOOD_D := Color(0.38, 0.25, 0.15)
const WOOD_L := Color(0.72, 0.52, 0.31)
const ROPE := Color("a38c74")
const HAIR := Color(0.24, 0.19, 0.26)
const HAIR_L := Color(0.36, 0.3, 0.36)
const DARK := Color(0.07, 0.06, 0.07)
const STONE := Color("a38c74")
const STONE_D := Color("7e6a5a")
const STONE_L := Color("c8b394")
const SAND := Color("b0916a")
const WOOL := Color("ece2c0")
const LEAF := Color("4a5a35")
const LEAF_D := Color(0.2, 0.27, 0.17)
const LEAF_L := Color("7d8a4c")
const CLAY := Color(0.66, 0.36, 0.22)
const CLAY_D := Color(0.46, 0.26, 0.17)
const IRON := Color(0.22, 0.2, 0.2)
const GOLD := Color("e1a62c")
const RED := Color(0.62, 0.22, 0.16)
const OCHRE := Color("c88a30")
const INDIGO := Color(0.28, 0.36, 0.6)
const COAL := Color(0.9, 0.5, 0.15)
const SKIN := Color(0.72, 0.5, 0.36)


# ---------- أدوات داخلية ----------

static func _rg(seed: int) -> RandomNumberGenerator:
	var r := RandomNumberGenerator.new()
	r.seed = seed * 2654435 + 977
	return r


## صندوق مركزه pos
static func _bx(lp: LowPoly, pos: Vector3, size: Vector3, col: Color, yaw := 0.0, vk := 0.02) -> void:
	lp.box(pos, size, col, yaw, vk)


## صندوق قاعدته عند pos (y أسفل)
static func _bb(lp: LowPoly, pos: Vector3, size: Vector3, col: Color, yaw := 0.0, vk := 0.02) -> void:
	lp.box(pos + Vector3(0, size.y * 0.5, 0), size, col, yaw, vk)


## أسطوانة بين نقطتين (عمود، حبل، ذراع)
static func _rod(lp: LowPoly, a: Vector3, b: Vector3, r: float, col: Color, seg := 5) -> void:
	var d := b - a
	var L := d.length()
	if L < 0.001:
		return
	var y := d / L
	var x := y.cross(Vector3.RIGHT)
	if x.length() < 0.05:
		x = y.cross(Vector3.FORWARD)
	x = x.normalized()
	var z := x.cross(y).normalized()
	var m := CylinderMesh.new()
	m.height = L
	m.top_radius = r
	m.bottom_radius = r
	m.radial_segments = seg
	m.rings = 0
	lp.put(m, Transform3D(Basis(x, y, z), (a + b) * 0.5), col, 0.015)


## حجر منخفض التفاصيل (كتلة غير منتظمة)
static func _rock(lp: LowPoly, pos: Vector3, r: Vector3, col: Color, seg := 6, rings := 3, jit := 0.24) -> void:
	lp.blob(pos, r, col, seg, rings, jit, 0.015)


## ظل أرضي مخبوز (قرص داكن مزاح يميناً/للأمام): يثبّت القطعة على الأرض مهما كان الضوء
static func _gshadow(lp: LowPoly, cx: float, cz: float, rx: float, rz: float, col := Color(0.52, 0.41, 0.31)) -> void:
	var prof := [Vector2(rx, 0.025), Vector2(0.001, 0.025)]
	lp.lathe(Vector3(cx + rx * 0.12, 0, cz + rz * 0.18), [Vector2(1.0, 0.03), Vector2(0.0, 0.03)], 9, col, Vector2(rx, rz), false)
	if prof.is_empty():
		return


static func _pole(lp: LowPoly, base: Vector3, h: float, r := 0.05, col := WOOD) -> void:
	lp.cyl(base, h, r * 1.15, r * 0.85, col, 5)


static func _tone(c: Color, k: float) -> Color:
	return Color(clampf(c.r + k, 0, 1), clampf(c.g + k, 0, 1), clampf(c.b + k * 0.8, 0, 1))


# تغطية مروحية لحافة مفتوحة (جوانب الخيمة)
static func _cap(lp: LowPoly, pts: Array, col: Color) -> void:
	var c := Vector3.ZERO
	for p in pts:
		c += p
	c /= pts.size()
	for i in pts.size():
		var a: Vector3 = pts[i]
		var b: Vector3 = pts[(i + 1) % pts.size()]
		lp.tri(c, a, b, col)
		lp.tri(c, b, a, col)


# ==========================================================
# A) الصحراء والمخيم
# ==========================================================

## خيمة شعر الماعز (بيت الشعر) ≈ 6×4 م، المقدمة مفتوحة نحو +z. الأعمدة والحبال والسجادة الداخلية.
static func goat_tent(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	# ملف المقطع (z, y): خلف الأرض ← جدار خلفي ← سنام ← حافة أمامية ← طرف الستارة المتدلية
	var prof := [Vector2(-1.95, 0.0), Vector2(-1.95, 0.95), Vector2(-0.4, 2.65), Vector2(1.2, 2.05), Vector2(2.15, 1.62), Vector2(2.2, 1.2)]
	var n := 13
	var rings: Array = []
	var cols: Array = []
	for i in n:
		var u := float(i) / (n - 1)
		var x := lerpf(-3.0, 3.0, u)
		# الأعمدة (u=0, .5, 1) ترفع السنام قمماً؛ وبينها يتهدّل القماش بعمق
		var pole := 0.5 + 0.5 * cos(u * TAU * 2.0)  # 1 عند الأعمدة
		var sag := (1.0 - pole) * 0.55
		var end_k := 1.0 - 0.3 * pow(absf(u - 0.5) * 2.0, 3.0)  # الأطراف تنزل
		var ring := PackedVector3Array()
		for k in prof.size():
			var pv: Vector2 = prof[k]
			var yy := pv.y
			if k == 2:
				yy = (pv.y - sag) * end_k
			elif k == 3:
				yy = (pv.y - sag * 0.6) * end_k
			elif k >= 4:
				yy = (pv.y - sag * 0.25) * end_k
			elif k == 1:
				yy = pv.y * end_k
			ring.append(Vector3(x, yy, pv.x))
		rings.append(ring)
	for i in n - 1:
		cols.append([HAIR, HAIR, HAIR_L, HAIR, HAIR, Color(0.42, 0.35, 0.4)][i % 6])
	# ترتيب الحلقات يجب أن يكون باتجاه ساعة من الأعلى؛ مقطعنا يسير من الخلف للأمام فنعكسه
	var rr: Array = []
	for ring in rings:
		var rv := PackedVector3Array()
		for k in range(ring.size() - 1, -1, -1):
			rv.append(ring[k])
		rr.append(rv)
	lp.loft(rr, cols, false, Color(0.09, 0.07, 0.07))
	# جانبا الخيمة (طيّات)
	for e in [0, n - 1]:
		var ring: PackedVector3Array = rings[e]
		var pts := []
		for k in ring.size():
			pts.append(ring[k])
		pts.append(Vector3(ring[ring.size() - 1].x, 0.0, ring[ring.size() - 1].z))
		pts.append(Vector3(ring[0].x, 0.0, ring[0].z))
		_cap(lp, pts, Color(0.14, 0.11, 0.1))
	# أعمدة الواجهة والوسط والخلف
	for xv in [-3.0, 0.0, 3.0]:
		var sag0 := 0.0
		_pole(lp, Vector3(xv * 0.97, 0, 2.05), 1.72 - sag0, 0.055)
		_pole(lp, Vector3(xv * 0.97, 0, -0.4), 2.7, 0.06)
	# خشب أفقي صغير خلف الواجهة (عارضة)
	# فرش داخلي: سجاد وقطع قماش
	var rug := Color(0.48, 0.16, 0.12)
	lp.box(Vector3(0.0, 0.03, 0.2), Vector3(4.6, 0.05, 2.4), Color(0.2, 0.1, 0.09), 0.0, 0.0)
	lp.box(Vector3(0.0, 0.058, 0.2), Vector3(4.2, 0.02, 2.0), rug, 0.0, 0.01)
	lp.box(Vector3(0.0, 0.07, 0.2), Vector3(3.2, 0.02, 1.2), Color(0.76, 0.52, 0.24), 0.0, 0.0)
	lp.box(Vector3(0.0, 0.08, 0.2), Vector3(2.6, 0.02, 0.8), Color(0.3, 0.2, 0.34), 0.0, 0.0)
	# وسادتان وصندوق خلفي
	lp.box(Vector3(-1.9, 0.18, -1.2), Vector3(0.7, 0.28, 0.5), Color(0.55, 0.3, 0.2), 0.3, 0.02)
	lp.box(Vector3(1.8, 0.14, -1.3), Vector3(0.9, 0.22, 0.4), Color(0.25, 0.3, 0.45), -0.2, 0.02)
	# حبال الشد إلى أوتاد على الأرض
	var peg_pts := [Vector3(-3.9, 0, 2.7), Vector3(-0.2, 0, 3.1), Vector3(3.9, 0, 2.7), Vector3(-4.3, 0, -0.5), Vector3(4.3, 0, -0.5), Vector3(-3.4, 0, -2.9), Vector3(0.2, 0, -3.0), Vector3(3.4, 0, -2.9)]
	var top_pts := [Vector3(-2.9, 1.3, 2.1), Vector3(0.0, 1.4, 2.15), Vector3(2.9, 1.3, 2.1), Vector3(-3.0, 1.7, -0.4), Vector3(3.0, 1.7, -0.4), Vector3(-2.9, 0.9, -1.9), Vector3(0.0, 1.0, -1.95), Vector3(2.9, 0.9, -1.9)]
	for i in peg_pts.size():
		_rod(lp, top_pts[i], peg_pts[i] + Vector3(0, 0.12, 0), 0.016, ROPE, 4)
		_bb(lp, peg_pts[i], Vector3(0.07, 0.2, 0.07), WOOD_D, r.randf() * 1.0, 0.0)
	lp.pop()


## حلقة أحجار وحطب: المصباح يضيفه المستدعي (الجمر ملوّن بدرجات النار 17–19).
static func fire_pit(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0, lit := true) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	_gshadow(lp, 0.1, 0.1, 0.95, 0.85)
	lp.lathe(Vector3.ZERO, [Vector2(0.62, 0.04), Vector2(0.0, 0.04)], 9, Color(0.13, 0.1, 0.1), Vector2.ONE, false)  # رماد
	var n := 9
	for i in n:
		var a := TAU * i / n + r.randf_range(-0.12, 0.12)
		var col: Color = [STONE, STONE_D, STONE_L][r.randi() % 3]
		_rock(lp, Vector3(cos(a) * 0.62, 0.1, sin(a) * 0.55), Vector3(0.17, 0.13, 0.15) * r.randf_range(0.9, 1.25), col, 5, 3, 0.2)
	# حطب متقاطع
	var wood := Color(0.30, 0.2, 0.14)
	for i in 3:
		var a := 0.5 + i * 2.1 + r.randf_range(-0.2, 0.2)
		var d := Vector3(cos(a), 0, sin(a))
		_rod(lp, d * 0.38 + Vector3(0, 0.11, 0), -d * 0.3 + Vector3(0, 0.2, 0) + Vector3(0, 0.0, 0), 0.055, wood, 5)
		lp.blob(d * 0.4 + Vector3(0, 0.11, 0), Vector3(0.05, 0.05, 0.05), Color(0.12, 0.09, 0.08), 4, 2, 0.1, 0.0)
	if lit:
		# جمر وشعلة صغيرة: ألوان دور النار
		lp.blob(Vector3(0, 0.16, 0), Vector3(0.22, 0.1, 0.2), COAL, 5, 3, 0.2, 0.02)
		lp.cone(Vector3(0, 0.15, 0), 0.42, 0.13, Color(1.0, 0.72, 0.2), 5)
		lp.cone(Vector3(0.05, 0.15, 0.03), 0.28, 0.08, Color(1.0, 0.92, 0.5), 4)
	lp.pop()


## بئر حجري بإطار خشبي وبكرة ودلو. الارتفاع الكلي ≈ 2.3 م.
static func stone_well(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	_gshadow(lp, 0.15, 0.2, 1.5, 1.3)
	# الحلقة: ثلاث طبقات من كتل حجرية متداخلة
	var tones := [STONE_D, STONE, STONE_L]
	var counts := [11, 11, 10]
	for c in 3:
		var n: int = counts[c]
		var off := 0.0 if c % 2 == 0 else PI / n
		for i in n:
			var a := TAU * i / n + off
			var col: Color = tones[(c + r.randi() % 2) % 3]
			var seg := TAU * 0.92 / n * 0.92
			lp.box(Vector3(cos(a) * 0.82, 0.16 + c * 0.3, sin(a) * 0.82), Vector3(0.52, 0.28, 0.4), col, -a + PI * 0.5 + r.randf_range(-0.05, 0.05), 0.02)
			if seg < 0.0:
				return
	# داخل البئر: ظلام
	lp.lathe(Vector3(0, 0.62, 0), [Vector2(0.66, 0.0), Vector2(0.0, 0.0)], 10, Color(0.04, 0.04, 0.06), Vector2.ONE, false)
	# قمة الحلقة (غطاء أفتح)
	for i in 12:
		var a := TAU * i / 12.0
		lp.box(Vector3(cos(a) * 0.8, 0.8, sin(a) * 0.8), Vector3(0.5, 0.1, 0.34), STONE_L, -a + PI * 0.5, 0.02)
	# الإطار: عمودان وعارضة وسقف صغير
	for sx in [-1.05, 1.05]:
		_rod(lp, Vector3(sx, 0.7, -0.25), Vector3(sx, 2.25, -0.25), 0.07, WOOD, 5)
		_rod(lp, Vector3(sx, 0.7, 0.45), Vector3(sx * 0.98, 2.1, 0.0), 0.05, WOOD_D, 4)  # سند مائل
	_bx(lp, Vector3(0, 2.2, -0.25), Vector3(2.4, 0.12, 0.14), WOOD_D)
	# سقف مسنَّم رفيع
	lp.plank(Vector3(0, 2.8, -0.25), Vector3(0, 2.38, 0.35), 2.5, 0.05, WOOD_D)
	lp.plank(Vector3(0, 2.8, -0.25), Vector3(0, 2.38, -0.85), 2.5, 0.05, WOOD)
	# بكرة وحبل ودلو
	var wm := CylinderMesh.new()
	wm.height = 0.12
	wm.top_radius = 0.17
	wm.bottom_radius = 0.17
	wm.radial_segments = 7
	lp.put(wm, Transform3D(Basis(Vector3(0, 0, 1), PI * 0.5), Vector3(0.0, 1.95, -0.25)), WOOD_L, 0.02)
	_rod(lp, Vector3(0.14, 1.95, -0.25), Vector3(0.14, 1.0, -0.25), 0.012, ROPE, 3)
	lp.cyl(Vector3(0.14, 0.82, -0.25), 0.26, 0.12, 0.15, WOOD, 7)
	lp.cyl(Vector3(0.14, 0.9, -0.25), 0.04, 0.155, 0.155, IRON, 7)
	lp.pop()


## معلف حجر بقاعدتين وماء داكن. 2.2 م.
static func trough(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	_gshadow(lp, 0.1, 0.15, 1.35, 0.7)
	_bb(lp, Vector3(-0.85, 0, 0), Vector3(0.28, 0.28, 0.55), STONE_D, 0.0)
	_bb(lp, Vector3(0.85, 0, 0), Vector3(0.28, 0.28, 0.55), STONE_D, 0.0)
	_bb(lp, Vector3(0, 0.28, 0.2), Vector3(2.2, 0.36, 0.12), STONE, 0.0, 0.025)   # الجدار الأمامي
	_bb(lp, Vector3(0, 0.28, -0.2), Vector3(2.2, 0.36, 0.12), STONE_L, 0.0, 0.025)
	_bb(lp, Vector3(-1.04, 0.28, 0), Vector3(0.12, 0.36, 0.52), STONE, 0.0)
	_bb(lp, Vector3(1.04, 0.28, 0), Vector3(0.12, 0.36, 0.52), STONE, 0.0)
	lp.box(Vector3(0, 0.54, 0), Vector3(2.0, 0.02, 0.3), Color(0.12, 0.16, 0.2), 0.0, 0.0)  # ماء/عمق داكن
	for i in 2:
		_rock(lp, Vector3(r.randf_range(-0.7, 0.7), 0.64, 0.2), Vector3(0.08, 0.04, 0.07), STONE_L)
	lp.pop()


## جدار حجر جاف (بلا ملاط) على المقطع a→b: أحجار غير منتظمة بدرجتين، الأعلى أفتح.
static func dry_stone_wall(lp: LowPoly, a: Vector3, b: Vector3, h := 0.9, seed := 0) -> void:
	var r := _rg(seed)
	var d := b - a
	var L := Vector2(d.x, d.z).length()
	if L < 0.2:
		return
	var dir := Vector3(d.x, 0, d.z) / L
	var nrm := Vector3(-dir.z, 0, dir.x)
	var yaw := atan2(-dir.z, dir.x)
	var rows := maxi(2, int(ceil(h / 0.27)))
	var depth := 0.5
	for row in rows:
		var t := float(row) / maxf(rows - 1, 1)
		var y := 0.0 + row * (h / rows)
		var pos := -r.randf() * 0.3 + (0.0 if row % 2 == 0 else 0.22)
		var tone_base := lerpf(0.0, 0.06, t)
		while pos < L:
			var w := r.randf_range(0.32, 0.62)
			var w2 := minf(w, L - pos + 0.1)
			if w2 < 0.12:
				break
			var cc := pos + w2 * 0.5
			var hh := (h / rows) * r.randf_range(0.95, 1.2)
			var col: Color = [STONE_D, STONE, STONE, STONE_L][r.randi() % 4]
			col = _tone(col, tone_base - 0.04)
			var ctr := a + dir * cc + nrm * r.randf_range(-0.03, 0.03) + Vector3(0, y + hh * 0.5 - (h / rows) * 0.05, 0)
			ctr.y = a.y + (b.y - a.y) * (cc / L) + y + hh * 0.5
			lp.box(ctr, Vector3(w2 * 0.96, hh, depth * r.randf_range(0.85, 1.0)), col, yaw + r.randf_range(-0.07, 0.07), 0.02)
			pos += w2
	# قطعة أحجار صغيرة على القمة وعند القاعدة
	var n_cap := int(L / 0.7)
	for i in n_cap:
		var t := r.randf()
		var ctr := a + d * t + Vector3(0, h + 0.03, 0)
		_rock(lp, ctr, Vector3(0.17, 0.1, 0.16), STONE_L if r.randf() < 0.6 else STONE, 5, 3, 0.25)


## سياج من أضلاع سعف النخل: أعواد قريبة مربوطة بحبلين وأوتاد.
static func palm_rib_fence(lp: LowPoly, a: Vector3, b: Vector3, h := 1.2, seed := 0) -> void:
	var r := _rg(seed)
	var d := b - a
	var L := Vector2(d.x, d.z).length()
	if L < 0.2:
		return
	var dir := Vector3(d.x, 0, d.z) / L
	var yaw := atan2(-dir.z, dir.x)
	var nrm := Vector3(-dir.z, 0, dir.x)
	var n := int(L / 0.13)
	var rib_cols := [Color(0.76, 0.62, 0.38), Color(0.68, 0.54, 0.32), Color(0.82, 0.69, 0.43)]
	for i in n:
		var t := float(i) / n
		var pos := a + d * t
		var hh := h * r.randf_range(0.88, 1.08)
		var lean := r.randf_range(-0.07, 0.07)
		var top := pos + Vector3(0, hh, 0) + nrm * lean
		_rod(lp, pos + Vector3(0, -0.02, 0) - nrm * lean * 0.3, top, 0.028, rib_cols[r.randi() % 3], 4)
	# أوتاد وحبال ربط
	var posts := maxi(2, int(L / 1.8) + 1)
	for i in posts:
		var t := float(i) / (posts - 1)
		var pos := a + d * t
		_rod(lp, pos + nrm * 0.07, pos + nrm * 0.07 + Vector3(0, h * 1.12, 0), 0.05, WOOD_D, 5)
	for yy in [0.28, 0.82]:
		lp.plank(a + Vector3(0, yy, 0) + nrm * 0.1, b + Vector3(0, yy, 0) + nrm * 0.1, 0.05, 0.05, ROPE if yy < 0.5 else WOOD)
	if yaw > 99.0:
		return


## سنط بمظلة مسطحة (الشجرة النموذجية في الصحراء). ارتفاعها ≈ 3.8 م.
static func acacia(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	_gshadow(lp, 0.9, 0.5, 2.2, 1.5)
	var trunk := Color(0.26, 0.19, 0.14)
	# جذع منحنٍ يتفرع
	var base := Vector3(0, 0, 0)
	var k1 := Vector3(0.15, 1.1, 0.05)
	var k2 := Vector3(-0.1, 2.1, -0.1)
	lp.cyl(base, 1.25, 0.2, 0.15, trunk, 6)
	_rod(lp, k1, k2, 0.12, trunk, 6)
	var tops := [Vector3(1.4, 3.0, 0.2), Vector3(-1.4, 2.9, 0.1), Vector3(0.1, 3.2, -1.0), Vector3(0.3, 2.95, 1.0)]
	for t in tops:
		_rod(lp, k2, t + Vector3(0, -0.15, 0), 0.07, trunk, 5)
	# مظلة: ثلاث طبقات من كتل مفلطحة (ظل / وسط / ضوء) كي تقرأ كحجوم
	for t in tops:
		var rx := r.randf_range(1.5, 1.9)
		lp.blob(t + Vector3(0, -0.05, 0), Vector3(rx, 0.42, rx * 0.8), LEAF_D, 6, 3, 0.18, 0.015)
	for t in tops:
		lp.blob(t + Vector3(0.05, 0.22, -0.05), Vector3(1.35, 0.36, 1.1), LEAF, 6, 3, 0.18, 0.015)
	for t in tops:
		lp.blob(t + Vector3(0.1, 0.5, -0.1), Vector3(0.9, 0.24, 0.72), LEAF_L, 5, 3, 0.15, 0.015)
	lp.pop()


## شجيرة شوكية جافة ≈ 0.7 م: كتل خضراء باهتة وسيقان.
static func shrub(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	_gshadow(lp, 0.12, 0.12, 0.7, 0.55)
	var n := r.randi_range(3, 5)
	for i in n:
		var a := TAU * i / n + r.randf() * 0.6
		var rad := r.randf_range(0.0, 0.3)
		var h := r.randf_range(0.28, 0.5)
		var col: Color = [LEAF, LEAF_L, Color(0.46, 0.46, 0.27)][r.randi() % 3]
		lp.blob(Vector3(cos(a) * rad, h * 0.6, sin(a) * rad), Vector3(0.27, h * 0.62, 0.26), col, 5, 3, 0.22, 0.015)
		_rod(lp, Vector3(cos(a) * rad * 0.4, 0, sin(a) * rad * 0.4), Vector3(cos(a) * rad, h * 0.45, sin(a) * rad), 0.012, WOOD_D, 3)
	lp.pop()


## مجموعة صخور: size = "s" | "m" | "l". حجر رئيسي كبير وأحجار صغيرة تتكئ عليه.
static func rock_cluster(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0, size := "m") -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	var tone := [Color(0.62, 0.54, 0.44), Color(0.54, 0.47, 0.4), Color(0.7, 0.6, 0.47)]
	var big := 0.5
	var med := 2
	var small := 3
	match size:
		"s":
			big = 0.3
			med = 1
			small = 2
		"l":
			big = 1.5
			med = 3
			small = 4
	_gshadow(lp, big * 0.5, big * 0.4, big * 1.6, big * 1.3)
	var main_col: Color = tone[r.randi() % 3]
	_rock(lp, Vector3(0, big * 0.42, 0), Vector3(big * 1.1, big * 0.55, big * 0.95), main_col, 7, 4, 0.28)
	# قمة أفتح: كتلة أصغر فوق الحجر الرئيسي كي تتدرج القيمة
	_rock(lp, Vector3(-big * 0.1, big * 0.78, -big * 0.05), Vector3(big * 0.7, big * 0.28, big * 0.6), _tone(main_col, 0.07), 6, 3, 0.25)
	for i in med:
		var a := r.randf() * TAU
		var rr := big * r.randf_range(1.0, 1.5)
		var rs := big * r.randf_range(0.35, 0.6)
		_rock(lp, Vector3(cos(a) * rr, rs * 0.45, sin(a) * rr * 0.8), Vector3(rs, rs * 0.7, rs * 0.85), tone[r.randi() % 3], 6, 3, 0.26)
	for i in small:
		var a := r.randf() * TAU
		var rr := big * r.randf_range(1.2, 2.2)
		var rs := big * r.randf_range(0.1, 0.2) + 0.04
		_rock(lp, Vector3(cos(a) * rr, rs * 0.4, sin(a) * rr * 0.8), Vector3(rs, rs * 0.7, rs), tone[r.randi() % 3], 5, 3, 0.25)
	lp.pop()


## واجهة صخرية ضخمة بعرض ≈ 12 م وارتفاع حتى 6.5 م، فيها شق داكن مدخلاً للمغارة عند x=0.
## طبقات رسوبية بألوان متناوبة تمتد عبر الواجهة كلها (قراءة قوية من بعيد).
static func cliff_outcrop(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0, crack := true) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	var strata := [Color(0.52, 0.44, 0.37), Color(0.62, 0.52, 0.42), Color(0.47, 0.4, 0.35), Color(0.7, 0.59, 0.46)]
	var ys := [0.0, 1.1, 2.0, 3.2, 4.1, 5.2, 6.0, 7.0]
	var cols := []
	for i in ys.size() - 1:
		cols.append(strata[i % 4])
	# أعمدة صخرية جنباً إلى جنب (فجوة في المنتصف للشق)
	var xs := [-5.6, -4.4, -3.2, -2.1, -1.0, 1.0, 2.1, 3.2, 4.4, 5.6]
	if not crack:
		xs = [-5.6, -4.4, -3.2, -2.1, -1.0, 0.0, 1.0, 2.1, 3.2, 4.4, 5.6]
	for i in xs.size():
		var x: float = xs[i]
		var edge := absf(x) / 5.6
		var hh := lerpf(6.2, 3.0, pow(edge, 1.3)) + r.randf_range(-0.5, 0.5)
		if crack and absf(x) < 1.5:
			hh = r.randf_range(4.4, 5.4)
		var prof := []
		var rad := r.randf_range(0.95, 1.25)
		var bulge := r.randf_range(-0.2, 0.2)
		for k in ys.size():
			if ys[k] >= hh:
				prof.append(Vector2(rad * (0.62 + bulge * 0.1), hh))
				break
			var tt: float = ys[k] / 7.0
			prof.append(Vector2(rad * (1.0 - 0.22 * tt + (0.1 if k % 2 == 1 else 0.0)), ys[k]))
		if prof.size() < 2:
			continue
		var z := r.randf_range(-0.5, 0.5) + 0.8 * edge * edge * 1.6
		lp.lathe(Vector3(x, 0, z), prof, 6, cols, Vector2(1.0, 0.9), true, r.randf() * 1.0)
	# كتلة خلفية تسد الفراغ وتعطي كتلة داكنة خلف الأعمدة
	lp.box(Vector3(0, 2.6, -1.9), Vector3(11.5, 5.2, 2.2), Color(0.4, 0.34, 0.3), 0.0, 0.01)
	lp.box(Vector3(0, 6.1, -1.4), Vector3(8, 1.2, 1.6), Color(0.5, 0.43, 0.37), 0.0, 0.01)
	if crack:
		# الشق: خلفية سوداء عميقة وعتبة صخرية وأحجار متساقطة
		lp.box(Vector3(0, 1.5, -0.7), Vector3(1.9, 3.0, 2.0), DARK, 0.0, 0.0)
		lp.box(Vector3(0, 1.8, -1.9), Vector3(2.4, 3.6, 1.0), Color(0.03, 0.03, 0.04), 0.0, 0.0)
		# عتبة: كتلتان مائلتان تتلاقيان فوق الشق (قوس خشن)
		_rock(lp, Vector3(-0.85, 3.2, 0.15), Vector3(0.95, 0.5, 0.9), strata[2], 6, 3, 0.2)
		_rock(lp, Vector3(0.85, 3.15, 0.1), Vector3(0.95, 0.5, 0.9), strata[0], 6, 3, 0.2)
		_rock(lp, Vector3(0, 3.45, 0.0), Vector3(0.9, 0.42, 0.85), strata[3], 6, 3, 0.2)
		# أرض الشق: عتبة مظلمة
		lp.box(Vector3(0, 0.05, 0.5), Vector3(2.0, 0.1, 1.2), Color(0.16, 0.13, 0.12), 0.0, 0.0)
	# أنقاض أمام الواجهة
	for i in 7:
		var x := r.randf_range(-6.2, 6.2)
		if crack and absf(x) < 1.6:
			x += 2.2 * signf(x if x != 0 else 1.0)
		var rs := r.randf_range(0.2, 0.55)
		_rock(lp, Vector3(x, rs * 0.4, r.randf_range(0.7, 1.7)), Vector3(rs * 1.2, rs * 0.7, rs), strata[r.randi() % 4], 6, 3, 0.28)
	lp.pop()


## نخلة تمر ≈ 4.8 م: جذع بحلقات وتاج من سعف مقوَّس وعناقيد تمر.
static func date_palm(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	_gshadow(lp, 1.0, 0.5, 2.0, 1.3)
	var lean := Vector3(r.randf_range(-0.5, 0.5), 0, r.randf_range(-0.3, 0.3))
	var segs := 9
	var h := 4.3
	var prev := Vector3.ZERO
	for i in segs:
		var t := float(i + 1) / segs
		var cur := Vector3(lean.x * t * t, h * t, lean.z * t * t)
		var rad := lerpf(0.2, 0.13, t)
		var col := Color(0.42, 0.32, 0.24) if i % 2 == 0 else Color(0.34, 0.26, 0.2)
		_rod(lp, prev, cur, rad, col, 6)
		prev = cur
	var top := prev
	# عناقيد تمر
	for i in 3:
		var a := r.randf() * TAU
		lp.blob(top + Vector3(cos(a) * 0.3, -0.25, sin(a) * 0.3), Vector3(0.14, 0.2, 0.14), Color(0.74, 0.42, 0.16), 5, 3, 0.15, 0.015)
	# سعف: 10 سعفات من ثلاثة أجزاء مقوّسة
	var n := 11
	for i in n:
		var a := TAU * i / n + r.randf_range(-0.12, 0.12)
		var dir := Vector3(cos(a), 0, sin(a))
		var len_ := r.randf_range(2.1, 2.7)
		var up := 0.5 if i % 2 == 0 else 0.15
		var p0 := top + Vector3(0, 0.05, 0)
		var p1 := p0 + dir * len_ * 0.35 + Vector3(0, up + 0.45, 0)
		var p2 := p0 + dir * len_ * 0.7 + Vector3(0, up + 0.5, 0)
		var p3 := p0 + dir * len_ + Vector3(0, up - 0.25, 0)
		var fc := LEAF if i % 3 else LEAF_D
		lp.plank(p0, p1, 0.2, 0.04, fc, 0.0)
		lp.plank(p1, p2, 0.42, 0.04, _tone(fc, 0.05), 0.0)
		lp.plank(p2, p3, 0.34, 0.04, LEAF_L if i % 2 == 0 else fc, 0.0)
		# سعيفات جانبية قصيرة تعطي ريشة
		for q in 2:
			var m := p1.lerp(p3, 0.3 + q * 0.35)
			lp.plank(m, m + dir.rotated(Vector3.UP, 0.7) * 0.5 + Vector3(0, -0.15, 0), 0.12, 0.03, fc)
			lp.plank(m, m + dir.rotated(Vector3.UP, -0.7) * 0.5 + Vector3(0, -0.15, 0), 0.12, 0.03, fc)
	lp.pop()


## حافة نبع: حلقة أحجار ووحل داكن وقصب. نصف القطر rx×rz؛ الماء يضيفه المستدعي عند y≈0.06.
static func spring_pool(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0, rx := 2.2, rz := 1.6) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	# وحل مبلل حول الحافة، ثم قاع الحوض
	lp.lathe(Vector3.ZERO, [Vector2(1.0, 0.02), Vector2(0.0, 0.02)], 14, Color(0.3, 0.22, 0.15), Vector2(rx * 1.35, rz * 1.4), false)
	lp.lathe(Vector3(0, -0.05, 0), [Vector2(1.0, 0.0), Vector2(0.0, 0.0)], 14, Color(0.10, 0.14, 0.15), Vector2(rx * 0.95, rz * 0.95), false)
	var n := 16
	for i in n:
		var a := TAU * i / n + r.randf_range(-0.08, 0.08)
		var sz := r.randf_range(0.2, 0.34)
		var col: Color = [STONE, STONE_D, STONE_L][r.randi() % 3]
		_rock(lp, Vector3(cos(a) * rx, sz * 0.35, sin(a) * rz), Vector3(sz * 1.2, sz * 0.65, sz), col, 6, 3, 0.24)
	# قصب وبردي عند طرف الحوض
	for i in 14:
		var a := r.randf_range(0.2, 2.6) + PI
		var rr := r.randf_range(0.95, 1.2)
		var base := Vector3(cos(a) * rx * rr, 0, sin(a) * rz * rr)
		var hh := r.randf_range(0.8, 1.5)
		_rod(lp, base, base + Vector3(r.randf_range(-0.2, 0.2), hh, r.randf_range(-0.2, 0.2)), 0.015, LEAF if r.randf() < 0.6 else LEAF_L, 3)
	lp.pop()


## خرج السرج: كيسان مخططان فوق بطانية ملفوفة.
static func saddle_bags(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	_gshadow(lp, 0.1, 0.1, 0.7, 0.5)
	var stripes := [RED, OCHRE, Color(0.2, 0.17, 0.3), Color(0.82, 0.74, 0.6)]
	for side in [-1.0, 1.0]:
		var x: float = side * 0.3
		lp.box(Vector3(x, 0.22, 0.0), Vector3(0.44, 0.4, 0.3), stripes[0] if side < 0 else stripes[2], r.randf_range(-0.2, 0.2), 0.015)
		for k in 3:
			lp.box(Vector3(x, 0.1 + k * 0.12, 0.155), Vector3(0.44, 0.06, 0.02), stripes[(k + 1) % 4], 0.0, 0.0)
		lp.box(Vector3(x, 0.45, 0.0), Vector3(0.38, 0.05, 0.26), _tone(stripes[0], 0.05), 0.0, 0.01)
	# حزام ينتقل بين الكيسين وبطانية ملفوفة فوقهما
	lp.box(Vector3(0, 0.45, 0), Vector3(0.7, 0.06, 0.1), WOOD_D, 0.0, 0.0)
	var m := CylinderMesh.new()
	m.height = 0.7
	m.top_radius = 0.1
	m.bottom_radius = 0.1
	m.radial_segments = 7
	lp.put(m, Transform3D(Basis(Vector3(0, 0, 1), PI * 0.5), Vector3(0, 0.56, 0)), Color(0.62, 0.5, 0.34), 0.02)
	lp.pop()


## جرّة ماء فخارية ≈ 0.8 م (جسم بطني، رقبة، حافة، شريط داكن).
static func water_jar(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	lp.push(p, yaw, s)
	_gshadow(lp, 0.08, 0.1, 0.4, 0.34)
	var prof := [Vector2(0.1, 0.0), Vector2(0.24, 0.12), Vector2(0.34, 0.34), Vector2(0.3, 0.52), Vector2(0.15, 0.68), Vector2(0.14, 0.74), Vector2(0.2, 0.8)]
	var cols := [CLAY, CLAY, CLAY_D, CLAY, CLAY, CLAY_D]
	lp.lathe(Vector3.ZERO, prof, 8, cols, Vector2.ONE, false)
	lp.lathe(Vector3(0, 0.79, 0), [Vector2(0.2, 0.0), Vector2(0.12, -0.03), Vector2(0.0, -0.03)], 8, Color(0.08, 0.06, 0.05), Vector2.ONE, false)
	# مقبضان
	for sd in [-1.0, 1.0]:
		_rod(lp, Vector3(sd * 0.16, 0.66, 0), Vector3(sd * 0.3, 0.5, 0), 0.025, CLAY_D, 4)
	# حلقة قاعدة
	lp.lathe(Vector3.ZERO, [Vector2(0.14, 0.0), Vector2(0.14, 0.04)], 8, CLAY_D, Vector2.ONE, false)
	lp.pop()


## خروف ≈ 0.9 م طولاً: صوف كريمي (كتلة وانتفاخات)، رأس وأرجل داكنة. الوجه نحو +z. stubborn: وجه أسود وطوق أحمر وقرون.
## كل خروف يُبنى في LowPoly مستقل كي يحرّكه المستدعي.
static func sheep_mesh(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, stubborn := false, seed := 0) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	var dark := Color(0.2, 0.15, 0.13) if not stubborn else Color(0.1, 0.08, 0.08)
	var wool := WOOL if not stubborn else Color("d8cca8")
	lp.blob(Vector3(0, 0.5, 0), Vector3(0.28, 0.27, 0.43), wool, 6, 3, 0.12, 0.015)
	lp.blob(Vector3(0.12, 0.62, 0.12), Vector3(0.2, 0.17, 0.22), wool, 5, 3, 0.15, 0.015)
	lp.blob(Vector3(-0.12, 0.6, -0.1), Vector3(0.2, 0.17, 0.22), _tone(wool, -0.04), 5, 3, 0.15, 0.015)
	lp.blob(Vector3(0.0, 0.46, -0.38), Vector3(0.14, 0.14, 0.12), wool, 5, 3, 0.1, 0.015)  # ذيل
	# عنق ورأس
	lp.blob(Vector3(0, 0.56, 0.38), Vector3(0.13, 0.15, 0.17), wool, 5, 3, 0.1, 0.015)
	lp.blob(Vector3(0, 0.55, 0.58), Vector3(0.095, 0.11, 0.15), dark, 5, 3, 0.1, 0.01)
	lp.box(Vector3(0.1, 0.62, 0.52), Vector3(0.1, 0.03, 0.06), dark, 0.4, 0.0)  # أذنان
	lp.box(Vector3(-0.1, 0.62, 0.52), Vector3(0.1, 0.03, 0.06), dark, -0.4, 0.0)
	for sx in [-1.0, 1.0]:
		for sz in [-0.26, 0.28]:
			lp.box(Vector3(sx * 0.12, 0.15, sz), Vector3(0.06, 0.3, 0.06), dark, 0.0, 0.0)
	if stubborn:
		lp.cyl(Vector3(0, 0.45, 0.4), 0.06, 0.14, 0.14, RED, 6)  # طوق
		for sx in [-1.0, 1.0]:
			_rod(lp, Vector3(sx * 0.07, 0.64, 0.56), Vector3(sx * 0.16, 0.72, 0.5), 0.025, Color("c8b394"), 4)
			_rod(lp, Vector3(sx * 0.16, 0.72, 0.5), Vector3(sx * 0.17, 0.66, 0.42), 0.022, Color("c8b394"), 4)
	if r.randf() < 0.0:
		return
	lp.pop()


## كلب قرية ≈ 0.75 م طولاً (لون رملي، سرج داكن، أذنان مدببتان، ذيل مرفوع).
static func dog(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	var fur := Color(0.72, 0.52, 0.32)
	var fur_d := Color(0.46, 0.32, 0.22)
	lp.blob(Vector3(0, 0.38, -0.05), Vector3(0.13, 0.15, 0.34), fur, 6, 3, 0.1, 0.015)
	lp.blob(Vector3(0, 0.44, 0.18), Vector3(0.14, 0.18, 0.2), fur, 6, 3, 0.1, 0.015)  # صدر
	lp.blob(Vector3(0, 0.45, -0.02), Vector3(0.11, 0.08, 0.3), fur_d, 5, 3, 0.1, 0.012)  # سرج
	lp.blob(Vector3(0, 0.56, 0.4), Vector3(0.1, 0.1, 0.12), fur, 5, 3, 0.1, 0.012)
	lp.box(Vector3(0, 0.52, 0.54), Vector3(0.09, 0.08, 0.16), Color(0.6, 0.43, 0.28), 0.0, 0.01)  # خطم
	lp.box(Vector3(0, 0.54, 0.62), Vector3(0.05, 0.04, 0.03), Color(0.08, 0.06, 0.06), 0.0, 0.0)
	for sx in [-1.0, 1.0]:
		lp.cone(Vector3(sx * 0.07, 0.6, 0.38), 0.14, 0.045, fur_d, 3)
		for sz in [-0.26, 0.2]:
			_rod(lp, Vector3(sx * 0.07, 0.3, sz), Vector3(sx * 0.07, 0.0, sz + 0.02), 0.032, fur, 4)
	_rod(lp, Vector3(0, 0.42, -0.36), Vector3(0, 0.62, -0.5), 0.03, fur_d, 4)
	_rod(lp, Vector3(0, 0.62, -0.5), Vector3(0, 0.74, -0.46), 0.025, fur_d, 4)
	if r.randf() < 0.0:
		return
	lp.pop()


## شخص عام (دمية مكان): look = {robe: Color, head: "turban"|"scarf"|"hijab"|"none", beard: bool, height: float, staff: bool, skin: Color, trim: Color}
static func person(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, look := {}) -> void:
	var robe: Color = look.get("robe", Color("c8b394"))
	var head: String = look.get("head", "turban")
	var beard: bool = look.get("beard", false)
	var hgt: float = look.get("height", 1.72)
	var staff: bool = look.get("staff", false)
	var skin: Color = look.get("skin", SKIN)
	var trim: Color = look.get("trim", Color("ece2c0"))
	var k := hgt / 1.72
	lp.push(p, yaw, s)
	# قدمان
	lp.box(Vector3(-0.09, 0.03, 0.05), Vector3(0.12, 0.06, 0.22), Color(0.2, 0.14, 0.1), 0.0, 0.0)
	lp.box(Vector3(0.09, 0.03, 0.05), Vector3(0.12, 0.06, 0.22), Color(0.2, 0.14, 0.1), 0.0, 0.0)
	# ثوب
	var prof := [Vector2(0.27, 0.05), Vector2(0.25, 0.5 * k), Vector2(0.21, 0.98 * k), Vector2(0.2, 1.22 * k), Vector2(0.13, 1.34 * k)]
	lp.lathe(Vector3.ZERO, prof, 7, [_tone(robe, -0.1), robe, robe, _tone(robe, 0.04)], Vector2(1.0, 0.8), false)
	lp.lathe(Vector3(0, 0.05, 0), [Vector2(0.27, 0.0), Vector2(0.27, 0.08)], 7, trim.darkened(0.2), Vector2(1.0, 0.8), false)
	lp.blob(Vector3(0, 1.28 * k, 0), Vector3(0.25, 0.1, 0.15), _tone(robe, 0.03), 6, 2, 0.05, 0.01)  # كتفان
	# ذراعان ويدان
	for sx in [-1.0, 1.0]:
		_rod(lp, Vector3(sx * 0.23, 1.26 * k, 0), Vector3(sx * 0.27, 0.8 * k, 0.1), 0.05, _tone(robe, -0.05), 5)
		lp.blob(Vector3(sx * 0.27, 0.77 * k, 0.11), Vector3(0.045, 0.05, 0.045), skin, 4, 2, 0.05, 0.0)
	# رأس
	lp.blob(Vector3(0, 1.5 * k, 0), Vector3(0.105, 0.125, 0.11), skin, 6, 4, 0.05, 0.01)
	lp.box(Vector3(0, 1.5 * k, 0.1), Vector3(0.025, 0.04, 0.03), _tone(skin, -0.05), 0.0, 0.0)  # أنف
	if beard:
		lp.blob(Vector3(0, 1.41 * k, 0.05), Vector3(0.085, 0.11, 0.07), Color(0.12, 0.1, 0.1), 5, 3, 0.1, 0.01)
	match head:
		"turban":
			lp.lathe(Vector3(0, 1.55 * k, 0), [Vector2(0.125, 0.0), Vector2(0.15, 0.06), Vector2(0.14, 0.14), Vector2(0.08, 0.19), Vector2(0.0, 0.2)], 7, [trim, _tone(trim, -0.08), trim, _tone(trim, -0.05)], Vector2.ONE, true)
		"scarf":
			lp.blob(Vector3(0, 1.56 * k, -0.01), Vector3(0.13, 0.1, 0.13), trim, 6, 3, 0.05, 0.01)
			lp.plank(Vector3(0, 1.56 * k, -0.1), Vector3(0, 1.2 * k, -0.17), 0.24, 0.04, _tone(trim, -0.06))
			lp.box(Vector3(0, 1.62 * k, 0.0), Vector3(0.27, 0.035, 0.12), _tone(HAIR_L, 0.0), 0.0, 0.0)  # عقال
		"hijab":
			lp.blob(Vector3(0, 1.54 * k, -0.02), Vector3(0.135, 0.14, 0.13), trim, 6, 3, 0.05, 0.01)
			lp.lathe(Vector3(0, 1.0 * k, 0), [Vector2(0.17, 0.0), Vector2(0.24, 0.3 * k), Vector2(0.15, 0.46 * k)], 7, trim, Vector2(1.0, 0.8), false)
			lp.blob(Vector3(0, 1.5 * k, 0.07), Vector3(0.075, 0.095, 0.05), skin, 5, 3, 0.04, 0.0)
		_:
			lp.blob(Vector3(0, 1.58 * k, -0.02), Vector3(0.11, 0.08, 0.11), Color(0.14, 0.1, 0.09), 5, 3, 0.05, 0.01)
	if staff:
		_rod(lp, Vector3(0.34, 0, 0.12), Vector3(0.34, 1.78 * k, 0.12), 0.022, WOOD, 4)
		_rod(lp, Vector3(0.34, 1.78 * k, 0.12), Vector3(0.28, 1.84 * k, 0.12), 0.02, WOOD, 4)
	lp.pop()


# ==========================================================
# B) المغارة
# ==========================================================

## عمود مكسور: قاعدة، جذع بأوجه، قمة متشظية، وقطعة ساقطة بجانبه. h = ارتفاع الجذع المتبقي.
static func broken_column(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0, h := 1.9) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	_gshadow(lp, 0.3, 0.3, 1.1, 0.9)
	_bb(lp, Vector3.ZERO, Vector3(1.05, 0.22, 1.05), STONE_D, 0.1, 0.02)
	lp.lathe(Vector3(0, 0.22, 0), [Vector2(0.5, 0.0), Vector2(0.46, 0.12)], 8, STONE, Vector2.ONE, false)
	# جذع: حلقتان ثم قمة متشظية
	var seg := 8
	var rings: Array = []
	var ys := [0.34, 0.34 + h * 0.5]
	var rad := [0.4, 0.37]
	for k in ys.size():
		var ring := PackedVector3Array()
		for j in seg:
			var a := TAU * j / seg
			ring.append(Vector3(cos(a) * rad[k], ys[k], sin(a) * rad[k]))
		rings.append(ring)
	var top := PackedVector3Array()
	var ctr := Vector3.ZERO
	for j in seg:
		var a := TAU * j / seg
		var y := 0.34 + h + r.randf_range(-0.28, 0.28) + 0.2 * cos(a - 0.8)
		var v := Vector3(cos(a) * 0.35, y, sin(a) * 0.35)
		top.append(v)
		ctr += v
	rings.append(top)
	lp.loft(rings, [STONE_L, STONE])
	ctr /= seg
	for j in seg:
		lp.tri(ctr + Vector3(0, -0.05, 0), top[(j + 1) % seg], top[j], STONE_L if j % 2 == 0 else STONE)
	# أسطوانة ساقطة وكسر
	var dm := CylinderMesh.new()
	dm.height = 1.2
	dm.top_radius = 0.34
	dm.bottom_radius = 0.34
	dm.radial_segments = 8
	dm.rings = 0
	lp.put(dm, Transform3D(Basis(Vector3.UP, 0.7) * Basis(Vector3(0, 0, 1), PI * 0.5), Vector3(1.15, 0.36, 0.7)), STONE, 0.02)
	_rock(lp, Vector3(-0.8, 0.14, 0.7), Vector3(0.28, 0.16, 0.22), STONE_D)
	_rock(lp, Vector3(0.6, 0.1, 1.05), Vector3(0.18, 0.1, 0.15), STONE_L)
	lp.pop()


## تمثال الأب: رجل حجري واقف ≈ 2.2 م على قاعدة. seed%3 يغير الزي: 0 رداء وعمامة، 1 كلافة ونمس ملكي، 2 ثوب وغطاء رأس وعصا.
static func father_statue(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	var r := _rg(seed)
	var kind := seed % 3
	lp.push(p, yaw, s)
	_gshadow(lp, 0.2, 0.3, 0.9, 0.8)
	var st := STONE
	var st_d := STONE_D
	var st_l := STONE_L
	# قاعدة بدرجتين
	_bb(lp, Vector3.ZERO, Vector3(1.1, 0.16, 1.0), st_d, 0.0, 0.02)
	_bb(lp, Vector3(0, 0.16, 0), Vector3(0.82, 0.26, 0.74), st, 0.0, 0.02)
	var y0 := 0.42
	match kind:
		1:
			# كلافة قصيرة، صدر عارٍ
			lp.lathe(Vector3(0, y0, 0), [Vector2(0.2, 0.0), Vector2(0.24, 0.35), Vector2(0.2, 0.6)], 6, [st, st_d], Vector2(1, 0.8), false)
			for sx in [-1.0, 1.0]:
				_rod(lp, Vector3(sx * 0.09, y0 + 0.02, 0), Vector3(sx * 0.1, y0 + 0.05, 0.01), 0.07, st, 5)
			lp.lathe(Vector3(0, y0 + 0.6, 0), [Vector2(0.2, 0.0), Vector2(0.26, 0.25), Vector2(0.28, 0.5), Vector2(0.22, 0.7)], 6, [st_l, st, st_l], Vector2(1, 0.7), false)
		_:
			lp.lathe(Vector3(0, y0, 0), [Vector2(0.26, 0.0), Vector2(0.27, 0.45), Vector2(0.24, 0.95), Vector2(0.23, 1.1)], 7, [st_d, st, st], Vector2(1, 0.8), false)
			lp.lathe(Vector3(0, y0 + 1.1, 0), [Vector2(0.23, 0.0), Vector2(0.29, 0.2), Vector2(0.3, 0.42), Vector2(0.2, 0.55)], 7, [st, st_l, st_l], Vector2(1, 0.75), false)
	var shoulder := y0 + 1.62
	# ذراعان: اليسرى على الصدر، اليمنى تحمل عصا
	_rod(lp, Vector3(-0.3, shoulder, 0), Vector3(-0.28, y0 + 1.0, 0.1), 0.065, st, 5)
	_rod(lp, Vector3(0.3, shoulder, 0), Vector3(0.3, y0 + 1.15, 0.12), 0.065, st, 5)
	lp.blob(Vector3(-0.27, y0 + 0.95, 0.12), Vector3(0.06, 0.06, 0.06), st_l, 4, 2, 0.1, 0.01)
	lp.blob(Vector3(0.3, y0 + 1.12, 0.14), Vector3(0.06, 0.06, 0.06), st_l, 4, 2, 0.1, 0.01)
	if kind != 0:
		_rod(lp, Vector3(0.3, 0.2, 0.14), Vector3(0.3, y0 + 2.0, 0.14), 0.03, st_d, 5)
	if kind == 0:
		lp.box(Vector3(-0.27, y0 + 1.2, 0.2), Vector3(0.1, 0.1, 0.34), st_l, 0.3, 0.01)  # لفافة
	# رأس
	lp.blob(Vector3(0, shoulder + 0.28, 0), Vector3(0.14, 0.17, 0.15), st_l, 6, 4, 0.06, 0.015)
	lp.box(Vector3(0, shoulder + 0.26, 0.14), Vector3(0.04, 0.07, 0.05), st, 0.0, 0.01)
	lp.box(Vector3(0, shoulder + 0.4, 0.13), Vector3(0.2, 0.02, 0.04), st_d, 0.0, 0.0)  # حاجب
	match kind:
		0:  # عمامة
			lp.lathe(Vector3(0, shoulder + 0.35, 0), [Vector2(0.15, 0.0), Vector2(0.19, 0.08), Vector2(0.18, 0.2), Vector2(0.1, 0.25), Vector2(0.0, 0.26)], 7, [st, st_l, st], Vector2.ONE, true)
			lp.blob(Vector3(0, shoulder + 0.15, 0.09), Vector3(0.1, 0.1, 0.06), st_d, 5, 3, 0.1, 0.01)  # لحية
		1:  # نمس مصري
			lp.box(Vector3(0, shoulder + 0.4, -0.02), Vector3(0.34, 0.06, 0.3), st_l, 0.0, 0.01)
			lp.box(Vector3(-0.19, shoulder + 0.17, 0.0), Vector3(0.08, 0.5, 0.26), st, 0.0, 0.01)
			lp.box(Vector3(0.19, shoulder + 0.17, 0.0), Vector3(0.08, 0.5, 0.26), st, 0.0, 0.01)
			lp.box(Vector3(0, shoulder + 0.25, -0.2), Vector3(0.3, 0.6, 0.1), st_d, 0.0, 0.01)
		_:  # غطاء رأس وعصا
			lp.blob(Vector3(0, shoulder + 0.36, -0.02), Vector3(0.17, 0.11, 0.17), st_l, 6, 3, 0.06, 0.01)
			lp.plank(Vector3(0, shoulder + 0.34, -0.16), Vector3(0, shoulder - 0.2, -0.25), 0.3, 0.04, st)
			lp.blob(Vector3(0, shoulder + 0.14, 0.09), Vector3(0.07, 0.09, 0.05), st_d, 5, 3, 0.1, 0.01)
	if r.randf() < 0.0:
		return
	lp.pop()


## مجمرة حديدية على ثلاث قوائم ≈ 1.2 م (الجمر والشعلة بألوان النار؛ الضوء يضيفه المستدعي).
static func brazier(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0, lit := true) -> void:
	lp.push(p, yaw, s)
	_gshadow(lp, 0.1, 0.12, 0.6, 0.5)
	for i in 3:
		var a := TAU * i / 3.0 + 0.4
		_rod(lp, Vector3(cos(a) * 0.32, 0.0, sin(a) * 0.32), Vector3(cos(a) * 0.14, 0.75, sin(a) * 0.14), 0.035, IRON, 4)
	lp.lathe(Vector3(0, 0.72, 0), [Vector2(0.12, 0.0), Vector2(0.26, 0.12), Vector2(0.34, 0.28), Vector2(0.36, 0.32)], 8, [Color(0.3, 0.27, 0.27), Color(0.36, 0.33, 0.32), Color(0.28, 0.26, 0.26)], Vector2.ONE, false)
	lp.lathe(Vector3(0, 1.0, 0), [Vector2(0.34, 0.0), Vector2(0.0, 0.0)], 8, Color(0.5, 0.22, 0.1), Vector2.ONE, false)
	if lit:
		lp.blob(Vector3(0, 1.02, 0), Vector3(0.28, 0.1, 0.28), COAL, 6, 3, 0.2, 0.02)
		lp.cone(Vector3(0, 1.05, 0), 0.55, 0.2, Color(1.0, 0.72, 0.2), 6)
		lp.cone(Vector3(0.04, 1.06, 0.02), 0.4, 0.11, Color(1.0, 0.92, 0.5), 5)
	lp.pop()


## صندوق كنز على مصطبة بدرجتين: غطاء مقوّس، أشرطة ذهبية، عملات متناثرة.
static func chest_on_plinth(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	_gshadow(lp, 0.1, 0.2, 1.2, 0.9)
	_bb(lp, Vector3.ZERO, Vector3(2.0, 0.18, 1.5), STONE_D, 0.0, 0.02)
	_bb(lp, Vector3(0, 0.18, -0.05), Vector3(1.5, 0.2, 1.1), STONE, 0.0, 0.02)
	var by := 0.38
	_bb(lp, Vector3(0, by, 0), Vector3(0.95, 0.38, 0.55), WOOD, 0.0, 0.02)
	# غطاء مقوّس (نصف أسطوانة) من حلقات قوس مفتوح على طول x
	var rings: Array = []
	var n := 7
	for i in 2:
		var x := -0.475 if i == 0 else 0.475
		var ring := PackedVector3Array()
		for j in n:
			var a := PI * float(j) / (n - 1)
			ring.append(Vector3(x, by + 0.38 + sin(a) * 0.2, -cos(a) * 0.275))
		rings.append(ring)
	lp.loft(rings, WOOD_L, false, WOOD_D)
	for i in 3:
		var x := -0.34 + i * 0.34
		lp.box(Vector3(x, by + 0.2, 0.28), Vector3(0.07, 0.4, 0.03), GOLD, 0.0, 0.0)
		lp.box(Vector3(x, by + 0.58, 0.0), Vector3(0.07, 0.04, 0.58), GOLD, 0.0, 0.0)
	lp.box(Vector3(0, by + 0.35, 0.29), Vector3(0.12, 0.14, 0.04), Color(0.95, 0.8, 0.35), 0.0, 0.0)
	for i in 6:
		var a := r.randf() * TAU
		lp.cyl(Vector3(cos(a) * 0.35, 0.38 + (0.02 if i > 3 else 0.0), 0.5 + sin(a) * 0.12), 0.025, 0.045, 0.045, GOLD, 6)
	lp.pop()


## كومة ركام: صخور وبلاطات مكسورة وقطعة عمود. radius تقريبي ≈ 1.2 م.
static func rubble_pile(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	_gshadow(lp, 0.3, 0.3, 1.4, 1.1)
	var cols := [STONE, STONE_D, STONE_L]
	for i in 4:
		var a := TAU * i / 4.0 + r.randf() * 0.7
		_rock(lp, Vector3(cos(a) * 0.55, 0.2, sin(a) * 0.5), Vector3(0.38, 0.26, 0.34) * r.randf_range(0.8, 1.2), cols[r.randi() % 3], 6, 3, 0.28)
	for i in 5:
		var a := r.randf() * TAU
		var rr := r.randf_range(0.1, 0.5)
		_rock(lp, Vector3(cos(a) * rr, 0.42 + r.randf() * 0.1, sin(a) * rr), Vector3(0.3, 0.2, 0.26) * r.randf_range(0.7, 1.1), cols[r.randi() % 3], 6, 3, 0.3)
	_rock(lp, Vector3(0.05, 0.66, 0), Vector3(0.24, 0.17, 0.2), STONE_L, 5, 3, 0.3)
	for i in 4:  # بلاطات مكسورة
		var a := r.randf() * TAU
		lp.box(Vector3(cos(a) * 0.95, 0.06, sin(a) * 0.8), Vector3(0.45, 0.1, 0.32), cols[r.randi() % 3], r.randf() * TAU, 0.02)
	for i in 6:
		var a := r.randf() * TAU
		_rock(lp, Vector3(cos(a) * 1.3, 0.06, sin(a) * 1.1), Vector3(0.1, 0.07, 0.09), cols[r.randi() % 3], 5, 2, 0.25)
	lp.pop()


## لوحة جدار منقوشة a→b بارتفاع h: كتل حجر، إفريز علوي منقوش، سجل وسطي لشخوص بارزة ورموز هيروغليفية هندسية.
## الوجه المنقوش يقع على يسار اتجاه a→b (نحو +z إن كان الجدار ممتداً على +x).
static func glyph_wall(lp: LowPoly, a: Vector3, b: Vector3, h := 2.6, seed := 0) -> void:
	var r := _rg(seed)
	var d := b - a
	var L := Vector2(d.x, d.z).length()
	if L < 0.3:
		return
	var yaw := atan2(-d.z, d.x)
	lp.push(a, yaw, 1.0)
	var t := 0.5
	# كتل الجدار: صفوف متفاوتة
	var rows := maxi(2, int(h / 0.55))
	var rh := h / rows
	for row in rows:
		var x := -r.randf() * 0.6 * (1.0 if row % 2 else 0.0)
		while x < L:
			var w := r.randf_range(0.9, 1.5)
			var x0 := maxf(x, 0.0)
			var x1 := minf(x + w, L)
			if x1 - x0 > 0.1:
				var col: Color = [STONE_D, STONE, STONE, STONE_L][r.randi() % 4]
				lp.box(Vector3((x0 + x1) * 0.5, row * rh + rh * 0.5, 0), Vector3((x1 - x0) - 0.03, rh - 0.03, t), col, 0.0, 0.02)
			x += w
	# إفريز: شريط بارز وفوقه كورنيش مائل
	var by := h * 0.78
	lp.box(Vector3(L * 0.5, by, t * 0.5 + 0.02), Vector3(L, h * 0.2, 0.05), STONE_L, 0.0, 0.01)
	lp.box(Vector3(L * 0.5, h + 0.03, 0.05), Vector3(L, 0.12, t + 0.2), STONE_L, 0.0, 0.01)
	lp.box(Vector3(L * 0.5, h - 0.04, 0.1), Vector3(L, 0.08, t + 0.28), STONE, 0.0, 0.01)
	var glyph := STONE_D.darkened(0.25)
	# صف رموز: كل خانة 0.24 م بشكل من 5 أشكال هندسية
	var gx := 0.2
	while gx < L - 0.2:
		var kind := r.randi() % 5
		var gy := by
		var z := t * 0.5 + 0.05
		match kind:
			0: lp.box(Vector3(gx, gy, z), Vector3(0.05, 0.26, 0.03), glyph, 0.0, 0.0)
			1:
				lp.box(Vector3(gx, gy + 0.08, z), Vector3(0.14, 0.04, 0.03), glyph, 0.0, 0.0)
				lp.box(Vector3(gx, gy - 0.08, z), Vector3(0.14, 0.04, 0.03), glyph, 0.0, 0.0)
				lp.box(Vector3(gx, gy, z), Vector3(0.04, 0.2, 0.03), glyph, 0.0, 0.0)
			2: lp.cyl(Vector3(gx, gy - 0.1, z - 0.014), 0.03, 0.09, 0.09, glyph, 6, Basis(Vector3.RIGHT, PI * 0.5))
			3:
				lp.box(Vector3(gx - 0.04, gy + 0.05, z), Vector3(0.05, 0.16, 0.03), glyph, 0.5, 0.0)
				lp.box(Vector3(gx + 0.04, gy - 0.05, z), Vector3(0.05, 0.16, 0.03), glyph, -0.5, 0.0)
			_:
				lp.box(Vector3(gx, gy - 0.06, z), Vector3(0.16, 0.06, 0.03), glyph, 0.0, 0.0)
				lp.box(Vector3(gx + 0.05, gy + 0.06, z), Vector3(0.06, 0.1, 0.03), glyph, 0.0, 0.0)
		gx += 0.3
	# سجل وسطي: شخوص بارزة بحجم بشري تقريباً
	var fx := 1.6
	while fx < L - 1.0:
		var fz := t * 0.5 + 0.04
		var hh := h * 0.5
		lp.box(Vector3(fx, h * 0.12 + hh * 0.5, fz), Vector3(0.34, hh * 0.75, 0.05), STONE_L, 0.0, 0.01)  # جسد
		lp.blob(Vector3(fx, h * 0.12 + hh * 0.9, fz), Vector3(0.12, 0.13, 0.04), STONE_L, 5, 3, 0.05, 0.01)  # رأس
		lp.box(Vector3(fx + 0.24, h * 0.12 + hh * 0.6, fz), Vector3(0.3, 0.05, 0.04), STONE_L, 0.0, 0.01)  # ذراع ممدودة
		lp.box(Vector3(fx + 0.1, h * 0.12 + hh * 0.12, fz), Vector3(0.3, hh * 0.28, 0.05), STONE_L, 0.0, 0.01)  # كلافة
		for q in 3:
			lp.box(Vector3(fx + 0.55, h * 0.12 + hh * (0.2 + q * 0.28), fz), Vector3(0.05, 0.16, 0.03), glyph, 0.0, 0.0)
		fx += r.randf_range(2.6, 3.6)
	lp.pop()


## درج حجري: steps درجة، العرض w، ارتفاع الدرجة rise وعمقها run. يصعد نحو -z من الأسفل (القاعدة عند p).
static func stairs(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0, steps := 6, w := 2.4, rise := 0.2, run := 0.42) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	for i in steps:
		var hh := rise * (i + 1)
		var col: Color = [STONE, STONE_L, STONE][r.randi() % 3]
		lp.box(Vector3(0, hh * 0.5, -i * run - run * 0.5), Vector3(w, hh, run - 0.01), col, 0.0, 0.02)
	# جداران جانبيان مائلان
	for sx in [-1.0, 1.0]:
		lp.box(Vector3(sx * (w * 0.5 + 0.15), (rise * steps) * 0.5 + 0.1, -steps * run * 0.5), Vector3(0.3, rise * steps + 0.2, steps * run), STONE_D, 0.0, 0.02)
	lp.pop()


# ==========================================================
# C) سوق القاهرة
# ==========================================================

## شبكة خشبية (مشربية): إطار وشبكة أعواد متقاطعة بارزة نحو +z، خلفها ظلام. w×h وبروز 0.35 م.
static func mashrabiya(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0, w := 1.5, h := 1.7) -> void:
	lp.push(p, yaw, s)
	lp.box(Vector3(0, h * 0.5, 0.05), Vector3(w, h, 0.1), Color(0.05, 0.04, 0.05), 0.0, 0.0)
	var wd := Color(0.46, 0.3, 0.17)
	lp.box(Vector3(0, h - 0.03, 0.25), Vector3(w + 0.14, 0.12, 0.5), wd, 0.0, 0.01)   # سقيفة
	lp.box(Vector3(0, 0.04, 0.25), Vector3(w + 0.1, 0.1, 0.5), WOOD_D, 0.0, 0.01)
	lp.box(Vector3(-w * 0.5, h * 0.5, 0.25), Vector3(0.08, h, 0.5), wd, 0.0, 0.01)
	lp.box(Vector3(w * 0.5, h * 0.5, 0.25), Vector3(0.08, h, 0.5), wd, 0.0, 0.01)
	var nx := int(w / 0.14)
	var ny := int(h / 0.14)
	for i in range(1, nx):
		lp.box(Vector3(-w * 0.5 + i * w / nx, h * 0.5, 0.48), Vector3(0.025, h - 0.2, 0.03), WOOD_L, 0.0, 0.0)
	for j in range(1, ny):
		lp.box(Vector3(0, 0.1 + j * (h - 0.2) / ny, 0.5), Vector3(w - 0.1, 0.025, 0.03), wd, 0.0, 0.0)
	# لوحة وسطية مزخرفة (فتحة أكبر)
	lp.box(Vector3(0, h * 0.62, 0.52), Vector3(w * 0.36, h * 0.2, 0.03), WOOD_D, 0.0, 0.0)
	lp.pop()


## بيت طوب لبن من 1–4 طوابق بعرض w وعمق d. الواجهة +z: باب مقوّس، نوافذ بمصاريع، مشربية في الطوابق العليا،
## سطح بسياج وخزان ماء وخشب بارز. ألوان الجص بقع كبيرة لا ضجيج.
static func mudbrick_house(lp: LowPoly, p: Vector3, yaw := 0.0, w := 5.0, d := 4.5, floors := 2, seed := 0) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, 1.0)
	var fh := 2.8
	var H := fh * floors
	var wall := Color("d0b384")
	var wall_l := Color("e6cf9f")
	var wall_d := Color("b0916a")
	_gshadow(lp, 0.2, 0.4, w * 0.62, d * 0.62)
	for f in floors:
		var inset := 0.0 if f < 2 else 0.25
		var ww := w - inset * 2.0
		var yc := f * fh + fh * 0.5
		lp.box(Vector3(0, yc, 0), Vector3(ww, fh - 0.02, d - inset * 2.0), wall if f % 2 == 0 else wall_l, r.randf_range(-0.01, 0.01), 0.015)
		# بقع جص أغمق وأفتح على الواجهة
		for q in 5:
			var px := r.randf_range(-ww * 0.4, ww * 0.4)
			var py := f * fh + r.randf_range(0.5, fh - 0.5)
			var pw := r.randf_range(0.6, 1.5)
			var ph := r.randf_range(0.4, 1.1)
			lp.box(Vector3(px, py, d * 0.5 - inset + 0.01), Vector3(pw, ph, 0.02), wall_d if q % 2 == 0 else wall_l, 0.0, 0.0)
		# نوافذ وأبواب
		var nwin := maxi(1, int(ww / 1.9))
		for i in nwin:
			var wx := -ww * 0.5 + (i + 0.5) * ww / nwin
			var zf := d * 0.5 - inset + 0.02
			if f == 0 and i == nwin / 2:
				# باب مقوّس
				lp.box(Vector3(wx, 1.05, zf), Vector3(1.0, 2.1, 0.04), Color(0.06, 0.05, 0.05), 0.0, 0.0)
				lp.box(Vector3(wx, 2.15, zf), Vector3(0.8, 0.3, 0.04), Color(0.06, 0.05, 0.05), 0.0, 0.0)
				lp.box(Vector3(wx, 1.0, zf + 0.03), Vector3(0.88, 1.9, 0.03), WOOD, 0.0, 0.01)
				lp.box(Vector3(wx - 0.52, 1.1, zf + 0.04), Vector3(0.1, 2.2, 0.06), WOOD_D, 0.0, 0.0)
				lp.box(Vector3(wx + 0.52, 1.1, zf + 0.04), Vector3(0.1, 2.2, 0.06), WOOD_D, 0.0, 0.0)
				lp.box(Vector3(wx, 2.3, zf + 0.04), Vector3(1.2, 0.1, 0.06), WOOD_D, 0.0, 0.0)
			elif f >= 1 and i == nwin / 2 and f == 1:
				lp.push(Vector3(wx, f * fh + 0.5, zf - 0.05), 0.0, 1.0)
				mashrabiya(lp, Vector3.ZERO, 0.0, 1.0, seed + f, minf(ww * 0.4, 1.7), 1.6)
				lp.pop()
			else:
				var wy := f * fh + 1.5
				lp.box(Vector3(wx, wy, zf), Vector3(0.6, 0.95, 0.04), Color(0.07, 0.06, 0.07), 0.0, 0.0)
				lp.box(Vector3(wx, wy + 0.55, zf), Vector3(0.45, 0.2, 0.04), Color(0.07, 0.06, 0.07), 0.0, 0.0)
				lp.box(Vector3(wx - 0.25, wy, zf + 0.05), Vector3(0.28, 0.9, 0.04), WOOD if r.randf() < 0.5 else INDIGO, 0.05, 0.0)
				lp.box(Vector3(wx, wy - 0.52, zf + 0.06), Vector3(0.72, 0.06, 0.1), wall_l, 0.0, 0.0)
		# رؤوس عوارض خشبية بارزة عند فواصل الطوابق
		if f > 0:
			for i in 6:
				lp.box(Vector3(-ww * 0.5 + (i + 0.5) * ww / 6.0, f * fh - 0.1, d * 0.5 + 0.04), Vector3(0.14, 0.14, 0.12), WOOD_D, 0.0, 0.0)
	# السطح: سياج وخزان
	var ry := H
	lp.box(Vector3(0, ry + 0.2, d * 0.5 - 0.05), Vector3(w + 0.1, 0.4, 0.18), wall_l, 0.0, 0.015)
	lp.box(Vector3(0, ry + 0.2, -d * 0.5 + 0.05), Vector3(w + 0.1, 0.4, 0.18), wall, 0.0, 0.015)
	lp.box(Vector3(-w * 0.5 + 0.05, ry + 0.2, 0), Vector3(0.18, 0.4, d), wall, 0.0, 0.015)
	lp.box(Vector3(w * 0.5 - 0.05, ry + 0.2, 0), Vector3(0.18, 0.4, d), wall_d, 0.0, 0.015)
	lp.box(Vector3(0, ry + 0.01, 0), Vector3(w - 0.1, 0.04, d - 0.1), wall_d, 0.0, 0.01)
	lp.cyl(Vector3(w * 0.25, ry, -d * 0.15), 0.7, 0.4, 0.4, Color(0.4, 0.4, 0.45), 7)
	lp.box(Vector3(-w * 0.28, ry + 0.45, -d * 0.2), Vector3(0.9, 0.9, 0.9), wall_l, 0.2, 0.015)
	lp.pop()


## كشك سوق: أربعة أعمدة، ظلة مخططة (لونان)، طاولة بضاعة وأكوام ملونة. awning = لون الظلة الأساسي.
static func stall(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0, awning := Color(0.62, 0.22, 0.16)) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	_gshadow(lp, 0.3, 0.4, 1.9, 1.3)
	for sx in [-1.4, 1.4]:
		_rod(lp, Vector3(sx, 0, 0.9), Vector3(sx, 2.3, 0.9), 0.055, WOOD, 5)
		_rod(lp, Vector3(sx, 0, -0.9), Vector3(sx, 2.7, -0.9), 0.055, WOOD, 5)
	# ظلة: حلقات على طول x بشرائح متناوبة
	var rings: Array = []
	var cols: Array = []
	var n := 9
	var alt := Color("ece2c0")
	for i in n:
		var x := lerpf(-1.6, 1.6, float(i) / (n - 1))
		var sag := 0.07 * sin(float(i) / (n - 1) * PI * 4.0)
		var ring := PackedVector3Array()
		ring.append(Vector3(x, 2.55, -1.0))
		ring.append(Vector3(x, 2.4 - sag, 0.1))
		ring.append(Vector3(x, 2.15 - sag, 1.05))
		ring.append(Vector3(x, 1.9 - sag * 1.5, 1.2))
		rings.append(ring)
	for i in n - 1:
		cols.append(awning if i % 2 == 0 else alt)
	var rr: Array = []
	for ring in rings:
		var v := PackedVector3Array()
		for k in range(ring.size() - 1, -1, -1):
			v.append(ring[k])
		rr.append(v)
	lp.loft(rr, cols, false, Color(0.3, 0.2, 0.16))
	# طاولة
	lp.box(Vector3(0, 0.82, 0.55), Vector3(2.8, 0.08, 0.8), WOOD_L, 0.0, 0.015)
	lp.box(Vector3(0, 0.38, 0.55), Vector3(2.6, 0.74, 0.7), WOOD_D, 0.0, 0.015)
	# بضاعة: أكوام ملونة وأوعية
	var goods := [Color(0.82, 0.58, 0.2), Color(0.7, 0.22, 0.14), Color("7d8a4c"), Color("e6cf9f"), Color(0.5, 0.3, 0.16)]
	for i in 6:
		var x := -1.2 + i * 0.48 + r.randf_range(-0.05, 0.05)
		lp.cyl(Vector3(x, 0.86, 0.55), 0.1, 0.2, 0.18, WOOD, 7)
		lp.cone(Vector3(x, 0.94, 0.55), 0.18, 0.2, goods[(i + seed) % goods.size()], 6)
	# خلفية: كيس وصندوقان
	lp.box(Vector3(-1.0, 0.25, -0.5), Vector3(0.8, 0.5, 0.6), WOOD, 0.2, 0.02)
	lp.box(Vector3(0.0, 0.2, -0.6), Vector3(0.6, 0.4, 0.5), WOOD_L, -0.1, 0.02)
	lp.blob(Vector3(1.0, 0.3, -0.5), Vector3(0.38, 0.32, 0.3), Color("d0b384"), 6, 3, 0.1, 0.015)
	lp.pop()


## صناديق خشبية وسلال توابل مكوَّمة بألوان (أحمر، أصفر، بني، أخضر).
static func crates_baskets(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	_gshadow(lp, 0.2, 0.3, 1.5, 1.0)
	lp.box(Vector3(-0.6, 0.22, -0.2), Vector3(0.8, 0.44, 0.6), WOOD, 0.1, 0.02)
	lp.box(Vector3(-0.55, 0.62, -0.22), Vector3(0.7, 0.36, 0.55), WOOD_L, -0.12, 0.02)
	for k in 3:
		lp.box(Vector3(-0.6, 0.12 + k * 0.14, 0.12), Vector3(0.78, 0.03, 0.02), WOOD_D, 0.1, 0.0)
	var spice := [Color(0.72, 0.2, 0.12), Color(0.9, 0.7, 0.2), Color(0.46, 0.28, 0.14), Color("7d8a4c"), Color(0.8, 0.45, 0.16)]
	for i in 4:
		var bx := 0.2 + (i % 2) * 0.62
		var bz := 0.35 - (i / 2) * 0.62
		lp.lathe(Vector3(bx, 0, bz), [Vector2(0.2, 0.0), Vector2(0.27, 0.12), Vector2(0.28, 0.26)], 8, [Color(0.62, 0.45, 0.25), Color(0.7, 0.52, 0.3)], Vector2.ONE, false)
		lp.lathe(Vector3(bx, 0.24, bz), [Vector2(0.27, 0.0), Vector2(0.14, 0.12), Vector2(0.0, 0.18)], 8, spice[(i + seed) % spice.size()], Vector2.ONE, true)
	lp.cyl(Vector3(1.25, 0.0, 0.2), 0.34, 0.2, 0.2, WOOD, 8)
	lp.cyl(Vector3(1.25, 0.34, 0.2), 0.04, 0.2, 0.2, WOOD_L, 8)
	if r.randf() < 0.0:
		return
	lp.pop()


## فانوس معلّق: ذراع حديد من الجدار (عند p) وسلسلة وفانوس نحاسي بزجاج أصفر. الارتفاع الكلي ≈ 1.0 م تحت p.
static func hanging_lamp(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	lp.push(p, yaw, s)
	_rod(lp, Vector3(0, 0, 0), Vector3(0, 0, 0.7), 0.03, IRON, 4)
	_rod(lp, Vector3(0, -0.2, 0.05), Vector3(0, 0, 0.55), 0.02, IRON, 4)
	_rod(lp, Vector3(0, 0, 0.7), Vector3(0, -0.4, 0.7), 0.012, IRON, 3)
	var br := Color(0.7, 0.48, 0.2)
	lp.lathe(Vector3(0, -0.95, 0.7), [Vector2(0.06, 0.0), Vector2(0.14, 0.05), Vector2(0.16, 0.3), Vector2(0.2, 0.42), Vector2(0.06, 0.55), Vector2(0.0, 0.6)], 6, [br, Color(1.0, 0.85, 0.4), Color(1.0, 0.85, 0.4), br, br], Vector2.ONE, true)
	for i in 6:
		var a := TAU * i / 6.0
		_rod(lp, Vector3(cos(a) * 0.15, -0.9, 0.7 + sin(a) * 0.15), Vector3(cos(a) * 0.19, -0.55, 0.7 + sin(a) * 0.19), 0.012, IRON, 3)
	lp.pop()


## سجاد: ثلاث لفافات مائلة على حامل وسجادة معلّقة بأشرطة هندسية (أحمر، نيلي، مغرة).
static func carpet_roll(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	_gshadow(lp, 0.2, 0.3, 1.5, 1.0)
	var pal := [Color(0.62, 0.2, 0.14), INDIGO, OCHRE, Color(0.4, 0.2, 0.28), Color("7d8a4c")]
	for i in 4:
		var cm := CylinderMesh.new()
		cm.height = 1.5
		cm.top_radius = 0.17
		cm.bottom_radius = 0.17
		cm.radial_segments = 8
		cm.rings = 0
		var pos := Vector3(-0.35 + (i % 2) * 0.36, 0.17 + (i / 2) * 0.32, -0.2)
		lp.put(cm, Transform3D(Basis(Vector3.UP, 0.15 * i) * Basis(Vector3(0, 0, 1), PI * 0.5), pos), pal[(i + seed) % 5], 0.02)
		# قرص طرف بنقشة: حلقات
		lp.cyl(pos + Vector3(0.76, 0, 0) - Vector3(0, 0.17, 0), 0.015, 0.14, 0.14, pal[(i + 2) % 5], 8, Basis(Vector3(0, 0, 1), PI * 0.5))
	# حامل وسجادة معلّقة
	for sx in [-1.0, 1.0]:
		_rod(lp, Vector3(sx, 0, 0.7), Vector3(sx, 1.9, 0.7), 0.04, WOOD, 4)
	_rod(lp, Vector3(-1.0, 1.9, 0.7), Vector3(1.0, 1.9, 0.7), 0.04, WOOD, 4)
	var bands := [pal[0], Color("ece2c0"), pal[1], pal[2], pal[1], Color("ece2c0"), pal[0]]
	for k in bands.size():
		lp.box(Vector3(0, 1.82 - k * 0.2, 0.73), Vector3(1.5, 0.2, 0.04), bands[k], 0.0, 0.0)
	for k in 5:
		lp.box(Vector3(-0.5 + k * 0.25, 1.22, 0.76), Vector3(0.12, 0.12, 0.02), pal[(k + 2) % 5], 0.7854, 0.0)
	if r.randf() < 0.0:
		return
	lp.pop()


## رفوف دكان التحف: هيكل خشبي 2.4×2.2 م بأربعة رفوف، جرار ومصابيح وتمثال وكتب وأطباق، وطاولة أمامية.
static func antique_shop_shelves(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	_gshadow(lp, 0.2, 0.5, 1.8, 1.1)
	var wd := Color(0.35, 0.22, 0.13)
	lp.box(Vector3(0, 1.1, -0.2), Vector3(2.4, 2.2, 0.1), Color(0.22, 0.14, 0.1), 0.0, 0.01)
	for sx in [-1.2, 1.2]:
		lp.box(Vector3(sx, 1.1, 0.0), Vector3(0.1, 2.2, 0.5), wd, 0.0, 0.01)
	for k in 5:
		lp.box(Vector3(0, 0.05 + k * 0.5, 0.0), Vector3(2.4, 0.07, 0.5), WOOD, 0.0, 0.01)
	var mats := [CLAY, Color(0.7, 0.5, 0.2), Color("ece2c0"), INDIGO, Color(0.55, 0.28, 0.2)]
	for k in 4:
		var y := 0.09 + k * 0.5
		var x := -1.0
		while x < 1.0:
			var kind := r.randi() % 5
			var c: Color = mats[r.randi() % 5]
			match kind:
				0:
					lp.lathe(Vector3(x, y, 0.02), [Vector2(0.06, 0.0), Vector2(0.12, 0.12), Vector2(0.06, 0.24), Vector2(0.08, 0.3)], 6, c, Vector2.ONE, false)
					x += 0.3
				1:
					lp.lathe(Vector3(x, y, 0.02), [Vector2(0.1, 0.0), Vector2(0.1, 0.08), Vector2(0.04, 0.14), Vector2(0.0, 0.16)], 6, GOLD.darkened(0.2), Vector2(1.0, 0.7), true)
					x += 0.3
				2:
					for q in 3:
						lp.box(Vector3(x + q * 0.07, y + 0.13, 0.02), Vector3(0.06, 0.26 - q * 0.02, 0.2), mats[(q + k) % 5], 0.0, 0.0)
					x += 0.3
				3:
					lp.cyl(Vector3(x, y, 0.0), 0.04, 0.16, 0.16, c, 8, Basis(Vector3.RIGHT, 1.2))
					x += 0.34
				_:
					lp.box(Vector3(x, y + 0.2, 0.02), Vector3(0.12, 0.4, 0.1), Color("c8b394"), 0.0, 0.01)
					lp.blob(Vector3(x, y + 0.44, 0.02), Vector3(0.07, 0.07, 0.07), Color("c8b394"), 5, 3, 0.05, 0.01)
					x += 0.28
	# طاولة أمامية
	lp.box(Vector3(0, 0.45, 0.95), Vector3(2.2, 0.08, 0.7), WOOD_L, 0.0, 0.015)
	for sx in [-0.95, 0.95]:
		lp.box(Vector3(sx, 0.2, 0.95), Vector3(0.1, 0.4, 0.55), wd, 0.0, 0.01)
	lp.pop()


# ==========================================================
# D) الإسكندرية
# ==========================================================

## حافة رصيف حجرية a→b: كتل بحافة بارزة (كورنيش) ووجه مائي أغمق وحلقات ربط. الماء على يسار الاتجاه (+z عند الامتداد على +x).
static func quay_edge(lp: LowPoly, a: Vector3, b: Vector3, h := 0.7, seed := 0) -> void:
	var r := _rg(seed)
	var d := b - a
	var L := Vector2(d.x, d.z).length()
	if L < 0.3:
		return
	lp.push(a, atan2(-d.z, d.x), 1.0)
	var x := 0.0
	var rows := 2
	for row in rows:
		x = -r.randf() * 0.4 if row == 1 else 0.0
		while x < L:
			var w := r.randf_range(0.8, 1.4)
			var x0 := maxf(x, 0.0)
			var x1 := minf(x + w, L)
			if x1 - x0 > 0.1:
				var col: Color = [STONE_D, STONE, STONE_D][r.randi() % 3]
				lp.box(Vector3((x0 + x1) * 0.5, -0.05 - row * 0.3 + h * 0.2, 0.0), Vector3(x1 - x0 - 0.03, h * 0.5, 0.9), col, 0.0, 0.02)
			x += w
	x = 0.0
	while x < L:
		var w2 := r.randf_range(1.0, 1.7)
		var x1b := minf(x + w2, L)
		lp.box(Vector3((x + x1b) * 0.5, h - 0.1, 0.05), Vector3(x1b - x - 0.04, 0.22, 1.05), STONE_L if r.randf() < 0.7 else STONE, 0.0, 0.015)
		x += w2
	var rings := int(L / 4.0) + 1
	for i in rings:
		var rx := (i + 0.5) * L / rings
		lp.cyl(Vector3(rx, h - 0.2, 0.6), 0.05, 0.11, 0.11, IRON, 6, Basis(Vector3.RIGHT, PI * 0.5))
	lp.pop()


## مربط حجري/حديدي ≈ 0.45 م مع لفة حبل.
static func bollard(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	lp.push(p, yaw, s)
	_gshadow(lp, 0.05, 0.08, 0.35, 0.28)
	lp.lathe(Vector3.ZERO, [Vector2(0.2, 0.0), Vector2(0.17, 0.1), Vector2(0.13, 0.28), Vector2(0.2, 0.38), Vector2(0.17, 0.46)], 7, [IRON, Color(0.3, 0.27, 0.27), IRON, Color(0.34, 0.3, 0.3)], Vector2.ONE, true)
	lp.lathe(Vector3(0, 0.12, 0), [Vector2(0.15, 0.0), Vector2(0.17, 0.05), Vector2(0.15, 0.1)], 7, ROPE, Vector2.ONE, false)
	lp.pop()


## فلوكة نيلية ≈ 5 م: جسم مدبب بمقدمة مرفوعة، سارية مائلة وشراع مثلثي كريمي، دفة وحبال. المقدمة نحو +z.
static func felucca(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0, sail := true) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	# مقاطع الهيكل على طول z من المؤخرة (-2.4) إلى المقدمة (+2.6)
	var n := 9
	var rings: Array = []
	for i in n:
		var t := float(i) / (n - 1)
		var z := lerpf(-2.4, 2.6, t)
		var wd := 0.78 * pow(sin(PI * (0.08 + 0.84 * t)), 0.55)
		var deck := 0.62 + 0.28 * pow(t, 3.0) + 0.1 * (1.0 - t)
		var keel := 0.08 + 0.2 * pow(t, 2.0)
		var ring := PackedVector3Array()
		ring.append(Vector3(-wd, deck, z))
		ring.append(Vector3(-wd * 0.8, deck * 0.55 + keel * 0.45, z))
		ring.append(Vector3(0.0, keel, z))
		ring.append(Vector3(wd * 0.8, deck * 0.55 + keel * 0.45, z))
		ring.append(Vector3(wd, deck, z))
		rings.append(ring)
	var hull_cols := [Color("ece2c0"), Color(0.3, 0.42, 0.62), Color("ece2c0"), Color(0.3, 0.42, 0.62)]
	# ترتيب الحلقة عكسي حتى تواجه الوجوه للخارج
	var rr: Array = []
	for ring in rings:
		var v := PackedVector3Array()
		for k in range(ring.size() - 1, -1, -1):
			v.append(ring[k])
		rr.append(v)
	lp.loft(rr, hull_cols[0], false, Color(0.4, 0.27, 0.16))
	# سطح الخشب (أرضية داخلية فاتحة) وعوارض
	for i in 3:
		var z := -1.2 + i * 1.3
		var wd2 := 0.72 * pow(sin(PI * (0.08 + 0.84 * (z + 2.4) / 5.0)), 0.55)
		lp.box(Vector3(0, 0.5 + 0.0, z), Vector3(wd2 * 2.0, 0.06, 0.12), WOOD_L, 0.0, 0.01)
	lp.box(Vector3(0, 0.3, -0.2), Vector3(0.9, 0.04, 3.2), Color(0.55, 0.38, 0.22), 0.0, 0.01)
	# سارية وشراع لاتيني
	var mast_base := Vector3(0, 0.5, 0.9)
	var mast_top := Vector3(0.0, 4.3, 0.5)
	_rod(lp, mast_base, mast_top, 0.055, WOOD, 5)
	if sail:
		var yard_a := Vector3(-0.2, 1.1, 2.9)
		var yard_b := Vector3(0.1, 4.6, -2.1)
		_rod(lp, yard_a, yard_b, 0.04, WOOD_L, 5)
		var tack := Vector3(0.0, 0.95, -2.2)
		var sail_col := Color("ece2c0")
		lp.tri(yard_a, yard_b, tack, sail_col)
		lp.tri(yard_a, tack, yard_b, _tone(sail_col, -0.12))
		lp.tri(yard_a.lerp(tack, 0.5), yard_b.lerp(tack, 0.5), tack, Color(0.5, 0.35, 0.2))  # رقعة
	# دفة وحبال
	lp.box(Vector3(0, 0.4, -2.5), Vector3(0.08, 0.55, 0.5), WOOD, 0.0, 0.01)
	_rod(lp, Vector3(0, 0.62, -2.35), Vector3(0.0, 0.5, -2.75), 0.03, WOOD_D, 4)
	_rod(lp, mast_top, Vector3(-0.5, 0.7, 1.4), 0.012, ROPE, 3)
	_rod(lp, mast_top, Vector3(0.5, 0.7, 1.4), 0.012, ROPE, 3)
	if r.randf() < 0.0:
		return
	lp.pop()


## عمود رخام كورنثي ≈ 4 م: قاعدة، جذع بـ12 وجهاً (أخاديد)، تاج مورّق وعبَق.
static func marble_column(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0, h := 3.6) -> void:
	lp.push(p, yaw, s)
	_gshadow(lp, 0.3, 0.4, 1.0, 0.85)
	var m := Color("f4e6c0")
	var m_d := Color("e6cf9f")
	var m_s := Color("d0b384")
	_bb(lp, Vector3.ZERO, Vector3(1.1, 0.22, 1.1), m_d, 0.0, 0.01)
	lp.lathe(Vector3(0, 0.22, 0), [Vector2(0.5, 0.0), Vector2(0.52, 0.08), Vector2(0.44, 0.16), Vector2(0.4, 0.26)], 12, [m, m_s, m], Vector2.ONE, false)
	lp.lathe(Vector3(0, 0.48, 0), [Vector2(0.38, 0.0), Vector2(0.35, h * 0.5), Vector2(0.31, h - 0.1)], 12, [m_d, m], Vector2.ONE, false)
	lp.lathe(Vector3(0, h + 0.38, 0), [Vector2(0.3, 0.0), Vector2(0.38, 0.08), Vector2(0.44, 0.25), Vector2(0.5, 0.45), Vector2(0.5, 0.5)], 12, [m_s, m, m_d, m], Vector2.ONE, false)
	for i in 8:
		var a := TAU * i / 8.0
		lp.blob(Vector3(cos(a) * 0.42, h + 0.62, sin(a) * 0.42), Vector3(0.1, 0.22, 0.08), m_s, 4, 3, 0.15, 0.01)
	_bb(lp, Vector3(0, h + 0.86, 0), Vector3(1.15, 0.16, 1.15), m, 0.0, 0.01)
	lp.pop()


## نافورة رخام: حوض ثماني الأضلاع وعمود مدرّج بطبقين وقمة. الماء يضيفه المستدعي داخل الحوض.
static func fountain(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	lp.push(p, yaw, s)
	_gshadow(lp, 0.4, 0.4, 2.2, 1.9)
	var m := Color("f4e6c0")
	var m_d := Color("d0b384")
	lp.lathe(Vector3.ZERO, [Vector2(1.7, 0.0), Vector2(1.72, 0.55), Vector2(1.6, 0.62), Vector2(1.38, 0.62)], 8, [m_d, m, m], Vector2.ONE, false)
	lp.lathe(Vector3(0, 0.0, 0), [Vector2(1.38, 0.5), Vector2(0.0, 0.5)], 8, Color(0.55, 0.62, 0.6), Vector2.ONE, false)  # قاع/ماء افتراضي
	lp.lathe(Vector3.ZERO, [Vector2(0.4, 0.0), Vector2(0.3, 0.5), Vector2(0.18, 1.0), Vector2(0.2, 1.1), Vector2(0.62, 1.3), Vector2(0.7, 1.4), Vector2(0.55, 1.45)], 8, [m_d, m, m_d, m, m_d, m], Vector2.ONE, false)
	lp.lathe(Vector3(0, 1.45, 0), [Vector2(0.55, 0.0), Vector2(0.0, 0.0)], 8, Color(0.55, 0.62, 0.6), Vector2.ONE, false)
	lp.lathe(Vector3(0, 1.4, 0), [Vector2(0.12, 0.0), Vector2(0.1, 0.45), Vector2(0.28, 0.65), Vector2(0.08, 0.85), Vector2(0.0, 1.05)], 8, [m_d, m, m, m_d], Vector2.ONE, true)
	lp.pop()


## قوس قصر ≈ 5 م عرضاً و6 م ارتفاعاً: دعامتان وقوس من قطع متناوبة وحجر مفتاح وكورنيش وشرفات.
static func palace_arch(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	lp.push(p, yaw, s)
	_gshadow(lp, 0.6, 0.6, 3.6, 1.8)
	var m := Color("e6cf9f")
	var m_d := Color("d0b384")
	var m_l := Color("f4e6c0")
	for sx in [-2.3, 2.3]:
		_bb(lp, Vector3(sx, 0, 0), Vector3(1.4, 0.3, 1.5), m_d, 0.0, 0.01)
		_bb(lp, Vector3(sx, 0.3, 0), Vector3(1.1, 3.2, 1.2), m, 0.0, 0.015)
		lp.box(Vector3(sx, 3.55, 0), Vector3(1.3, 0.2, 1.4), m_l, 0.0, 0.01)
		lp.cyl(Vector3(sx + (-0.5 if sx < 0 else 0.5), 0.3, 0.7), 3.1, 0.12, 0.12, m_l, 8)
	# القوس: 11 قطعة على نصف دائرة
	var n := 11
	var R := 1.7
	var cy := 3.65
	for i in n:
		var a := PI * (float(i) + 0.5) / n
		var cx := -cos(a) * R
		var cyy := cy + sin(a) * R
		var col := m_l if i % 2 == 0 else m
		var bm := BoxMesh.new()
		bm.size = Vector3(0.52, 0.55, 1.2)
		lp.put(bm, Transform3D(Basis(Vector3(0, 0, 1), a - PI * 0.5), Vector3(cx, cyy, 0)), col, 0.01)
	lp.box(Vector3(0, cy + R + 0.12, 0.0), Vector3(0.6, 0.7, 1.3), GOLD.darkened(0.1), 0.0, 0.0)
	# جدار علوي بكورنيش وشرفات
	lp.box(Vector3(0, 6.0, 0), Vector3(6.4, 0.7, 1.1), m, 0.0, 0.015)
	lp.box(Vector3(0, 6.45, 0.05), Vector3(6.7, 0.18, 1.3), m_l, 0.0, 0.01)
	for i in 7:
		lp.box(Vector3(-3.0 + i * 1.0, 6.85, 0.0), Vector3(0.5, 0.6, 0.9), m, 0.0, 0.01)
		lp.cone(Vector3(-3.0 + i * 1.0, 7.15, 0.0), 0.35, 0.32, m_l, 4)
	lp.pop()


# ==========================================================
# E) الأقصر
# ==========================================================

## عمود بردي ≈ 5 م: حزمة سيقان مثلثة المقطع، تاج برعم مغلق بأشرطة ملونة، قاعدة وعبَق.
static func papyrus_column(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	lp.push(p, yaw, s)
	_gshadow(lp, 0.3, 0.4, 1.2, 1.0)
	var ls := Color("e6cf9f")
	var ls_d := Color("d0b384")
	lp.lathe(Vector3.ZERO, [Vector2(0.75, 0.0), Vector2(0.72, 0.25), Vector2(0.5, 0.3)], 10, [ls_d, ls], Vector2.ONE, false)
	# حزمة سيقان: 8 سيقان حول المركز تضيق نحو الأسفل
	for i in 8:
		var a := TAU * i / 8.0
		var c := ls if i % 2 == 0 else ls_d
		_rod(lp, Vector3(cos(a) * 0.3, 0.3, sin(a) * 0.3), Vector3(cos(a) * 0.38, 2.9, sin(a) * 0.38), 0.17, c, 5)
	lp.lathe(Vector3(0, 0.3, 0), [Vector2(0.52, 0.0), Vector2(0.5, 0.2)], 8, Color(0.6, 0.25, 0.18), Vector2.ONE, false)
	# أشرطة ربط ملونة
	lp.lathe(Vector3(0, 2.7, 0), [Vector2(0.58, 0.0), Vector2(0.58, 0.1), Vector2(0.56, 0.2)], 8, [Color(0.3, 0.42, 0.62), Color(0.62, 0.22, 0.16)], Vector2.ONE, false)
	# تاج برعم مغلق
	lp.lathe(Vector3(0, 2.95, 0), [Vector2(0.45, 0.0), Vector2(0.62, 0.25), Vector2(0.7, 0.6), Vector2(0.55, 1.0), Vector2(0.32, 1.25), Vector2(0.0, 1.35)], 10, [ls_d, ls, ls_d, ls, ls_d], Vector2.ONE, true)
	for i in 10:
		var a := TAU * i / 10.0
		_rod(lp, Vector3(cos(a) * 0.5, 3.2, sin(a) * 0.5), Vector3(cos(a) * 0.3, 4.1, sin(a) * 0.3), 0.03, Color(0.3, 0.42, 0.62) if i % 2 else Color(0.62, 0.22, 0.16), 3)
	_bb(lp, Vector3(0, 4.35, 0), Vector3(1.1, 0.2, 1.1), ls, 0.0, 0.01)
	lp.pop()


## بيلون مصري: برجان مائلان الجدران مع مدخل وعتبة، كورنيش مقعّر، فتحات رايات، ونقوش بارزة. العرض ≈ 14 م والارتفاع 8 م.
static func pylon(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	_gshadow(lp, 0.8, 1.2, 8.0, 2.8)
	var m := Color("e6cf9f")
	var m_d := Color("d0b384")
	var m_l := Color("f4e6c0")
	for sx in [-1.0, 1.0]:
		var cx: float = sx * 3.9
		# برج: حلقات مربعة تضيق للأعلى (جدران مائلة)
		var rings: Array = []
		for k in 4:
			var t := float(k) / 3.0
			var hw := lerpf(3.0, 2.55, t)
			var hd := lerpf(1.7, 1.45, t)
			var y := t * 7.4
			var ring := PackedVector3Array([Vector3(cx - hw, y, -hd), Vector3(cx + hw, y, -hd), Vector3(cx + hw, y, hd), Vector3(cx - hw, y, hd)])
			rings.append(ring)
		lp.loft(rings, [m_d, m, m], true)
		# سطح البرج وكورنيش مقعّر
		lp.box(Vector3(cx, 7.4, 0), Vector3(5.4, 0.35, 3.2), m_l, 0.0, 0.01)
		lp.box(Vector3(cx, 7.7, 0.05), Vector3(5.6, 0.25, 3.35), m, 0.0, 0.01)
		# حز الرايات: أربع فتحات رأسية داكنة + سارية
		for i in 2:
			var fx := cx + (i - 0.5) * 2.2
			lp.box(Vector3(fx, 4.3, 1.68), Vector3(0.28, 4.4, 0.06), Color(0.2, 0.15, 0.14), 0.0, 0.0)
			_rod(lp, Vector3(fx, 0.5, 1.9), Vector3(fx, 7.0, 1.9), 0.05, WOOD, 4)
			lp.box(Vector3(fx + 0.35, 6.4, 1.9), Vector3(0.7, 0.45, 0.04), Color(0.62, 0.22, 0.16), 0.0, 0.0)
		# لوحة نقش بارزة وسط الوجه: ملك وأعداء (أشكال هندسية)
		lp.box(Vector3(cx, 3.4, 1.55 + 0.05), Vector3(3.6, 3.2, 0.08), m_d, 0.0, 0.01)
		for i in 5:
			lp.box(Vector3(cx - 1.4 + i * 0.7, 3.3 + r.randf_range(-0.2, 0.2), 1.66), Vector3(0.28, 1.5 + r.randf() * 0.7, 0.05), m_l, 0.0, 0.01)
			lp.blob(Vector3(cx - 1.4 + i * 0.7, 4.3, 1.66), Vector3(0.14, 0.15, 0.05), m_l, 5, 3, 0.05, 0.01)
		lp.box(Vector3(cx, 1.0, 1.58), Vector3(3.6, 0.2, 0.08), m_l, 0.0, 0.01)
	# المدخل
	lp.box(Vector3(0, 2.0, 0), Vector3(2.4, 4.0, 3.0), Color(0.1, 0.08, 0.09), 0.0, 0.0)
	lp.box(Vector3(0, 4.55, 0), Vector3(3.8, 1.2, 3.0), m, 0.0, 0.015)
	lp.box(Vector3(0, 5.3, 0.05), Vector3(4.2, 0.3, 3.3), m_l, 0.0, 0.01)
	lp.box(Vector3(0, 5.65, 0.1), Vector3(4.4, 0.22, 3.4), m, 0.0, 0.01)
	lp.pop()


## مسلة ≈ 6.5 م: منشور رباعي متناقص على قاعدة، رأس هرمي مذهّب، وأشرطة نقش رأسية داكنة.
static func obelisk(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	lp.push(p, yaw, s)
	_gshadow(lp, 0.5, 0.7, 1.6, 1.2)
	var gr := Color("c89080")
	var gr_d := Color("a37264")
	_bb(lp, Vector3.ZERO, Vector3(1.7, 0.3, 1.7), Color("c8b394"), 0.0, 0.01)
	_bb(lp, Vector3(0, 0.3, 0), Vector3(1.35, 0.25, 1.35), Color("e6cf9f"), 0.0, 0.01)
	var rings: Array = []
	for k in 2:
		var hw := 0.5 if k == 0 else 0.3
		var y := 0.55 if k == 0 else 5.6
		rings.append(PackedVector3Array([Vector3(-hw, y, -hw), Vector3(hw, y, -hw), Vector3(hw, y, hw), Vector3(-hw, y, hw)]))
	lp.loft(rings, gr, true)
	# أشرطة النقش على الوجه الأمامي
	for i in 3:
		lp.box(Vector3(-0.12 + i * 0.12, 3.1, 0.43), Vector3(0.05, 4.4, 0.02), gr_d.darkened(0.15), 0.0, 0.0)
	# رأس هرمي مذهّب
	lp.cyl(Vector3(0, 5.6, 0), 0.6, 0.3 * 1.414, 0.0, GOLD, 4, Basis(Vector3.UP, PI * 0.25))
	lp.pop()


## أبو الهول صغير ≈ 3 م: جسم أسد راقد، مخالب ممدودة، رأس بعمامة نمس، ذيل.
static func sphinx_small(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	lp.push(p, yaw, s)
	_gshadow(lp, 0.2, 0.2, 1.8, 2.0)
	var m := Color("d0b384")
	var m_l := Color("e6cf9f")
	var m_d := Color("b0916a")
	_bb(lp, Vector3(0, 0, 0.2), Vector3(1.5, 0.2, 3.6), m_d, 0.0, 0.015)
	lp.blob(Vector3(0, 0.62, -0.5), Vector3(0.62, 0.5, 1.2), m, 6, 4, 0.1, 0.015)
	lp.blob(Vector3(0, 0.75, -1.0), Vector3(0.5, 0.52, 0.6), m_l, 6, 3, 0.1, 0.015)
	for sx in [-1.0, 1.0]:
		lp.box(Vector3(sx * 0.34, 0.33, 0.9), Vector3(0.24, 0.22, 1.5), m, 0.0, 0.015)
		lp.box(Vector3(sx * 0.34, 0.27, 1.65), Vector3(0.28, 0.16, 0.22), m_l, 0.0, 0.015)
	lp.blob(Vector3(0, 0.95, 0.5), Vector3(0.45, 0.55, 0.5), m, 6, 3, 0.08, 0.015)  # صدر
	# رأس ونمس
	lp.blob(Vector3(0, 1.6, 0.52), Vector3(0.28, 0.32, 0.3), m_l, 6, 4, 0.05, 0.01)
	lp.box(Vector3(0, 1.57, 0.8), Vector3(0.08, 0.14, 0.1), m, 0.0, 0.0)
	lp.box(Vector3(0, 1.95, 0.5), Vector3(0.7, 0.1, 0.62), GOLD.darkened(0.05), 0.0, 0.01)
	lp.box(Vector3(-0.36, 1.6, 0.46), Vector3(0.14, 0.72, 0.5), Color(0.3, 0.42, 0.62), 0.0, 0.01)
	lp.box(Vector3(0.36, 1.6, 0.46), Vector3(0.14, 0.72, 0.5), Color(0.3, 0.42, 0.62), 0.0, 0.01)
	lp.box(Vector3(0, 1.4, 0.24), Vector3(0.62, 0.9, 0.1), GOLD.darkened(0.1), 0.0, 0.01)
	_rod(lp, Vector3(0, 0.5, -1.7), Vector3(0.4, 0.2, -2.0), 0.06, m, 4)
	lp.pop()


## جدار معبد a→b بارتفاع h: واجهة مائلة قليلاً (بطانة)، إفريز نقوش بارزة وكورنيش مقعّر وقاعدة بارزة. الواجهة على يسار الاتجاه.
static func temple_wall(lp: LowPoly, a: Vector3, b: Vector3, h := 3.2, seed := 0) -> void:
	var r := _rg(seed)
	var d := b - a
	var L := Vector2(d.x, d.z).length()
	if L < 0.3:
		return
	lp.push(a, atan2(-d.z, d.x), 1.0)
	var m := Color("e6cf9f")
	var m_d := Color("d0b384")
	var m_l := Color("f4e6c0")
	var rows := maxi(2, int(h / 0.6))
	var rh := h / rows
	for row in rows:
		var inset := 0.06 * row
		var x := -r.randf() * 0.7 * (1.0 if row % 2 else 0.0)
		while x < L:
			var w := r.randf_range(1.2, 2.0)
			var x0 := maxf(x, 0.0)
			var x1 := minf(x + w, L)
			if x1 - x0 > 0.1:
				var col: Color = [m_d, m, m, m_l][r.randi() % 4]
				lp.box(Vector3((x0 + x1) * 0.5, row * rh + rh * 0.5, -inset * 0.5), Vector3((x1 - x0) - 0.03, rh - 0.03, 0.9 - inset), col, 0.0, 0.015)
			x += w
	lp.box(Vector3(L * 0.5, 0.15, 0.1), Vector3(L, 0.3, 1.1), m_d, 0.0, 0.01)
	lp.box(Vector3(L * 0.5, h + 0.12, 0.0), Vector3(L, 0.2, 1.0), m_l, 0.0, 0.01)
	lp.box(Vector3(L * 0.5, h - 0.08, 0.1), Vector3(L, 0.12, 0.96), m, 0.0, 0.01)
	# شريط نقوش وأعمدة بارزة
	var fx := 0.6
	var z := 0.5 - 0.06 * rows - 0.02
	while fx < L - 0.6:
		var ph := h * 0.55
		lp.box(Vector3(fx, h * 0.45, z), Vector3(0.4, ph, 0.05), m_d.darkened(0.12), 0.0, 0.01)
		lp.box(Vector3(fx, h * 0.45 + ph * 0.5 + 0.1, z), Vector3(0.18, 0.18, 0.05), m_d.darkened(0.12), 0.0, 0.0)
		fx += r.randf_range(0.9, 1.4)
	lp.pop()


# ==========================================================
# F) أسوان النوبية
# ==========================================================

## بيت نوبي: قبو (vault) أو قبة (dome=true)، جدران بيضاء-مغرة بأشرطة زرقاء، باب مزخرف، نوافذ دائرية، أسنان حافة.
static func nubian_house(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0, dome := false) -> void:
	var r := _rg(seed)
	lp.push(p, yaw, s)
	_gshadow(lp, 0.4, 0.5, 3.2, 2.6)
	var cream := Color("e6cf9f")
	var ochre := Color("c88a30")
	var blue := Color(0.3, 0.45, 0.65)
	var W := 4.6
	var D := 4.0
	var H := 2.6
	lp.box(Vector3(0, H * 0.5, 0), Vector3(W, H, D), cream, 0.0, 0.015)
	lp.box(Vector3(0, 0.3, 0.0), Vector3(W + 0.05, 0.6, D + 0.05), ochre.darkened(0.12), 0.0, 0.01)   # حزام سفلي
	lp.box(Vector3(0, H - 0.2, 0.0), Vector3(W + 0.06, 0.28, D + 0.06), blue, 0.0, 0.01)     # حزام علوي
	# أسنان الحافة
	for i in 8:
		lp.box(Vector3(-W * 0.5 + 0.3 + i * (W - 0.6) / 7.0, H + 0.12, D * 0.5 - 0.1), Vector3(0.32, 0.24, 0.2), cream, 0.0, 0.01)
	if dome:
		lp.lathe(Vector3(0, H, 0), [Vector2(1.9, 0.0), Vector2(1.85, 0.3), Vector2(1.55, 0.7), Vector2(1.0, 1.05), Vector2(0.4, 1.22), Vector2(0.0, 1.25)], 8, [cream, Color("d0b384"), cream, Color("d0b384"), cream], Vector2(1.0, 0.9), true)
	else:
		# قبو: قوس نصف أسطواني على طول z
		var rings: Array = []
		for i in 2:
			var z := -D * 0.5 - 0.05 if i == 0 else D * 0.5 + 0.05
			var ring := PackedVector3Array()
			for j in 9:
				var a := PI * float(j) / 8.0
				ring.append(Vector3(-cos(a) * (W * 0.5 + 0.03), H + sin(a) * 1.3, z))
			rings.append(ring)
		lp.loft(rings, Color("d0b384"), false, Color("b0916a"))
		for k in 3:
			var ang := PI * (k + 1.0) / 4.0
			lp.box(Vector3(-cos(ang) * (W * 0.5 + 0.02), H + sin(ang) * 1.3, D * 0.5 + 0.04), Vector3(0.3, 0.3, 0.1), blue, 0.0, 0.0)
	# باب بزخرفة: إطار أزرق، فتحة داكنة، مثلثات ومعينات
	var zf := D * 0.5 + 0.03
	lp.box(Vector3(0, 1.1, zf), Vector3(1.3, 2.2, 0.06), blue, 0.0, 0.01)
	lp.box(Vector3(0, 1.0, zf + 0.03), Vector3(0.96, 1.9, 0.05), Color(0.07, 0.06, 0.07), 0.0, 0.0)
	lp.box(Vector3(0, 1.0, zf + 0.07), Vector3(0.9, 1.8, 0.03), WOOD, 0.0, 0.0)
	for i in 4:
		lp.box(Vector3(0, 0.5 + i * 0.4, zf + 0.1), Vector3(0.5, 0.22, 0.03), ochre if i % 2 == 0 else blue, 0.7854, 0.0)
	for sx in [-1.5, 1.5]:
		lp.cyl(Vector3(sx, 1.65, zf - 0.02), 0.06, 0.3, 0.3, Color(0.3, 0.45, 0.65), 8, Basis(Vector3.RIGHT, PI * 0.5))
		lp.cyl(Vector3(sx, 1.65, zf + 0.02), 0.04, 0.2, 0.2, Color(0.07, 0.06, 0.07), 8, Basis(Vector3.RIGHT, PI * 0.5))
	# زخارف جدارية: مثلثات ومربعات ملونة على الحزام الأوسط
	for i in 6:
		var x := -W * 0.5 + 0.5 + i * (W - 1.0) / 5.0
		if absf(x) < 1.0:
			continue
		lp.box(Vector3(x, 2.0, zf - 0.01), Vector3(0.24, 0.24, 0.03), ochre if i % 2 == 0 else blue, 0.7854, 0.0)
	if r.randf() < 0.0:
		return
	lp.pop()


## صخور على حافة النيل a→b: صف أحجار مدورة داكنة مبللة، وحزم قصب.
static func nile_edge(lp: LowPoly, a: Vector3, b: Vector3, seed := 0) -> void:
	var r := _rg(seed)
	var d := b - a
	var L := d.length()
	if L < 0.3:
		return
	var n := int(L / 0.8)
	var dir := d / L
	var nrm := Vector3(-dir.z, 0, dir.x)
	for i in n:
		var t := (i + r.randf()) * 0.8
		var pos := a + dir * t + nrm * r.randf_range(-0.35, 0.35)
		var rs := r.randf_range(0.25, 0.55)
		var tone: Color = [Color("7e6a5a"), Color("5a4a42"), Color("a38c74")][r.randi() % 3]
		_rock(lp, pos + Vector3(0, rs * 0.3, 0), Vector3(rs * 1.2, rs * 0.6, rs), tone, 6, 3, 0.25)
	for i in int(L / 2.5):
		var base := a + dir * (r.randf() * L) + nrm * r.randf_range(-0.9, -0.3)
		for k in 6:
			var o := Vector3(r.randf_range(-0.2, 0.2), 0, r.randf_range(-0.2, 0.2))
			_rod(lp, base + o, base + o + Vector3(r.randf_range(-0.15, 0.15), r.randf_range(0.9, 1.6), r.randf_range(-0.15, 0.15)), 0.014, LEAF if k % 2 else LEAF_L, 3)


## قارب صغير ≈ 3 م: هيكل خشبي مدبب، مقعدان، مجدافان. المقدمة +z.
static func small_boat(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0) -> void:
	lp.push(p, yaw, s)
	_gshadow(lp, 0.1, 0.1, 1.0, 1.9)
	var n := 7
	var rings: Array = []
	for i in n:
		var t := float(i) / (n - 1)
		var z := lerpf(-1.5, 1.6, t)
		var wd := 0.5 * pow(sin(PI * (0.06 + 0.88 * t)), 0.6)
		var deck := 0.42 + 0.16 * pow(t, 3.0)
		var ring := PackedVector3Array()
		ring.append(Vector3(wd, deck, z))
		ring.append(Vector3(wd * 0.7, 0.2, z))
		ring.append(Vector3(0, 0.1, z))
		ring.append(Vector3(-wd * 0.7, 0.2, z))
		ring.append(Vector3(-wd, deck, z))
		rings.append(ring)
	lp.loft(rings, [Color(0.3, 0.45, 0.65), Color(0.3, 0.45, 0.65), WOOD, WOOD], false, Color(0.4, 0.27, 0.16))
	for z in [-0.4, 0.5]:
		lp.box(Vector3(0, 0.4, z), Vector3(0.95, 0.06, 0.22), WOOD_L, 0.0, 0.01)
	_rod(lp, Vector3(-0.5, 0.45, 0.4), Vector3(-1.3, 0.2, 0.9), 0.025, WOOD_L, 4)
	lp.box(Vector3(-1.4, 0.18, 1.0), Vector3(0.08, 0.04, 0.4), WOOD_L, 0.4, 0.0)
	lp.pop()
