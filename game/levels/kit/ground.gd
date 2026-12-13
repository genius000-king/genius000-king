class_name Ground
extends RefCounted
## أرض بلا نسيج صورة: كل تفصيلة من هندسة (أوجه، تموجات، قمم كثبان) أو من لون لكل وجه.
## الألوان مختارة لتقع على أدوار اللوحة 4–8 (رمل/أرض) بعد التكميم: خمس درجات فقط لكل نمط.
## أنماط: dunes, camp_earth, cave_stone, street, temple_paving, nile_bank
##
## cfg: origin: Vector3 (الزاوية الصغرى) ، size: Vector2 (م) ، cell: float ، style: String ، seed: int ،
##      amp: float (ارتفاع الكثبان) ، flats: [{center: Vector2, radius: float, y: float}] ،
##      paths: [PackedVector2Array] ، اختياري: wind (راديان)، wavelength (م)، prints ("hoof"|"foot"|"none")،
##      path_w (نصف عرض الدرب)، detail (كثافة الدمغات 0..2)
##
## الاستخدام:  var g := Ground.new({...});  var body := g.build(parent);  g.height(x, z)

# المصابيح تضيء السطح العلوي بمعامل ≈1.04: نقسم ألوان السلم عليه كي يقع الناتج على درجة اللوحة نفسها
const ALB := 0.96
const CHUNK := 10  # خلايا في كل قطعة: القطع الخارجة عن الكاميرا تُقص (الكاميرا ترى 7×6 م فقط)

# سلالم الألوان: 5 درجات (0 أغمق → 4 أفتح). تُضبط على أدوار اللوحة 4–8
const RAMPS := {
	"dunes": [Color("8a6f56"), Color("b0916a"), Color("d0b384"), Color("e6cf9f"), Color("f4e6c0")],
	"camp_earth": [Color(0.36, 0.28, 0.22), Color("8a6f56"), Color("b0916a"), Color("d0b384"), Color("e6cf9f")],
	"cave_stone": [Color("392d26"), Color("5b4b3d"), Color("635243"), Color("867059"), Color("ae936f")],
	"street": [Color(0.46, 0.35, 0.27), Color("8a6f56"), Color("b0916a"), Color("d0b384"), Color("e6cf9f")],
	"temple_paving": [Color("b0916a"), Color("d0b384"), Color("e6cf9f"), Color("f4e6c0"), Color(0.98, 0.94, 0.82)],
	"nile_bank": [Color(0.25, 0.2, 0.18), Color(0.42, 0.34, 0.27), Color("8a6f56"), Color("b0916a"), Color("d0b384")],
}
const GROUT := {"cave_stone": Color(0.14, 0.11, 0.13), "street": Color(0.4, 0.3, 0.24), "temple_paving": Color(0.5, 0.42, 0.34)}

var origin := Vector3.ZERO
var size := Vector2(40, 30)
var cell := 0.9
var style := "dunes"
var seed_ := 1
var amp := 1.2
var flats: Array = []
var paths: Array = []
var wind := 0.22
var wavelength := 11.0
var prints := "hoof"
var path_w := 0.9
var detail := 1.0
var tri_count := 0

var nx := 0
var nz := 0
var _wd := Vector2.ZERO
var _n1 := FastNoiseLite.new()
var _n2 := FastNoiseLite.new()
var _n3 := FastNoiseLite.new()
var _n4 := FastNoiseLite.new()
var _n5 := FastNoiseLite.new()
var _rng := RandomNumberGenerator.new()
var _sts: Array = []   # SurfaceTool لكل قطعة
var _cx := 0
var _cz := 0
var _ramp: Array
var _min_y := 0.0
var _paved := false
var _tops := PackedVector3Array()  # وجوه الاصطدام


func _init(cfg: Dictionary = {}) -> void:
	origin = cfg.get("origin", origin)
	size = cfg.get("size", size)
	cell = cfg.get("cell", cell)
	style = cfg.get("style", style)
	seed_ = cfg.get("seed", seed_)
	var def_amp := 1.2
	match style:
		"camp_earth": def_amp = 0.25
		"cave_stone", "street", "temple_paving": def_amp = 0.0
		"nile_bank": def_amp = 0.5
	amp = cfg.get("amp", def_amp)
	flats = cfg.get("flats", [])
	paths = cfg.get("paths", [])
	wind = cfg.get("wind", wind)
	wavelength = cfg.get("wavelength", wavelength)
	prints = cfg.get("prints", "hoof" if style == "dunes" else "foot")
	path_w = cfg.get("path_w", path_w)
	detail = cfg.get("detail", detail)
	_paved = style in ["cave_stone", "street", "temple_paving"]
	_ramp = RAMPS.get(style, RAMPS["dunes"])
	_wd = Vector2(sin(wind), cos(wind))
	for n in [_n1, _n2, _n3, _n4, _n5]:
		n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		n.frequency = 1.0
	_n1.seed = seed_
	_n2.seed = seed_ + 11
	_n3.seed = seed_ + 23
	_n4.seed = seed_ + 37
	_n5.seed = seed_ + 51
	_rng.seed = seed_ * 7919 + 13
	nx = maxi(1, int(ceil(size.x / cell)))
	nz = maxi(1, int(ceil(size.y / cell)))


# ---------- الارتفاع ----------

func _nzf(n: FastNoiseLite, x: float, z: float, f: float) -> float:
	return n.get_noise_2d(x * f, z * f)


## عنصر الكثيب: يعيد (ارتفاع، طور داخل الدورة f) كي يُستعمل اللون أيضاً.
func _dune(x: float, z: float) -> Vector2:
	var u := x * _wd.x + z * _wd.y
	var warp := _nzf(_n1, x, z, 0.035) * 0.55 * wavelength
	var f := fposmod((u + warp) / wavelength, 1.0)
	var prof := 0.0
	if f < 0.7:
		prof = pow(f / 0.7, 1.5)
	else:
		var t := (f - 0.7) / 0.3
		prof = 1.0 - t * t * (3.0 - 2.0 * t)
	var env := smoothstep(-0.25, 0.3, _nzf(_n2, x, z, 0.011))
	var m := 0.55 + 0.45 * clampf(_nzf(_n3, x, z, 0.03) * 1.5, -1.0, 1.0)
	var h := amp * env * m * prof
	h += amp * 0.22 * _nzf(_n4, x, z, 0.05)
	return Vector2(h, f)


func _base(x: float, z: float) -> float:
	if _paved:
		return amp * _nzf(_n4, x, z, 0.04)
	var h := _dune(x, z).x
	if style == "nile_bank":
		var t := clampf((z - origin.z) / size.y, 0.0, 1.0)
		h -= 1.3 * smoothstep(0.62, 1.0, t)
	return h


func _final(x: float, z: float) -> float:
	var h := _base(x, z)
	var hw := path_w
	for p in paths:
		var pts: PackedVector2Array = p
		for i in pts.size() - 1:
			var a := pts[i]
			var b := pts[i + 1]
			if x < minf(a.x, b.x) - hw - 1.4 or x > maxf(a.x, b.x) + hw + 1.4 or z < minf(a.y, b.y) - hw - 1.4 or z > maxf(a.y, b.y) + hw + 1.4:
				continue
			var ab := b - a
			var ap := Vector2(x, z) - a
			var t := clampf(ap.dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
			var q := a + ab * t
			var d := (Vector2(x, z) - q).length()
			if d < hw + 1.3:
				var w := 1.0 - smoothstep(hw, hw + 1.3, d)
				h = lerpf(h, _base(q.x, q.y), w)
	for f in flats:
		var c: Vector2 = f["center"]
		var r: float = f["radius"]
		var d2 := Vector2(x, z).distance_to(c)
		var w2 := 1.0 - smoothstep(r, r * 1.5 + 1.2, d2)
		h = lerpf(h, float(f["y"]), w2)
	return h


## ارتفاع السطح عند (x, z) لوضع الدعائم.
func height(x: float, z: float) -> float:
	return _final(x, z)


# ---------- اللون ----------

func _path_dist(x: float, z: float) -> float:
	var best := 99.0
	for p in paths:
		var pts: PackedVector2Array = p
		for i in pts.size() - 1:
			var a := pts[i]
			var b := pts[i + 1]
			if x < minf(a.x, b.x) - 3.0 or x > maxf(a.x, b.x) + 3.0 or z < minf(a.y, b.y) - 3.0 or z > maxf(a.y, b.y) + 3.0:
				continue
			var ab := b - a
			var t := clampf((Vector2(x, z) - a).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
			best = minf(best, (Vector2(x, z) - (a + ab * t)).length())
	return best


func _flat_in(x: float, z: float) -> float:
	# 1 داخل بساط مسطّح، 0 خارجه (حافة حادة: «كنس» حول المخيم)
	for f in flats:
		var c: Vector2 = f["center"]
		var r: float = f["radius"]
		var d := Vector2(x, z).distance_to(c)
		if d < r * 0.82:
			return 1.0
		if d < r * 1.0:
			return 0.5
	return 0.0


func _tone(x: float, z: float, n: Vector3) -> float:
	var t := 2.0
	var lv := _nzf(_n5, x, z, 0.022)
	t += 1.0 if lv > 0.38 else (-1.0 if lv < -0.38 else 0.0)  # بقع كبيرة هادئة بحواف حادة
	if style in ["dunes", "nile_bank", "camp_earth"]:
		var ph := _dune(x, z)
		var lee := n.x * _wd.x + n.z * _wd.y
		if lee > 0.2 and amp > 0.4:
			t -= 1.0  # جانب الكثيب المحجوب عن الريح أغمق
		elif ph.y > 0.6 and ph.y < 0.72 and amp > 0.4:
			t += 1.0  # خيط ضوء على القمة
		if style == "nile_bank" and _final(x, z) < -0.35:
			t -= 1.5  # طين مبلل قرب الماء
		if style == "camp_earth":
			t -= 0.3
	var pd := _path_dist(x, z)
	if pd < path_w * 0.7:
		t = minf(t, 1.0) - 0.6  # درب مدكوك
	elif pd < path_w * 1.2:
		t = minf(t, 2.0)
	var fi := _flat_in(x, z)
	if fi >= 1.0:
		t = 1.0 + (1.0 if _nzf(_n3, x, z, 0.5) > 0.45 else 0.0)  # أرض المخيم المدكوكة
	elif fi > 0.0:
		t = 3.0  # حافة مكنوسة أفتح
	return clampf(roundf(t), 0.0, 4.0)


# ---------- بناء الشبكة ----------

func _st(x: float, z: float) -> SurfaceTool:
	var ci := clampi(int((x - origin.x) / (cell * CHUNK)), 0, _cx - 1)
	var cj := clampi(int((z - origin.z) / (cell * CHUNK)), 0, _cz - 1)
	var i := cj * _cx + ci
	if _sts[i] == null:
		var s := SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		s.set_smooth_group(-1)
		_sts[i] = s
	return _sts[i]


## وجه بترتيب عشوائي: يُقلَب كي ينظر لأعلى.
func _up(a: Vector3, b: Vector3, c: Vector3, col: Color) -> void:
	var n := (b - a).cross(c - a)
	var s := _st((a.x + b.x + c.x) / 3.0, (a.z + b.z + c.z) / 3.0)
	var fn := n.normalized()
	if n.y < 0.0:
		fn = -fn
	s.set_color(col)
	s.set_normal(fn)
	if n.y >= 0.0:
		s.add_vertex(a)
		s.add_vertex(c)
		s.add_vertex(b)
	else:
		s.add_vertex(a)
		s.add_vertex(b)
		s.add_vertex(c)
	tri_count += 1


## وجه ينظر للخارج بعيداً عن النقطة ctr (دمغات ثلاثية الأبعاد صغيرة).
func _out(a: Vector3, b: Vector3, c: Vector3, ctr: Vector3, col: Color) -> void:
	var n := (b - a).cross(c - a)
	var s := _st(ctr.x, ctr.z)
	var outward := n.dot((a + b + c) / 3.0 - ctr) >= 0.0
	s.set_color(col)
	s.set_normal(n.normalized() if outward else -n.normalized())
	if outward:
		s.add_vertex(a)
		s.add_vertex(c)
		s.add_vertex(b)
	else:
		s.add_vertex(a)
		s.add_vertex(b)
		s.add_vertex(c)
	tri_count += 1


func _rcol(i: int) -> Color:
	var c: Color = _ramp[clampi(i, 0, 4)]
	return Color(c.r * ALB, c.g * ALB, c.b * ALB)


func _col(t: float) -> Color:
	t = clampf(t, 0.0, 4.0)
	var i := int(floor(t))
	var j := mini(i + 1, 4)
	return _rcol(i).lerp(_rcol(j), t - i)


func build(parent: Node3D) -> StaticBody3D:
	_cx = int(ceil(float(nx) / CHUNK))
	_cz = int(ceil(float(nz) / CHUNK))
	_sts.clear()
	_sts.resize(_cx * _cz)
	_tops.clear()
	tri_count = 0
	if _paved:
		_build_paved()
	else:
		_build_grid()
	var body := StaticBody3D.new()
	body.name = "Ground_" + style
	var mat := LowPoly.material()
	for s in _sts:
		if s == null:
			continue
		var mi := MeshInstance3D.new()
		mi.mesh = (s as SurfaceTool).commit()
		mi.material_override = mat
		body.add_child(mi)
	var cs := CollisionShape3D.new()
	var sh := ConcavePolygonShape3D.new()
	sh.set_faces(_tops)
	cs.shape = sh
	body.add_child(cs)
	if _paved:  # أرضية صلبة تحت الفواصل: لا شقوق في التصادم (كانت توقف اللاعب كأنها حافة)
		var base := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = Vector3(size.x, 0.2, size.y)
		base.shape = bs
		base.position = Vector3(origin.x + size.x * 0.5, _min_y - 0.0, origin.z + size.y * 0.5)
		body.add_child(base)
	parent.add_child(body)
	return body


func _jit(i: int, j: int) -> Vector2:
	if i <= 0 or j <= 0 or i >= nx or j >= nz:
		return Vector2.ZERO  # الحدود مستقيمة
	var h1 := fposmod(sin(float(i) * 12.9898 + float(j) * 78.233 + seed_ * 0.37) * 43758.5453, 1.0)
	var h2 := fposmod(sin(float(i) * 39.346 + float(j) * 11.135 + seed_ * 0.73) * 24634.6345, 1.0)
	return Vector2(h1 - 0.5, h2 - 0.5) * cell * 0.55


## لون قمة/سفح ناعم لكل رأس: يبقى في الأدوار 6–8 تقريباً؛ الظل الأغمق فقط على جانب الكثيب المحجوب عن الريح.
func _vtone(x: float, z: float, n: Vector3, h: float) -> float:
	var t := 2.75
	t += 0.45 * clampf(_nzf(_n5, x, z, 0.02) * 2.0, -1.0, 1.0)
	if amp > 0.4:
		var lee := n.x * _wd.x + n.z * _wd.y
		t -= 1.0 * smoothstep(0.10, 0.4, lee)
		var ph := _dune(x, z).y
		t += 0.35 * exp(-pow((ph - 0.67) / 0.05, 2.0))
	if style == "camp_earth":
		t -= 0.5
	if style == "nile_bank":
		t -= 1.8 * smoothstep(-0.15, -0.55, h)
	var pd := _path_dist(x, z)
	t = lerpf(t, 2.0, 1.0 - smoothstep(path_w * 0.6, path_w * 1.7, pd))  # درب مدكوك أغمق قليلاً وهادئ
	for f in flats:
		var c: Vector2 = f["center"]
		var r: float = f["radius"]
		var w := 1.0 - smoothstep(r * 0.75, r * 1.15, Vector2(x, z).distance_to(c))
		t = lerpf(t, 1.9, w)
	return t


func _build_grid() -> void:
	var P := []
	var C := []
	var N := []
	var cnt := (nx + 1) * (nz + 1)
	P.resize(cnt)
	C.resize(cnt)
	N.resize(cnt)
	for j in nz + 1:
		for i in nx + 1:
			var j2 := _jit(i, j) * 0.6
			var x := origin.x + minf(i * cell, size.x) + j2.x
			var z := origin.z + minf(j * cell, size.y) + j2.y
			var y := _final(x, z)
			var e := cell * 0.5
			var nrm := Vector3(_final(x - e, z) - _final(x + e, z), 2.0 * e, _final(x, z - e) - _final(x, z + e)).normalized()
			var idx := j * (nx + 1) + i
			P[idx] = Vector3(x, y, z)
			N[idx] = nrm
			C[idx] = _col(_vtone(x, z, nrm, y))
			_min_y = minf(_min_y, y)
	for j in nz:
		for i in nx:
			var q := [j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1]  # 00 10 01 11
			var tris: Array
			if (i + j) % 2 == 0:
				tris = [[q[0], q[2], q[3]], [q[0], q[3], q[1]]]
			else:
				tris = [[q[0], q[2], q[1]], [q[1], q[2], q[3]]]
			for t in tris:
				var a: Vector3 = P[t[0]]
				var b: Vector3 = P[t[1]]
				var c: Vector3 = P[t[2]]
				var s := _st((a.x + b.x + c.x) / 3.0, (a.z + b.z + c.z) / 3.0)
				var up := (b - a).cross(c - a).y >= 0.0
				var order: Array = [t[0], t[2], t[1]] if up else [t[0], t[1], t[2]]
				for vi in order:
					s.set_color(C[vi])
					s.set_normal(N[vi])
					s.add_vertex(P[vi])
					_tops.append(P[vi])
				tri_count += 1
	_scatter()


# ---------- دمغات: تموجات ريح، حصى، أعشاب، آثار حوافر ----------

func _ground_y(x: float, z: float) -> float:
	return _final(x, z) + 0.03


func _strip(a: Vector2, b: Vector2, w: float, col: Color, segs := 2) -> void:
	# شريط رفيع يتبع الأرض بين نقطتين
	var d := (b - a)
	var side := Vector2(-d.y, d.x).normalized() * w * 0.5
	var prev_l := Vector3.ZERO
	var prev_r := Vector3.ZERO
	for k in segs + 1:
		var q := a + d * (float(k) / segs)
		var l := q + side
		var r := q - side
		var pl := Vector3(l.x, _ground_y(l.x, l.y), l.y)
		var pr := Vector3(r.x, _ground_y(r.x, r.y), r.y)
		if k > 0:
			_up(prev_l, prev_r, pr, col)
			_up(prev_l, pr, pl, col)
		prev_l = pl
		prev_r = pr


func _pebble(x: float, z: float, r: float, col: Color) -> void:
	var y := _final(x, z)
	var ctr := Vector3(x, y + r * 0.3, z)
	var ang := _rng.randf() * TAU
	var ring := []
	for k in 3:
		var a := ang + k * TAU / 3.0
		ring.append(Vector3(x + cos(a) * r, y - 0.01, z + sin(a) * r * 0.8))
	var apex := Vector3(x + _rng.randf_range(-0.2, 0.2) * r, y + r * 0.75, z + _rng.randf_range(-0.2, 0.2) * r)
	for k in 3:
		_out(ring[k], ring[(k + 1) % 3], apex, ctr, col)
	# تظليل: وجه ظل صغير على جهة الكاميرا يُعطيها وزناً
	var dk := col.darkened(0.35)
	var sx := x + r * 0.2
	var sz := z + r * 0.85
	_up(Vector3(sx - r * 0.7, _ground_y(sx, sz), sz), Vector3(sx + r * 0.9, _ground_y(sx, sz), sz), Vector3(sx + r * 0.1, _ground_y(sx, sz + r * 0.5), sz + r * 0.5), dk)


func _tuft(x: float, z: float, col: Color) -> void:
	var y := _final(x, z)
	var n := 5
	for k in n:
		var a := _rng.randf() * TAU
		var h := _rng.randf_range(0.18, 0.34)
		var lean := Vector2(cos(a), sin(a)) * h * 0.55
		var w := 0.035
		var base := Vector3(x + cos(a) * 0.04, y, z + sin(a) * 0.04)
		var tip := base + Vector3(lean.x, h, lean.y)
		var s := Vector3(-lean.y, 0, lean.x).normalized() * w
		_out(base - s, base + s, tip, base + Vector3(0, 0.1, 0), col)
		_out(base + s, base - s, tip, base + Vector3(0, 0.1, 0), col)


func _inside(x: float, z: float, margin := 1.0) -> bool:
	return x > origin.x + margin and x < origin.x + size.x - margin and z > origin.z + margin and z < origin.z + size.y - margin


func _scatter() -> void:
	var area := size.x * size.y
	var perp := Vector2(_wd.y, -_wd.x)
	var sand := style in ["dunes", "nile_bank", "camp_earth"]
	# تموجات الريح: عناقيد خطوط قصيرة عمودية على الريح فوق السفوح المواجهة للريح
	if sand and style != "camp_earth":
		var n_cl := int(area / 30.0 * detail)
		for k in n_cl:
			var x := origin.x + _rng.randf() * size.x
			var z := origin.z + _rng.randf() * size.y
			if not _inside(x, z, 1.5) or _flat_in(x, z) > 0.0 or _path_dist(x, z) < path_w * 1.5:
				continue
			var ph := _dune(x, z)
			if ph.y > 0.62 or ph.x < amp * 0.02:  # لا على الجانب الحاد ولا في المسطح
				continue
			var lines := _rng.randi_range(3, 5)
			var len_ := _rng.randf_range(1.2, 2.6)
			for l in lines:
				var off := _wd * (l * 0.42) + perp * _rng.randf_range(-0.25, 0.25)
				var c0 := Vector2(x, z) + off - perp * len_ * 0.5 * _rng.randf_range(0.7, 1.0)
				var c1 := Vector2(x, z) + off + perp * len_ * 0.5 * _rng.randf_range(0.7, 1.0)
				var light := _rng.randf() < 0.5
				var base_t := _vtone(x, z, Vector3.UP, 0.0)
				_strip(c0, c1, 0.07, _col(base_t + (0.45 if light else -0.45)), 3)
	# حصى: عناقيد صغيرة وقطع منفردة
	var n_pb := int(area / 40.0 * detail * (2.2 if style == "camp_earth" else 1.0))
	for k in n_pb:
		var x := origin.x + _rng.randf() * size.x
		var z := origin.z + _rng.randf() * size.y
		if not _inside(x, z, 1.0):
			continue
		var cnt := _rng.randi_range(1, 4)
		var rc := _col(_rng.randi_range(1, 2)).lerp(Color(0.45, 0.4, 0.38), 0.45)
		for q in cnt:
			_pebble(x + _rng.randf_range(-0.5, 0.5), z + _rng.randf_range(-0.5, 0.5), _rng.randf_range(0.06, 0.15), rc if q > 0 else rc.darkened(0.1))
	# أعشاب جافة: عناقيد نادرة
	var n_tf := int(area / 150.0 * detail * (2.0 if style == "camp_earth" else 1.0))
	for k in n_tf:
		var x := origin.x + _rng.randf() * size.x
		var z := origin.z + _rng.randf() * size.y
		if not _inside(x, z, 1.0) or _flat_in(x, z) >= 1.0 or _path_dist(x, z) < 1.0:
			continue
		var tc := Color(0.62, 0.55, 0.28) if style != "nile_bank" else Color(0.38, 0.48, 0.24)
		for q in _rng.randi_range(2, 4):
			_tuft(x + _rng.randf_range(-0.4, 0.4), z + _rng.randf_range(-0.4, 0.4), tc)
	_scatter_paths(perp)
	_scatter_camp()


func _scatter_paths(_perp: Vector2) -> void:
	if prints == "none":
		return
	for p in paths:
		var pts: PackedVector2Array = p
		var side := 1.0
		var carry := 0.0
		for i in pts.size() - 1:
			var a := pts[i]
			var b := pts[i + 1]
			var d := b - a
			var L := d.length()
			if L < 0.01:
				continue
			var dir := d / L
			var nrm := Vector2(-dir.y, dir.x)
			var s := carry
			while s < L:
				var q := a + dir * s + nrm * side * _rng.randf_range(0.1, 0.5) * (0.35 if prints == "foot" else 0.6)
				if prints == "hoof":
					var dark: Color = _rcol(0).darkened(0.1)
					# حافر مشقوق: قطعتان صغيرتان متقابلتان
					for h in [-1.0, 1.0]:
						var c: Vector2 = q + nrm * h * 0.045
						_strip(c - dir * 0.07, c + dir * 0.07, 0.07, dark, 1)
					# مجموعة حافرين متتابعين (خطوة ماعز)
					var q2 := q + dir * 0.4 - nrm * side * 0.18
					for h in [-1.0, 1.0]:
						var c2: Vector2 = q2 + nrm * h * 0.045
						_strip(c2 - dir * 0.07, c2 + dir * 0.07, 0.07, dark, 1)
				else:
					# أثر قدم: بيضاوي صغير غامق
					var dark2: Color = _rcol(0)
					_strip(q - dir * 0.13, q + dir * 0.13, 0.11, dark2, 1)
				side = -side
				s += _rng.randf_range(0.55, 0.85)
			carry = s - L


func _scatter_camp() -> void:
	if style != "camp_earth" and style != "dunes":
		return
	for f in flats:
		var c: Vector2 = f["center"]
		var r: float = f["radius"]
		# حلقة من الحصى والأحجار الصغيرة على حافة البساط، وبقع غامقة (رماد وبول) داخله
		var n := int(r * 5.0 * detail)
		for k in n:
			var a := _rng.randf() * TAU
			var rr := r * _rng.randf_range(0.96, 1.12)
			_pebble(c.x + cos(a) * rr, c.y + sin(a) * rr, _rng.randf_range(0.05, 0.12), _col(2).lerp(Color(0.5, 0.45, 0.42), 0.5))


# ---------- أرضيات مرصوفة: بلاطات هندسية فعلية ----------

func _build_paved() -> void:
	var slab_w := Vector2(0.9, 1.7)
	var row_d := Vector2(0.8, 1.15)
	var gap := 0.045
	match style:
		"street":
			slab_w = Vector2(0.9, 1.6)
			row_d = Vector2(0.8, 1.1)
			gap = 0.0
		"temple_paving":
			slab_w = Vector2(1.5, 2.4)
			row_d = Vector2(1.4, 1.8)
			gap = 0.0
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_ * 31 + 5
	var grout := GROUT.get(style, Color(0.1, 0.08, 0.08)) as Color
	if style != "cave_stone":  # فواصل هادئة: قريبة من لون البلاط (رسم يدوي لا شبكة)
		grout = _col(2.0).darkened(0.12)
	var x1 := origin.x + size.x
	var z1 := origin.z + size.y
	# أرضية الفواصل: قاعدة داكنة تحت كل شيء (تظهر كخطوط بين البلاطات)
	var z := origin.z
	var row := 0
	var all := []  # [x0,x1,z0,z1]
	while z < z1 - 0.05:
		var d := minf(rng.randf_range(row_d.x, row_d.y), z1 - z)
		var x := origin.x - (rng.randf() * slab_w.x if row % 2 == 1 else 0.0)
		while x < x1 - 0.05:
			var w := rng.randf_range(slab_w.x, slab_w.y)
			if style == "temple_paving":
				w = slab_w.y * (0.6 if rng.randf() < 0.3 else 1.0)
			var xa := maxf(x, origin.x)
			var xb := minf(x + w, x1)
			if xb - xa > 0.25:
				all.append([xa, xb, z, z + d])
			x += w
		z += d
		row += 1
	# قاعدة الفواصل
	var gy := -0.1
	for f in flats:
		gy = minf(gy, float(f["y"]) - 0.1)
	_min_y = gy
	# قاعدة الفواصل تُقسَّم بنفس القطع (كي لا تُقص كلها حين يغيب جزء منها)
	for cj in _cz:
		for ci in _cx:
			var ax := origin.x + ci * cell * CHUNK
			var az := origin.z + cj * cell * CHUNK
			var bx := minf(ax + cell * CHUNK, x1)
			var bz := minf(az + cell * CHUNK, z1)
			_up(Vector3(ax, gy, az), Vector3(bx, gy, az), Vector3(bx, gy, bz), grout)
			_up(Vector3(ax, gy, az), Vector3(bx, gy, bz), Vector3(ax, gy, bz), grout)
	# مناطق «محطّمة»: فجوة تُظهر الفاصل الداكن، تتجمع كبقع لا كضجيج
	for s in all:
		var cxs: float = (s[0] + s[1]) * 0.5
		var czs: float = (s[2] + s[3]) * 0.5
		var hole := false  # كانت حفراً بلا تصادم: اللاعب يقف عند حافتها أو يسقط فيها (خلل)
		if hole:
			continue
		var a: float = s[0] + gap
		var b: float = s[1] - gap
		var c: float = s[2] + gap
		var d: float = s[3] - gap
		var jit := 0.012 if style == "cave_stone" else 0.0
		var tilt_x := rng.randf_range(-jit, jit)
		var tilt_z := rng.randf_range(-jit, jit)
		var sink := rng.randf_range(-0.03, 0.01) if style == "cave_stone" else 0.0  # المصقول مستوٍ: لا حواف يرسمها خط الحدود
		var h00 := _final(a, c) + sink + tilt_x + tilt_z
		var h10 := _final(b, c) + sink - tilt_x + tilt_z
		var h01 := _final(a, d) + sink + tilt_x - tilt_z
		var h11 := _final(b, d) + sink - tilt_x - tilt_z
		# تباين الدرجة: مجموعات واسعة (نمط عام) مع تغيير لكل بلاطة
		var base_t := 2.0
		var lvl := _nzf(_n5, cxs, czs, 0.05)
		base_t += 1.0 if lvl > 0.3 else (-1.0 if lvl < -0.3 else 0.0)
		var r := rng.randf()
		var odd := 0.82 if style == "cave_stone" else 0.95
		base_t += (1.0 if r > odd else (-1.0 if r < 1.0 - odd else 0.0))
		var pd := _path_dist(cxs, czs)
		if pd < path_w * 1.1:
			base_t = maxf(base_t, 3.0) if style != "cave_stone" else base_t + 1.0  # بلاطات مصقولة بالمشي
		var fi := _flat_in(cxs, czs)
		if fi >= 1.0 and style != "cave_stone":
			base_t = maxf(base_t, 2.0)
		base_t = clampf(roundf(base_t), 0.0, 4.0)
		var col := _col(base_t)
		var p00 := Vector3(a, h00, c)
		var p10 := Vector3(b, h10, c)
		var p01 := Vector3(a, h01, d)
		var p11 := Vector3(b, h11, d)
		# قطر البلاطة يتبدل فيتغير وجهها (وجهان بدرجتين مختلفتين = سطح مكسور مقروء)
		var f1: Array
		var f2: Array
		if rng.randf() < 0.5:
			f1 = [p00, p01, p11]
			f2 = [p00, p11, p10]
		else:
			f1 = [p00, p01, p10]
			f2 = [p10, p01, p11]
		_up(f1[0], f1[1], f1[2], col)
		_up(f2[0], f2[1], f2[2], col)
		for t in [f1, f2]:
			var tt: Array = t
			var aa: Vector3 = tt[0]
			var bb: Vector3 = tt[1]
			var cc: Vector3 = tt[2]
			_tops.append(aa)
			if (bb - aa).cross(cc - aa).y >= 0:
				_tops.append(cc)
				_tops.append(bb)
			else:
				_tops.append(bb)
				_tops.append(cc)
		# حافة أمامية: سمك البلاطة يُرى على جهة الكاميرا (+z)
		var drop := 0.09 if style == "cave_stone" else 0.0
		var edge := col.darkened(0.22)
		if drop > 0.0:
			_up(Vector3(a, h01 - drop, d), Vector3(b, h11 - drop, d), Vector3(b, h11, d), edge)
			_up(Vector3(a, h01 - drop, d), Vector3(b, h11, d), Vector3(a, h01, d), edge)
		# شق: خط داكن رفيع عبر بعض البلاطات (طويل ومنكسر)
		if style != "temple_paving" or rng.randf() < 0.5:
			if rng.randf() < (0.2 if style == "cave_stone" else 0.025):
				var p0 := Vector2(rng.randf_range(a, b), c)
				var mid := Vector2(rng.randf_range(a, b), (c + d) * 0.5)
				var p2 := Vector2(rng.randf_range(a, b), d)
				var crack: Color = _rcol(0).darkened(0.4)
				_crack(p0, mid, crack, (h00 + h10) * 0.5)
				_crack(mid, p2, crack, (h01 + h11) * 0.5)
	# حصى وكسرات فوق الأرضية
	var n_r := int(size.x * size.y / 28.0 * detail * (1.0 if style == "cave_stone" else 0.3))
	for k in n_r:
		var x := origin.x + _rng.randf() * size.x
		var zz := origin.z + _rng.randf() * size.y
		if not _inside(x, zz, 0.6):
			continue
		var rc := _col(_rng.randi_range(1, 3))
		for q in _rng.randi_range(1, 3):
			_pebble(x + _rng.randf_range(-0.35, 0.35), zz + _rng.randf_range(-0.35, 0.35), _rng.randf_range(0.05, 0.14), rc)
	_scatter_paths(Vector2.ZERO)


func _crack(a: Vector2, b: Vector2, col: Color, y: float) -> void:
	var d := b - a
	var side := Vector2(-d.y, d.x).normalized() * 0.022
	var pa := Vector3(a.x, y + 0.012, a.y)
	var pb := Vector3(b.x, y + 0.012, b.y)
	_up(pa + Vector3(side.x, 0, side.y), pa - Vector3(side.x, 0, side.y), pb - Vector3(side.x, 0, side.y), col)
	_up(pa + Vector3(side.x, 0, side.y), pb - Vector3(side.x, 0, side.y), pb + Vector3(side.x, 0, side.y), col)
