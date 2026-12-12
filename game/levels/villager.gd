class_name Villager
extends Node3D
## أهل القرية وحيواناتها. ليسوا ديكوراً:
##  - يمشون بين أماكن قريبة من بيوتهم ويتوقفون ويتلفتون
##  - إذا اقترب منهم أحد الأخوين يقفون ويلتفتون له، ويحيّونه مرة (بكلام يناسب من هو)
##  - إذا طار شيء قريباً يرفعون رؤوسهم ويتبعونه بأعينهم
##  - الدجاج يهرب من الراكض، والجاموسة لا تتحرك لأحد
## kind: "man" | "woman" | "kid" | "merchant" | "chicken" | "buffalo" | "donkey"

var kind := "man"
var npc_name := ""
var greet := {}           # {"ghanim": "…", "sakhr": "…"}
var talk_lines: Array = []  # حوار عند «كلّمه»
var home := Vector3.ZERO
var roam := 3.0
var speed := 1.1
var level: Node = null    # المرحلة: height_at() و brothers
var busy := false         # في مهمة: لا يتجول

var _target := Vector3.ZERO
var _wait := 0.0
var _greeted := {}
var _walk_t := 0.0
var _body: Node3D
var _head_pivot: Node3D
var _look_yaw := 0.0


func build(kind_: String, cols: Dictionary = {}) -> void:
	kind = kind_
	_body = Node3D.new()
	add_child(_body)
	var lp := LowPoly.new(hash(npc_name + kind))
	var skin: Color = cols.get("skin", Color("b97a50"))
	match kind:
		"chicken":
			speed = 1.6
			roam = 2.5
			lp.blob(Vector3(0, 0.2, 0), Vector3(0.14, 0.13, 0.18), Color("f2ede0"), 6, 4, 0.15)
			lp.blob(Vector3(0, 0.36, -0.12), Vector3(0.07, 0.08, 0.07), Color("f2ede0"), 6, 3, 0.1)
			lp.box(Vector3(0, 0.45, -0.12), Vector3(0.03, 0.05, 0.06), Color("d23a2a"))
			lp.box(Vector3(0, 0.35, -0.2), Vector3(0.03, 0.03, 0.05), Color("e8a030"))
			lp.box(Vector3(0, 0.27, 0.17), Vector3(0.08, 0.1, 0.05), Color("d8d0c0"))
		"buffalo":
			speed = 0.4
			roam = 2.0
			var c := Color("3d3a3c")
			lp.box(Vector3(0, 0.75, 0), Vector3(0.7, 0.6, 1.4), c, 0.0, 0.04)
			lp.box(Vector3(0, 0.75, -0.85), Vector3(0.4, 0.4, 0.45), c)
			for sx in [-1, 1]:
				lp.plank(Vector3(0.15 * sx, 0.95, -0.9), Vector3(0.38 * sx, 1.0, -0.72), 0.07, 0.07, Color("cdbf9f"))
				for sz in [-0.5, 0.5]:
					lp.box(Vector3(0.24 * sx, 0.25, sz), Vector3(0.15, 0.5, 0.15), Color("2e2b2d"))
		"donkey":
			speed = 0.5
			roam = 1.0
			var c := Color("8e8478")
			lp.box(Vector3(0, 0.7, 0), Vector3(0.42, 0.42, 1.0), c)
			lp.box(Vector3(0, 1.0, -0.55), Vector3(0.22, 0.45, 0.25), c)
			lp.box(Vector3(0, 1.12, -0.72), Vector3(0.2, 0.22, 0.32), Color("a39a8e"))
			for sx in [-1, 1]:
				lp.box(Vector3(0.07 * sx, 1.35, -0.55), Vector3(0.05, 0.25, 0.08), c)
				for sz in [-0.35, 0.35]:
					lp.box(Vector3(0.14 * sx, 0.25, sz), Vector3(0.1, 0.5, 0.1), Color("6e665c"))
		_:
			# إنسان «لعبة خشبية»: جلابية، رأس، عمامة أو طرحة، عينان واضحتان
			var sc := 0.72 if kind == "kid" else 1.0
			var robe: Color = cols.get("robe", Color("6f8fa8"))
			lp.cyl(Vector3(0, 0.0, 0), 1.05 * sc, 0.27 * sc, 0.19 * sc, robe, 8)
			lp.cyl(Vector3(0, 1.05 * sc, 0), 0.12 * sc, 0.19 * sc, 0.14 * sc, robe.darkened(0.12), 8)
			for sx in [-1, 1]:
				lp.plank(Vector3(0.2 * sx * sc, 1.08 * sc, 0), Vector3(0.27 * sx * sc, 0.62 * sc, -0.03), 0.1 * sc, 0.1 * sc, robe.darkened(0.06))
				lp.blob(Vector3(0.28 * sx * sc, 0.58 * sc, -0.03), Vector3(0.05, 0.05, 0.05) * sc, skin, 5, 3, 0.0)
			if kind == "merchant":
				lp.cyl(Vector3(0, 0.5 * sc, 0), 0.12, 0.275, 0.25, Color("7a2e2a"), 8)  # حزام عريض
			_body.add_child(lp.mesh(LowPoly.material()))
			_head_pivot = Node3D.new()
			_head_pivot.position = Vector3(0, 1.17 * sc, 0)
			_body.add_child(_head_pivot)
			var hp := LowPoly.new(hash(npc_name) + 3)
			hp.blob(Vector3(0, 0.17 * sc, 0), Vector3(0.17, 0.18, 0.16) * sc, skin, 8, 5, 0.0, 0.03)
			var wrap: Color = cols.get("wrap", Color("f1ece0"))
			if kind == "woman":
				hp.blob(Vector3(0, 0.22 * sc, 0.03), Vector3(0.2, 0.2, 0.19) * sc, wrap, 8, 5, 0.0)
				hp.box(Vector3(0, 0.05 * sc, 0.1), Vector3(0.36, 0.3, 0.12) * sc, wrap)
			elif kind == "kid":
				hp.blob(Vector3(0, 0.27 * sc, 0.03), Vector3(0.17, 0.11, 0.16) * sc, Color("2e1c12"), 8, 4, 0.1)
			else:
				hp.cyl(Vector3(0, 0.25 * sc, 0.02), 0.12 * sc, 0.19 * sc, 0.17 * sc, wrap, 8)  # عمامة
				if kind == "merchant":
					hp.box(Vector3(0, 0.08 * sc, -0.13 * sc), Vector3(0.2, 0.1, 0.06) * sc, Color("1e1410"))  # لحية
			# عينان: بكسلان داكنان واضحان على الأقل
			for sx in [-1, 1]:
				hp.box(Vector3(0.06 * sx * sc, 0.19 * sc, -0.15 * sc), Vector3(0.05, 0.06, 0.02) * sc, Color("1a100a"), 0.0, 0.0)
			_head_pivot.add_child(hp.mesh(LowPoly.material()))
			return
	_body.add_child(lp.mesh(LowPoly.material()))


func _ready() -> void:
	home = position
	_target = position
	_wait = randf_range(0.5, 3.0)


func _physics_process(delta: float) -> void:
	if level == null:
		return
	var bros: Array = [level.ghanim, level.sakhr]
	var near: Node3D = null
	var nd := 99.0
	for b in bros:
		var d := Vector2(b.global_position.x - position.x, b.global_position.z - position.z).length()
		if d < nd:
			nd = d
			near = b
	var look = null
	var moving := false
	var flee := false
	if kind == "chicken" and nd < 2.6 and Vector2(near.velocity.x, near.velocity.z).length() > 2.5:
		# الدجاج يفر من الراكض (بعكس اتجاهه)
		var away := position - near.global_position
		away.y = 0
		_target = position + away.normalized() * 2.5
		_wait = 0.0
		flee = true
	elif kind in ["man", "woman", "kid", "merchant"] and nd < 2.6:
		look = near.global_position  # يقف ويلتفت لمن اقترب
		var who: String = near.who
		if greet.has(who) and not _greeted.has(who) and level.has_method("npc_say"):
			_greeted[who] = true
			level.npc_say(self, greet[who])
	else:
		var fl: Array = level._flying()
		if fl.size() > 0 and kind != "buffalo":
			var it: Node3D = fl[0]
			if Vector2(it.global_position.x - position.x, it.global_position.z - position.z).length() < 9.0:
				look = it.global_position  # شيء يطير: الكل يتابعه
	if look == null and not busy:
		if _wait > 0.0:
			_wait -= delta
		else:
			var to := _target - position
			to.y = 0
			if to.length() < 0.15:
				_wait = randf_range(1.5, 4.5)
				var a := randf() * TAU
				var cand := home + Vector3(cos(a), 0, sin(a)) * randf_range(0.5, roam)
				if level.walkable(cand):
					_target = cand
			else:
				var spd := speed * (2.4 if flee else 1.0)
				var step := to.normalized() * minf(spd * delta, to.length())
				var nxt := position + step
				if level.walkable(nxt):
					position = nxt
					rotation.y = lerp_angle(rotation.y, atan2(-to.x, -to.z), 1.0 - exp(-8.0 * delta))
					moving = true
				else:
					_target = position
	elif look != null:
		var to: Vector3 = look - position
		rotation.y = lerp_angle(rotation.y, atan2(-to.x, -to.z), 1.0 - exp(-6.0 * delta))
	position.y = level.height_at(position.x, position.z)
	# مشية «لعبة»: تمايل وارتفاع خفيف
	if moving:
		_walk_t += delta * (9.0 if kind != "chicken" else 16.0)
		_body.rotation.z = sin(_walk_t) * 0.07
		_body.position.y = absf(sin(_walk_t)) * (0.05 if kind != "chicken" else 0.04)
	else:
		_body.rotation.z = lerpf(_body.rotation.z, 0.0, 0.2)
		_body.position.y = lerpf(_body.position.y, 0.0, 0.2)
		if kind == "chicken" and randf() < 0.01:
			_body.rotation.x = 0.5  # نقرة على الأرض
		else:
			_body.rotation.x = lerpf(_body.rotation.x, 0.0, 0.15)
	if _head_pivot and look != null:
		var lp: Vector3 = _head_pivot.global_transform.affine_inverse() * look
		_head_pivot.rotation.x = clampf(atan2(lp.y - 0.2, maxf(0.3, Vector2(lp.x, lp.z).length())), -0.4, 0.6)
	elif _head_pivot:
		_head_pivot.rotation.x = lerpf(_head_pivot.rotation.x, 0.0, 0.1)
