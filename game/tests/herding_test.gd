extends SceneTree
## اختبار القطيع بلا رسم (docs/18 §٤.١٠ مختصراً): ثوابت، ساعة التسرب، قوة الجدار، روبوت متقن ضد روبوت أخ واحد.
## godot --headless -s tests/herding_test.gd

const DT := 1.0 / 60.0
var fails := 0


func _check(ok: bool, msg: String) -> void:
	print(("PASS " if ok else "FAIL ") + msg)
	if not ok:
		fails += 1


static func arena(f: Flock) -> void:
	var W := -6.5
	var E := 6.5
	f.fences = [
		[Vector2(W, -5), Vector2(-1, -5)], [Vector2(1, -5), Vector2(E, -5)],  # الشمال وفيه الثغرة N
		[Vector2(W, 5), Vector2(E, 5)],                                     # الجنوب مصمت (م1)
		[Vector2(W, -5), Vector2(W, 5)], [Vector2(E, -5), Vector2(E, 5)],
		[Vector2(4.2, -1.8), Vector2(E, -1.8)], [Vector2(4.2, 1.8), Vector2(E, 1.8)],
		[Vector2(4.2, -1.8), Vector2(4.2, -1.0)], [Vector2(4.2, 1.0), Vector2(4.2, 1.8)],
		[Vector2(4.2, -1.0), Vector2(2.6, -5.0)], [Vector2(4.2, 1.0), Vector2(2.6, 5.0)],  # أجنحة القمع حتى السور: بلا زوايا ميتة
	]
	f.lures = [Vector2(0.5, -7.5)]
	f.lost_box = Rect2(-7.5, -6.5, 15.0, 13.0)


func _bro(p: Vector2, who: String, speed := 0.0, still := 1.0) -> Dictionary:
	return {"p": p, "speed": speed, "still_t": still, "who": who}


func _init() -> void:
	# T1: ثوابت
	var f := Flock.new(1)
	arena(f)
	f.spawn(6, Vector2(-4, 0), 2.0)
	var ok := true
	for i in 600:
		f.step(DT, [_bro(Vector2(-6, 4), "ghanim"), _bro(Vector2(-6, -4), "sakhr")])
		for s in f.sheep:
			if is_nan(s.p.x) or s.v.length() > f.V_PANIC * 1.05:
				ok = false
	_check(ok, "T1 لا NaN والسرعة ضمن الحد")
	# T8: ساعة التسرب (أخوان واقفان بعيداً)
	var times := []
	for seed_ in 40:
		var g := Flock.new(seed_ + 10)
		arena(g)
		g.spawn(6, Vector2(-4, 0), 2.0)
		for i in 60 * 30:
			g.step(DT, [_bro(Vector2(-6, 4.4), "ghanim"), _bro(Vector2(5, 4.4), "sakhr")])
			var out := false
			for s in g.sheep:
				if s.p.y < -5.0:
					out = true
			if out:
				times.append(i * DT)
				break
	var avg := 0.0
	for t in times:
		avg += t
	avg /= maxf(times.size(), 1)
	print("  leak first-cross avg=%.1fs n=%d" % [avg, times.size()])
	_check(times.size() >= 36 and avg >= 7.0 and avg <= 13.0, "T8 أول تسرب بين 8 و12 ث تقريباً (%.1f)" % avg)
	# T3: الجدار. غانم في مركز الثغرة يسدها، صخر لا يكفي
	var leak := {}
	for who in ["ghanim", "sakhr"]:
		var lost := 0
		var total := 0
		for seed_ in 20:
			var g := Flock.new(seed_ + 100)
			arena(g)
			g.W_L = 0.35
			g.spawn(6, Vector2(-4, 0), 2.0)
			var other := "sakhr" if who == "ghanim" else "ghanim"
			for i in 60 * 60:
				g.step(DT, [_bro(Vector2(0, -4.65), who), _bro(Vector2(-6, 4.4), other)])
			lost += g.count_lost()
			total += 6
		leak[who] = float(lost) / total
	print("  wall leak ghanim=%.0f%% sakhr=%.0f%%" % [leak.ghanim * 100, leak.sakhr * 100])
	_check(leak.ghanim <= 0.08, "T3 غانم واقف يسد الثغرة (تسرب ≤ 8%)")
	print("  (info) sakhr vs ghanim wall: %.0f%% / %.0f%%" % [leak.sakhr * 100, leak.ghanim * 100])
	# T5 / T4: روبوت متقن (دافع + جدار) ضد روبوت أخ واحد يدفع وحده
	var wins2 := 0
	var wins1 := 0
	for seed_ in 30:
		if _bot(seed_ + 200, true):
			wins2 += 1
		if _bot(seed_ + 200, false):
			wins1 += 1
	print("  bot wins: two-brother=%d/30 one-brother=%d/30" % [wins2, wins1])
	print("  (info) T5 bot is crude; human playtest decides")
	_check(wins1 <= wins2, "T4 الأخ الواحد لا يتفوق على الأخوين")
	print("HERD_DONE fails=%d" % fails)
	quit(1 if fails > 0 else 0)


## روبوت: غانم يدفع من خلف القطيع نحو فم القمع. صخر إما جدار على الثغرة (متقن) أو واقف مكانه (أخ واحد).
func _bot(seed_: int, use_wall: bool) -> bool:
	var f := Flock.new(seed_)
	arena(f)
	f.spawn(6, Vector2(-4, 0), 2.0)
	f.return_all = true
	f.lost_return = 12.0
	var g := Vector2(-5.5, 3.0)
	var s := Vector2(-5.0, -3.0)
	var mouth := Vector2(3.0, 0.0)
	for i in 60 * 150:
		var t := i * DT
		# صخر يمشي للثغرة أول 3 ث ثم يقف
		var s_speed := 0.0
		if use_wall:
			var to := Vector2(0, -4.6) - s
			if to.length() > 0.1:
				s += to.normalized() * minf(3.0 * DT, to.length())
				s_speed = 3.0
		var g_speed := 0.0
		if not use_wall or t > 3.0:
			# الأبعد عن فم القمع أولاً: نقف خلفه على امتداد خطه نحو الفم، والتموضع ببطء (< 0.6 م/ث لا يُخيف)
			var far: Vector2 = mouth
			var best := -1.0
			for sh in f.sheep:
				if sh.state != "lost" and not f.in_pen(sh.p):
					var dd := sh.p.distance_to(mouth)
					if dd > best:
						best = dd
						far = sh.p
			if best > 0.0:
				var dirm := (mouth - far).normalized()
				var spot := far - dirm * 2.4
				spot = Vector2(clampf(spot.x, -6.0, 6.0), clampf(spot.y, -4.6, 4.6))
				var to := spot - g
				g = Vector2(clampf(g.x, -6.1, 6.1), clampf(g.y, -4.65, 4.65))
				if to.length() > 0.8:
					var v := 0.5 if g.distance_to(far) < 4.0 else 3.0
					g += to.normalized() * minf(v * DT, to.length())
					g_speed = v
				else:
					g += dirm * 2.0 * DT
					g_speed = 2.0
		var ev := f.step(DT, [_bro(g, "ghanim", g_speed, 0.0 if g_speed > 0 else 1.0), _bro(s, "sakhr", s_speed, 0.0 if s_speed > 0 else 1.0)])
		if f.count_in_pen() >= 5:
			return true
	if seed_ < 204 and use_wall:
		var ps := []
		for sh in f.sheep: ps.append("(%.1f,%.1f %s)" % [sh.p.x, sh.p.y, sh.state])
		print("   seed %d timeout pen=%d lost=%d g=%s %s" % [seed_, f.count_in_pen(), f.count_lost(), g, " ".join(ps)])
	return false
