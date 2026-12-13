extends ChapterBase
## الفصل الثاني «دكان مِسعَر» (docs/17 الفصل 2): زقاق مغربي ← البيع (C05) ← مهمة «الجرد» ← سطح الليل (C06) ←
## مهمة «ليلة الدكان» ← الصبح: مسعر يعطي الطفل برضاه + أسماء من اشتروا.
## الزقاق على x، والدكان جنوبه (بابه في جداره الشمالي)، والمخزن شرق الدكان ببابه الواطي (غانم لا يمر).

const SHOP := Rect2(30, 3, 10, 8)        # x, z, w, d
const STORE := Rect2(40, 5, 6, 6)
const DOOR := Vector3(33.8, 0, 3)          # باب الدكان على الزقاق
const LOWDOOR := Vector3(40, 0, 8)         # باب المخزن (عتبة 1.6 م)
const CART := Vector3(27.5, 0, -0.5)
const NEED_CRATES := 6
const JARD_TIME := 240.0
const NIGHT_TIME := 90.0

var phase := "walk"
var watch: Guard
var shelves: Array[Vector3] = []
var placed := 0
var crates: Array[Throwable] = []
var jard_left := JARD_TIME
var lanterns := []        # [{pos, light, oil}]
var door_hold := 1.0
var night_left := NIGHT_TIME
var _caught_cool := 0.0
var _knock_t := 0.0


func _palette() -> String:
	return "sunset"


func _spawn_points() -> Array:
	return [Vector3(4, 0.1, 0), Vector3(3, 0.1, 1.2)]


func _build_chapter() -> void:
	make_ground({"origin": Vector3(-5, 0, -14), "size": Vector2(60, 30), "cell": 1.0, "style": "street", "seed": 2, "amp": 0.0, "flats": [], "paths": []}, Color("8a6f56"))
	var lp := LowPoly.new(31)
	# بيوت الزقاق (الشمال: كاملة؛ الجنوب: أكشاك وواجهات واطية كي لا تحجب)
	var x := -2.0
	var i := 0
	while x < 56:
		var w := 5.0 + (i % 3)
		if not kit("mudbrick_house", lp, [Vector3(x + w / 2, 0, -6.5), 0.0, w, 5.0, 2 + i % 2, i]):
			lp.box(Vector3(x + w / 2, 3, -6.5), Vector3(w - 0.2, 6, 5), Color("b0916a"))
		_box(Vector3(x + w / 2, 3, -6.5), Vector3(w, 6, 5), Color.WHITE, false)
		if i % 2 == 0:
			kit("mashrabiya", lp, [Vector3(x + w / 2, 3.2, -3.95), 0.0, 1.0, i])
		x += w
		i += 1
	for k in 5:
		var sx := 3.0 + k * 5.5
		if not kit("stall", lp, [Vector3(sx, 0, 4.5), PI, 1.0, k, [Color("9a3a2a"), Color("2f5a6a"), Color("b8803e")][k % 3]]):
			lp.box(Vector3(sx, 1.0, 4.5), Vector3(2.4, 2.0, 1.4), Color("8a5a32"))
		_box(Vector3(sx, 0.6, 4.6), Vector3(2.4, 1.2, 1.3), Color.WHITE, false)
		kit("crates_baskets", lp, [Vector3(sx + 1.6, 0, 3.6), 0.0, 1.0, k])
	for k in 6:
		kit("hanging_lamp", lp, [Vector3(6 + k * 8, 2.8, -3.6), 0.0, 1.0, k])
		flame_light(Vector3(6 + k * 8, 2.6, -3.2), 0.9, 4.5)
	# الدكان: جدار شمالي كامل ببابه، جانبيان، والجنوبي واطٍ (الكاميرا من الجنوب)
	var wallc := Color("c8a87a")
	var s0 := SHOP.position
	seg_wall(Vector3(s0.x, 0, s0.y), Vector3(DOOR.x - 0.8, 0, s0.y), 3.0, "plain", lp, wallc)
	seg_wall(Vector3(DOOR.x + 0.8, 0, s0.y), Vector3(s0.x + SHOP.size.x, 0, s0.y), 3.0, "plain", lp, wallc)
	seg_wall(Vector3(s0.x, 0, s0.y), Vector3(s0.x, 0, s0.y + SHOP.size.y), 3.0, "plain", lp, wallc)
	_low_wall(Vector3(s0.x, 0, s0.y + SHOP.size.y), Vector3(STORE.end.x, 0, s0.y + SHOP.size.y), lp, wallc)
	# الجدار الفاصل بين الدكان والمخزن وفيه الباب الواطي
	seg_wall(Vector3(40, 0, 3), Vector3(40, 0, LOWDOOR.z - 0.7), 3.0, "plain", lp, wallc)
	seg_wall(Vector3(40, 0, LOWDOOR.z + 0.7), Vector3(40, 0, 11), 3.0, "plain", lp, wallc)
	solid_box(Vector3(40, 2.3, LOWDOOR.z), Vector3(0.36, 1.4, 1.4), wallc.darkened(0.1), lp)  # عتبة 1.6 م
	seg_wall(Vector3(40, 0, STORE.position.y), Vector3(STORE.end.x, 0, STORE.position.y), 3.0, "plain", lp, wallc)
	seg_wall(Vector3(STORE.end.x, 0, STORE.position.y), Vector3(STORE.end.x, 0, STORE.end.y), 3.0, "plain", lp, wallc)
	seg_wall(Vector3(40, 0, 3), Vector3(40, 0, 5), 3.0, "plain", lp, wallc)
	# أثاث الدكان
	kit("antique_shop_shelves", lp, [Vector3(36.5, 0, 3.5), 0.0, 1.0, 1])
	kit("carpet_roll", lp, [Vector3(31.2, 0, 9.5), 0.3, 1.0, 1])
	solid_box(Vector3(37.5, 0.5, 6.2), Vector3(2.6, 1.0, 0.8), Color("6a4227"), lp)  # الكاونتر
	# رفوف المخزن: أماكن الرصّ
	for k in NEED_CRATES:
		var p := Vector3(41.2 + (k % 3) * 1.8, 0, 5.6 if k < 3 else 10.3)
		shelves.append(p)
		lp.box(p + Vector3(0, 0.05, 0), Vector3(1.2, 0.1, 0.6), Color("5b4b3d"))
	solid_box(CART + Vector3(0, 0.45, 0), Vector3(2.2, 0.5, 1.2), Color("6a4227"), lp)
	for w in [-0.8, 0.8]:
		lp.cyl(CART + Vector3(w, 0, 0.7), 0.1, 0.4, 0.4, Color("3b2a20"), 8, Basis(Vector3.RIGHT, PI / 2))
	mesh_of(lp)
	var store_lamp := flame_light(Vector3(43, 2.2, 8), 1.1, 5.0)
	store_lamp.name = "store_lamp"
	npc("مسعر", {"robe": Color("6a4227"), "head": "none", "beard": true, "height": 1.75}, Vector3(37.5, 0, 5.2), -PI / 2, 4)
	npc("حمادة", {"robe": Color("3d6a8a"), "head": "none", "height": 1.25}, Vector3(31.5, 0, 7.5), 0.0, 5)
	var wb := person({"robe": Color("2b2640"), "head": "turban", "beard": true, "height": 1.8, "staff": true}, 6, false)
	watch = Guard.new()
	level.add_child(watch)
	watch.setup(wb, [Vector3(12, 0, -1.2), Vector3(48, 0, -1.2)], 6.5, 60.0)
	watch.speed = 1.3
	watch.visible = false
	watch.process_mode = Node.PROCESS_MODE_DISABLED
	var wl := OmniLight3D.new()
	wl.light_color = Color(1, 0.7, 0.35)
	wl.light_energy = 1.2
	wl.omni_range = 4.0
	wl.position = Vector3(0.5, 1.5, 0)
	watch.add_child(wl)


func _low_wall(a: Vector3, b: Vector3, lp: LowPoly, c: Color) -> void:
	var d := b - a
	var len := Vector2(d.x, d.z).length()
	var yaw := atan2(-d.z, d.x)
	lp.box((a + b) * 0.5 + Vector3(0, 0.3, 0), Vector3(len, 0.6, 0.36), c, yaw)
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(len, 3.0, 0.36)
	cs.shape = bs
	body.add_child(cs)
	body.position = (a + b) * 0.5 + Vector3(0, 1.5, 0)
	body.rotation.y = yaw
	level.add_child(body)


func _start_chapter() -> void:
	music("cairo_market", 2.0)
	objective("دكان مِسعَر آخر الزقاق")
	goal_pos = DOOR + Vector3(0, 0, 1.5)
	zone("shop", DOOR + Vector3(0, 0, 1.2), 1.6, _c05)
	if Engine.has_meta("skip_intro"):
		return
	await wait(1.0)
	await scene([
		["", "القاهرة. زقاق ضيق قبل المغرب. ريحة بخور وجاز."],
		["صخر", "الناس هنا ما بتبصش في وش حد."],
		["غانم", "أحسن. امشِ جنبي ومتكلمش."],
	])


func _c05() -> void:
	phase = "scene"
	goal_pos = null
	objective("")
	place(ghanim, Vector3(35.5, 0, 6.8))
	place(sakhr, Vector3(34.5, 0, 7.6))
	sakhr.follow_target = null
	await scene([
		["", "دكان نحاسي دافئ. مِسعَر يضع أربعة تماثيل ذهبية على ميزان نحاس."],
		["مسعر", "طقم كامل. أربعة بسنّ مختلف. والله العظيم يا باشا إنت جايب الدنيا."],
		["غانم", "الدين خلص؟"],
		["مسعر", "الدين خلص وفاضل لك… (يعدّ) كده."],
		["صخر", "يا غانم. عم مرزوق…"],
		["غانم", "عم مرزوق مش هيسدّد الدين."],
		["صخر", "ده كان قال…"],
		["غانم", "كفاية يا صخر. كفاية."],
		["حمادة", "يا معلم… الصندوق بيبكي."],
		["مسعر", "اخرس يا ولد. ده الخشب بيقرقع."],
		["مسعر", "(بصوت واطي) بِعت تلاتة بالتليفون قبل ما تيجي. فاضل الصغيّر ده. والولد خايف منه."],
		["مسعر", "اسمع. البضاعة اللي على العربية لازم تدخل المخزن قبل لفّة الغفير. ولو شافكم شايلين، هيسأل."],
		["مسعر", "شيلوا الصناديق وأنا أدفع لكم المبيت."],
		["غانم", "الباب ده واطي عليّ."],
		["صخر", "يبقى إنت ترمي، وأنا أرصّ."],
	], Vector3(36.5, 0.9, 6.5))
	_start_jard()


# ---------- مهمة «الجرد» ----------

func _start_jard() -> void:
	phase = "jard"
	placed = 0
	jard_left = JARD_TIME
	for c in crates:
		if is_instance_valid(c):
			items.erase(c)
			c.queue_free()
	crates.clear()
	for k in 8:
		var c := _add_item("crate", CART + Vector3(-0.7 + (k % 4) * 0.45, 0.75 + int(k / 4) * 0.32, -0.25 + 0.5 * int(k / 4)))
		crates.append(c)
	watch.visible = true
	watch.process_mode = Node.PROCESS_MODE_INHERIT
	watch.reset_alert()
	place(ghanim, CART + Vector3(-1.5, 0, 1.0))
	place(sakhr, Vector3(42.5, 0, 8))
	_set_active(ghanim)
	music("mission_herding", 1.0)
	objective("ارمِ الصناديق لصخر عند الباب الواطي، وهو يرصّها")
	goal_pos = CART
	if not said.has("jard_tip"):
		said["jard_tip"] = true
		_say(ghanim, "الغفير بالفانوس… استنى يعدّي.", "", true)


func _update_jard(delta: float) -> void:
	jard_left -= delta
	hud.set_timer(maxf(jard_left, 0.0))
	hud.set_count(Hud.digits(placed) + "/" + Hud.digits(NEED_CRATES))
	goal_pos = (shelves[mini(placed, shelves.size() - 1)] if sakhr.carrying != null else (LOWDOOR + Vector3(-0.8, 0, 0) if ghanim.carrying != null else CART))
	_caught_cool = maxf(0.0, _caught_cool - delta)
	var seen := watch.tick(delta, [ghanim, sakhr])
	if seen != null and _caught_cool <= 0.0:
		_caught_cool = 4.0
		_caught()
	if jard_left <= 0.0:
		phase = "scene"
		hud.set_timer(-1)
		sting("sting_fail")
		await scene([["مسعر", "الغفير لفّ لفّته وإنتو لسه بتلعبوا. تاني!"]])
		_start_jard()


func _caught() -> void:
	sting("sting_danger")
	shake = 0.3
	hud.bark(watch, 2.0, "الغفير", "مين هناك؟! إيه اللي في إيدك؟")
	# من يحمل صندوقاً في الزقاق يرجعه للعربة، والغفير يقف يتفرّج
	for b in [ghanim, sakhr]:
		if b.carrying != null and b.position.z < 3.0:
			var it: Throwable = b.carrying
			b.carrying = null
			it.get_parent().remove_child(it)
			level.add_child(it)
			it.state = Throwable.State.REST
			it.position = CART + Vector3(randf_range(-0.6, 0.6), 0.75, 0)
	jard_left -= 15.0
	watch.distract(watch.position, 3.0)
	await wait(0.8)
	say_npc("مسعر", "ده شغّال عندي يا عم حسن! سيبه!")
	watch.alert = 0.0


func _near_shelf(b: Brother) -> int:
	for k in shelves.size():
		if k >= placed and _flat(b.position - shelves[k]) < 1.4:
			return k
	return -1


func _place_crate() -> void:
	var it: Throwable = sakhr.carrying
	sakhr.carrying = null
	it.get_parent().remove_child(it)
	level.add_child(it)
	it.state = Throwable.State.LOST  # مرصوص: لا يُلتقط ثانية
	items.erase(it)
	it.position = shelves[placed] + Vector3(0, 0.12, 0)
	it.rotation = Vector3.ZERO
	placed += 1
	snd("pluck", [1.0, 1.125, 1.3333, 1.5, 1.7778, 2.0][mini(placed - 1, 5)], -5.0)
	if placed >= NEED_CRATES:
		_jard_win()


func _jard_win() -> void:
	phase = "scene"
	hud.set_timer(-1)
	hud.set_count("")
	objective("")
	goal_pos = null
	watch.visible = false
	watch.process_mode = Node.PROCESS_MODE_DISABLED
	sting("sting_win")
	await wait(1.0)
	await scene([
		["", "بين الصناديق، دفتر ممزق. صفحة فيها خريطة المغارة… واسم مشطوب."],
		["صخر", "غانم! الخريطة دي… مسعر عارف المغارة من زمان."],
		["غانم", "حطها مكانها. مش شغلنا."],
		["مسعر", "خلصتوا؟ اطلعوا ناموا على السطح. والصغيّر ده… بكرة الصبح نتكلم."],
	], Vector3(40, 0.9, 7))
	await _c06()


func _c06() -> void:
	await fade_out(0.6)
	sky("night", 0.1)
	music("night_camp", 2.0)
	torch.visible = true
	place(ghanim, Vector3(35, 0, 7))
	place(sakhr, Vector3(36.2, 0, 8))
	for it in items.duplicate():
		if is_instance_valid(it) and it.state != Throwable.State.LOST:
			items.erase(it)
			it.queue_free()
	await fade_in(0.8)
	await scene([
		["", "سطح الغرفة. قمر أزرق. ظل غانم يتأخر عن يده… كأنه يفكر قبله."],
		["غانم", "(لنفسه) الحر… والتعب."],
		["", "في الزاوية طفل بلا ظل. كتّانه أبيض."],
		["الطفل", "اللي فتح الصندوق صار لي. رجّعهم."],
		["غانم", "إيه؟ مين؟"],
		["الطفل", "اللي فتح الصندوق صار لي. رجّعهم."],
		["صخر", "غانم؟ بتكلم مين؟"],
		["غانم", "ولا حد. نام."],
		["", "تحت، في الدكان… خبط على الباب. ومسعر يصرخ."],
		["مسعر", "الفوانيس بتطفي لوحدها! حد يمسك الباب!"],
	])
	_start_night()


# ---------- مهمة «ليلة الدكان» ----------

func _start_night() -> void:
	phase = "night"
	night_left = NIGHT_TIME
	door_hold = 1.0
	for l in lanterns:
		l.light.queue_free()
	lanterns.clear()
	var spots := [Vector3(31, 2.0, 4), Vector3(38.8, 2.0, 4), Vector3(31, 2.0, 10), Vector3(38.8, 2.0, 10)]
	for k in spots.size():
		var li := flame_light(spots[k], 1.4, 5.0)
		lanterns.append({"pos": Vector3(spots[k].x, 0, spots[k].z), "light": li, "oil": 1.0 - k * 0.15})
	place(ghanim, Vector3(36, 0, 8))
	place(sakhr, DOOR + Vector3(0, 0, 1.0))
	_set_active(ghanim)
	music("cave_tension", 1.5)
	objective("غانم يملأ الفوانيس — صخر يقف عند الباب")
	goal_pos = null


func _update_night(delta: float) -> void:
	night_left -= delta
	hud.set_timer(maxf(night_left, 0.0))
	for l in lanterns:
		l.oil = maxf(0.0, l.oil - delta / 16.0)
		l.light.light_energy = 1.4 * clampf(l.oil * 2.5, 0.0, 1.0) * (0.9 + 0.1 * sin(time * 13.0 + l.pos.x))
		l.light.visible = l.oil > 0.0
	# الباب: أحد واقف عنده يثبّته، وإلا الخطوات تدفعه
	var holder := false
	for b in [ghanim, sakhr]:
		if _flat(b.position - (DOOR + Vector3(0, 0, 0.8))) < 1.2 and Vector2(b.velocity.x, b.velocity.z).length() < 0.6:
			holder = true
	door_hold = clampf(door_hold + (0.08 if holder else -0.09) * delta * 1.0, 0.0, 1.0)
	_knock_t -= delta
	if _knock_t <= 0.0:
		_knock_t = randf_range(2.0, 4.5)
		snd("door", randf_range(0.7, 0.9), -10.0 if holder else -4.0)
		shake = maxf(shake, 0.08 if holder else 0.2)
	bar("door", "الباب", door_hold, Color("b8803e"))
	var oil := 1.0
	for l in lanterns:
		oil = minf(oil, l.oil)
	bar("oil", "الفوانيس", oil, Color("f3c141"))
	if door_hold <= 0.0:
		_night_fail()
	elif night_left <= 0.0:
		_night_win()


func _level_lit(p: Vector3) -> bool:
	for l in lanterns:
		if l.oil > 0.05 and _flat(p - l.pos) < 4.2:
			return true
	return false


func _fear_paused() -> bool:
	return phase != "night"


func _night_fail() -> void:
	phase = "scene"
	sting("sting_fail")
	hud.set_timer(-1)
	clear_bars()
	for l in lanterns:
		l.light.visible = false
	await scene([
		["", "الباب ينفتح بعنف. ريح باردة تطفي كل شيء. ثم… صمت."],
		["صخر", "غانم… كان في حد واقف هنا."],
		["مسعر", "تاني! ولّعوا تاني!"],
	])
	_start_night()


func _night_win() -> void:
	phase = "scene"
	hud.set_timer(-1)
	clear_bars()
	objective("")
	sting("sting_win")
	await wait(1.0)
	await fade_out(0.8)
	sky("dawn", 0.1)
	music("cairo_market", 2.0)
	await fade_in(1.0)
	await scene([
		["", "أذان الفجر. الباب ساكن. حمادة نايم في حضن أبوه."],
		["مسعر", "(يمد الطفل الذهبي بإيد بترتعش) خده. أنا مش عايزه. بس ده مش رد لفلوسك."],
		["مسعر", "ده عطية. برضايا. بشرط تطلعه من بيتي."],
		["غانم", "والتلاتة التانيين؟"],
		["مسعر", "ضرار بيه في إسكندرية. سطيح في الأقصر. والست عفراء في أسوان."],
		["صخر", "ومين اللي باعلك الخريطة يا معلم؟"],
		["مسعر", "(يسكت طويلاً) …قطر إسكندرية بيقوم كمان ساعة."],
	], Vector3(36.5, 0.9, 6.5))
	sting("sting_statue")
	game.flags["consent_misar"] = true
	game.flags["names"] = true
	end_chapter()


# ---------- الربط ----------

func _level_context() -> Dictionary:
	match phase:
		"jard":
			if active == sakhr and sakhr.carrying != null and _near_shelf(sakhr) >= 0:
				return {"verb": "رُصّ", "id": "shelf"}
			if active == sakhr and sakhr.carrying == null and _nearest_item(sakhr) != null:
				return {"verb": "ثقيل!", "id": "heavy"}
			return {}
		"night":
			for l in lanterns:
				if l.oil < 0.85 and _flat(active.position - l.pos) < 1.6:
					return {"verb": "املأ الفانوس", "id": "oil"} if active == ghanim else {"verb": "مش طايلها", "id": "short"}
			return {"id": "none"}
		"walk":
			return {}
	return {"id": "none"}


func _level_action(id: String) -> void:
	match id:
		"shelf":
			_place_crate()
		"heavy":
			_say(sakhr, "ثقيل عليّ… ارميه لي يا غانم.", "", true)
		"short":
			_say(sakhr, "مش طايلها! غانم!", "", true)
		"oil":
			for l in lanterns:
				if _flat(active.position - l.pos) < 1.6:
					l.oil = 1.0
					snd("plate", 1.4, -8.0)
					break


func _chapter_physics(delta: float) -> void:
	match phase:
		"jard":
			_update_jard(delta)
		"night":
			_update_night(delta)


## اختبار آلي: يمر بالفصل كله بالغش (يتحقق من الترابط لا من المهارة)
func _test_run(t) -> void:
	ghanim.position = DOOR + Vector3(0, 0.1, 1.2)
	await t.until(func(): return phase == "jard", 30.0)
	t.check(crates.size() == 8, "ch2: ثمانية صناديق على العربة")
	t.check(watch.visible, "ch2: الغفير يدور")
	_set_active(sakhr)
	t.check(_level_context().get("id", "") == "heavy" or _nearest_item(sakhr) == null, "ch2: صخر لا يشيل من العربة")
	for k in NEED_CRATES:
		var it: Throwable = crates[k]
		it.get_parent().remove_child(it)
		sakhr.carry_anchor.add_child(it)
		sakhr.carrying = it
		sakhr.position = shelves[k] + Vector3(0, 0.1, 0.6)
		await t.frames(2)
		t.check(_level_context().get("id", "") == "shelf", "ch2: فعل الرصّ ظاهر %d" % k) if k == 0 else null
		_place_crate()
	await t.until(func(): return phase == "night", 40.0)
	t.check(lanterns.size() == 4, "ch2: أربعة فوانيس")
	night_left = 0.3
	await t.until(func(): return finished, 40.0)
	t.check(game.flags.get("consent_misar", false), "ch2: مسعر أعطى برضاه")


func _pot_ok(p: Vector3) -> bool:
	return _flat(p - CART) > 8.0
