extends ChapterBase
## الفصل الثامن «البيت». صخر وحده في الحارة ← البيت ← C16 «حاضر يمّه» (يحط طبقين، يصفّر، الأم تدندن).
## ثم C17 «الجملة»: المغارة بعد سنين، مستكشف شاب يقرأ «من فتح فقد ورث»… وصوت غانم. ثم الأسماء.

const HOME := Vector3(0, 0, 0)
const ALLEY := Vector3(-24, 0, 0)
const CAVE := Vector3(200, 0, 0)

var phase := "walk"
var plates := 0
var table := HOME + Vector3(1.2, 0, -0.6)
var _credits: CanvasLayer


func _palette() -> String:
	return "sunset"


func _spawn_points() -> Array:
	return [ALLEY + Vector3(0, 0.1, 0), ALLEY + Vector3(-2, 0.1, 0)]


func _build_chapter() -> void:
	make_ground({"origin": Vector3(-40, 0, -14), "size": Vector2(56, 28), "cell": 1.0, "style": "street", "seed": 8}, Color("8a7560"))
	var lp := LowPoly.new(88)
	for i in 6:
		var x := -36.0 + i * 6.5
		kit("mudbrick_house", lp, [Vector3(x, 0, -6.5), 0.0, 5.5, 4.0, 2 if i % 2 else 1, i])
		_box(Vector3(x, 2, -6.5), Vector3(5.5, 4, 4), Color.WHITE, false)
		if i != 5:
			kit("mudbrick_house", lp, [Vector3(x + 3, 0, 6.5), PI, 5.5, 4.0, 1 if i % 2 else 2, i + 9])
			_box(Vector3(x + 3, 2, 6.5), Vector3(5.5, 4, 4), Color.WHITE, false)
	kit("hanging_lamp", lp, [ALLEY + Vector3(6, 0, -4.2), 0.0, 1.0, 1])
	# البيت: غرفة مفتوحة من الجنوب للكاميرا
	_box(HOME + Vector3(0, -0.2, 0), Vector3(8, 0.4, 7), Color("7a5e46"), true, "")
	seg_wall(HOME + Vector3(-4, 0, -3.5), HOME + Vector3(4, 0, -3.5), 2.6, "stone", lp, Color("b89c7c"))
	seg_wall(HOME + Vector3(4, 0, -3.5), HOME + Vector3(4, 0, 3.5), 2.6, "stone", lp, Color("b89c7c"))
	seg_wall(HOME + Vector3(-4, 0, -3.5), HOME + Vector3(-4, 0, -0.8), 2.6, "stone", lp, Color("b89c7c"))
	seg_wall(HOME + Vector3(-4, 0, 1.2), HOME + Vector3(-4, 0, 3.5), 2.6, "stone", lp, Color("b89c7c"))
	seg_wall(HOME + Vector3(-4, 0, 3.5), HOME + Vector3(4, 0, 3.5), 0.5, "stone", lp, Color("b89c7c"))
	lp.cyl(table, 0.55, 0.7, 0.6, Color("6b4a30"), 8)
	_box(table + Vector3(0, 0.27, 0), Vector3(1.3, 0.55, 1.3), Color.WHITE, false)
	kit("carpet_roll", lp, [HOME + Vector3(2.6, 0, 2.2), 0.3, 1.0, 2])
	kit("water_jar", lp, [HOME + Vector3(3.3, 0, -2.8), 0.0, 1.0, 3])
	mesh_of(lp)
	var lamp := flame_light(table + Vector3(0, 1.6, 0), 1.3, 6.0)
	flames.append(lamp)
	npc("الأم", {"robe": Color("2f3b4a"), "head": "hijab", "height": 1.6}, HOME + Vector3(2.4, 0, -1.6), PI * 0.8, 31)
	# المغارة بعد سنين
	_box(CAVE + Vector3(0, -0.25, 0), Vector3(30, 0.5, 6), Color("4d4038"), true, "")
	var cl := LowPoly.new(90)
	kit("glyph_wall", cl, [CAVE + Vector3(-14, 0, -2.6), CAVE + Vector3(14, 0, -2.6), 2.8, 4])
	kit("glyph_wall", cl, [CAVE + Vector3(-14, 0, 2.6), CAVE + Vector3(14, 0, 2.6), 0.6, 5])
	kit("person", cl, [CAVE + Vector3(10, 0, 0), -PI / 2, 1.0, {"robe": Color("8d8478"), "head": "none", "beard": true, "height": 1.8, "skin": Color("9a9184")}])
	mesh_of(cl)
	_box(CAVE + Vector3(0, 1.4, -2.8), Vector3(30, 2.8, 0.4), Color.WHITE, false)
	_box(CAVE + Vector3(0, 1.4, 2.8), Vector3(30, 2.8, 0.4), Color.WHITE, false)
	_box(CAVE + Vector3(10, 1, 0), Vector3(0.6, 2, 0.6), Color.WHITE, false)
	var still := OmniLight3D.new()  # شعلة غانم المستقيمة
	still.light_color = Color(1, 0.7, 0.35)
	still.light_energy = 1.5
	still.omni_range = 5.0
	still.position = CAVE + Vector3(9.6, 1.9, 0.4)
	level.add_child(still)


func _start_chapter() -> void:
	set_solo(true, sakhr)
	_set_active(sakhr)
	torch.visible = false
	music("night_camp", 2.0)
	objective("البيت")
	goal_pos = HOME + Vector3(-3, 0, 0.2)
	await scene([
		["", "القاهرة. المغرب. صخر يمشي في الحارة وحده. في جيبه ساعة بتدق."],
	])
	zone("door", HOME + Vector3(-3.2, 0, 0.2), 1.6, _c16)


func _c16() -> void:
	phase = "scene"
	goal_pos = null
	objective("")
	music("ending_home", 2.0)
	await scene([
		["الأم", "فين أخوك؟"],
		["صخر", "غانم اتأخر يا ماما. شغلة طويلة في الصعيد."],
		["صخر", "بس قال لي أقول لك: حاضر."],
	], npcs["الأم"].position + Vector3(0, 1.0, 0))
	phase = "plates"
	objective("حط طبقين")
	goal_pos = table


func _level_context() -> Dictionary:
	if phase == "plates" and _flat(sakhr.position - table) < 1.5:
		return {"verb": "حط الطبق", "id": "plate"}
	if phase == "whistle":
		return {"verb": "صفّر", "id": "whistle"}
	return {"id": "none"} if phase != "walk" else {}


func _level_action(id: String) -> void:
	match id:
		"plate":
			plates += 1
			var p := MeshInstance3D.new()
			var cm := CylinderMesh.new()
			cm.top_radius = 0.2
			cm.bottom_radius = 0.14
			cm.height = 0.05
			p.mesh = cm
			p.material_override = _mat(Color("d8cbb0"))
			p.position = table + Vector3(-0.3 + plates * 0.4 - 0.2, 0.62, 0.1)
			level.add_child(p)
			snd("pluck", 0.9 + plates * 0.1, -8.0)
			if plates >= 2:
				phase = "whistle"
				goal_pos = null
				objective("")
				_say(sakhr, "واحد ليّا… وواحد له.", "", true)
		"whistle":
			phase = "scene"
			_hum()


func _hum() -> void:
	snd("pluck", 1.5, -4.0)
	hud.bark(sakhr, 2.5, "صخر", "(يصفّر لحن ماما)")
	await wait(2.6)
	await scene([
		["الأم", "(تدندن اللحن معه، بصوت واطي)"],
		["", "طبقين. واحد فاضي."],
	], npcs["الأم"].position + Vector3(0, 1.0, 0))
	await fade_out(1.5)
	_c17()


func _c17() -> void:
	phase = "cave"
	sky("cave", 0.1)
	reskin(sakhr, {"robe": Color("6a7a5a"), "head": "none", "height": 1.72, "skin": Color("b98a62")}, 41)
	place(sakhr, CAVE + Vector3(-12, 0, 0))
	torch.visible = true
	music("cave_explore", 2.0)
	await fade_in(1.5)
	await scene([["", "بعد سنين. مستكشف شاب، ومعاه شعلة."]])
	objective("")
	goal_pos = CAVE + Vector3(8, 0, 0)
	zone("read", CAVE + Vector3(7.5, 0, 0), 1.6, _the_line)


func _the_line() -> void:
	phase = "scene"
	goal_pos = null
	await scene([
		["المستكشف", "(يقرأ على الحيطة) «من فتح فقد ورث»… (يضحك) طب يلا."],
		["", "صوت. بشري. تعبان."],
		["غانم", "ارجع يا ابني. ما فيش هنا حاجة تستاهل أخوك."],
		["", "الشعلة اللي في إيد التمثال… مستقيمة. ما بتترعش."],
	], CAVE + Vector3(9.5, 1.2, 0))
	music("finale", 3.0)
	await _roll_credits()
	game.flags["finished"] = true
	game.save_game()
	end_chapter()


func _roll_credits() -> void:
	_credits = CanvasLayer.new()
	_credits.layer = 90
	add_child(_credits)
	var bg := ColorRect.new()
	bg.color = Color(0.02, 0.015, 0.03, 0.0)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_credits.add_child(bg)
	var box := VBoxContainer.new()
	box.position = Vector2(120, 380)
	box.custom_minimum_size = Vector2(400, 0)
	box.add_theme_constant_override("separation", 10)
	bg.add_child(box)
	var mins := int(float(game.stats.get("play_time", 0.0)) / 60.0)
	var lines := [
		["غانم", 26, Px.CREAM, "ruqaa"],
		["الحارس", 14, Px.OCHRE, "kufi"],
		["", 10, Px.CREAM, "kufi"],
		["صخر · عم مرزوق · المسعّر · ضرار · نوشي", 12, Px.CREAM, "kufi"],
		["سطيح · فرقد · الست عفراء · رضوى · بَرق", 12, Px.CREAM, "kufi"],
		["", 10, Px.CREAM, "kufi"],
		["التماثيل: %d من 4 — كلها بالرضا" % int(game.statues), 12, Px.OCHRE, "kufi"],
		["التبديلات بين الأخوين: %d" % int(game.stats.get("switches", 0)), 12, Px.OCHRE, "kufi"],
		["الجعارين الذهبية: %d من %d" % [game.flags.get("scarabs", {}).size(), 27], 12, Px.OCHRE, "kufi"],
		["الوقت: %d دقيقة" % mins, 12, Px.OCHRE, "kufi"],
		["", 10, Px.CREAM, "kufi"],
		["«من فتح فقد ورث. ومن أخذ غصباً أُخِذ.»", 14, Px.CREAM, "ruqaa"],
	]
	for l in lines:
		var lab := Px.label(l[0], l[1], l[2], l[3])
		lab.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lab.custom_minimum_size = Vector2(400, 0)
		box.add_child(lab)
	var tw := create_tween()
	tw.tween_property(bg, "color:a", 1.0, 1.5)
	tw.tween_property(box, "position:y", -260.0, 22.0)
	tw.tween_interval(1.0)
	await tw.finished


func _test_run(t) -> void:
	await t.until(func(): return not dialog.active and zones.size() > 0, 20.0)
	t.check(solo and not ghanim.visible, "ch8: صخر وحده")
	sakhr.position = HOME + Vector3(-3.2, 0.1, 0.2)
	await t.until(func(): return phase == "plates", 30.0)
	place(sakhr, table + Vector3(1.0, 0, 0))
	await t.secs(0.2)
	t.check(_level_context().get("id", "") == "plate", "ch8: حط الطبق")
	_action()
	_action()
	t.check(plates == 2 and phase == "whistle", "ch8: طبقين")
	_action()
	await t.until(func(): return phase == "cave", 30.0)
	await t.until(func(): return zones.size() > 0, 20.0)
	sakhr.position = CAVE + Vector3(7.5, 0.1, 0)
	await t.until(func(): return finished, 60.0)
	t.check(game.flags.get("finished", false), "ch8: النهاية والأسماء")
