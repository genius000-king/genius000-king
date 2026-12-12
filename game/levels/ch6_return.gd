extends ChapterBase
## الفصل السادس «الأمانة» (docs/17 الفصل 6): نفس الصحراء ليلاً. غانم وحده. مخيّم مرزوق (C13): «المستعجل بيبعثر القطيع. استنّى.» ←
## مهمة «السكون»: بَرق يتشمم أثر القافلة. اتبعه، وحين يقف ويتشمم: قف ساكناً حتى يلقط الأثر. الحركة تبعثر الريحة،
## والجري قربه يخوّفه. أربع وقفات حتى شق الجبل ← الفجر.

const CAMP := Vector3(0, 0, 0)
const CAVE := Vector3(-70, 0, 4)
const SNIFF_NEED := 6.0

var phase := "walk"
var dog: Node3D
var stops: Array[Vector3] = [Vector3(-14, 0, 3), Vector3(-29, 0, -2), Vector3(-44, 0, 5), Vector3(-58, 0, 2)]
var stop_i := 0
var sniff := 0.0
var dog_state := "run"   # run / sniff / wait
var _whine_t := 0.0


func _palette() -> String:
	return "night"


func _spawn_points() -> Array:
	return [CAMP + Vector3(6, 0.1, 2), CAMP + Vector3(0, -50, 0)]


func _build_chapter() -> void:
	make_ground({"origin": Vector3(-85, 0, -30), "size": Vector2(100, 60), "cell": 1.0, "style": "dunes", "seed": 12, "amp": 2.0,
		"flats": [{"center": Vector2(CAMP.x, CAMP.z), "radius": 9.0, "y": 0.0}, {"center": Vector2(CAVE.x, CAVE.z), "radius": 6.0, "y": 0.0}],
		"paths": [PackedVector2Array([Vector2(0, 2), Vector2(-14, 3), Vector2(-29, -2), Vector2(-44, 5), Vector2(-58, 2), Vector2(-68, 4)])]}, Color("2f2d56"))
	var lp := LowPoly.new(81)
	kit("goat_tent", lp, [CAMP + Vector3(-2, 0, 4), -0.5, 1.0, 1])
	_box(CAMP + Vector3(-2, 0.8, 4), Vector3(5.6, 1.6, 3.6), Color.WHITE, false)
	kit("fire_pit", lp, [CAMP + Vector3(2, 0, 0.5), 0.0, 1.0, 2, true])
	kit("stone_well", lp, [CAMP + Vector3(-4, 0, -5), 0.2, 1.0, 3])
	kit("cliff_outcrop", lp, [CAVE + Vector3(-4, 0, 0), PI / 2, 1.0, 3, true])
	_box(CAVE + Vector3(-7, 2, 0), Vector3(4, 4, 30), Color.WHITE, false)
	var rng := RandomNumberGenerator.new()
	rng.seed = 6
	for i in 12:
		var p := Vector3(rng.randf_range(-62, -6), 0, rng.randf_range(-16, 16))
		if absf(p.z - 2.0) < 4.0:
			continue
		p.y = gy(p.x, p.z)
		kit("rock_cluster" if i % 2 else "shrub", lp, [p, rng.randf() * TAU, 1.0, i] + (["m"] if i % 2 else []))
	mesh_of(lp)
	var fl := flame_light(CAMP + Vector3(2, 0.6, 0.5), 0.8, 5.0)
	flames.append(fl)
	npc("مرزوق", {"robe": Color("4a3a55"), "head": "turban", "beard": true, "height": 1.7, "staff": true}, CAMP + Vector3(3.2, 0, -0.4), PI * 0.75, 7)
	var lantern := OmniLight3D.new()
	lantern.light_color = Color(1, 0.7, 0.35)
	lantern.light_energy = 0.5
	lantern.omni_range = 4.0
	lantern.position = Vector3(0.3, 1.0, 0)
	npcs["مرزوق"].add_child(lantern)
	dog = Node3D.new()
	var dlp := LowPoly.new(3)
	if not kit("dog", dlp, [Vector3.ZERO, 0.0, 1.0, 1]):
		dlp.blob(Vector3(0, 0.3, 0), Vector3(0.45, 0.22, 0.2), Color("8a6f56"), 6, 3, 0.1, 0.02)
	dog.add_child(dlp.mesh(LowPoly.material()))
	dog.position = CAMP + Vector3(1.0, 0, 2.5)
	level.add_child(dog)
	npcs["بَرق"] = dog


func _start_chapter() -> void:
	set_solo(true)
	torch.visible = true
	music("night_camp", 2.0)
	objective("المخيّم")
	goal_pos = npcs["مرزوق"].position
	zone("marzouq", npcs["مرزوق"].position, 3.0, _c13)


func _c13() -> void:
	phase = "scene"
	goal_pos = null
	objective("")
	place(ghanim, npcs["مرزوق"].position + Vector3(-1.6, 0, 0.6))
	await scene([
		["", "مخيّم تحت القمر. فانوس. بَرق يجري ويلف حوالين غانم."],
		["مرزوق", "فين الولد يا غانم؟"],
		["غانم", "اتأخر يا حاج. حد أخده."],
		["غانم", "كنت مستعجل. كنت دايماً مستعجل."],
		["مرزوق", "والمستعجل بيبعثر القطيع. الليلة نستنّى ونمشي مع الفجر."],
		["غانم", "ما عنديش وقت."],
		["مرزوق", "واللي مالوش وقت بيوصل بدري ويلاقي الباب مقفول. استنّى."],
		["غانم", "(يجلس) …حاضر."],
	], npcs["مرزوق"].position + Vector3(-0.8, 0.9, 0))
	await fade_out(1.0)
	await wait(0.6)
	await fade_in(1.0)
	await scene([
		["", "ساعة قبل الفجر. مرزوق يدّي غانم فانوسه."],
		["مرزوق", "بَرق يعرف ريحة الجمال. امشي وراه. ولما يقف يتشمم… اقف إنت كمان. ولا نَفَس."],
		["مرزوق", "لو اتحركت، الريحة تطير."],
	], npcs["مرزوق"].position + Vector3(-0.8, 0.9, 0))
	_start_follow()


func _start_follow() -> void:
	phase = "follow"
	stop_i = 0
	sniff = 0.0
	dog_state = "run"
	music("desert_walk", 2.0)
	objective("اتبع بَرق — وحين يتشمم: لا تتحرك")


func _update_follow(delta: float) -> void:
	var target: Vector3 = stops[stop_i]
	target.y = gy(target.x, target.z)
	var gd := _flat(ghanim.position - dog.position)
	var gspeed := Vector2(ghanim.velocity.x, ghanim.velocity.z).length()
	match dog_state:
		"run":
			var to := target - dog.position
			to.y = 0
			if gd > 11.0:  # بعيد عنك: يستناك
				_bark_once("wait%d" % stop_i, "(بَرق يقف ويبص وراه)")
			elif to.length() > 0.3:
				dog.position += to.normalized() * minf(4.2 * delta, to.length())
				dog.rotation.y = atan2(-to.z, to.x)
			else:
				dog_state = "sniff"
				sniff = 0.0
				snd("baa", 0.55, -14.0)
		"sniff":
			if gd > 6.0:
				bar("scent", "الأثر", sniff / SNIFF_NEED, Color("d4a99c"))
				objective("اقترب من بَرق")
			elif gspeed > 0.35:
				sniff = maxf(0.0, sniff - delta * 3.0)
				_whine_t -= delta
				if _whine_t <= 0.0:
					_whine_t = 1.5
					snd("baa", 0.5, -10.0)
					_say(ghanim, ["…ششش.", "استنى. استنى.", "اهدا يا غانم."][randi() % 3], "", true)
				if gspeed > 5.0 and gd < 3.0:
					sniff = 0.0
			else:
				sniff += delta
				objective("ولا حركة…")
			dog.rotation.y += sin(time * 6.0) * delta * 2.0
			bar("scent", "الأثر", sniff / SNIFF_NEED, Color("d4a99c"))
			if sniff >= SNIFF_NEED:
				snd("pluck", [1.0, 1.125, 1.3333, 1.5][stop_i], -5.0)
				stop_i += 1
				dog_state = "run"
				objective("اتبع بَرق")
				if stop_i >= stops.size():
					_dawn()
	goal_pos = dog.position


func _bark_once(key: String, text: String) -> void:
	if not said.has(key):
		said[key] = true
		hud.bark(dog, 1.0, "بَرق", text)


func _dawn() -> void:
	phase = "scene"
	clear_bars()
	objective("")
	goal_pos = null
	sky("dawn", 6.0, 1.2)
	music("dawn_ney", 2.0)
	var tw := create_tween()
	tw.tween_property(dog, "position", CAVE + Vector3(2, 0, 0), 2.0)
	await wait(2.5)
	await scene([
		["", "الفجر. أثر الجمال يدخل الشق اللي خرجوا منه أول مرة."],
		["", "بَرق يقعد عند الصخر. ما بيدخلش."],
		["غانم", "عارف. ده مش مكانك. ارجع لعم مرزوق."],
		["غانم", "(يحضن الحقيبة: أربعة تماثيل) …يلا."],
	], CAVE + Vector3(3, 0.9, 0))
	end_chapter()


func _level_context() -> Dictionary:
	return {"id": "none"}


func _chapter_physics(delta: float) -> void:
	if phase == "follow":
		_update_follow(delta)


func _test_run(t) -> void:
	ghanim.position = npcs["مرزوق"].position + Vector3(-2, 0.1, 0)
	await t.until(func(): return phase == "follow", 40.0)
	t.check(solo, "ch6: غانم وحده")
	for k in stops.size():
		dog.position = stops[k]
		dog_state = "sniff"
		sniff = 0.0
		place(ghanim, stops[k] + Vector3(2.0, 0, 0))
		ghanim.velocity = Vector3(3, 0, 0)
		await t.secs(0.3)
		if k == 0:
			ghanim.velocity = Vector3.ZERO
			place(ghanim, stops[k] + Vector3(2.0, 0, 0))
			await t.secs(1.0)
			t.check(sniff > 0.5, "ch6: الوقوف ساكناً يملأ الأثر")
		sniff = SNIFF_NEED
		await t.secs(0.2)
	await t.until(func(): return finished, 40.0)
	t.check(stop_i >= stops.size(), "ch6: وصلنا الشق مع الفجر")
