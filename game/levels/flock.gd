class_name Flock
extends RefCounted
## قطيع الغنم (docs/18 §٤.٣): منطق خالص بلا عُقد، في مستوى الساحة (x شرق، z جنوب، الأصل مركز الساحة).
## كل نعجة: آلة حالات صغيرة + توجيه بالأولوية (لا جمع أعمى: الجمع يلغي نفسه عند الجدار).
## الأخ المتحرك «يدفع» (تهرب منه)، والأخ الواقف «جدار» (تتجنبه). هذا كل سر المهمة.

class Sheep:
	var p := Vector2.ZERO
	var v := Vector2.ZERO
	var state := "graze"   # graze / walk / flee / panic / settled / lost
	var st := 0.0          # زمن في الحالة
	var stubborn := false
	var inside_t := 0.0
	var panic_t := 0.0
	var lost_t := 0.0
	var wander_a := 0.0
	var stuck_t := 0.0
	var stuck_p := Vector2.ZERO
	var flee_raw := 0.0
	var drift_t := 0.0     # «جائعة»: تتجه للعشب وحدها (ساعة التسرب مقروءة: نعجة واحدة تمشي للثغرة)

# ---------- مقابض الضبط (كلها من الجدول ٤.٣) ----------
var R_BODY := 0.30
var V_DRIFT := 0.75   # انجراف القطيع نحو العشب بلا ضغط (ساعة التسرب)
var V_WALK := 1.1
var V_FLEE := 2.4
var V_PANIC := 3.2
var ACC := 4.0
var W_C := 1.0
var W_S := 1.6
var W_A := 0.6
var W_F := 3.0
var W_W := 2.2
var W_L := 0.25
var W_N := 0.25
var R_COH := 5.0
var COH_DEAD := 1.5
var R_SEP := 0.9
var R_ALI := 3.0
const MOVING_V := 0.6        # R2: متحرك = 0.6 م/ث فأكثر
const WALL_DELAY := 0.25     # الواقف يصير جداراً بعد ربع ثانية
const PANIC_T := 2.5
const PANIC_COOL := 4.0
const PANIC_BOTH_T := 0.4
const SETTLE_T := 1.5
const LOST_RETURN := 15.0

## ثوابت الأخوين: [R0, k] للدفع، و R_w للجدار
const PUSH := {"ghanim": [2.6, 0.35], "sakhr": [2.0, 0.30]}
const WALL := {"ghanim": 1.8, "sakhr": 1.1}

var sheep: Array[Sheep] = []
var fences: Array = []        # [[Vector2 a, Vector2 b], ...]
var gate_seg: Array = []      # جزء البوابة (يُضاف عند الإغلاق)
var gate_closed := false
var lures: Array[Vector2] = []
var pen_min := Vector2(4.2, -1.8)
var pen_max := Vector2(6.4, 1.8)
var lost_box := Rect2(-7.5, -6.5, 20.0, 13.0)  # خارجها = ضائعة
var return_at := Vector2(0, -4.2)
var rng := RandomNumberGenerator.new()
var flock_panic_cool := 0.0
var _both_t := 0.0
var panics := 0
var returned_once := false
var return_all := false  # المرحلة الأولى «الدرس»: كل ضائعة تعود بعد مدة (تكلّف وقتاً لا فشلاً)
var lost_return := LOST_RETURN
var time := 0.0
var drift_every := Vector2(5.0, 9.0)
var _next_drift := 2.5


func _init(seed_ := 7) -> void:
	rng.seed = seed_


func spawn(n: int, center: Vector2, radius: float) -> void:
	sheep.clear()
	for i in n:
		var s := Sheep.new()
		var a := TAU * i / n + rng.randf_range(-0.3, 0.3)
		s.p = center + Vector2(cos(a), sin(a)) * radius * sqrt(rng.randf_range(0.2, 1.0))
		s.wander_a = rng.randf() * TAU
		s.st = rng.randf()
		sheep.append(s)


func in_pen(p: Vector2) -> bool:
	return p.x > pen_min.x and p.x < pen_max.x and p.y > pen_min.y and p.y < pen_max.y


func count_in_pen() -> int:
	var n := 0
	for s in sheep:
		if s.state != "lost" and in_pen(s.p):
			n += 1
	return n


func count_lost() -> int:
	var n := 0
	for s in sheep:
		if s.state == "lost":
			n += 1
	return n


func centroid() -> Vector2:
	var c := Vector2.ZERO
	var n := 0
	for s in sheep:
		if s.state != "lost" and s.state != "settled":
			c += s.p
			n += 1
	return c / n if n > 0 else Vector2.ZERO


func gate_clear() -> bool:  # لا نعجة واقفة على خط البوابة نفسه (التي داخل الحظيرة تُدفع للداخل)
	for s in sheep:
		if s.state != "lost" and s.p.x > pen_min.x - 0.45 and s.p.x < pen_min.x + 0.25 and absf(s.p.y) < 1.1:
			return false
	return true


func close_gate() -> void:
	gate_closed = true
	for s in sheep:  # اللي جوّه قرب الباب تنزاح للداخل
		if s.state != "lost" and in_pen(s.p) and s.p.x < pen_min.x + R_BODY + 0.05:
			s.p.x = pen_min.x + R_BODY + 0.05
	gate_seg = [Vector2(pen_min.x, -1.0), Vector2(pen_min.x, 1.0)]


## bros: [{p: Vector2, speed: float, still_t: float, who: String, torch: bool}]
## ترجع أحداثاً: [{"e": "settled"/"lost"/"panic"/"back", "i": idx}]
func step(dt: float, bros: Array) -> Array:
	time += dt
	var ev := []
	flock_panic_cool = maxf(0.0, flock_panic_cool - dt)
	# الذعر 1: الأخوان يتحركان معاً قرب القطيع ≥ 0.4 ث (التبديل العادي لا يسببه)
	var c := centroid()
	var near_moving := 0
	for b in bros:
		if b.speed >= MOVING_V and (b.p as Vector2).distance_to(c) < 6.0:
			near_moving += 1
	_both_t = _both_t + dt if near_moving >= 2 else 0.0
	if _both_t >= PANIC_BOTH_T and flock_panic_cool <= 0.0:
		flock_panic_cool = PANIC_T + PANIC_COOL
		panics += 1
		ev.append({"e": "panic", "i": -1})
		for s in sheep:
			if s.state != "lost" and s.state != "settled":
				s.panic_t = PANIC_T
	# نعجة جائعة كل بضع ثوانٍ: تنفصل وتمشي للعشب
	_next_drift -= dt
	if _next_drift <= 0.0 and not lures.is_empty():
		_next_drift = rng.randf_range(drift_every.x, drift_every.y)
		var cands := []
		for j in sheep.size():
			var o := sheep[j]
			if o.state != "lost" and o.state != "settled" and o.drift_t <= 0.0 and not in_pen(o.p):
				cands.append(j)
		if not cands.is_empty():
			var j: int = cands[rng.randi() % cands.size()]
			sheep[j].drift_t = 12.0
			ev.append({"e": "drift", "i": j})
	for i in sheep.size():
		var s := sheep[i]
		s.st += dt
		s.drift_t = maxf(0.0, s.drift_t - dt)
		if s.state == "lost":
			s.lost_t += dt
			if (return_all or not returned_once) and s.lost_t >= lost_return:
				returned_once = true
				s.state = "walk"
				s.st = 0.0
				s.p = return_at
				s.v = Vector2.ZERO
				ev.append({"e": "back", "i": i})
			continue
		s.panic_t = maxf(0.0, s.panic_t - dt)
		var acc := _steer(s, bros)
		# السرعة حسب الحالة
		var spd := V_DRIFT * clampf(acc.length() / 0.45, 0.0, 1.0)
		if s.state == "settled":
			spd = minf(spd, 0.5)
		if s.flee_raw > 0.0 or s.state == "flee":
			spd = maxf(spd, V_WALK)
		if s.flee_raw >= 1.0:
			spd = V_FLEE
			s.drift_t = 0.0  # أخافوها: نسيت الجوع
		if s.panic_t > 0.0:
			spd = V_PANIC
		var want := acc.normalized() * spd if acc.length() > 0.02 else Vector2.ZERO
		var a := ACC * (1.6 if spd >= V_FLEE else 1.0)
		s.v = s.v.move_toward(want, a * dt)
		s.p += s.v * dt
		# حالة (مع تخلّف: لا اهتزاز بين الهرب والمشي)
		if s.state != "settled":
			var ns: String = s.state
			if s.panic_t > 0.0:
				ns = "panic"
			elif s.flee_raw > 0.0:
				ns = "flee"
			elif s.state == "flee" or s.state == "panic":
				if s.st > 0.35:
					ns = "walk"
			elif s.v.length() < 0.25:
				ns = "graze"
			else:
				ns = "walk"
			if ns != s.state:
				s.state = ns
				s.st = 0.0
		# الحظيرة
		if in_pen(s.p):
			s.inside_t += dt
			if s.state != "settled" and s.inside_t >= SETTLE_T:
				s.state = "settled"
				s.st = 0.0
				ev.append({"e": "settled", "i": i})
		else:
			s.inside_t = 0.0
			if s.state == "settled":
				s.state = "walk"
		# الضياع
		if not lost_box.has_point(s.p):
			s.state = "lost"
			s.lost_t = 0.0
			s.v = Vector2.ZERO
			ev.append({"e": "lost", "i": i})
			continue
		# عدم التعليق: مضغوطة ولا تتقدم ← دفعة جانبية
		if s.flee_raw > 0.0:
			s.stuck_t += dt
			if s.stuck_t > 1.5:
				if s.p.distance_to(s.stuck_p) < 0.5:
					s.v += s.v.orthogonal().normalized() * 1.5 if s.v.length() > 0.01 else Vector2(1.5, 0)
				s.stuck_t = 0.0
				s.stuck_p = s.p
		else:
			s.stuck_t = 0.0
			s.stuck_p = s.p
	_collide(bros)
	return ev


func _segs() -> Array:
	return fences + ([gate_seg] if gate_closed else [])


static func _closest(p: Vector2, a: Vector2, b: Vector2) -> Vector2:
	var ab := b - a
	var t := clampf((p - a).dot(ab) / maxf(ab.length_squared(), 1e-6), 0.0, 1.0)
	return a + ab * t


func _steer(s: Sheep, bros: Array) -> Vector2:
	var budget := [1.0]
	var acc := [Vector2.ZERO]
	var add := func(f: Vector2) -> void:
		var m := f.length()
		if m <= 0.00001 or budget[0] <= 0.0:
			return
		if m <= budget[0]:
			acc[0] += f
			budget[0] -= m
		else:
			acc[0] += f / m * budget[0]
			budget[0] = 0.0
	var settled := s.state == "settled"
	var panic := s.panic_t > 0.0
	# 1) الهرب من المتحرك
	var flee := Vector2.ZERO
	s.flee_raw = 0.0
	for b in bros:
		var bp: Vector2 = b.p
		var d := s.p.distance_to(bp)
		var who: String = b.who
		if b.speed >= MOVING_V:
			var rf: float = PUSH[who][0] + PUSH[who][1] * minf(b.speed, 6.4)
			var k := pow(clampf(1.0 - d / rf, 0.0, 1.0), 1.5) * W_F
			if s.stubborn:
				k *= 0.6
			if settled:
				k *= 0.3
			if k > 0.0:
				flee += (s.p - bp).normalized() * k
				s.flee_raw = maxf(s.flee_raw, k)
			# الذعر 2: جري قريب
			if b.speed > 5.5 and d < rf * 0.5 and not settled:
				s.panic_t = maxf(s.panic_t, PANIC_T)
	add.call(flee)
	# 2) الواقف جدار
	var wall := Vector2.ZERO
	for b in bros:
		if b.speed < MOVING_V and b.still_t >= WALL_DELAY:
			var bp: Vector2 = b.p
			var rw: float = 2.4 if b.get("torch", false) else WALL[b.who]
			var d := s.p.distance_to(bp)
			var k := pow(clampf(1.0 - d / rw, 0.0, 1.0), 2.0) * W_W
			if k > 0.0:
				wall += (s.p - bp).normalized() * k
	add.call(wall)
	# 3) الأسوار
	var fence := Vector2.ZERO
	for sg in _segs():
		var q := _closest(s.p, sg[0], sg[1])
		var d := s.p.distance_to(q)
		if d < 0.7 and d > 0.0001:
			fence += (s.p - q) / d * (1.0 - d / 0.7) * 2.0
	add.call(fence)
	# 4) التباعد
	var sep := Vector2.ZERO
	var coh := Vector2.ZERO
	var ncoh := 0
	var ali := Vector2.ZERO
	var nali := 0
	for o in sheep:
		if o == s or o.state == "lost":
			continue
		var d := s.p.distance_to(o.p)
		if d < R_SEP and d > 0.0001:
			sep += (s.p - o.p) / d * (1.0 - d / R_SEP)
		if d < R_COH and (o.state == "settled") == settled:
			coh += o.p
			ncoh += 1
		if d < R_ALI:
			ali += o.v
			nali += 1
	add.call(sep * W_S * (2.0 if panic else 1.0))
	# 5) الباقي معاً: تماسك + محاذاة + طُعم + تشويش
	var rest := Vector2.ZERO
	if settled:
		var pc := (pen_min + pen_max) * 0.5
		rest += (pc - s.p).limit_length(1.0) * W_C * 2.0
	else:
		if ncoh > 0:
			var cc := coh / ncoh
			var d := s.p.distance_to(cc)
			if d > COH_DEAD:
				rest += (cc - s.p) / d * clampf((d - COH_DEAD) / (R_COH - COH_DEAD), 0.0, 1.0) * W_C * (0.3 if panic else 1.0) * (0.15 if s.drift_t > 0.0 else 1.0)
		if nali > 0:
			rest += (ali / nali / V_WALK).limit_length(1.0) * W_A
		if not lures.is_empty():
			var best := lures[0]
			for l in lures:
				if s.p.distance_squared_to(l) < s.p.distance_squared_to(best):
					best = l
			var lw := (1.0 if s.drift_t > 0.0 else 0.12) * W_L * 3.2
			rest += (best - s.p).normalized() * lw * (2.0 if s.stubborn else 1.0)
	s.wander_a += rng.randf_range(-2.5, 2.5) * 0.016
	rest += Vector2(cos(s.wander_a), sin(s.wander_a)) * W_N * (2.0 if panic else 1.0)
	add.call(rest)
	return acc[0]


## تصادم صلب: النعاج لا تخترق الأسوار ولا الأخوين ولا بعضها
func _collide(bros: Array) -> void:
	var segs := _segs()
	for s in sheep:
		if s.state == "lost":
			continue
		for sg in segs:
			var q := _closest(s.p, sg[0], sg[1])
			var d := s.p.distance_to(q)
			if d < R_BODY:
				var n := (s.p - q) / d if d > 0.0001 else Vector2(0, 1)
				s.p = q + n * R_BODY
				var vn := s.v.dot(n)
				if vn < 0.0:
					s.v -= n * vn
		for b in bros:
			var bp: Vector2 = b.p
			var d := s.p.distance_to(bp)
			var mn := R_BODY + 0.24  # الكبسولة 0.32 لكن الساقان أنحف من الكتفين
			if d < mn:
				var n := (s.p - bp) / d if d > 0.0001 else Vector2(1, 0)
				s.p = bp + n * mn
	for i in sheep.size():
		var a := sheep[i]
		if a.state == "lost":
			continue
		for j in range(i + 1, sheep.size()):
			var b := sheep[j]
			if b.state == "lost":
				continue
			var d := a.p.distance_to(b.p)
			var mn := R_BODY * 1.7
			if d < mn and d > 0.0001:
				var push := (a.p - b.p) / d * (mn - d) * 0.5
				a.p += push
				b.p -= push
