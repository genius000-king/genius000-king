extends SceneTree
## يلعب النموذج الرمادي آلياً: يتحقق من الزر والرافعة والمرايا والانهيار، ويصوّر.
const OUT := "/tmp/claude-0/s/477002524337/scratchpad/proto_%d.png"
var fails := 0

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func _check(ok: bool, what: String) -> void:
	print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		fails += 1

func _snap(i: int) -> void:
	await process_frame
	root.get_viewport().get_texture().get_image().save_png(OUT % i)

func _initialize() -> void:
	Engine.set_meta("skip_intro", true)
	var s = load("res://proto/proto_cave.tscn").instantiate()
	root.add_child(s)
	await _frames(30)
	await _snap(0)
	_check(not s.door_a_open, "الباب A مقفل في البداية")
	# صخر على الزر
	s._switch()
	s.sakhr.position = Vector3(6, 0.1, -3)
	await _frames(20)
	_check(s.door_a_open, "الزر يفتح الباب A ما دام صخر عليه")
	await _snap(1)
	s._switch()
	s.ghanim.position = Vector3(14.5, 0.1, -3.4)
	await _frames(40)
	s._interact()
	_check(s.lever_locked, "الرافعة تثبّت الباب")
	s.sakhr.position = Vector3(3, 0.1, 0)
	await _frames(20)
	_check(s.door_a_open, "الباب يبقى مفتوحاً بعد نزول صخر")
	# المرايا: الكبيرة لغانم، والصغيرة لصخر عبر الفتحة
	s.ghanim.position = Vector3(17, 0.1, 1.8)
	await _frames(30)
	s.sakhr.position = Vector3(15, 0.1, -3.5)
	s._switch()
	s._interact()
	_check(s.mirrors[0].state == 1, "صخر لا يستطيع تدوير المرآة الثقيلة")
	s._switch()
	s._interact()
	_check(s.mirrors[0].state == 2, "غانم يدوّر المرآة الكبيرة")
	await _frames(10)
	await _snap(2)
	# هل يدخل غانم الكوة؟ (يجب ألا يدخل)
	s.ghanim.position = Vector3(17, 0.1, 0.0)
	s.stick_vec = Vector2(0, -1)
	await _frames(90)
	_check(s.ghanim.position.z > -1.3 and s.ghanim.position.z < -0.3, "غانم يصطدم بالعتبة ولا يمر (z=%.2f)" % s.ghanim.position.z)
	s.stick_vec = Vector2.ZERO
	s.ghanim.position = Vector3(19.5, 0.1, 1.8)
	s._switch()  # صخر
	s.sakhr.position = Vector3(17, 0.1, 0.0)
	s.stick_vec = Vector2(0, -1)
	await _frames(45)
	s.stick_vec = Vector2.ZERO
	await _frames(5)
	_check(s.sakhr.position.z < -2.0, "صخر يمر من الفتحة (z=%.2f)" % s.sakhr.position.z)
	s._interact()
	s.stick_vec = Vector2(-1, 0)
	await _frames(25)
	s.stick_vec = Vector2.ZERO
	await _frames(10)
	_check(s.solved, "الشعاع يصل عين الصقر ويفتح الباب B")
	await _snap(3)
	# المطاردة
	s._switch()
	s._call()
	s.sakhr.position = Vector3(23, 0.1, 0.5)
	s.ghanim.position = Vector3(26, 0.1, 0)
	s.stick_vec = Vector2(0.5, 0)  # نصف ميلان = مشي
	await _frames(150)
	_check(s.chase_on and s.fallen > 2, "الانهيار يبدأ وتسقط البلاطات (%d)" % s.fallen)
	await _frames(200)
	_check(s.deaths >= 1, "المشي بدون جري يُسقطك (محاولات: %d)" % s.deaths)
	await _snap(4)
	s.ghanim.position = Vector3(25.5, 0.2, 0)
	s.stick_vec = Vector2(1, 0)
	s.touch_run = true
	for i in 400:
		await physics_frame
		if s.finished:
			break
	_check(s.finished, "الجري ينجّيك ويوصلك للنهاية (محاولات: %d)" % s.deaths)
	await _snap(5)
	print("PROTO_DONE fails=", fails)
	quit(1 if fails else 0)
