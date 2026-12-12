extends SceneTree
## مسك اليد + خوف صخر من الظلمة.
var fails := 0

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func _check(ok: bool, what: String) -> void:
	print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		fails += 1

func _initialize() -> void:
	Engine.set_meta("skip_intro", true)
	var s = load("res://proto/proto_cave.tscn").instantiate()
	root.add_child(s)
	await _frames(20)
	s.ghanim.position = Vector3(3, 0.1, 0)
	s.sakhr.position = Vector3(3, 0.1, 1.2)
	await _frames(5)
	_check(s._context().get("id", "") == "hold", "الفعل قرب الأخ = «امسك يده» (%s)" % s._context())
	s._action()
	_check(s.holding and s.sakhr.hold_target == s.ghanim, "مسك اليد يربط الأخوين")
	s.stick_vec = Vector2(1, 0.3)
	await _frames(80)
	var d: float = Vector2(s.sakhr.position.x - s.ghanim.position.x, s.sakhr.position.z - s.ghanim.position.z).length()
	_check(d < 1.1, "صخر ملتصق بجانب غانم وهو يمشي (%.2f م)" % d)
	_check(s.ghanim.arm_mod != null and s.ghanim.arm_mod.influence > 0.5, "ذراع غانم ممدودة نحو يد صخر")
	s.stick_vec = Vector2.ZERO
	_check(s._context().get("id", "") == "release", "الفعل الآن = «اترك يده»")
	s._switch()
	await _frames(30)
	_check(s.holding and s.ghanim.hold_target == s.sakhr, "التبديل لا يفلت اليد: غانم الآن هو الملتصق")
	s._action()
	_check(not s.holding, "اترك يده")
	# الخوف: صخر وحده في زاوية مظلمة
	s.ghanim.position = Vector3(10, 0.1, 3.5)
	s.sakhr.position = Vector3(1.0, 0.1, 4.2)
	await _frames(10)
	_check(not s._lit(s.sakhr.position), "الزاوية مظلمة فعلاً")
	await _frames(200)
	_check(s.fear > 2.5 and s.sakhr.speed_mult < 0.9, "الخوف يزداد ويبطئ صخر (خوف %.1f، سرعة ×%.2f)" % [s.fear, s.sakhr.speed_mult])
	s.ghanim.position = Vector3(2, 0.1, 3.5)
	await _frames(120)
	_check(s.fear < 1.0, "يهدأ إذا اقترب ضوء شعلة غانم (%.1f)" % s.fear)
	print("HOLD_DONE fails=", fails)
	quit(1 if fails else 0)
