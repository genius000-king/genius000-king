extends ChapterBase
## الفصل الرابع «المكانان» (docs/17 الفصل 4): القطار (C09) ← ساحة سطيح (C10: يعطي «الرجل» ببلاش — عطية مشبوهة) ←
## مهمة المكانين: غانم فوق في المعبد (ظهر أبيض)، وصخر تحت في المقبرة (بنفسجي داكن). كل تبديل يغيّر العالم.
## غانم يشد الرافعات (تفتح بوابة تحت 9 ث) ويدق الجرس (حارس المقبرة يصعد يتفرج). صخر يولّع المواقد ويعبر ← C11 «اللحن».

const TEMPLE := Vector3(0, 0, 0)
const TOMB := Vector3(100, 0, 0)
const GATE_OPEN := 9.0

var phase := "walk"
var levers := []      # [{pos, gate}]
var gates := []       # [{x, body, mesh, open_t}]
var bell := Vector3(18, 0, -6)
var tomb_guard: Guard
var braziers := []    # [{pos, lit, light}]
var checkpoint := TOMB + Vector3(2, 0, 0)
var _bell_cool := 0.0


func _palette() -> String:
	return "noon"


func _spawn_points() -> Array:
	return [TEMPLE + Vector3(2, 0.1, 2), TOMB + Vector3(2, 0.1, 0)]


func _build_chapter() -> void:
	make_ground({"origin": Vector3(-6, 0, -14), "size": Vector2(160, 28), "cell": 1.0, "style": "temple_paving", "seed": 4, "amp": 0.0, "flats": [], "paths": []}, Color("d0b384"))
	var lp := LowPoly.new(51)
	# المعبد (غانم): أعمدة بردي، صرح، مسلة، أبو الهول، والرافعات والجرس
	for k in 6:
		for side in [-3.0, 3.0]:
			var p := TEMPLE + Vector3(6 + k * 4.0, 0, side)
			if not kit("papyrus_column", lp, [p, 0.0, 1.0, k]):
				lp.cyl(p, 4.0, 0.45, 0.4, Color("c8b394"), 8)
			_box(p + Vector3(0, 2, 0), Vector3(0.9, 4, 0.9), Color.WHITE, false)
	kit("pylon", lp, [TEMPLE + Vector3(32, 0, 0), PI / 2, 1.0, 1])
	_box(TEMPLE + Vector3(33, 3, -6), Vector3(3, 6, 6), Color.WHITE, false)
	_box(TEMPLE + Vector3(33, 3, 6), Vector3(3, 6, 6), Color.WHITE, false)
	kit("obelisk", lp, [TEMPLE + Vector3(-2, 0, -6), 0.0, 1.0, 1])
	kit("sphinx_small", lp, [TEMPLE + Vector3(-1, 0, 6), 0.0, 1.0, 1])
	seg_wall(TEMPLE + Vector3(-4, 0, -9), TEMPLE + Vector3(32, 0, -9), 3.2, "temple", lp)
	var lp_pos := [TEMPLE + Vector3(10, 0, -6.5), TEMPLE + Vector3(19, 0, 6.5), TEMPLE + Vector3(28, 0, -6.5)]
	for k in 3:
		levers.append({"pos": lp_pos[k], "gate": k})
		lp.box(lp_pos[k] + Vector3(0, 0.5, 0), Vector3(0.4, 1.0, 0.4), Color("6b5a6a"))
		lp.box(lp_pos[k] + Vector3(0, 1.2, 0.1), Vector3(0.1, 0.8, 0.1), Color("b8803e"))
	lp.cyl(bell + Vector3(0, 0, 0), 2.2, 0.08, 0.08, Color("5b4b3d"))
	lp.cone(bell + Vector3(0, 1.7, 0), 0.5, 0.3, Color("b8803e"), 8)
	# المقبرة (صخر): ممر 4 م، ثلاث بوابات، طاقات للاختباء، سلم جانبي للحارس، وقاعة النقوش
	var stone := Color("4a3a55")
	# الشمال عالٍ (خلفية)، والجنوب منخفض للعين صلب للحارس (قطع للكاميرا). فتحات عند الطاقات.
	seg_wall(TOMB + Vector3(0, 0, -2), TOMB + Vector3(19, 0, -2), 3.0, "glyph", lp)
	seg_wall(TOMB + Vector3(21, 0, -2), TOMB + Vector3(46, 0, -2), 3.0, "glyph", lp)
	for seg in [[0.0, 16.0], [18.0, 22.0], [24.0, 46.0]]:
		_low_wall(lp, TOMB + Vector3(seg[0], 0, 2), TOMB + Vector3(seg[1], 0, 2), stone)
	seg_wall(TOMB + Vector3(0, 0, -2), TOMB + Vector3(0, 0, 2), 3.0, "plain", lp, stone)
	for nx in [17.0, 23.0]:  # طاقة جنوبية للاختباء
		_cut_niche(lp, TOMB + Vector3(nx, 0, 2), 1, stone)
	_cut_niche(lp, TOMB + Vector3(20, 0, -2), -1, stone)  # سلم الحارس (شمال)
	kit("stairs", lp, [TOMB + Vector3(20, 0, -3.4), 0.0, 0.8, 1, 4])
	for k in 3:
		var gx := 10.0 + k * 10.0
		var body := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = Vector3(0.4, 3.0, 4.0)
		cs.shape = bs
		body.add_child(cs)
		body.position = TOMB + Vector3(gx, 1.5, 0)
		level.add_child(body)
		var m := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.35, 2.8, 3.8)
		m.mesh = bm
		m.material_override = _mat(Color("6a5a58"))
		body.add_child(m)
		gates.append({"x": gx, "body": body, "open_t": 0.0})
	seg_wall(TOMB + Vector3(46, 0, -5), TOMB + Vector3(46, 0, 5), 3.0, "glyph", lp)
	seg_wall(TOMB + Vector3(40, 0, -5), TOMB + Vector3(46, 0, -5), 3.0, "glyph", lp)
	for bx in [5.0, 15.0, 25.0, 35.0]:
		var bp := TOMB + Vector3(bx, 0, -1.4)
		kit("brazier", lp, [bp, 0.0, 1.0, int(bx), false])
		braziers.append({"pos": bp, "lit": false, "light": null})
	mesh_of(lp)
	npc("سطيح", {"robe": Color("e8d3b4"), "head": "turban", "beard": true, "height": 1.8}, TEMPLE + Vector3(6, 0, 0.8), PI, 12)
	npc("فرقد", {"robe": Color("f4e6c0"), "head": "none", "height": 1.15}, TOMB + Vector3(43, 0, 0), PI, 13)
	var glow := OmniLight3D.new()
	glow.light_color = Color(1, 0.8, 0.35)
	glow.light_energy = 1.4
	glow.omni_range = 4.0
	glow.position.y = 1.0
	npcs["فرقد"].add_child(glow)
	npcs["فرقد"].visible = false
	tomb_guard = Guard.new()
	level.add_child(tomb_guard)
	tomb_guard.setup(person({"robe": Color("e8d3b4"), "head": "scarf", "height": 1.85}, 14, false), [TOMB + Vector3(12.5, 0, 0), TOMB + Vector3(27.5, 0, 0)], 7.0, 50.0)
	tomb_guard.speed = 1.2


func _cut_niche(lp: LowPoly, at: Vector3, side: int, c: Color) -> void:
	# طاقة 2 م عرض و1.6 م عمق خلف الجدار
	var z2 := at.z + side * 1.6
	if side > 0:
		_low_wall(lp, Vector3(at.x - 1, 0, z2), Vector3(at.x + 1, 0, z2), c)
		_low_wall(lp, Vector3(at.x - 1, 0, at.z), Vector3(at.x - 1, 0, z2), c)
		_low_wall(lp, Vector3(at.x + 1, 0, at.z), Vector3(at.x + 1, 0, z2), c)
		return
	seg_wall(Vector3(at.x - 1, 0, z2), Vector3(at.x + 1, 0, z2), 3.0, "plain", lp, c)
	seg_wall(Vector3(at.x - 1, 0, at.z), Vector3(at.x - 1, 0, z2), 3.0, "plain", lp, c)
	seg_wall(Vector3(at.x + 1, 0, at.z), Vector3(at.x + 1, 0, z2), 3.0, "plain", lp, c)


func _low_wall(lp: LowPoly, a: Vector3, b: Vector3, c: Color) -> void:
	seg_wall(a, b, 0.6, "plain", lp, c)
	var mid := (a + b) * 0.5
	var ln := Vector2(b.x - a.x, b.z - a.z).length()
	var blk := _box(mid + Vector3(0, 1.5, 0), Vector3(ln + 0.3, 3.0, 0.3), Color.WHITE, false)
	blk.rotation.y = -atan2(b.z - a.z, b.x - a.x)


func _start_chapter() -> void:
	set_solo(true)
	tomb_guard.process_mode = Node.PROCESS_MODE_DISABLED
	music("luxor", 2.0)
	if not Engine.has_meta("skip_intro"):
		await fade_out(0.01)
		await scene([
			["", "قطار الليل. انعكاس غانم على الزجاج. صحراء فضية."],
			["الأم", "غانم؟ ما فيش صوت لصخر ليه؟ ده ما بيسكتش."],
			["غانم", "نايم يا ماما. نام من التعب."],
			["الأم", "صحّيه أسمع صوته."],
			["غانم", "ما ينفعش. سيبيه يرتاح. الصبح يكلّمك."],
			["الأم", "انتبه لأخوك."],
			["غانم", "…حاضر يمّه."],
		])
		await fade_in(1.0)
	objective("ساحة سطيح")
	goal_pos = npcs["سطيح"].position
	zone("satih", npcs["سطيح"].position, 2.4, _c10)


func _c10() -> void:
	phase = "scene"
	goal_pos = null
	objective("")
	place(ghanim, npcs["سطيح"].position + Vector3(-1.5, 0, 0.4))
	await scene([
		["", "ساحة بيضاء أوكر. ظلال حادة. سطيح يصب الشاي. ثلاثة رجال على السطح."],
		["سطيح", "اتفضل يا غانم. الشاي على حسابي."],
		["غانم", "فين أخويا؟"],
		["سطيح", "ضيفي. بخير. ما يتعبش خاطرك."],
		["غانم", "إنت اللي خطفته؟"],
		["سطيح", "أنا ما ألمس حد. (يدفع التمثال) خد. ببلاش. أنا بنتظر من ألفين سنة واحد يكمّل."],
		["غانم", "ليه؟"],
		["سطيح", "بعد تلات أيام في المغارة، هتعرف. أخوك هيكون واقف جنبي."],
		["", "سطيح يقوم. تحت أقدامهم، في الحجر، صدى صفير بعيد… لحن أمهما."],
		["غانم", "(يلتصق بالأرض) صخر؟! …ده تحت. المقبرة تحت المعبد."],
	], npcs["سطيح"].position + Vector3(-0.8, 0.9, 0))
	game.statues += 1
	game.flags["gift_satih"] = true  # عطية بلا رضا حقيقي: مشبوهة
	npcs["سطيح"].visible = false
	_start_two()


# ---------- المكانان ----------

func _start_two() -> void:
	phase = "two"
	set_solo(false)
	tomb_guard.process_mode = Node.PROCESS_MODE_INHERIT
	tomb_guard.reset_alert()
	place(sakhr, checkpoint)
	music("cave_tension", 1.0)
	objective("بدّل: غانم يشد الرافعة — صخر يعبر البوابة")
	_say(ghanim, "صخر! لو سامعني… استنى عند البوابة!", "", true)
	await wait(1.2)
	_say(sakhr, "(من تحت) غانم؟! أنا هنا! في الضلمة!", "", true)


func _switch() -> void:
	super._switch()
	if phase == "two":
		sky("cave" if active == sakhr else "noon", 0.45, 1.0 if active == sakhr else 1.15)
		torch.visible = false
		snd("swap", 0.8 if active == sakhr else 1.1, -10.0)


func _update_two(delta: float) -> void:
	_bell_cool = maxf(0.0, _bell_cool - delta)
	for k in gates.size():
		var g = gates[k]
		if g.open_t > 0.0:
			g.open_t -= delta
			g.body.position.y = lerpf(g.body.position.y, -1.6, minf(1.0, delta * 6.0))
			g.body.get_child(0).disabled = true
			if g.open_t <= 0.0:
				snd("door", 0.7, -8.0)
		else:
			g.body.position.y = lerpf(g.body.position.y, 1.5, minf(1.0, delta * 4.0))
			# لا تنزل على صخر
			if absf(sakhr.position.x - (TOMB.x + g.x)) < 0.5:
				g.body.position.y = maxf(g.body.position.y, 0.0)
			g.body.get_child(0).disabled = g.body.position.y < 0.6
	var open_bar := 0.0
	for g in gates:
		open_bar = maxf(open_bar, g.open_t / GATE_OPEN)
	bar("gate", "البوابة", open_bar, Color("e1a62c"))
	var seen := tomb_guard.tick(delta, [sakhr])
	if seen:
		_tomb_caught()
		return
	# نقطة الحفظ: بعد كل بوابة يعبرها صخر
	for g in gates:
		if sakhr.position.x > TOMB.x + g.x + 1.0 and checkpoint.x < TOMB.x + g.x + 1.0:
			checkpoint = TOMB + Vector3(g.x + 1.5, 0, 0)
			snd("pluck", 1.3333, -6.0)
	if sakhr.position.x > TOMB.x + 40.0:
		_c11()


func _tomb_caught() -> void:
	phase = "scene"
	sting("sting_danger")
	hud.bark(tomb_guard, 2.0, "الحارس", "إنت طلعت إزاي؟!")
	await wait(1.2)
	await fade_out(0.3)
	place(sakhr, checkpoint)
	tomb_guard.reset_alert()
	phase = "two"
	await fade_in(0.4)


func _level_lit(p: Vector3) -> bool:
	for b in braziers:
		if b.lit and _flat(p - b.pos) < 5.0:
			return true
	return _flat(p - (TOMB + Vector3(43, 0, 0))) < 5.0 and npcs["فرقد"].visible


func _fear_paused() -> bool:
	return phase != "two" or active != sakhr


func _c11() -> void:
	phase = "scene"
	clear_bars()
	objective("")
	tomb_guard.process_mode = Node.PROCESS_MODE_DISABLED
	tomb_guard.visible = false
	npcs["فرقد"].visible = true
	_set_active(sakhr)
	sky("cave", 0.5)
	music("finale", 2.0)
	place(sakhr, TOMB + Vector3(41.5, 0, 0))
	await scene([
		["", "قاعة النقوش. صخر وحده. ضوء ذهبي يتزايد… وطفل جالس أمامه."],
		["صخر", "ما فيش حاجة. دي ضلمة. الضلمة مش بتعضّ. (يصفّر)"],
		["فرقد", "لماذا تصفّر؟"],
		["صخر", "ده لحن ماما كانت بتغنيه لنا. وإنت مين؟"],
		["فرقد", "اسمي فرقد. أبي كان يغنّي أيضاً. لا أذكر اللحن."],
		["صخر", "اسمع. (يصفّر)"],
		["فرقد", "أعد."],
		["فرقد", "لم يسألني أحد ماذا أريد."],
		["صخر", "طب… عايز إيه؟"],
		["فرقد", "لا أعرف."],
	], TOMB + Vector3(42, 0.9, 0))
	sting("sting_discover")
	game.flags["met_farqad"] = true
	await fade_out(0.8)
	sky("noon", 0.1)
	_set_active(ghanim)
	set_solo(true)
	await fade_in(0.8)
	await scene([
		["", "غانم يصحو على حجر المعبد. الشمس مالت. ساعات مفقودة."],
		["", "على يديه دم ليس دمه. لا يذكر شيئاً."],
		["غانم", "صخر؟… صخر!"],
		["", "تحت، البوابات مفتوحة والممر فاضي. أثر عجلات قافلة… جنوباً."],
		["غانم", "أسوان. الست عفراء."],
	])
	end_chapter()


func _level_context() -> Dictionary:
	if phase != "two":
		return {} if phase == "walk" else {"id": "none"}
	if active == ghanim:
		for l in levers:
			if _flat(ghanim.position - l.pos) < 1.4:
				return {"verb": "شد الرافعة", "id": "lever"}
		if _flat(ghanim.position - bell) < 1.5 and _bell_cool <= 0.0:
			return {"verb": "دق الجرس", "id": "bell"}
	else:
		for b in braziers:
			if not b.lit and _flat(sakhr.position - b.pos) < 1.4:
				return {"verb": "ولّع", "id": "brazier"}
	return {"id": "none"}


func _level_action(id: String) -> void:
	match id:
		"lever":
			for l in levers:
				if _flat(ghanim.position - l.pos) < 1.4:
					gates[l.gate].open_t = GATE_OPEN
					snd("door", 1.1, -4.0)
					shake = 0.12
					_say(ghanim, ["البوابة الأولى!", "التانية! جري!", "الأخيرة يا صخر!"][l.gate], "", true)
		"bell":
			_bell_cool = 12.0
			snd("bell", 0.6, 0.0)
			tomb_guard.distract(TOMB + Vector3(20, 0, -3.0), 6.0)
			hud.bark(tomb_guard, 2.0, "الحارس", "مين بيدق فوق؟")
		"brazier":
			for b in braziers:
				if not b.lit and _flat(sakhr.position - b.pos) < 1.4:
					b.lit = true
					b.light = flame_light(b.pos + Vector3(0, 1.1, 0), 1.5, 5.0)
					brazier_pos.append(b.pos)
					snd("fire", 1.2, -8.0)
					_say(sakhr, "نور… الحمد لله.", "", true)


func _chapter_physics(delta: float) -> void:
	if phase == "two":
		_update_two(delta)


func _test_run(t) -> void:
	ghanim.position = npcs["سطيح"].position + Vector3(-1, 0.1, 0)
	await t.until(func(): return phase == "two", 30.0)
	t.check(sakhr.visible and _flat(sakhr.position - ghanim.position) > 50.0, "ch4: الأخوان في مكانين")
	ghanim.position = levers[0].pos + Vector3(0.5, 0.1, 0)
	await t.frames(2)
	t.check(_level_context().get("id", "") == "lever", "ch4: رافعة")
	_action()
	t.check(gates[0].open_t > 0.0, "ch4: الرافعة تفتح بوابة تحت")
	_switch()
	t.check(active == sakhr, "ch4: التبديل لصخر في المقبرة")
	sakhr.position = braziers[0].pos + Vector3(0.6, 0.1, 0.8)
	await t.frames(2)
	_action()
	t.check(braziers[0].lit, "ch4: صخر يولّع الموقد")
	_switch()
	ghanim.position = bell + Vector3(0.6, 0.1, 0)
	await t.frames(2)
	_action()
	t.check(tomb_guard.is_distracted(), "ch4: الجرس يلهي حارس المقبرة")
	for g in gates:
		g.open_t = 30.0
	await t.secs(0.5)
	_switch()
	sakhr.position = TOMB + Vector3(41, 0.1, 0)
	await t.until(func(): return finished, 40.0)
	t.check(game.flags.get("met_farqad", false), "ch4: صخر قابل فرقد")
