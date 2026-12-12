extends SceneTree
## الفصل الأول من البداية للنهاية بلا رسم: مشي ← المخيّم ← الرعي ← فشل ← فوز ← التمثال.
var fails := 0
var s


func _check(ok: bool, msg: String) -> void:
	print(("PASS " if ok else "FAIL ") + msg)
	if not ok:
		fails += 1


func _frames(n: int) -> void:
	for i in n:
		await process_frame


func _talk(max_lines := 60) -> void:  # يقلّب الحوار حتى ينتهي
	for i in max_lines:
		await _frames(4)
		if s.dialog.active:
			s.dialog.advance()
			s.dialog.advance()


func _init() -> void:
	Engine.set_meta("skip_intro", true)
	Engine.set_meta("no_chapter_jump", true)
	s = load("res://levels/ch1_desert.tscn").instantiate()
	root.add_child(s)
	await _frames(10)
	_check(s.phase == "walk", "يبدأ بالمشي في الصحراء")
	s.ghanim.position = s.CAMP + Vector3(-6, 0.1, 0)
	await _frames(5)
	_check(s.phase == "camp", "الوصول للمخيّم يبدأ مشهد الماء")
	for k in 8:
		await _talk(20)
		if s.phase == "herd":
			break
	_check(s.phase == "herd", "مهمة الغنم بدأت")
	_check(s.game.flags.get("gift_marzouq", false), "غانم أعطى التمثال ثمناً للماء")
	_check(s.flock.sheep.size() == 6, "ست نعاج")
	# السور يصد غانم (0.9 م لا يقفزه)
	s.ghanim.position = s._L(Vector2(-3, 4.2), 0.1)
	s.stick_vec = Vector2(0, 1)
	await _frames(60)
	s.stick_vec = Vector2.ZERO
	_check(s.ghanim.position.z < s.ARENA.z + 5.0, "السور الجنوبي يصد غانم (z=%.2f)" % s.ghanim.position.z)
	# الأخ الواقف جدار والنشط يدفع: القطيع يبتعد عن الماشي
	var c0: Vector2 = s.flock.centroid()
	s.ghanim.position = s._L(c0 + Vector2(-2.5, 0), 0.1)
	for k in 3:  # يمشي قليلاً ويتوقف خلف القطيع، كما يفعل لاعب حقيقي
		s.stick_vec = Vector2(0.6, 0)
		await _frames(25)
		s.stick_vec = Vector2.ZERO
		await _frames(30)
	_check(s.flock.centroid().x > c0.x + 0.8, "الماشي يسوق القطيع شرقاً (%.1f ← %.1f)" % [c0.x, s.flock.centroid().x])
	# فشل الغروب ثم إعادة
	s.herd_left = 0.3
	await _frames(30)
	await _talk(10)
	_check(s.phase == "herd" and s._tries == 2 and s.herd_left > 150.0, "الغروب بلا نجاح يعيد المهمة")
	# فوز: النعاج داخل الحظيرة، غانم عند البوابة، اقفل
	for sh in s.flock.sheep:
		sh.p = Vector2(5.3, randf_range(-1.2, 1.2))
		sh.v = Vector2.ZERO
	await _frames(120)
	_check(s.flock.count_in_pen() >= 5, "النعاج استقرت في الحظيرة (%d)" % s.flock.count_in_pen())
	s.ghanim.position = s._gate_post() + Vector3(-0.6, 0.1, 0)
	if s.active != s.ghanim:
		s._switch()
	await _frames(3)
	_check(s._context().get("id", "") == "gate", "فعل «اقفل الباب» ظاهر")
	s._action()
	await _frames(10)
	_check(s.phase == "won", "إغلاق الباب = فوز")
	for k in 6:
		await _talk(20)
	await _frames(240)
	for k in 3:
		await _talk(20)
	_check(s.game.flags.get("consent_marzouq", false) and s.game.statues == 1, "مرزوق أعطى التمثال برضاه")
	_check(s.finished, "الفصل انتهى")
	print("CH1_DONE fails=%d" % fails)
	quit(1 if fails > 0 else 0)
