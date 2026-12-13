extends ChapterBase
## الفصل الثالث «قصر ضرار» (docs/17 الفصل 3): القاعة تحت المطر (ضرار يرفض) ← C07 الرمل (صخر يسرق، الذهب يرجع رملاً، صخر يُحبس) ←
## مهمة «التسلل»: غانم وحده يلهي الحرس بكسر الجرار ويصل باب القبو ← مهمة «طوفان القبو»: صخر يسد التسرب بالوقوف،
## وغانم يرفع صناديق ضرار، وينقذان نصحي ← ضرار يرى فيعطي برضاه ← C08 الرصيف: الاختطاف.

const HALL := Vector3(10, 0, 0)
const YARD0 := Vector3(24, 0, 0)
const BASE_DOOR := Vector3(44, 0, 0)
const CELLAR := Vector3(57, 0, 0)
const QUAY := Vector3(80, 0, 0)
const NEED_BOX := 5

var phase := "walk"
var guards: Array[Guard] = []
var jars: Array[Vector3] = []
var jar_used := {}
var leaks := []          # [{pos, open, t, seal, node}]
var water := 0.0
var water_mesh: MeshInstance3D
var shelf := Vector3(57, 0, -5.2)
var boxes: Array[Throwable] = []
var saved := 0
var nushi_safe := false
var _leak_timer := 0.0
var _flood_t := 0.0


func _palette() -> String:
	return "dawn"


func _spawn_points() -> Array:
	return [HALL + Vector3(-7, 0.1, 3), HALL + Vector3(-8, 0.1, 4)]


func _build_chapter() -> void:
	_time_of_day("rain", 0.0)
	make_ground({"origin": Vector3(-4, 0, -12), "size": Vector2(100, 24), "cell": 1.0, "style": "temple_paving", "seed": 3, "amp": 0.0, "flats": [], "paths": []}, Color("c8b394"))
	var lp := LowPoly.new(41)
	var marble := Color("d8cdb8")
	# القاعة
	seg_wall(Vector3(0, 0, -6), Vector3(20, 0, -6), 4.0, "plain", lp, marble)
	seg_wall(Vector3(0, 0, -6), Vector3(0, 0, 6), 4.0, "plain", lp, marble)
	for k in 5:
		for side in [-3.5, 3.5]:
			var p := Vector3(2.5 + k * 3.8, 0, side)
			if not kit("marble_column", lp, [p, 0.0, 1.0, k, 3.6]):
				lp.cyl(p, 3.6, 0.3, 0.3, marble, 8)
			_box(p + Vector3(0, 1.8, 0), Vector3(0.6, 3.6, 0.6), Color.WHITE, false)
	kit("fountain", lp, [HALL, 0.0, 1.0, 1])
	_box(HALL + Vector3(0, 0.4, 0), Vector3(2.4, 0.8, 2.4), Color.WHITE, false)
	solid_box(Vector3(16, 0.5, -4.6), Vector3(0.9, 1.0, 0.9), Color("8a6f56"), lp)  # قاعدة التمثال
	kit("palace_arch", lp, [Vector3(20, 0, 0), PI / 2, 1.0, 1])
	# الحوش: سواتر وجرار وحارسان
	seg_wall(Vector3(22, 0, -8), Vector3(46, 0, -8), 3.0, "plain", lp, marble.darkened(0.1))
	seg_wall(Vector3(46, 0, -8), Vector3(46, 0, 8), 3.0, "plain", lp, marble.darkened(0.1))
	for c in [Vector3(28, 0, -3), Vector3(31, 0, 3.5), Vector3(35, 0, -1), Vector3(39, 0, 4), Vector3(41, 0, -4)]:
		solid_box(c + Vector3(0, 0.7, 0), Vector3(1.6, 1.4, 1.2), Color("7e6a5a"), lp)
		kit("crates_baskets", lp, [c + Vector3(0.9, 0, 0.8), 0.0, 1.0, int(c.x)])
	for j in [Vector3(26, 0, 5), Vector3(33, 0, -6), Vector3(37, 0, 6.5), Vector3(43, 0, -6.5)]:
		jars.append(j)
		if not kit("water_jar", lp, [j, 0.0, 1.2, int(j.x)]):
			lp.cyl(j, 0.6, 0.22, 0.14, Color("a0532c"), 7)
	lp.box(BASE_DOOR + Vector3(1.6, 1.1, 0), Vector3(0.3, 2.2, 1.6), Color("4a3a42"))
	# القبو
	var cel := Color("5a4a52")
	seg_wall(Vector3(50, 0, -6), Vector3(64, 0, -6), 3.0, "plain", lp, cel)
	seg_wall(Vector3(50, 0, -6), Vector3(50, 0, 6), 3.0, "plain", lp, cel)
	seg_wall(Vector3(64, 0, -6), Vector3(64, 0, 6), 3.0, "plain", lp, cel)
	_box(Vector3(57, 1.5, 6.2), Vector3(14, 3, 0.4), Color.WHITE, false)
	lp.box(Vector3(57, 0.25, 6.2), Vector3(14, 0.5, 0.4), cel)
	lp.box(shelf + Vector3(0, 1.2, 0), Vector3(4.0, 0.12, 0.7), Color("6a4227"))
	for sx in [-1.9, 1.9]:
		lp.box(shelf + Vector3(sx, 0.6, 0), Vector3(0.12, 1.2, 0.7), Color("5b4b3d"))
	# الرصيف
	kit("quay_edge", lp, [Vector3(70, 0, -4), Vector3(92, 0, -4), 0.7, 1])
	_box(Vector3(81, 0.5, -4.4), Vector3(22, 1.0, 0.4), Color.WHITE, false)
	for k in 4:
		kit("bollard", lp, [Vector3(72 + k * 5, 0, -3.4), 0.0, 1.0, k])
	kit("felucca", lp, [Vector3(84, -0.4, -7), 0.2, 1.0, 1, true])
	mesh_of(lp)
	var sea := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(30, 10)
	sea.mesh = pm
	sea.position = Vector3(81, -0.3, -9)
	sea.material_override = _mat(Color("3d5a70"), 0.1)
	level.add_child(sea)
	water_mesh = MeshInstance3D.new()
	var wm := PlaneMesh.new()
	wm.size = Vector2(14, 12)
	water_mesh.mesh = wm
	var wmat := StandardMaterial3D.new()
	wmat.albedo_color = Color(0.3, 0.42, 0.55, 0.65)
	wmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	water_mesh.material_override = wmat
	water_mesh.position = CELLAR + Vector3(0, -0.1, 0)
	water_mesh.visible = false
	level.add_child(water_mesh)
	npc("ضرار", {"robe": Color("2b2640"), "head": "none", "beard": false, "height": 1.78}, Vector3(15, 0, -3.4), -PI / 2, 8)
	npc("نصحي", {"robe": Color("6b5a6a"), "head": "scarf", "beard": true, "height": 1.62}, CELLAR + Vector3(5.6, 0, 4.4), PI, 9)
	for k in 2:
		var g := Guard.new()
		level.add_child(g)
		var body := person({"robe": Color("e8d3b4"), "head": "none", "height": 1.85}, 20 + k, false)
		var pts := [Vector3(27, 0, -6.2), Vector3(27, 0, 6.2)] if k == 0 else [Vector3(42.5, 0, 6.5), Vector3(33.5, 0, 6.5), Vector3(33.5, 0, -5.8), Vector3(42.5, 0, -5.8)]
		g.setup(body, pts, 6.0, 62.0)
		g.speed = 1.4 + k * 0.2
		g.visible = false
		g.process_mode = Node.PROCESS_MODE_DISABLED
		guards.append(g)


func _start_chapter() -> void:
	music("alexandria", 2.0)
	objective("قاعة العرض: ضرار بيه")
	goal_pos = Vector3(14, 0, -2.5)
	zone("dirar", Vector3(14, 0, -2), 2.5, _c_refuse)
	if Engine.has_meta("skip_intro"):
		return
	await wait(0.8)
	await scene([
		["", "إسكندرية. مطر على السقف الزجاجي. قصر أبيض، وكل شيء فيه في مكانه."],
		["صخر", "ده بيت ولا متحف؟"],
		["غانم", "الاتنين. اسكت ودعني أتكلم."],
	])


func _c_refuse() -> void:
	phase = "scene"
	goal_pos = null
	objective("")
	place(ghanim, Vector3(12.6, 0, -2.2))
	place(sakhr, Vector3(12.8, 0, -0.9))
	sakhr.follow_target = null
	await scene([
		["ضرار", "مِسعَر قال إنك هتيجي. ادخل. ما تلمسش حاجة."],
		["غانم", "ضرار بيه، التمثال ده… عايز أشتريه تاني. بأي تمن."],
		["ضرار", "أنا ما ببيعش. أنا بأكمّل. الحاجة اللي بتدخل هنا ما بتطلعش."],
		["صخر", "حتى لو كانت مش بتاعتك؟"],
		["ضرار", "(يبتسم) كل حاجة هنا كانت مش بتاعتي. لحد ما بقت."],
		["ضرار", "الضيافة لحد المغرب. بعدها الباب."],
	], Vector3(14, 0.9, -2.5))
	await _c07()


func _c07() -> void:
	await fade_out(0.4)
	sky("rain", 0.1)
	place(ghanim, Vector3(14.6, 0, -2.6))
	place(sakhr, Vector3(15.6, 0, -3.8))
	npcs["ضرار"].position = Vector3(11, 0, 1)
	await fade_in(0.6)
	await scene([
		["", "القاعة فاضية. المطر يدق. التمثال على قاعدته لوحده."],
		["صخر", "(هامساً) غانم… بصّ."],
		["", "غانم يرى. ويسكت."],
		["صخر", "أنا اللي هعمل. إنت ما شفتش حاجة."],
		["غانم", "…بسرعة."],
		["صخر", "ده بيدفى… لأ لأ لأ!"],
		["", "الذهب يذوب رملاً بين صوابعه… ويرجع يتجمع فوق القاعدة."],
		["ضرار", "شكراً يا ولد. وفّرت عليّ الاعتذار."],
		["غانم", "ضرار بيه، أرجوك…"],
		["ضرار", "الشرطة بكرة. الليلة… ضيف عندي. في القبو."],
	], Vector3(15, 0.9, -3))
	sting("sting_danger")
	game.flags["silence_alex"] = true
	await _start_sneak()


# ---------- «التسلل» ----------

func _start_sneak() -> void:
	await fade_out(0.4)
	set_solo(true)
	sky("night", 0.1)
	torch.visible = false
	place(ghanim, YARD0 + Vector3(-1, 0, 0))
	for g in guards:
		g.visible = true
		g.process_mode = Node.PROCESS_MODE_INHERIT
		g.reset_alert()
	jar_used.clear()
	phase = "sneak"
	music("cave_tension", 1.0)
	objective("انزل للقبو — اكسر جرّة تلهي الحارس")
	goal_pos = BASE_DOOR
	await fade_in(0.6)
	if not said.has("sneak1"):
		said["sneak1"] = true
		_say(ghanim, "لو شافوني… مش هيبقى في حد يطلّعه.", "", true)


func _update_sneak(delta: float) -> void:
	for g in guards:
		var seen := g.tick(delta, [ghanim])
		if seen:
			_sneak_caught()
			return
	if _flat(ghanim.position - BASE_DOOR) < 1.6:
		_start_flood()


func _sneak_caught() -> void:
	phase = "scene"
	sting("sting_fail")
	shake = 0.3
	await scene([["", "«إنت! واقف عندك!»… غانم يُجرّ للباب الخلفي."]])
	await fade_out(0.3)
	place(ghanim, YARD0 + Vector3(-1, 0, 0))
	for g in guards:
		g.reset_alert()
	jar_used.clear()
	phase = "sneak"
	await fade_in(0.4)


func _break_jar(j: Vector3) -> void:
	jar_used[j] = true
	snd("crack", 1.0, -2.0)
	_shatter(j + Vector3(0, 0.3, 0), "jar")
	var best: Guard = null
	for g in guards:
		if best == null or g.position.distance_to(j) < best.position.distance_to(j):
			best = g
	best.distract(j, 5.0)
	hud.bark(best, 2.0, "الحارس", "إيه ده؟!")


# ---------- «طوفان القبو» ----------

func _start_flood() -> void:
	phase = "scene"
	await fade_out(0.4)
	for g in guards:
		g.visible = false
		g.process_mode = Node.PROCESS_MODE_DISABLED
	set_solo(false)
	sky("cave", 0.1)
	torch.visible = true
	place(ghanim, CELLAR + Vector3(-5, 0, 3))
	place(sakhr, CELLAR + Vector3(-4, 0, 1.5))
	_set_active(ghanim)
	await fade_in(0.5)
	await scene([
		["صخر", "غانم! جيت!"],
		["غانم", "اسكت. يلا نطلع."],
		["", "رعد. الحيطة الشمال بتعرق… ثم تنفجر منها المية."],
		["نصحي", "(من آخر القبو) الحقوني! رجلي محشورة!"],
		["ضرار", "(من على السلم) الصناديق! حاجاتي!"],
		["صخر", "أنا أسد الخروم. إنت شيل الصناديق فوق الرف!"],
	], CELLAR + Vector3(0, 0.9, 0))
	_setup_flood()


func _setup_flood() -> void:
	phase = "flood"
	water = 0.0
	saved = 0
	nushi_safe = false
	_flood_t = 0.0
	_leak_timer = 2.0
	for l in leaks:
		l.node.queue_free()
	leaks.clear()
	for b in boxes:
		if is_instance_valid(b):
			items.erase(b)
			b.queue_free()
	boxes.clear()
	for k in 7:
		var p := CELLAR + Vector3(-5 + (k % 4) * 3.0, 0.05, -1.5 + int(k / 4) * 3.5)
		boxes.append(_add_item("crate", p))
	water_mesh.visible = true
	music("chase", 1.0)
	objective("صخر: قف على الخرم — غانم: الصناديق للرف")
	npcs["ضرار"].position = CELLAR + Vector3(-6.2, 0, -4.6)


func _add_leak() -> void:
	var spots := [Vector3(-5.5, 0, -5.2), Vector3(-2, 0, -5.3), Vector3(3.5, 0, -5.3), Vector3(6.3, 0, -2), Vector3(-6.3, 0, 2.2), Vector3(6.3, 0, 3)]
	var free := []
	for sp in spots:
		var used := false
		for l in leaks:
			if l.pos.distance_to(CELLAR + sp) < 0.5 and l.open:
				used = true
		if not used:
			free.append(sp)
	if free.is_empty():
		return
	var p: Vector3 = CELLAR + free[randi() % free.size()]
	var node := CPUParticles3D.new()
	node.amount = 24
	node.lifetime = 0.8
	node.direction = Vector3(0, 0.6, 1) if p.z < CELLAR.z else Vector3(-sign(p.x - CELLAR.x), 0.6, 0)
	node.spread = 18.0
	node.initial_velocity_min = 2.0
	node.initial_velocity_max = 3.0
	var sm := SphereMesh.new()
	sm.radius = 0.06
	sm.height = 0.12
	node.mesh = sm
	node.material_override = _mat(Color("9db8c6"), 0.3)
	node.position = p + Vector3(0, 0.8, 0)
	level.add_child(node)
	leaks.append({"pos": p, "open": true, "seal": 0.0, "node": node})
	snd("crack", 0.7, -6.0)


func _update_flood(delta: float) -> void:
	_flood_t += delta
	_leak_timer -= delta
	var open := 0
	for l in leaks:
		if l.open:
			open += 1
	if _leak_timer <= 0.0 and open < 3:
		_leak_timer = randf_range(5.0, 8.0) - minf(_flood_t / 40.0, 2.5)
		_add_leak()
	for l in leaks:
		if not l.open:
			continue
		var plug := false
		for b in [ghanim, sakhr]:
			if _flat(b.position - l.pos) < 0.9 and Vector2(b.velocity.x, b.velocity.z).length() < 0.6:
				plug = true
		# صخر يسدّه بالخرقة في 1.2 ث؛ غانم يداه مشغولتان فيبطئه فقط
		var rate := 0.0
		if plug and _flat(sakhr.position - l.pos) < 0.9:
			rate = 1.0 / 1.2
		elif plug:
			rate = 0.25
		l.seal += rate * delta
		if l.seal >= 1.0:
			l.open = false
			l.node.emitting = false
			snd("plate", 0.8, -6.0)
	open = 0
	for l in leaks:
		if l.open:
			open += 1
	water = clampf(water + open * 0.0045 * delta * 60.0 / 60.0 * 1.0, 0.0, 1.0)
	water_mesh.position.y = -0.05 + water * 0.9
	bar("water", "المية", water, Color("6f93ad"))
	hud.set_count(Hud.digits(saved) + "/" + Hud.digits(NEED_BOX))
	sakhr.speed_mult = 1.0 - water * 0.4
	ghanim.speed_mult = 1.0 - water * 0.3
	# على الرف
	for b in [ghanim]:
		if b.carrying != null and _flat(b.position - shelf) < 1.6:
			pass
	if not nushi_safe and _flat(sakhr.position - npcs["نصحي"].position) < 1.3 and water > 0.15:
		_rescue_nushi()
	if water >= 1.0:
		_flood_fail()
	elif saved >= NEED_BOX and nushi_safe:
		_flood_win()


func _rescue_nushi() -> void:
	nushi_safe = true
	snd("pluck", 1.5, -4.0)
	say_npc("نصحي", "الله يسترك يا ابني!")
	_say(sakhr, "اطلع على السلم يا عم!", "", true)
	var tw := create_tween()
	tw.tween_property(npcs["نصحي"], "position", CELLAR + Vector3(-6.0, 0, -3.6), 2.0)


func _flood_fail() -> void:
	phase = "scene"
	sting("sting_fail")
	clear_bars()
	await scene([["", "المية وصلت للركب… ضرار يصرخ يطلّعوهم. البرق يطفي، ثم يرجع."], ["صخر", "تاني! أنا أسرع المرة دي!"]])
	_setup_flood()


func _flood_win() -> void:
	phase = "scene"
	clear_bars()
	hud.set_count("")
	objective("")
	for l in leaks:
		l.node.emitting = false
	sting("sting_win")
	await wait(1.0)
	await scene([
		["", "المية تقف. الصناديق على الرف. نصحي على السلم يرتعش."],
		["ضرار", "(ينزل السلم ببطء) نصحي شغال عندي من أربعين سنة. أنا… ما نزلتش."],
		["ضرار", "والولد ده نزل. للراجل، مش للصناديق."],
		["ضرار", "(يطلّع التمثال من جيبه) الحاجة اللي بتملكني… خدها. عطية. برضايا."],
		["غانم", "(يتردد) …شكراً."],
		["", "غبار ذهبي خفيف يلزق في كفّي غانم ولا يطلع."],
	], CELLAR + Vector3(-4, 0.9, -2))
	sting("sting_statue")
	game.statues += 1
	game.flags["consent_dirar"] = true
	await _c08()


func _c08() -> void:
	await fade_out(0.6)
	sky("night", 0.1)
	music("night_camp", 2.0)
	place(ghanim, QUAY + Vector3(-4, 0, -1))
	place(sakhr, QUAY + Vector3(-3, 0, -0.2))
	for k in 3:
		npc("ملثّم%d" % k, {"robe": Color("e8d3b4"), "head": "scarf", "height": 1.85}, QUAY + Vector3(3 + k * 0.8, 0, 1.6 - k * 0.6), PI, 30 + k)
	await fade_in(0.8)
	await scene([
		["", "الرصيف. ضباب رمادي أزرق. الأخوان يتعانقان."],
		["صخر", "خرجنا! شفتني يا دكتور؟ أنا مش ضعيف خالص."],
		["غانم", "شفتك يا صخر. أنا اللي كنت ضعيف."],
		["", "صخر يصفّر لحن أمهما. ثلاثة رجال بأكتاف بيضاء وحزام أحمر يخرجون من الضباب."],
		["الملثّم", "هو ده. هات الولد."],
		["غانم", "صخر!"],
		["صخر", "غانم! ما تنساش تكلم ماما!"],
	], QUAY + Vector3(-1, 0.9, 0))
	sting("sting_danger")
	set_solo(true)
	for k in 3:
		npcs["ملثّم%d" % k].visible = false
	await scene([["", "على الأرض، في كف غانم: خيط أحمر أوكر بعقدة سوداء."], ["غانم", "…الأقصر."]])
	game.flags["kidnap"] = true
	end_chapter()


# ---------- الربط ----------

func _level_context() -> Dictionary:
	match phase:
		"sneak":
			for j in jars:
				if not jar_used.has(j) and _flat(active.position - j) < 1.3:
					return {"verb": "اكسر الجرة", "id": "jar"}
			return {"id": "none"}
		"flood":
			if active.carrying != null and _flat(active.position - shelf) < 1.8:
				return {"verb": "على الرف", "id": "shelf"} if active == ghanim else {"verb": "مش طايل", "id": "short"}
			if active == sakhr and active.carrying == null and _nearest_item(active) != null:
				return {"verb": "ثقيل!", "id": "heavy"}
			return {}
		"walk":
			return {}
	return {"id": "none"}


func _level_action(id: String) -> void:
	match id:
		"jar":
			for j in jars:
				if not jar_used.has(j) and _flat(active.position - j) < 1.3:
					_break_jar(j)
					break
		"shelf":
			var it: Throwable = active.carrying
			active.carrying = null
			it.get_parent().remove_child(it)
			level.add_child(it)
			it.state = Throwable.State.LOST
			items.erase(it)
			it.position = shelf + Vector3(-1.6 + saved * 0.8, 1.27, 0)
			saved += 1
			snd("pluck", [1.0, 1.125, 1.3333, 1.5, 1.7778][mini(saved - 1, 4)], -5.0)
		"short":
			_say(sakhr, "الرف عالي عليّ!", "", true)
		"heavy":
			_say(sakhr, "ده تقيل… شيله إنت.", "", true)


func _chapter_physics(delta: float) -> void:
	match phase:
		"sneak":
			_update_sneak(delta)
		"flood":
			_update_flood(delta)


func _test_run(t) -> void:
	ghanim.position = Vector3(14, 0.1, -2)
	await t.until(func(): return phase == "sneak", 40.0)
	t.check(solo and not sakhr.visible, "ch3: صخر محبوس وغانم وحده")
	ghanim.position = jars[0] + Vector3(0.5, 0.1, 0)
	await t.frames(2)
	t.check(_level_context().get("id", "") == "jar", "ch3: فعل كسر الجرة")
	_action()
	t.check(guards[0].is_distracted() or guards[1].is_distracted(), "ch3: الحارس يلتفت للصوت")
	ghanim.position = BASE_DOOR + Vector3(-0.5, 0.1, 0)
	await t.until(func(): return phase == "flood", 30.0)
	t.check(boxes.size() == 7 and not solo, "ch3: القبو والصناديق وصخر رجع")
	await t.secs(4.0)
	t.check(leaks.size() >= 1, "ch3: الخروم تظهر")
	var l0 = leaks[0]
	_set_active(sakhr)
	sakhr.position = l0.pos + Vector3(0, 0.1, 0.3)
	await t.secs(2.0)
	t.check(not l0.open, "ch3: صخر واقف يسد الخرم")
	_set_active(ghanim)
	for k in NEED_BOX:
		var it: Throwable = boxes[k]
		it.get_parent().remove_child(it)
		ghanim.carry_anchor.add_child(it)
		ghanim.carrying = it
		ghanim.position = shelf + Vector3(0, 0.1, 1.0)
		await t.frames(2)
		_action()
	water = 0.3
	sakhr.position = npcs["نصحي"].position + Vector3(0.6, 0.1, 0)
	await t.until(func(): return finished, 60.0)
	t.check(game.flags.get("consent_dirar", false) and game.flags.get("kidnap", false), "ch3: ضرار أعطى برضاه، ثم الخطف")


func _pot_ok(p: Vector3) -> bool:
	return _flat(p - CELLAR) > 12.0
