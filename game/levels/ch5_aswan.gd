extends ChapterBase
## الفصل الخامس «بيت عفراء» (docs/17 الفصل 5): غانم بلا صخر. شريكته رضوى (11 سنة)، حفيدة عفراء: يتعلم الثقة بيد طفلة.
## مهمة «الحجارة تمشي»: صخور الشلال أزواج مربوطة: من يقف على «الحجر المفتاح» يرفع شريكه من الماء.
## وحجارة هشّة تغطس تحت غانم الثقيل ولا تغطس تحت رضوى. ← بيت عفراء (C12): الصورة، الاعتراف، «لم يسأله أحد».

const WATER_Y := -0.35
const HOUSE := Vector3(40, 0, 0)

var phase := "walk"
var stones := []        # [{body, base_y, kind, key, t, home}]
var checkpoint := Vector3(-2.5, 0, 0)
var _water: MeshInstance3D


func _palette() -> String:
	return "sunset"


func _spawn_points() -> Array:
	return [Vector3(-6, 0.1, 0.5), Vector3(-5, 0.1, -0.8)]


func _build_chapter() -> void:
	# ضفتان وبينهما الماء (لا أرض في النهر)
	var lp := LowPoly.new(61)
	_box(Vector3(-8, -0.5, 0), Vector3(12, 1.0, 14), Color("b0916a"))
	_box(Vector3(42, -0.5, 0), Vector3(22, 1.0, 14), Color("b0916a"))
	kit("nile_edge", lp, [Vector3(-2, 0, -7), Vector3(-2, 0, 7), 1])
	kit("nile_edge", lp, [Vector3(31, 0, 7), Vector3(31, 0, -7), 2])
	for k in 4:
		kit("rock_cluster", lp, [Vector3(4 + k * 7, WATER_Y, -5.5 + (k % 2) * 11), k * 1.1, 1.2, k, "l"])
	kit("nubian_house", lp, [HOUSE, PI, 1.0, 1, true])
	_box(HOUSE + Vector3(0, 1.5, -2.5), Vector3(7, 3, 4), Color.WHITE, false)
	kit("nubian_house", lp, [HOUSE + Vector3(8, 0, 3), PI * 0.9, 0.9, 2, false])
	kit("small_boat", lp, [Vector3(-3.5, WATER_Y, 5.5), 0.4, 1.0, 1])
	for k in 3:
		kit("date_palm", lp, [Vector3(33 + k * 3.5, 0, -6.5 - k * 0.8), k * 1.7, 1.0, k])
	mesh_of(lp)
	_water = MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(34, 40)
	_water.mesh = pm
	_water.position = Vector3(14.5, WATER_Y, 0)
	_water.material_override = _mat(Color("3d6a8a"), 0.12)
	level.add_child(_water)
	# الصخور: (x, z, نوع، مجموعة). ثلاث فقرات بنفس النمط: مفتاح على كل ضفة يرفع الحجر المربوط بينهما.
	# واحد يقف على المفتاح، والآخر يعبر ويقف على المفتاح المقابل، فيعبر الأول. وبينها حجر هش ينطّه غانم.
	var spec := [
		[1.5, 0.0, "normal", ""], [1.5, -2.5, "key", "a"], [4.0, 0.0, "linked", "a"], [6.5, 0.0, "normal", ""], [6.5, -2.5, "key", "a"],
		[9.0, 0.0, "fragile", ""],
		[11.5, 0.0, "normal", ""], [11.5, 2.5, "key", "b"], [14.0, 0.0, "linked", "b"], [16.5, 0.0, "linked", "b"], [19.0, 0.0, "normal", ""], [19.0, 2.5, "key", "b"],
		[21.5, 0.0, "fragile", ""],
		[24.0, 0.0, "normal", ""], [24.0, -2.5, "key", "c"], [26.5, 0.0, "linked", "c"], [29.0, 0.0, "normal", ""], [29.0, -2.5, "key", "c"],
	]
	for s in spec:
		var body := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = Vector3(1.5, 1.0, 1.5)
		cs.shape = bs
		body.add_child(cs)
		var m := MeshInstance3D.new()
		var slp := LowPoly.new(int(s[0] * 10))
		var col: Color = {"normal": Color("8a7a6a"), "key": Color("6b5a6a"), "linked": Color("8a7a6a"), "fragile": Color("a38c74")}[s[2]]
		slp.blob(Vector3(0, 0.0, 0), Vector3(0.82, 0.5, 0.82), col, 7, 3, 0.18, 0.02)
		if s[2] == "key":
			slp.cyl(Vector3(0, 0.45, 0), 0.06, 0.35, 0.35, Color("b8803e"), 8)  # نقش المفتاح
		if s[2] == "fragile":
			slp.box(Vector3(0.1, 0.48, -0.1), Vector3(0.7, 0.03, 0.05), Color("5b4b3d"), 0.6)  # شق
		m.mesh = slp.st.commit()
		m.material_override = LowPoly.material()
		body.add_child(m)
		var base_y := -0.5
		var y0 := base_y if s[2] != "linked" else -1.45
		body.position = Vector3(s[0], y0, s[1])
		level.add_child(body)
		stones.append({"body": body, "base_y": base_y, "kind": s[2], "key": s[3], "t": 0.0})


func _start_chapter() -> void:
	set_solo(false)
	reskin(sakhr, {"robe": Color("2f5a8a"), "head": "scarf", "height": 1.25, "trim": Color("e1a62c")}, 71)
	sakhr.follow_target = null
	music("aswan_nubian", 2.0)
	if not Engine.has_meta("skip_intro"):
		await wait(0.6)
	await scene([
		["", "أسوان. صخور سوداء في نهر ذهبي. على الضفة طفلة بطرحة زرقاء."],
		["رضوى", "إنت اللي جاي لستّي؟ أنا رضوى. ستّي قالت الحجارة دي ما بتعدّيش واحد لوحده."],
		["غانم", "أنا متعود أعدّي لوحدي."],
		["رضوى", "يبقى اتعلم. الحجر المنقوش لو وقف عليه حد، صاحبه يطلع من المية."],
		["رضوى", "والحجر المشروخ ما بيستحملكش. إنت تقيل. نطّه."],
	], Vector3(-4, 0.9, 0))
	phase = "cross"
	objective("قف على الحجر المنقوش ليطلع صاحبه — بدّل بينك وبين رضوى")
	goal_pos = HOUSE + Vector3(0, 0, 2.5)
	_set_active(ghanim)


func _occupied(body: StaticBody3D) -> Array:
	var out := []
	for b in [ghanim, sakhr]:
		var d := Vector2(b.position.x - body.position.x, b.position.z - body.position.z)
		if absf(d.x) < 0.85 and absf(d.y) < 0.85 and b.position.y > body.position.y + 0.3 and b.position.y < body.position.y + 1.2:
			out.append(b)
	return out


func _update_cross(delta: float) -> void:
	for i in stones.size():
		var s = stones[i]
		var body: StaticBody3D = s.body
		var on := _occupied(body)
		var want: float = s.base_y
		match s.kind:
			"linked":
				want = -1.45
				for k in stones:
					if k.kind == "key" and k.key == s.key and not _occupied(k.body).is_empty():
						want = s.base_y
			"fragile":
				if ghanim in on:
					s.t += delta
				else:
					s.t = maxf(0.0, s.t - delta * 0.5)
				if s.t > 0.9:
					want = -1.45
					if s.t < 1.0:
						snd("crack", 0.8, -6.0)
				if s.t > 3.5:
					s.t = 0.0
		body.position.y = move_toward(body.position.y, want, delta * (2.2 if want < body.position.y else 1.6))
	# السقوط في الماء
	for b in [ghanim, sakhr]:
		if b.position.y < WATER_Y - 0.25:
			snd("crack", 0.5, -4.0)
			_say(b, "آه! المية!" if b == ghanim else "غانم! أنا وقعت!", "", true)
			var spot: Vector3 = checkpoint if b == active else checkpoint + Vector3(-0.8, 0, 0.8)
			place(b, spot)
	# نقاط حفظ: الضفة وصخور معيّنة
	for cp in [11.5, 24.0]:
		if active.position.x > cp - 0.5 and checkpoint.x < cp - 0.5 and active.is_on_floor():
			checkpoint = Vector3(cp, 0.1, 0.0)
	if ghanim.position.x > 31.5 and sakhr.position.x > 31.5:
		_house()
	elif ghanim.position.x > 31.5 and not said.has("wait_r"):
		said["wait_r"] = true
		_say(ghanim, "رضوى! دورك. أنا أرفع لك الحجر.", "", true)


func _house() -> void:
	phase = "scene"
	objective("")
	goal_pos = null
	sting("sting_win")
	sky("sunset", 1.0)
	npc("عفراء", {"robe": Color("2b2640"), "head": "hijab", "height": 1.55, "trim": Color("e1a62c")}, HOUSE + Vector3(-1, 0, 2.6), PI, 15)
	place(ghanim, HOUSE + Vector3(-3, 0, 3.4))
	place(sakhr, HOUSE + Vector3(-1.8, 0, 3.9))
	await wait(0.8)
	await scene([
		["", "شرفة نوبية ذهبية. عفراء تخيط شبكة. رضوى تجري تحضنها."],
		["عفراء", "عدّيت الشلال بإيد طفلة. يبقى فيك خير."],
		["غانم", "يا حاجة، أنا جاي عشان التمثال. بس قبل… (يطلّع الهاتف) دي صورة الممر اللي لقيناه فيه."],
		["", "عفراء تكبّر الصورة بصوابعها. تقف عند تمثال حجري لراجل… في إيده ساعة."],
		["عفراء", "دوّرت عليه ستين سنة. هي الساعة. ساعة أبويا."],
		["رضوى", "ستي… ده جدّي؟"],
		["عفراء", "حجر يا بنتي. بس هو."],
		["غانم", "أنا اللي فتحت الصندوق. وأنا اللي خلّيت أخويا يسرق. واتخطف."],
		["عفراء", "كل واحد فينا سرق مرة. بس إنت أول واحد يقولها بصوت."],
		["عفراء", "لو رجّعتهم، تعيش. لو ما رجّعتش، تبقى حجر جنبه."],
		["عفراء", "في دفتره آخر سطر ما فهمته: «لم يسأله أحد.» خدّه."],
		["", "تمد له التمثال الرابع: وجه الطفل نفسه، لكن شيخ."],
		["عفراء", "سلّم على أبويا."],
	], HOUSE + Vector3(-1.5, 0.9, 2.8))
	sting("sting_statue")
	game.statues += 1
	game.flags["consent_afraa"] = true
	game.flags["notebook"] = true
	sky("night", 4.0)
	await wait(1.0)
	await scene([
		["غانم", "(لنفسه) أربعة. كلهم برضا… إلا واحد."],
		["رضوى", "يا عمو… لما تلاقي أخوك، قول له رضوى بتسلّم عليه."],
		["غانم", "حاضر."],
	])
	end_chapter()


func _level_context() -> Dictionary:
	return {"id": "none"} if phase != "walk" else {}


func _chapter_physics(delta: float) -> void:
	if phase == "cross":
		_update_cross(delta)


func _test_run(t) -> void:
	await t.until(func(): return phase == "cross", 30.0)
	t.check(sakhr.visible, "ch5: رضوى معه")
	# الحجر المربوط تحت الماء حتى يقف أحد على المفتاح
	var linked = stones[2]  # مربوط بالمجموعة a
	t.check(linked.body.position.y < -1.0, "ch5: الحجر المربوط غاطس")
	_set_active(sakhr)
	place(sakhr, stones[1].body.position + Vector3(0, 0.5, 0))
	await t.secs(1.5)
	t.check(linked.body.position.y > -0.7, "ch5: الوقوف على المفتاح يرفع صاحبه (%.2f)" % linked.body.position.y)
	# الهش يغطس تحت غانم
	_set_active(ghanim)
	place(ghanim, stones[5].body.position + Vector3(0, 0.5, 0))
	await t.secs(2.0)
	t.check(stones[5].t > 0.9 or ghanim.position.x < 2.0, "ch5: الحجر الهش يغطس تحت غانم")
	place(ghanim, Vector3(33, 0.1, 1))
	place(sakhr, Vector3(33, 0.1, -1))
	await t.until(func(): return finished, 60.0)
	t.check(game.flags.get("consent_afraa", false), "ch5: عفراء أعطت برضاها")


func _floor_tex() -> Array:
	return ["aerial_sand", 0.15]
