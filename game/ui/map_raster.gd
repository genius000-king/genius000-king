class_name MapRaster
## يرسم الخريطة بكسلاً بكسلاً من شبكة المشي (لا لقطة كاميرا): أرضية فاتحة، جدار داكن بحافة علوية مضيئة،
## ظل بكسل تحت الجدار، شبكة نقاط خفيفة كل 2م للمقياس، والمكان غير المستكشف ورق فاضي.
## القواعد من فن خرائط البكسل: تباين قيمة كبير بين الأرض والجدار، لوحة ألوان قليلة، بلا تنعيم.

const PAPER := Color(0, 0, 0, 0)            # شفاف: تبان البردية تحته
const FLOOR := Color("f4e4b8")
const FLOOR_HI := Color("fbf0cf")           # أرض مرتفعة (درجة/منصة)
const FLOOR_LO := Color("e6cf9a")           # أرض منخفضة
const SHADOW := Color("d2b47a")             # ظل الجدار على الأرض
const GRID := Color("e2c98e")
const WALL := Color("3b2616")
const WALL_TOP := Color("8a6038")
const WALL_SIDE := Color("5e3e22")
const FOG_EDGE := Color("c9ab72")


## rect: حدود العالم (x,z) بالمتر، ppm: بكسل لكل متر
static func build(nm: NavigationMesh, rect: Rect2, ppm: float, explored: Dictionary, start: Vector3) -> Image:
	var w := maxi(8, int(ceil(rect.size.x * ppm)))
	var h := maxi(8, int(ceil(rect.size.y * ppm)))
	var hy := PackedFloat32Array()
	hy.resize(w * h)
	hy.fill(INF)
	var verts := nm.get_vertices()
	# 1) نرسم كل مضلع مشي على شبكة ارتفاعات (نختار الطبقة الأقرب لارتفاع اللاعب)
	for pi in nm.get_polygon_count():
		var idx := nm.get_polygon(pi)
		if idx.size() < 3:
			continue
		var pts := PackedVector2Array()
		var ysum := 0.0
		var mn := Vector2(INF, INF)
		var mx := Vector2(-INF, -INF)
		for k in idx:
			var v := verts[k]
			var q := Vector2((v.x - rect.position.x) * ppm, (v.z - rect.position.y) * ppm)
			pts.append(q)
			mn = mn.min(q)
			mx = mx.max(q)
			ysum += v.y
		var y := ysum / idx.size()
		var x0 := clampi(int(floor(mn.x)), 0, w - 1)
		var x1 := clampi(int(ceil(mx.x)), 0, w - 1)
		var y0 := clampi(int(floor(mn.y)), 0, h - 1)
		var y1 := clampi(int(ceil(mx.y)), 0, h - 1)
		for py in range(y0, y1 + 1):
			for px in range(x0, x1 + 1):
				if _inside(pts, Vector2(px + 0.5, py + 0.5)):
					_put(hy, w, px, py, y, start.y)
		# المضلعات الرفيعة (باب ضيق) قد لا تغطي مركز أي بكسل: نمشي على أضلاعها كي لا ينقطع الممر
		for i in pts.size():
			var a := pts[i]
			var b := pts[(i + 1) % pts.size()]
			var n := int(ceil(a.distance_to(b) * 3.0)) + 1
			for t in n + 1:
				var q := a.lerp(b, float(t) / n)
				var qx := int(floor(q.x))
				var qy := int(floor(q.y))
				if qx >= 0 and qy >= 0 and qx < w and qy < h:
					_put(hy, w, qx, qy, y, start.y)
	# 2) نُبقي فقط الأرض الموصولة باللاعب (لا أسطح بيوت ولا جزر معزولة). قفزة ≤ 1م مسموحة.
	var reach := PackedByteArray()
	reach.resize(w * h)
	var sp := Vector2i(int((start.x - rect.position.x) * ppm), int((start.z - rect.position.y) * ppm))
	var seed := _nearest_floor(hy, w, h, sp)
	if seed >= 0:
		var stack := PackedInt32Array([seed])
		reach[seed] = 1
		while stack.size() > 0:
			var o := stack[stack.size() - 1]
			stack.remove_at(stack.size() - 1)
			var ox := o % w
			var oy := o / w
			for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var nx: int = ox + d.x
				var ny: int = oy + d.y
				if nx < 0 or ny < 0 or nx >= w or ny >= h:
					continue
				var n := ny * w + nx
				if reach[n] == 0 and hy[n] != INF and absf(hy[n] - hy[o]) <= 1.0:
					reach[n] = 1
					stack.append(n)
	# 3) المستكشف: خلايا 2م
	var seen := PackedByteArray()
	seen.resize(w * h)
	for py in h:
		for px in w:
			var wx := rect.position.x + (px + 0.5) / ppm
			var wz := rect.position.y + (py + 0.5) / ppm
			if explored.has(Vector2i(floori(wx / 2.0), floori(wz / 2.0))):
				seen[py * w + px] = 1
	# 4) التلوين
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	img.fill(PAPER)
	var base_y := start.y
	var step := maxi(2, int(round(2.0 * ppm)))  # نقطة شبكة كل 2م
	for py in h:
		for px in w:
			var o := py * w + px
			if seen[o] == 0:
				continue
			if reach[o] == 1:
				var c := FLOOR
				var dy := hy[o] - base_y
				if dy > 0.35:
					c = FLOOR_HI
				elif dy < -0.35:
					c = FLOOR_LO
				if px % step == 0 and py % step == 0:
					c = GRID
				if py > 0 and reach[o - w] == 0:  # ظل الجدار اللي فوقي (شمال)
					c = SHADOW
				elif py > 0 and reach[o - w] == 1 and hy[o - w] - hy[o] > 0.35:
					c = SHADOW  # حافة درجة
				img.set_pixel(px, py, c)
			else:
				# جدار: أي بكسل غير ممشي ملاصق لأرض (بسماكة 2)
				var d1 := _near_reach(reach, w, h, px, py, 1)
				var d2 := d1 or _near_reach(reach, w, h, px, py, 2)
				if d1:
					img.set_pixel(px, py, WALL)
				elif d2:
					# الحافة العلوية للجدار مضيئة (إحساس 3/4): إذا الأرض تحتي
					var below := py + 2 < h and reach[(py + 2) * w + px] == 1
					img.set_pixel(px, py, WALL_TOP if below else WALL_SIDE)
	# 5) حافة الضباب: بكسل منقّط حيث ينتهي المستكشف
	for py in range(1, h - 1):
		for px in range(1, w - 1):
			var o := py * w + px
			if seen[o] == 0 and (seen[o - 1] == 1 or seen[o + 1] == 1 or seen[o - w] == 1 or seen[o + w] == 1):
				if (px + py) % 2 == 0 and (reach[o] == 1 or _near_reach(reach, w, h, px, py, 1)):
					img.set_pixel(px, py, FOG_EDGE)
	return img


static func _put(hy: PackedFloat32Array, w: int, x: int, y: int, v: float, ref: float) -> void:
	var o := y * w + x
	if hy[o] == INF or absf(v - ref) < absf(hy[o] - ref):
		hy[o] = v


static func _inside(pts: PackedVector2Array, p: Vector2) -> bool:
	var sgn := 0
	var n := pts.size()
	for i in n:
		var a := pts[i]
		var b := pts[(i + 1) % n]
		var c := (b - a).cross(p - a)
		if absf(c) < 1e-6:
			continue
		var s := 1 if c > 0 else -1
		if sgn == 0:
			sgn = s
		elif s != sgn:
			return false
	return true


static func _near_reach(reach: PackedByteArray, w: int, h: int, x: int, y: int, r: int) -> bool:
	for dy in range(-r, r + 1):
		for dx in range(-r, r + 1):
			if maxi(absi(dx), absi(dy)) != r:
				continue
			var nx := x + dx
			var ny := y + dy
			if nx >= 0 and ny >= 0 and nx < w and ny < h and reach[ny * w + nx] == 1:
				return true
	return false


static func _nearest_floor(hy: PackedFloat32Array, w: int, h: int, p: Vector2i) -> int:
	for r in range(0, 12):
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				var x := p.x + dx
				var y := p.y + dy
				if x >= 0 and y >= 0 and x < w and y < h and hy[y * w + x] != INF:
					return y * w + x
	return -1
