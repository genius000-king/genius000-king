extends ChapterBase
## الفصل السابع «الصندوق» (الذروة). ممر الآباء ← غرفة الصندوق.
## «الأماكن الأربعة»: أربع جولات. غانم وحده يقدر يشيل التمثال من الصندوق إلى قاعدته (بطيء، والأرض تتشقق وتسقط تحته).
## صخر يصفّر قرب نار مولّعة ليهدّي فرقد، وإلا فاض غضبه: الموجة تطفي النار وتوقع التمثال من غانم.
## ساعتان بآن واحد: خطوات غانم، وصبر فرقد. ← C14 «الكلمات»، C15 «العمر». غانم يتحجّر برضاه، وصخر يطلع وحده.

const CORR := Vector3(-34, 0, 0)
const ROOM := Vector3(0, 0, 0)
const TILE := 2.0
const HALF := 4                       # الأرضية 8×8 بلاطات
const PIT_Y := -3.0
const RATE := [0.030, 0.038, 0.047, 0.056]
const CRACKS := [1, 2, 3, 4]          # بلاطات تتشقق معاً كل نبضة
const CRACK_T := 2.4
const BACK_T := 6.0

var phase := "corr"
var round_i := 0
var rage := 0.0
var whistle_t := 0.0
var tiles := {}                       # Vector2i ← {body, mesh, state, t, y0}
var pedestals: Array[Vector3] = [Vector3(-5, 0, -5), Vector3(5, 0, -5), Vector3(5, 0, 5), Vector3(-5, 0, 5)]
var placed: Array[bool] = [false, false, false, false]
var fires := []                       # [{pos, lit, light, flame}]
var carrying := false
var statue_node: Node3D
var _crack_cd := 3.0
var _rage_said := 0
var _stone: Node3D
var watch_taken := false


func _palette() -> String:
	return "cave"


func _ppm() -> float:
	return 30.0 if phase in ["round", "scene", "after"] else cam_ppm


func _spawn_points() -> Array:
	return [CORR + Vector3(-4, 0.1, 0), ROOM + Vector3(2.0, 0.1, -1.2)]


func _build_chapter() -> void:
	var lp := LowPoly.new(71)
	# ممر الآباء: سطران منقوشان على الجانبين
	_box(CORR + Vector3(4, -0.25, 0), Vector3(30, 0.5, 4), Color("5a4a3e"), true, "")
	kit("glyph_wall", lp, [CORR + Vector3(-10, 0, -2.1), CORR + Vector3(18, 0, -2.1), 2.6, 1])
	kit("glyph_wall", lp, [CORR + Vector3(-10, 0, 2.1), CORR + Vector3(18, 0, 2.1), 0.6, 2])  # جنوب منخفض: قطع للكاميرا
	_box(CORR + Vector3(4, 1.3, -2.3), Vector3(30, 2.6, 0.4), Color.WHITE, false)
	_box(CORR + Vector3(4, 1.3, 2.3), Vector3(30, 2.6, 0.4), Color.WHITE, false)
	_box(CORR + Vector3(-11, 1.3, 0), Vector3(0.4, 2.6, 4), Color.WHITE, false)
	for i in 5:
		kit("father_statue", lp, [CORR + Vector3(-6 + i * 5.5, 0, -1.6 if i % 2 else 1.6), PI if i % 2 else 0.0, 0.8, i])
	kit("rubble_pile", lp, [CORR + Vector3(12, 0, 1.4), 0.4, 0.7, 2])
	# الغرفة
	var room_w := HALF * 2 * TILE + 4.0
	for z in [-room_w / 2, room_w / 2]:
		kit("glyph_wall", lp, [ROOM + Vector3(-room_w / 2, 0, z), ROOM + Vector3(room_w / 2, 0, z), 3.2 if z < 0 else 0.6, 7])
		_box(ROOM + Vector3(0, 1.6, z), Vector3(room_w, 3.2, 0.4), Color.WHITE, false)
	for x in [-room_w / 2, room_w / 2]:
		_box(ROOM + Vector3(x, 1.6, 0), Vector3(0.4, 3.2, room_w), Color.WHITE, false)
	# حافة حجرية حول الحفرة (آمنة)
	for s in [-1, 1]:
		_box(ROOM + Vector3(0, -0.25, s * (HALF * TILE + 1.0)), Vector3(room_w, 0.5, 2.0), Color("4a3d33"), true, "")
		_box(ROOM + Vector3(s * (HALF * TILE + 1.0), -0.25, 0), Vector3(2.0, 0.5, HALF * 2 * TILE), Color("4a3d33"), true, "")
	# فتحة الممر في الجدار الغربي
	_box(ROOM + Vector3(-room_w / 2 - 4, -0.25, 0), Vector3(8, 0.5, 4), Color("4a3d33"), true, "")
	# الحفرة: ظلام تحت البلاط
	var pit := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(HALF * 2 * TILE, HALF * 2 * TILE)
	pit.mesh = pm
	pit.position = ROOM + Vector3(0, -6, 0)
	pit.material_override = _mat(Color("120a12"))
	level.add_child(pit)
	for ix in range(-HALF, HALF):
		for iz in range(-HALF, HALF):
			_make_tile(Vector2i(ix, iz))
	kit("chest_on_plinth", lp, [ROOM, 0.0, 1.0, 3])
	_box(ROOM + Vector3(0, 0.5, 0), Vector3(1.6, 1.0, 1.1), Color.WHITE, false)
	for i in 4:
		var p: Vector3 = pedestals[i]
		lp.cyl(p, 0.7, 0.42, 0.5, Color("6b5a4c"), 7)
		_box(p + Vector3(0, 0.35, 0), Vector3(0.8, 0.7, 0.8), Color.WHITE, false)
	for p in [Vector3(0, 0, -8.6), Vector3(8.6, 0, 0), Vector3(0, 0, 8.6), Vector3(-8.6, 0, 2.6)]:
		kit("brazier", lp, [ROOM + p, 0.0, 1.0, 1, false])
		fires.append({"pos": ROOM + p, "lit": false, "light": null, "flame": null})
	mesh_of(lp)
	# ضوء الغرفة البنفسجي الأحمر
	var glow := OmniLight3D.new()
	glow.light_color = Color(0.75, 0.3, 0.6)
	glow.light_energy = 1.4
	glow.omni_range = 9.0
	glow.position = ROOM + Vector3(0, 2.2, 0)
	level.add_child(glow)
	npc("سطيح", {"robe": Color("2b2b33"), "head": "cap", "beard": false, "height": 1.78, "trim": Color("b08a3a")}, ROOM + Vector3(1.6, 0, 1.4), -PI / 2, 21)
	npc("رجل", {"robe": Color("3a3a32"), "head": "scarf", "height": 1.8}, ROOM + Vector3(-9.4, 0, -1.4), 0.0, 22)
	npc("فرقد", {"robe": Color("e8d6a0"), "head": "none", "height": 1.0, "skin": Color("c9a070")}, ROOM + Vector3(0, 0, -2.0), PI / 2, 23)
	npcs["فرقد"].visible = false
	statue_node = Node3D.new()
	var slp := LowPoly.new(5)
	kit("father_statue", slp, [Vector3.ZERO, 0.0, 0.32, 9])
	statue_node.add_child(slp.mesh(LowPoly.material()))
	statue_node.visible = false
	level.add_child(statue_node)


func _make_tile(k: Vector2i) -> void:
	var pos := ROOM + Vector3((k.x + 0.5) * TILE, -0.25, (k.y + 0.5) * TILE)
	var shade := 0.9 + 0.1 * float((k.x * 7 + k.y * 13) % 5) / 4.0
	var body := _box(pos, Vector3(TILE - 0.06, 0.5, TILE - 0.06), Color("6e5b4b") * shade, true, "")
	tiles[k] = {"body": body, "state": "ok", "t": 0.0, "y0": pos.y}


func _tint(t: Dictionary, c: Color) -> void:
	var mi: MeshInstance3D = t.body.get_child(1)
	if not t.has("c0"):
		t.c0 = mi.material_override.albedo_color
	mi.material_override.albedo_color = t.c0 if c == Color.WHITE else t.c0.lerp(c, 0.6)


func _safe_tile(k: Vector2i) -> bool:
	var c := ROOM + Vector3((k.x + 0.5) * TILE, 0, (k.y + 0.5) * TILE)
	if _flat(c - ROOM) < 2.2:
		return true
	for p in pedestals:
		if _flat(c - p) < 1.5:
			return true
	return false


func _start_chapter() -> void:
	set_solo(true)
	torch.visible = true
	music("cave_tension", 2.0)
	objective("ممر الآباء")
	goal_pos = CORR + Vector3(14, 0, 0)
	zone("line1", CORR + Vector3(2, 0, 0), 2.5, _read_lines)
	zone("room", ROOM + Vector3(-11, 0, 0), 2.5, _c_room)


func _read_lines() -> void:
	await scene([
		["غانم", "(يقرأ السطر الأول) «من فتح فقد ورث»."],
		["", "تحته سطر تاني… مدفون نصّه في الرمل. ما يبانش غير أوله: «ومن…»"],
		["غانم", "ما عنديش وقت للكلام ده."],
	], CORR + Vector3(2, 1.2, -1.8))


func _c_room() -> void:
	phase = "scene"
	goal_pos = null
	objective("")
	music("finale", 2.0)
	place(ghanim, ROOM + Vector3(-7.5, 0, 0), 0.0)
	set_solo(false)
	place(sakhr, ROOM + Vector3(2.0, 0, -1.2), PI)
	await scene([
		["", "غرفة بنفسجية حمراء. صندوق في النص. أربع قواعد فاضية. وصخر… إيديه مربوطة."],
		["صخر", "غانم!"],
		["سطيح", "جيت في ميعادك. كويس."],
		["سطيح", "التماثيل الأربعة، على القواعد الأربعة. إنت اللي بتشيلها — هي ما بتطاوعش غير اللي أخدها بالرضا."],
		["سطيح", "وأخوك يمسك النور. (يفك إيدين صخر) الولد ده بيخاف من الضلمة، صح؟"],
		["صخر", "(بصوت واطي) غانم… فيه حد هنا. حد صغير. زعلان."],
		["غانم", "يعني إيه؟"],
		["صخر", "لو زعل الأرض بتتهز. أنا هصفّر له. إنت شيل بسرعة… بس ما تستعجلش."],
	], ROOM + Vector3(0, 1.0, 0))
	_start_round(0)


func _start_round(i: int) -> void:
	round_i = i
	phase = "round"
	rage = 0.15 if i == 0 else rage
	carrying = false
	statue_node.visible = false
	music("mission_herding" if i < 2 else "mission_herding_hi", 1.5)
	objective("الجولة %d من 4 — شيل التمثال للقاعدة" % (i + 1))
	goal_pos = ROOM
	if i == 0:
		hud.bark(sakhr, 3.0, "صخر", "أولّع النار وأصفّر جنبها. وإنت شيل.")


func _level_lit(p: Vector3) -> bool:
	for f in fires:
		if f.lit and _flat(p - f.pos) < 4.5:
			return true
	return false


func _fear_paused() -> bool:
	return phase != "round" or active != sakhr


func _level_context() -> Dictionary:
	if phase != "round":
		if phase == "after" and not watch_taken and _flat(sakhr.position - (ROOM + Vector3(1.6, 0, 1.4))) < 1.4:
			return {"verb": "خذ الساعة", "id": "watch"}
		return {"id": "none"} if phase != "corr" else {}
	if active == ghanim:
		if not carrying and _flat(ghanim.position - ROOM) < 1.9:
			return {"verb": "شيل التمثال", "id": "take"}
		if carrying and _flat(ghanim.position - pedestals[round_i]) < 1.3:
			return {"verb": "حطّه", "id": "put"}
	else:
		for f in fires:
			if not f.lit and _flat(sakhr.position - f.pos) < 1.4:
				return {"verb": "ولّع", "id": "fire"}
		if whistle_t <= 0.0:
			return {"verb": "صفّر", "id": "whistle"}
	return {"id": "none"}


func _level_action(id: String) -> void:
	match id:
		"take":
			carrying = true
			statue_node.visible = true
			ghanim.speed_mult = 0.6
			ghanim.jump_v = 0.0
			goal_pos = pedestals[round_i]
			snd("pluck", 0.8, -6.0)
			_say(ghanim, ["تقيل… تقيل قوي.", "التاني.", "التالت. فاضل واحد.", "الأخير."][round_i], "", true)
		"put":
			_put()
		"fire":
			for f in fires:
				if not f.lit and _flat(sakhr.position - f.pos) < 1.4:
					_light(f, true)
					_say(sakhr, "نور… الحمد لله.", "", true)
		"watch":
			_on_watch()
		"whistle":
			if _level_lit(sakhr.position):
				whistle_t = 2.2
				snd("pluck", 1.5, -4.0)
				hud.bark(sakhr, 2.0, "صخر", "(يصفّر لحن ماما)")
			else:
				_say(sakhr, "في الضلمة… صوتي ما بيطلعش.", "", true)


func _light(f: Dictionary, on: bool) -> void:
	f.lit = on
	if on and f.light == null:
		f.light = flame_light(f.pos + Vector3(0, 1.1, 0), 1.5, 5.0)
		snd("fire", 1.2, -8.0)
	elif not on and f.light != null:
		f.light.queue_free()
		f.light = null


func _put() -> void:
	carrying = false
	statue_node.visible = false
	ghanim.speed_mult = 1.0
	ghanim.jump_v = 5.4
	placed[round_i] = true
	var lp := LowPoly.new(40 + round_i)
	kit("father_statue", lp, [pedestals[round_i] + Vector3(0, 0.7, 0), 0.0, 0.42, round_i])
	mesh_of(lp)
	var gl := OmniLight3D.new()
	gl.light_color = Color(1.0, 0.85, 0.5)
	gl.light_energy = 0.9
	gl.omni_range = 3.0
	gl.position = pedestals[round_i] + Vector3(0, 1.6, 0)
	level.add_child(gl)
	sting("sting_statue")
	shake = 0.2
	rage = maxf(0.0, rage - 0.25)
	if round_i < 3:
		_start_round(round_i + 1)
	else:
		_c14()


func _rage_burst() -> void:
	snd("door", 0.5, 0.0)
	sting("sting_danger")
	shake = 0.5
	rage = 0.45
	hud.bark(npcs["فرقد"] if npcs["فرقد"].visible else sakhr, 2.5, "فرقد", ["سيبوه!", "مش بتاعكم!", "كفاية!", "ابعدوا!"][_rage_said % 4])
	_rage_said += 1
	var lit := fires.filter(func(f): return f.lit)
	for j in range(lit.size()):
		if j > 0 or lit.size() == 1:
			_light(lit[j], false)
	if carrying:
		carrying = false
		statue_node.visible = false
		ghanim.speed_mult = 1.0
		ghanim.jump_v = 5.4
		goal_pos = ROOM
		_say(ghanim, "وقع! رجع للصندوق!", "", true)


func _update_round(delta: float) -> void:
	# صبر فرقد
	var r: float = RATE[round_i] * (1.5 if carrying else 1.0)
	if whistle_t > 0.0:
		whistle_t -= delta
		if _level_lit(sakhr.position):
			r = -0.16
	rage = clampf(rage + r * delta, 0.0, 1.0)
	npcs["فرقد"].visible = rage > 0.55
	if rage > 0.75 and not said.has("rage%d" % round_i):
		said["rage%d" % round_i] = true
		_say(sakhr if active == ghanim else ghanim, "صخر! صفّر!" if active == ghanim else "الأرض بتتهز يا صخر!", "", true)
	if rage >= 1.0:
		_rage_burst()
	bar("rage", "غضب فرقد", rage, Color("b0405a"))
	# الأرض
	_crack_cd -= delta
	if _crack_cd <= 0.0:
		_crack_cd = 3.2 - round_i * 0.4
		_crack_some(CRACKS[round_i])
	for k in tiles:
		var t: Dictionary = tiles[k]
		match t.state:
			"crack":
				t.t -= delta
				t.body.position.y = t.y0 + sin(time * 40.0) * 0.03
				if t.t <= 0.0:
					t.state = "gone"
					t.t = BACK_T
					t.body.get_child(0).disabled = true
					var tw := create_tween()
					tw.tween_property(t.body, "position:y", t.y0 - 5.0, 0.6).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
			"gone":
				t.t -= delta
				if t.t <= 0.0:
					t.state = "ok"
					_tint(t, Color.WHITE)
					t.body.get_child(0).disabled = false
					var tw := create_tween()
					tw.tween_property(t.body, "position:y", t.y0, 0.8).set_ease(Tween.EASE_OUT)
	for b in [ghanim, sakhr]:
		if b.position.y < PIT_Y:
			_fell(b)
	if carrying:
		statue_node.position = ghanim.position + Vector3(0, 1.85, 0)
		statue_node.rotation.y = ghanim.pivot.rotation.y


func _crack_some(n: int) -> void:
	var cands := []
	var aim: Vector3 = ghanim.position
	for k in tiles:
		if tiles[k].state != "ok" or _safe_tile(k):
			continue
		var c := ROOM + Vector3((k.x + 0.5) * TILE, 0, (k.y + 0.5) * TILE)
		if active != ghanim and _flat(c - ghanim.position) < 1.6:
			continue
		if active != sakhr and _flat(c - sakhr.position) < 1.6:
			continue
		cands.append([_flat(c - aim) + randf() * 3.0, k])
	cands.sort_custom(func(a, b): return a[0] < b[0])
	for i in mini(n, cands.size()):
		var t: Dictionary = tiles[cands[i][1]]
		t.state = "crack"
		t.t = CRACK_T
		_tint(t, Color("b0405a"))
	if n > 0:
		snd("door", 1.6, -14.0)


func _fell(b: Brother) -> void:
	if b == ghanim and carrying:
		carrying = false
		statue_node.visible = false
		ghanim.speed_mult = 1.0
		ghanim.jump_v = 5.4
		goal_pos = ROOM
	place(b, ROOM + (Vector3(-1.6, 0, 1.6) if b == ghanim else Vector3(1.6, 0, -1.6)))
	b.velocity = Vector3.ZERO
	shake = 0.3
	rage = minf(1.0, rage + 0.1)
	snd("swap", 0.6, -4.0)
	_say(b, "وقعت… رجعت للنص.", "", true)


func _c14() -> void:
	phase = "scene"
	clear_bars()
	objective("")
	goal_pos = null
	for k in tiles:
		var t: Dictionary = tiles[k]
		t.state = "ok"
		t.body.get_child(0).disabled = false
		t.body.position.y = t.y0
	place(ghanim, ROOM + Vector3(-1.8, 0, 2.0), 0.0)
	place(sakhr, ROOM + Vector3(-2.2, 0, -1.6), 0.0)
	npcs["فرقد"].visible = false
	music("finale", 1.0)
	await scene([
		["", "التماثيل الأربعة تنوّر. سطيح في النص."],
		["سطيح", "يا حارس الباب، يا سيّد الأعمار الأربعة، أنا…"],
		["صخر", "غانم! السطر التاني! (يقرأ) «ومن أخذ غصباً أُخِذ.»"],
		["سطيح", "كلام فاضي. أنا ما أخدتش…"],
		["غانم", "أخدت أخويا بالغصب يا سطيح."],
		["سطيح", "(ينظر إلى قدميه، تتحوّلان رملاً ذهبياً) لأ… أنا حفيد…"],
	], ROOM + Vector3(1.6, 1.0, 1.4))
	var s: Node3D = npcs["سطيح"]
	var tw := create_tween()
	tw.tween_property(s, "scale", Vector3(1.3, 0.02, 1.3), 2.0).set_ease(Tween.EASE_IN)
	snd("wind", 0.8, -4.0)
	await wait(2.2)
	s.visible = false
	npcs["رجل"].visible = false
	_c15()


func _c15() -> void:
	var f: Node3D = npcs["فرقد"]
	f.visible = true
	f.position = ROOM + Vector3(0, 0, -2.4)
	await scene([
		["غانم", "(راكعاً) فرقد. عم مرزوق بيسلّم عليك. راعي. حفيده اسمه عيد."],
		["غانم", "أنا مش هأخدك. أنا بسألك. عايز إيه؟"],
		["فرقد", "لا أعرف."],
		["", "(صخر يصفّر)"],
		["فرقد", "أريد أن أنام. وأن يسمعني أحد."],
		["فرقد", "القبر يريد حارساً. أنا لا أريد أن أحرس."],
		["غانم", "أنا أحرس."],
		["فرقد", "لا أستطيع أن آخذك. لكني أستطيع أن أعطيك."],
		["صخر", "لأ يا غانم!"],
		["غانم", "المرة دي أنا اللي هستنى يا صخر. انتبه لنفسك."],
	], ROOM + Vector3(-0.6, 1.0, 0))
	game.flags["guardian"] = true
	# فرقد يمشي نحو الضوء ويكبر عبر أعماره ثم يتبدد
	var tw := create_tween()
	for k in 4:
		tw.tween_property(f, "scale", Vector3.ONE * (1.0 + k * 0.3), 1.2)
		tw.parallel().tween_property(f, "position:x", f.position.x + 2.0 * (k + 1), 1.2)
	tw.tween_property(f, "scale", Vector3(0.01, 2.2, 0.01), 0.8)
	sting("sting_discover")
	await wait(5.6)
	f.visible = false
	# غانم يتحجّر
	_stone = Node3D.new()
	var lp := LowPoly.new(77)
	if not kit("person", lp, [Vector3.ZERO, 0.0, 1.0, {"robe": Color("8d8478"), "head": "none", "beard": true, "height": 1.8, "skin": Color("9a9184")}]):
		lp.cyl(Vector3.ZERO, 1.7, 0.28, 0.2, Color("8d8478"), 7)
	_stone.add_child(lp.mesh(LowPoly.material()))
	_stone.position = ghanim.position
	_stone.rotation.y = ghanim.pivot.rotation.y + PI / 2
	level.add_child(_stone)
	set_solo(true, sakhr)
	torch.visible = false
	snd("door", 0.4, -2.0)
	shake = 0.4
	await wait(1.0)
	phase = "after"
	music("ending_home", 3.0)
	await scene([
		["صخر", "…غانم؟"],
		["", "حجر. دافي. الشعلة اللي في إيده مستقيمة، ما بتترعش."],
		["صخر", "(يصفّر اللحن مرة أخيرة)"],
	], _stone.position + Vector3(0, 1.0, 0))
	objective("خذ الساعة… واطلع")
	goal_pos = ROOM + Vector3(1.6, 0, 1.4)


func _exit_zone() -> void:
	phase = "scene"
	goal_pos = null
	objective("")
	sky("dawn", 3.0, 1.2)
	await scene([
		["", "الفجر يدخل من الشق. صخر يطلع وحده، وفي إيده ساعة أبو الست عفراء."],
		["صخر", "حاضر يا غانم. حاضر."],
	])
	game.flags["watch"] = true
	end_chapter()


func _chapter_physics(delta: float) -> void:
	if phase == "round":
		_update_round(delta)


func _on_watch() -> void:
	watch_taken = true
	snd("bell", 1.6, -8.0)
	_say(sakhr, "ساعة الست عفراء… لسه بتدق.", "", true)
	objective("اطلع للفجر")
	goal_pos = ROOM + Vector3(-14, 0, 0)
	zone("exit", ROOM + Vector3(-14, 0, 0), 2.0, _exit_zone)


func _test_run(t) -> void:
	ghanim.position = CORR + Vector3(2, 0.1, 0)
	await t.secs(0.5)
	ghanim.position = ROOM + Vector3(-11, 0.1, 0)
	await t.until(func(): return phase == "round", 40.0)
	t.check(not solo and sakhr.visible, "ch7: صخر فُكّ")
	# صخر يولّع ويصفّر
	_set_active(sakhr)
	place(sakhr, fires[0].pos + Vector3(0.8, 0, 0.6))
	await t.secs(0.2)
	t.check(_level_context().get("id", "") == "fire", "ch7: ولّع")
	_action()
	rage = 0.8
	_action()
	await t.secs(1.5)
	t.check(rage < 0.8, "ch7: التصفير في النور يهدّي فرقد (%.2f)" % rage)
	# انفجار الغضب يوقع التمثال
	_set_active(ghanim)
	place(ghanim, ROOM + Vector3(-1.5, 0, 0))
	await t.secs(0.2)
	_action()
	t.check(carrying, "ch7: غانم شال التمثال")
	whistle_t = 0.0
	rage = 0.999
	await t.secs(0.3)
	t.check(not carrying, "ch7: الغضب أوقع التمثال")
	# البلاط يسقط والسقوط يرجّع للنص
	var k := Vector2i(-3, 0)
	tiles[k].state = "crack"
	tiles[k].t = 0.01
	await t.secs(0.4)
	t.check(tiles[k].state == "gone", "ch7: البلاطة سقطت")
	ghanim.position = ROOM + Vector3(0, -4, 0)
	await t.secs(0.2)
	t.check(_flat(ghanim.position - ROOM) < 3.0 and ghanim.position.y > -1.0, "ch7: السقوط يرجّع للنص")
	# أربع جولات
	for i in 4:
		rage = 0.0
		place(ghanim, ROOM + Vector3(-1.5, 0, 0))
		await t.secs(0.15)
		_action()
		place(ghanim, pedestals[i] + Vector3(0.9, 0, 0))
		await t.secs(0.15)
		t.check(_level_context().get("id", "") == "put", "ch7: حطّه %d" % i)
		_action()
		await t.secs(0.2)
	await t.until(func(): return phase == "after", 60.0)
	t.check(game.flags.get("guardian", false), "ch7: غانم الحارس")
	place(sakhr, ROOM + Vector3(1.6, 0, 1.4) + Vector3(0.5, 0, 0))
	await t.secs(0.2)
	_action()
	t.check(watch_taken, "ch7: الساعة")
	sakhr.position = ROOM + Vector3(-14, 0.1, 0)
	await t.until(func(): return finished, 30.0)
	t.check(game.flags.get("watch", false), "ch7: صخر طلع")
