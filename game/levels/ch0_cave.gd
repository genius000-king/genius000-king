extends ChapterBase
## المقدمة «تحت» (docs/17 الفصل 0 و«أول عشر دقائق»):
## C01 الصندوق ← القوس الواطي (غانم أكبر: صخر يعدّي ويدفع الركام) ← الممر المظلم (غانم يولّع، صخر يخاف،
## الرافعة في غرفة لا يدخلها إلا صخر) ← ممر الآباء (النقش، الساعة، البلاطة تهوي وصخر يمسك غانم) ← الانهيار ← الشق والفجر.

const ROOM := Vector3(0, 0, 0)
const ARCH_X := 14.0
const GATE_X := 40.0
const CHASE_X0 := 58.0
const CHASE_X1 := 80.0
const EXIT := Vector3(85, 0, 0)
const HINT_T := 20.0

var phase := "intro"
var rubble: StaticBody3D
var rubble_mesh: Node3D
var gate: StaticBody3D
var lever_done := false
var lever_arm: MeshInstance3D
var fires := []                # [{pos, lit}]
var dust_t := 0.0
var line2 := false
var photo := false
var catch_t := 0.0
var catch_ok := false
var tiles := []                # [{body, x, state}]
var front := 0.0
var _hint_t := 0.0
var _steps_t := 0.0


func _palette() -> String:
	return "cave"


func _floor_tex() -> Array:
	return ["dry_riverbed_rock", 0.3]


func _spawn_points() -> Array:
	return [ROOM + Vector3(0.8, 0.1, 1.2), ROOM + Vector3(-0.8, 0.1, 2.0)]


func _build_chapter() -> void:
	cam_ppm = 30.0
	make_ground({"origin": Vector3(-8, 0, -8), "size": Vector2(66, 16), "cell": 1.0, "style": "cave_stone", "seed": 3}, Color("4d4038"))
	var lp := LowPoly.new(5)
	var rock := Color("5b4b3d")
	# ---- غرفة الصندوق
	kit("glyph_wall", lp, [ROOM + Vector3(-6, 0, -6), ROOM + Vector3(6, 0, -6), 3.4, 1])
	_box(ROOM + Vector3(0, 1.7, -6.2), Vector3(12, 3.4, 0.4), Color.WHITE, false)
	seg_wall(ROOM + Vector3(-6, 0, -6), ROOM + Vector3(-6, 0, 6), 3.4, "plain", lp, rock)
	cut_wall(ROOM + Vector3(-6, 0, 6), ROOM + Vector3(6, 0, 6), lp, rock)
	seg_wall(ROOM + Vector3(6, 0, -6), ROOM + Vector3(6, 0, -2), 3.4, "plain", lp, rock)
	seg_wall(ROOM + Vector3(6, 0, 2), ROOM + Vector3(6, 0, 6), 3.4, "plain", lp, rock)
	kit("chest_on_plinth", lp, [ROOM + Vector3(0, 0, -3.2), 0.0, 1.0, 3])
	_box(ROOM + Vector3(0, 0.5, -3.2), Vector3(1.6, 1.0, 1.1), Color.WHITE, false)
	for p in [Vector3(-4.6, 0, -4.6), Vector3(4.4, 0, -4.4), Vector3(-4.8, 0, 4.0)]:
		kit("rock_cluster", lp, [ROOM + p, randf() * TAU, 1.0, int(p.x * 3), "l"])
	kit("broken_column", lp, [ROOM + Vector3(-3.6, 0, -1.0), 0.4, 1.0, 2, 1.4])
	kit("stairs", lp, [ROOM + Vector3(-4.2, 0, 3.2), PI / 2, 0.8, 1, 4])
	# ---- ممر 1 حتى القوس
	kit("glyph_wall", lp, [Vector3(6, 0, -2), Vector3(ARCH_X, 0, -2), 3.0, 2])
	_box(Vector3(10, 1.5, -2.2), Vector3(8, 3, 0.4), Color.WHITE, false)
	cut_wall(Vector3(6, 0, 2), Vector3(ARCH_X, 0, 2), lp, rock)
	# القوس: فتحة واطية (عتبة 1.6: صخر 1.5 يمر، غانم 1.8 لا) + باب مسدود بالركام
	seg_wall(Vector3(ARCH_X, 0, -2), Vector3(ARCH_X, 0, -1.5), 3.0, "plain", lp, rock)
	solid_box(Vector3(ARCH_X, 2.3, -0.9), Vector3(0.4, 1.4, 1.2), rock.darkened(0.1), lp)
	seg_wall(Vector3(ARCH_X, 0, -0.3), Vector3(ARCH_X, 0, 0.3), 3.0, "plain", lp, rock)
	seg_wall(Vector3(ARCH_X, 0, 1.9), Vector3(ARCH_X, 0, 2), 3.0, "plain", lp, rock)
	rubble = _box(Vector3(ARCH_X + 0.5, 1.1, 1.1), Vector3(1.0, 2.2, 1.6), Color.WHITE, false)
	var rlp := LowPoly.new(9)
	kit("rubble_pile", rlp, [Vector3.ZERO, 0.0, 1.3, 4])
	rlp.box(Vector3(0, 0.9, 0), Vector3(0.9, 1.8, 1.5), Color("6b5a4c"), 0.1, 0.06)
	rubble_mesh = Node3D.new()
	rubble_mesh.add_child(rlp.mesh(LowPoly.material()))
	rubble_mesh.position = Vector3(ARCH_X + 0.5, 0, 1.1)
	level.add_child(rubble_mesh)
	# ---- الممر المظلم
	kit("glyph_wall", lp, [Vector3(ARCH_X, 0, -2), Vector3(30.8, 0, -2), 3.0, 3])
	kit("glyph_wall", lp, [Vector3(33.2, 0, -2), Vector3(GATE_X, 0, -2), 3.0, 4])
	_box(Vector3(22.4, 1.5, -2.2), Vector3(16.8, 3, 0.4), Color.WHITE, false)
	_box(Vector3(36.6, 1.5, -2.2), Vector3(6.8, 3, 0.4), Color.WHITE, false)
	cut_wall(Vector3(ARCH_X, 0, 2), Vector3(GATE_X, 0, 2), lp, rock)
	# غرفة الرافعة الصغيرة (شمالاً): قوس واطٍ لا يدخله إلا صخر
	solid_box(Vector3(32, 2.3, -2.0), Vector3(2.4, 1.4, 0.4), rock.darkened(0.1), lp)
	seg_wall(Vector3(30.8, 0, -2), Vector3(30.8, 0, -6.5), 3.0, "plain", lp, rock)
	seg_wall(Vector3(33.2, 0, -2), Vector3(33.2, 0, -6.5), 3.0, "plain", lp, rock)
	seg_wall(Vector3(30.8, 0, -6.5), Vector3(33.2, 0, -6.5), 3.0, "plain", lp, rock)
	var lever := _box(Vector3(32, 0.5, -5.3), Vector3(0.4, 1.0, 0.3), Color(0.3, 0.28, 0.27))
	lever_arm = MeshInstance3D.new()
	var lm := BoxMesh.new()
	lm.size = Vector3(0.12, 0.8, 0.12)
	lever_arm.mesh = lm
	lever_arm.material_override = _mat(Color(0.8, 0.6, 0.2), 0.4)
	lever_arm.position = Vector3(0, 0.7, 0.15)
	lever_arm.rotation_degrees.x = 35
	lever.add_child(lever_arm)
	for fp in [Vector3(20, 0, -1.6), Vector3(31.0, 0, -1.4), Vector3(38, 0, 1.6)]:
		kit("brazier", lp, [fp, 0.0, 1.0, 1, false])
		fires.append({"pos": fp, "lit": false})
	for i in 6:
		kit("rock_cluster", lp, [Vector3(16 + i * 4.1, 0, 1.6 if i % 2 else -1.5), i * 1.3, 0.6, 30 + i, "s"])
	# البوابة
	gate = _box(Vector3(GATE_X, 1.5, 0), Vector3(0.3, 3, 4), Color("4a3a2c"))
	for z in [-1.5, -0.75, 0.0, 0.75, 1.5]:
		var bar := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.12, 3.0, 0.12)
		bar.mesh = bm
		bar.material_override = _mat(Color("2a2520"))
		bar.position = Vector3(-0.2, 0, z)
		gate.add_child(bar)
	# ---- ممر الآباء
	kit("glyph_wall", lp, [Vector3(GATE_X, 0, -2.2), Vector3(CHASE_X0, 0, -2.2), 3.2, 5])
	_box(Vector3(49, 1.6, -2.4), Vector3(18, 3.2, 0.4), Color.WHITE, false)
	cut_wall(Vector3(GATE_X, 0, 2.2), Vector3(CHASE_X0, 0, 2.2), lp, rock)
	for i in 4:
		var x := 41.5 + i * 3.2
		kit("father_statue", lp, [Vector3(x, 0, -1.7), 0.0, 0.85, i])
		_box(Vector3(x, 0.9, -1.75), Vector3(0.7, 1.8, 0.5), Color.WHITE, false)
	# لوح النقش
	lp.box(Vector3(54.0, 1.5, -2.05), Vector3(2.2, 1.2, 0.08), Color("8a7458"), 0.0, 0.02)
	lp.box(Vector3(54.0, 0.7, -2.03), Vector3(2.2, 0.35, 0.06), Color("6b5a4c"), 0.0, 0.03)
	# ---- الانهيار
	kit("glyph_wall", lp, [Vector3(CHASE_X0, 0, -2.2), Vector3(CHASE_X1 + 8, 0, -2.2), 3.2, 6])
	_box(Vector3(73, 1.6, -2.4), Vector3(30, 3.2, 0.4), Color.WHITE, false)
	cut_wall(Vector3(CHASE_X0, 0, 2.2), Vector3(CHASE_X1 + 8, 0, 2.2), lp, rock)
	var pit := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(CHASE_X1 - CHASE_X0, 4.4)
	pit.mesh = pm
	pit.position = Vector3((CHASE_X0 + CHASE_X1) / 2, -5, 0)
	pit.material_override = _mat(Color("0c0810"))
	level.add_child(pit)
	var n := int((CHASE_X1 - CHASE_X0) / 2.0)
	for i in n:
		var x := CHASE_X0 + 1.0 + i * 2.0
		var t := _box(Vector3(x, -0.25, 0), Vector3(1.96, 0.5, 4.2), Color("6e5b4b") * (0.92 + 0.08 * (i % 2)))
		tiles.append({"body": t, "x": x, "state": "ok"})
	_box(Vector3(CHASE_X1 + 4, -0.25, 0), Vector3(8, 0.5, 4.4), Color("5f5044"))
	seg_wall(Vector3(CHASE_X1 + 8, 0, -2.2), Vector3(CHASE_X1 + 8, 0, 2.2), 3.0, "plain", lp, rock)
	kit("cliff_outcrop", lp, [EXIT + Vector3(2.5, 0, -1.2), PI / 2, 0.8, 3, true])
	mesh_of(lp)
	# ضوء الفجر من الشق
	var dawn := OmniLight3D.new()
	dawn.light_color = Color(1.0, 0.78, 0.6)
	dawn.light_energy = 2.2
	dawn.omni_range = 7.0
	dawn.position = EXIT + Vector3(1.5, 2.0, 0)
	level.add_child(dawn)
	# غبار عائم في الهواء (يظهر في الضوء)
	var dust := CPUParticles3D.new()
	dust.amount = 90
	dust.lifetime = 8.0
	dust.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	dust.emission_box_extents = Vector3(45, 1.5, 3)
	dust.position = Vector3(40, 1.6, 0)
	dust.gravity = Vector3(0, -0.02, 0)
	dust.initial_velocity_min = 0.02
	dust.initial_velocity_max = 0.08
	dust.direction = Vector3(1, 0.2, 0)
	dust.spread = 180
	var q := QuadMesh.new()
	q.size = Vector2(0.03, 0.03)
	var dm := StandardMaterial3D.new()
	dm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dm.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	dm.albedo_color = Color(1, 0.9, 0.7, 0.5)
	dm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	q.material = dm
	dust.mesh = q
	level.add_child(dust)


func _start_chapter() -> void:
	torch.visible = true
	music("", 0.5)
	snd("wind", 0.5, -16.0)
	if Engine.has_meta("skip_intro"):
		_c01_done()
		return
	await scene([
		["", "تحت الأرض. قبل الفجر. شعلة واحدة."],
		["صخر", "غانم… الجو ده مش عاجبني."],
		["غانم", "اهدا يا صخر. تلاتين سنة والناس بتدوّر على الحتة دي."],
	], ROOM + Vector3(0, 1.0, -2.4))
	sting("sting_discover")
	shake = 0.15
	await scene([
		["", "الغطاء يتفتح. أربعة تماثيل دهب… لوجه طفل واحد، بأعمار مختلفة."],
		["غانم", "(هامساً) لا… مش معقول. أربعة. دهب خالص."],
		["صخر", "النار… شايف النار؟ بتميل ناحيته!"],
		["غانم", "ريح."],
		["صخر", "ما فيش ريح يا دكتور."],
	], ROOM + Vector3(0, 1.0, -2.4))
	for k in 3:
		snd("step", 1.7, -10.0)
		await wait(0.35)
	await scene([
		["صخر", "سمعت؟"],
		["غانم", "لمّ الحاجة. يلا."],
		["صخر", "ده وش عيّل. نفس العيّل في الأربعة."],
		["غانم", "كل واحد بسنّه. شغل ملوك. يلا بسرعة."],
	], ROOM + Vector3(0, 1.0, -2.4))
	_c01_done()


func _c01_done() -> void:
	game.flags["took_statues"] = true
	phase = "walk"
	music("cave_explore", 3.0)
	objective("الطريق للخروج: امشِ للممر")
	goal_pos = Vector3(ARCH_X - 1.2, 0, 0)
	_hint_t = 0.0
	zone("arch", Vector3(ARCH_X - 1.5, 0, 0), 1.8, _at_arch, ghanim)


func _at_arch() -> void:
	phase = "arch"
	_hint_t = 0.0
	objective("القوس واطي على غانم — بدّل لصخر")
	goal_pos = Vector3(ARCH_X + 1.0, 0, -0.9)
	_say(ghanim, "ما أعدّيش من هنا. الباب التاني مسدود بالركام.", "", true)


func _rubble_pushed() -> void:
	phase = "dark"
	snd("rumble", 1.0, -2.0)
	shake = 0.25
	rubble.get_child(0).disabled = true
	var tw := create_tween()
	tw.tween_property(rubble_mesh, "position", rubble_mesh.position + Vector3(1.2, -0.9, 0.6), 0.7).set_ease(Tween.EASE_IN)
	tw.parallel().tween_property(rubble_mesh, "rotation:z", -0.6, 0.7)
	_say(sakhr, "اتفتح! تعالى يا غانم.", "", true)
	music("cave_tension", 3.0)
	objective("الممر ضلمة: ولّع المواقد بشعلة غانم")
	goal_pos = fires[0].pos
	zone("gate", Vector3(GATE_X - 2.0, 0, 0), 2.0, _at_gate, ghanim)
	await wait(2.0)
	if phase == "dark":
		hud.bark(sakhr, 2.0, "صخر", "خليك جنبي… صخر بيخاف من الضلمة.")


func _level_lit(p: Vector3) -> bool:
	for f in fires:
		if f.lit and _flat(p - f.pos) < 4.5:
			return true
	return _flat(p - EXIT) < 7.0


func _fear_paused() -> bool:
	return not (phase in ["dark", "gate", "fathers"])


func _level_context() -> Dictionary:
	match phase:
		"arch":
			if active == sakhr and sakhr.position.x > ARCH_X + 0.2 and _flat(sakhr.position - rubble.position) < 1.6:
				return {"verb": "ادفع الركام", "id": "rubble"}
		"dark", "gate", "fathers":
			if active == ghanim:
				for f in fires:
					if not f.lit and _flat(ghanim.position - f.pos) < 1.6:
						return {"verb": "ولّع", "id": "fire"}
				if phase == "fathers":
					if not photo and absf(ghanim.position.x - 45.5) < 1.5:
						return {"verb": "صوّر الممر", "id": "photo"}
					if _flat(ghanim.position - Vector3(54.0, 0, -1.4)) < 1.4:
						return {"verb": "امسح الغبار" if not line2 and dust_t <= 0.0 else "اقرأ", "id": "read"}
			elif not lever_done and _flat(sakhr.position - Vector3(32, 0, -5.3)) < 1.3:
				return {"verb": "اسحب الرافعة", "id": "lever"}
		"catch":
			return {"verb": "امسك يده!", "id": "catch"}
		"intro", "scene", "chase", "end":
			return {"id": "none"}
	return {}


func _level_action(id: String) -> void:
	match id:
		"rubble":
			_rubble_pushed()
		"fire":
			for f in fires:
				if not f.lit and _flat(ghanim.position - f.pos) < 1.6:
					f.lit = true
					var l := flame_light(f.pos + Vector3(0, 1.15, 0), 1.4, 5.0)
					flames.append(l)
					brazier_pos.append(f.pos)
					var fm := MeshInstance3D.new()
					var sm := SphereMesh.new()
					sm.radius = 0.16
					sm.height = 0.36
					fm.mesh = sm
					fm.material_override = _mat(Color(1.0, 0.62, 0.2), 2.5)
					fm.position = f.pos + Vector3(0, 1.2, 0)
					level.add_child(fm)
					snd("fire", 1.1, -6.0)
			var n := fires.filter(func(f): return f.lit).size()
			if n == 1 and phase == "dark":
				goal_pos = Vector3(GATE_X - 1.0, 0, 0)
				objective("كمّل الممر — ولّع الباقي")
		"lever":
			lever_done = true
			snd("gate", 0.8, -2.0)
			var tw := create_tween()
			tw.tween_property(lever_arm, "rotation_degrees:x", -35.0, 0.3)
			tw.tween_property(gate, "position:y", 4.6, 1.4).set_ease(Tween.EASE_IN_OUT)
			gate.get_child(0).disabled = true
			shake = 0.2
			_say(sakhr, "البوابة! يلا نطلع من هنا.", "", true)
			phase = "fathers"
			music("cave_explore", 2.0)
			objective("ممر الآباء")
			goal_pos = Vector3(54.0, 0, -1.4)
			zone("watch", Vector3(48, 0, -1.0), 1.6, _watch_line, sakhr)
			zone("fall", Vector3(56.6, 0, 0), 1.2, _fall, ghanim)
		"photo":
			photo = true
			game.flags["photo"] = true
			snd("pluck", 2.0, -6.0)
			var fl := flame_light(ghanim.position + Vector3(0, 1.8, 0), 6.0, 9.0)
			fl.light_color = Color(0.9, 0.95, 1.0)
			create_tween().tween_property(fl, "light_energy", 0.0, 0.3).finished.connect(fl.queue_free)
			_say(ghanim, "للذكرى. الناس مش هتصدق.", "", true)
		"read":
			if line2 or dust_t > 0.0:
				_say(ghanim, "«من فتح فقد ورث»… (يضحك) إحنا فتحنا يا صخر.", "", true)
			else:
				dust_t = 4.0
				objective("امسح بهدوء — لا تتحرك")
		"catch":
			catch_ok = true


func _watch_line() -> void:
	hud.bark(sakhr, 2.0, "صخر", "شوف ده! التمثال ده لابس ساعة!")


func _at_gate() -> void:
	if lever_done:
		return
	phase = "gate"
	objective("البوابة مقفولة — الرافعة في الغرفة الصغيرة (صخر بس يدخل)")
	goal_pos = Vector3(32, 0, -4.8)
	_say(ghanim, "فيه رافعة جوّه الفتحة دي. أنا ما أدخلش.", "", true)


func _fall() -> void:
	phase = "catch"
	clear_bars()
	goal_pos = null
	objective("")
	snd("crack", 0.8, 0.0)
	shake = 0.6
	sting("sting_danger")
	ghanim.process_mode = Node.PROCESS_MODE_DISABLED
	var hole := ghanim.position
	var tw := create_tween()
	tw.tween_property(ghanim, "position:y", -1.2, 0.25).set_ease(Tween.EASE_IN)
	place(sakhr, hole + Vector3(-1.2, 0, 0.3))
	_set_active(sakhr)
	_say(ghanim, "صخر!!", "", true)
	catch_ok = false
	catch_t = 2.0
	while catch_t > 0.0 and not catch_ok:
		await get_tree().physics_frame
		catch_t -= get_physics_process_delta_time()
	if not catch_ok:  # فاتت: صخر يمسكه على أي حال، بس بصعوبة
		_say(sakhr, "…مسكتك! تقيل يا أخي!", "", true)
		await wait(1.2)
	snd("turn", 1.0, -4.0)
	var up := create_tween()
	up.tween_property(ghanim, "position", hole + Vector3(0.9, 0.1, -0.4), 0.6).set_ease(Tween.EASE_OUT)
	await up.finished
	ghanim.process_mode = Node.PROCESS_MODE_INHERIT
	game.flags["debt"] = true
	await scene([
		["غانم", "(ينهج) …مسكتني."],
		["صخر", "طبعاً مسكتك. إنت أخويا."],
		["", "الأرض تحت رجليهم بتتكسر."],
		["غانم", "اجري!"],
	])
	_start_chase()


func _start_chase() -> void:
	phase = "chase"
	_set_active(ghanim)
	for t in tiles:
		t.state = "ok"
		t.body.get_child(0).disabled = false
		t.body.position.y = -0.25
	place(ghanim, Vector3(CHASE_X0 - 1.0, 0, -0.6))
	place(sakhr, Vector3(CHASE_X0 - 2.0, 0, 0.6))
	front = CHASE_X0 - 6.0
	ghanim.chase_boost = true
	sakhr.chase_boost = true
	sakhr.follow_target = ghanim
	music("chase", 0.4)
	objective("اجري للضوء!")
	goal_pos = EXIT
	zones = zones.filter(func(z): return z.id != "exit")
	zone("exit", EXIT + Vector3(-2, 0, 0), 2.2, _exit)


func _update_chase(delta: float) -> void:
	front += delta * 3.4
	for t in tiles:
		if t.state == "ok" and t.x < front:
			t.state = "gone"
			t.body.get_child(0).disabled = true
			var tw := create_tween()
			tw.tween_property(t.body, "position:y", -6.0, 0.7).set_ease(Tween.EASE_IN)
			snd("crack", randf_range(0.8, 1.2), -10.0)
		elif t.state == "ok" and t.x < front + 2.0:
			t.body.position.y = -0.25 + sin(time * 50.0) * 0.03
	shake = maxf(shake, 0.08)
	for b in [ghanim, sakhr]:
		if b.position.y < -2.5:
			phase = "scene"
			_say(ghanim, "تاني! بسرعة المرة دي!", "", true)
			sting("sting_fail")
			await fade_out(0.3)
			_start_chase()
			await fade_in(0.3)
			return


func _exit() -> void:
	if phase == "end":
		return
	phase = "end"
	ghanim.chase_boost = false
	sakhr.chase_boost = false
	goal_pos = null
	objective("")
	music("", 2.0)
	sky("dawn", 2.5, 1.3)
	await fade_out(2.0)
	end_chapter()


func _chapter_physics(delta: float) -> void:
	_hint_t += delta
	match phase:
		"arch":
			if active == sakhr and sakhr.position.x > ARCH_X + 0.2:
				objective("ادفع الركام من الجهة التانية")
				goal_pos = rubble.position
			if _hint_t > HINT_T and not said.has("hint_arch"):
				said["hint_arch"] = true
				hud.bark(sakhr, 2.0, "صخر", "أنا أدخل؟ أنا أصغر منك.")
		"gate":
			if active == sakhr and sakhr.position.z < -2.4:
				_steps_t -= delta
				if _steps_t <= 0.0:  # خطوات طفل في أذنه وحده
					_steps_t = 3.5
					snd("step", 1.8, -9.0)
					if not said.has("steps"):
						said["steps"] = true
						hud.bark(sakhr, 2.0, "صخر", "في حد ماشي ورايا… لا لا لا.")
		"fathers":
			if dust_t > 0.0:
				var still: bool = Vector2(ghanim.velocity.x, ghanim.velocity.z).length() < 0.3 and active == ghanim
				if not still:
					dust_t = 0.0
					clear_bars()
					objective("انتهز وقتك… امسح من غير ما تتحرك")
				else:
					dust_t -= delta
					bar("dust", "الغبار", 1.0 - dust_t / 4.0, Color("c8a070"))
					if dust_t <= 0.0:
						line2 = true
						game.flags["read_line2"] = true
						clear_bars()
						objective("ممر الآباء")
						await scene([
							["", "تحت الغبار سطر تاني: «ومن أخذ غصباً…» والباقي مكسور."],
							["غانم", "كلام. يلا يا صخر."],
						], Vector3(54.0, 1.4, -1.6))
						goal_pos = Vector3(57, 0, 0)
		"chase":
			_update_chase(delta)


func _test_run(t) -> void:
	await t.until(func(): return phase == "walk", 30.0)
	ghanim.position = Vector3(ARCH_X - 1.5, 0.1, 0)
	await t.until(func(): return phase == "arch", 10.0)
	t.check(ghanim.position.x < ARCH_X, "ch0: غانم لا يعدّي القوس")
	_set_active(sakhr)
	place(sakhr, Vector3(ARCH_X + 0.9, 0, 0.3))
	await t.secs(0.2)
	t.check(_level_context().get("id", "") == "rubble", "ch0: ادفع الركام")
	_action()
	t.check(phase == "dark" and rubble.get_child(0).disabled, "ch0: الركام انزاح")
	_set_active(ghanim)
	place(ghanim, fires[0].pos + Vector3(0.9, 0, 0.6))
	await t.secs(0.2)
	t.check(_level_context().get("id", "") == "fire", "ch0: ولّع")
	_action()
	t.check(fires[0].lit, "ch0: الموقد مولّع")
	ghanim.position = Vector3(GATE_X - 2.0, 0.1, 0)
	await t.until(func(): return phase == "gate", 10.0)
	_set_active(sakhr)
	place(sakhr, Vector3(32, 0, -4.6))
	await t.secs(0.2)
	t.check(_level_context().get("id", "") == "lever", "ch0: الرافعة لصخر")
	_action()
	await t.secs(1.6)
	t.check(phase == "fathers" and gate.get_child(0).disabled, "ch0: البوابة اتفتحت")
	_set_active(ghanim)
	place(ghanim, Vector3(54.0, 0, -0.8))
	await t.secs(0.2)
	_action()
	ghanim.velocity = Vector3.ZERO
	await t.secs(4.6)
	t.check(line2, "ch0: الصبر يكشف السطر التاني")
	ghanim.position = Vector3(56.6, 0.1, 0)
	await t.until(func(): return phase == "catch", 10.0)
	_action()
	await t.until(func(): return phase == "chase", 20.0)
	t.check(game.flags.get("debt", false), "ch0: صخر مسك غانم")
	await t.secs(1.0)
	ghanim.position = Vector3(CHASE_X0 + 2, -4, 0)
	await t.secs(0.6)
	t.check(ghanim.position.x < CHASE_X0, "ch0: السقوط يعيد الجري")
	ghanim.position = EXIT + Vector3(-2, 0.1, 0)
	await t.until(func(): return finished, 20.0)
	t.check(finished, "ch0: الخروج للفجر")
