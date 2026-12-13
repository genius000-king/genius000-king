class_name ChapterBase
extends LevelBase
## أساس مشترك لفصول القصة 2–8: مكتبة القطع، الأشخاص، الأسوار، الشمس والجو، المشاهد، مناطق الأحداث،
## علامة الهدف وسهم الحافة، أشرطة العدّادات، وضع «الأخ الواحد» (صخر مخطوف) وإلباس الأخ الثاني شخصاً آخر.
## الفصل يكتب: _build_chapter() و _start_chapter() و _chapter_physics(delta) فقط.

var K = null
var ground = null
var sun: DirectionalLight3D
var solo := false
var zones := []            # [{id, pos, r, cb, who}]
var goal_pos = null        # Vector3: علامة الهدف + سهم الحافة
var _goal_mark: MeshInstance3D
var _arrow: Control
var _guide_t := 0.0
var _guide_aim = null
var _obj_label: Label
var _obj_scrap: Control
var _bars := {}
var _bar_box: VBoxContainer
var _fade: ColorRect
var npcs := {}             # اسم ← Node3D (لفقاعات الكلام)
var cam_ppm := 24.0
var cam_off := Vector3(0, 8.2, 7.4)
var _no_switch := false

const SKY := {
	"dawn": [Vector3(-14, 95, 0), Color("f2b8a2"), 0.85, Color("5d5878"), 0.75, Color("8a8aa8")],
	"noon": [Vector3(-52, 40, 0), Color("fff1d6"), 0.8, Color("8a86a0"), 0.55, Color("d8cdb8")],
	"sunset": [Vector3(-11, -80, 0), Color("ff9550"), 1.05, Color("6e4a68"), 0.6, Color("b07060")],
	"night": [Vector3(-40, -150, 0), Color("7d8cff"), 0.22, Color("262a55"), 0.55, Color("10122a")],
	"cave": [Vector3(-70, 20, 0), Color("6a5a8a"), 0.12, Color("4a3f66"), 0.9, Color("0b0a12")],
	"indoor": [Vector3(-60, 30, 0), Color("ffd9a0"), 0.25, Color("5a4040"), 0.55, Color("1e1530")],
	"rain": [Vector3(-50, 60, 0), Color("b8c4d8"), 0.45, Color("5a6078"), 0.7, Color("5a6078")],
}


# ---------- ما يكتبه الفصل ----------

func _build_chapter() -> void:
	pass


func _start_chapter() -> void:
	pass


func _chapter_physics(_delta: float) -> void:
	pass


# ---------- الربط بالأساس ----------

func _build_level() -> void:
	ambience.call_deferred(AMB_DAY.get(_chapter_id(), ""), 1.5)
	dialog_zoom = 0.86
	box_plain = true
	torch_base = 1.3
	flame_base = 0.9
	if ResourceLoader.exists("res://levels/kit/kit.gd"):
		K = load("res://levels/kit/kit.gd")
	sun = DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 40.0
	world.add_child(sun)
	fill.light_energy = 0.12
	env.fog_density = 0.006
	var p := _palette()
	if SKY.has(p):
		_time_of_day(p, 0.0)
	_build_chapter()
	_goal_mark = MeshInstance3D.new()
	var pm := PrismMesh.new()
	pm.size = Vector3(0.3, 0.4, 0.08)
	_goal_mark.mesh = pm
	_goal_mark.rotation.z = PI
	_goal_mark.material_override = _mat(Color("f3c141"), 1.8)
	_goal_mark.visible = false
	_goal_mark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	level.add_child(_goal_mark)


func _level_start() -> void:
	_arrow = _make_arrow()
	add_child(_arrow)
	_obj_scrap = Px.nine("papyrus", 10)
	Hud.pin(_obj_scrap, Vector2(0.5, 0), Vector2(-150, 6), Vector2(300, 30))
	_obj_scrap.visible = false
	_obj_scrap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(_obj_scrap)
	_obj_label = Px.label("", 14, Px.INK_C, "kufi")
	_obj_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_obj_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_obj_label.size = Vector2(300, 30)
	_obj_scrap.add_child(_obj_label)
	_bar_box = VBoxContainer.new()
	_bar_box.position = Vector2(10, 40)
	_bar_box.add_theme_constant_override("separation", 4)
	_bar_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(_bar_box)
	_fade = ColorRect.new()
	_fade.color = Color(0.02, 0.015, 0.03, 0.0)
	_fade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_fade)
	torch.visible = _palette() in ["cave", "night"]
	_start_chapter.call_deferred()


func _level_physics(delta: float) -> void:
	for z in zones.duplicate():
		var who: Brother = active if z.who == null else z.who
		if who.visible and _flat(who.position - z.pos) < z.r:
			zones.erase(z)
			z.cb.call()
	_chapter_physics(delta)
	if goal_pos != null:
		_goal_mark.visible = true
		_goal_mark.position = goal_pos + Vector3(0, 1.6 + 0.12 * sin(time * 4.0), 0)
		_goal_mark.rotation.y += delta * 2.0
	else:
		_goal_mark.visible = false


func _palette() -> String:
	return "noon"


func _floor_tex() -> Array:
	var st: String = ground.style if ground != null and "style" in ground else ""
	match st:
		"dunes":
			return ["sand_01", 0.3]
		"camp_earth":
			return ["dirt_floor", 0.3]
		"street":
			return ["cobblestone_floor_08", 0.55]
		"cave_stone":
			return ["dry_riverbed_rock", 0.3]
		"nile_bank":
			return ["brown_mud_dry", 0.25]
	return ["large_sandstone_blocks_01", 0.25]


func _ppm() -> float:
	return cam_ppm


func _cam_offset() -> Vector3:
	return cam_off


func _fear_paused() -> bool:
	return not (_palette() in ["cave", "night"]) and pal_name != "night" and pal_name != "cave"


func _switch() -> void:
	if solo or _no_switch:
		return
	var before := active
	super._switch()
	if active != before:
		game.stats.switches = int(game.stats.get("switches", 0)) + 1


# ---------- أدوات ----------

func kit(name: String, lp: LowPoly, args: Array) -> bool:
	if K != null and K.has_method(name):
		K.callv(name, [lp] + args)
		return true
	return false


func gy(x: float, z: float) -> float:
	return ground.height(x, z) if ground != null else 0.0


func make_ground(cfg: Dictionary, fallback_color := Color("d0b384")) -> void:
	if ResourceLoader.exists("res://levels/kit/ground.gd"):
		var G = load("res://levels/kit/ground.gd")
		ground = G.new(cfg)
		ground.build(level)
		return
	var o: Vector3 = cfg.origin
	var sz: Vector2 = cfg.size
	_box(o + Vector3(sz.x / 2, -0.25, sz.y / 2), Vector3(sz.x, 0.5, sz.y), fallback_color)


func person(look: Dictionary, seed_ := 1, solid := true) -> Node3D:
	var n := Node3D.new()
	var lp := LowPoly.new(seed_)
	if not kit("person", lp, [Vector3.ZERO, 0.0, 1.0, look]):
		var h: float = look.get("height", 1.7)
		lp.cyl(Vector3.ZERO, h * 0.8, 0.34, 0.2, look.get("robe", Color("4a3a55")), 7)
		lp.blob(Vector3(0, h * 0.86, 0), Vector3(0.14, 0.16, 0.14), Color("b0805c"), 6, 4, 0.05, 0.02)
	n.add_child(lp.mesh(LowPoly.material()))
	if solid:
		var col := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var cap := CapsuleShape3D.new()
		cap.radius = 0.32
		cap.height = 1.7
		cs.shape = cap
		cs.position.y = 0.85
		col.add_child(cs)
		n.add_child(col)
	level.add_child(n)
	return n


func npc(name: String, look: Dictionary, pos: Vector3, yaw := 0.0, seed_ := 1) -> Node3D:
	var n := person(look, seed_)
	n.position = pos
	n.rotation.y = yaw
	npcs[name] = n
	return n


func say_npc(name: String, text: String, head := 2.0) -> void:
	if npcs.has(name):
		hud.bark(npcs[name], head, name, text)


## جدار على قطعة مستقيمة: جسم صلب + شكل من المكتبة (stone/rib/temple/glyph/quay/plain)
func seg_wall(a: Vector3, b: Vector3, h: float, kind: String, lp: LowPoly, color := Color("a38c74")) -> StaticBody3D:
	var d := b - a
	var len := Vector2(d.x, d.z).length()
	var yaw := atan2(-d.z, d.x)
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(len + 0.3, h, 0.36)
	cs.shape = bs
	body.add_child(cs)
	body.position = (a + b) * 0.5 + Vector3(0, h * 0.5, 0)
	body.rotation.y = yaw
	level.add_child(body)
	var seed_ := int(absf(a.x * 7 + a.z * 3))
	var done := false
	match kind:
		"stone":
			done = kit("dry_stone_wall", lp, [a, b, h, seed_])
		"rib":
			done = kit("palm_rib_fence", lp, [a, b, h, seed_])
		"temple":
			done = kit("temple_wall", lp, [a, b, h, seed_])
		"glyph":
			done = kit("glyph_wall", lp, [a, b, h, seed_])
		"quay":
			done = kit("quay_edge", lp, [a, b, h, seed_])
	if not done:
		lp.box((a + b) * 0.5 + Vector3(0, h * 0.5, 0), Vector3(len + 0.3, h, 0.36), color, yaw, 0.02)
	return body


## جدار قطع للكاميرا: يُرى منخفضاً (0.6 م) ويصد كجدار كامل (للأخوين ولنظر الحراس)
func cut_wall(a: Vector3, b: Vector3, lp: LowPoly, color := Color("5b4b3d"), h := 3.0) -> void:
	seg_wall(a, b, 0.6, "plain", lp, color)
	var mid := (a + b) * 0.5
	var ln := Vector2(b.x - a.x, b.z - a.z).length()
	var blk := _box(mid + Vector3(0, h * 0.5, 0), Vector3(ln + 0.3, h, 0.3), Color.WHITE, false)
	blk.rotation.y = -atan2(b.z - a.z, b.x - a.x)


## صندوق جدار/أرضية بلون (بدون صورة ممطوطة) يُضاف لمجسم lp، وجسمه الصلب منفصل
func solid_box(pos: Vector3, size: Vector3, color: Color, lp: LowPoly, yaw := 0.0) -> StaticBody3D:
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	body.add_child(cs)
	body.position = pos
	body.rotation.y = yaw
	level.add_child(body)
	lp.box(pos, size, color, yaw, 0.02)
	return body


func snd(n: String, pitch := 1.0, db := -6.0) -> void:
	var p := AudioStreamPlayer.new()
	p.stream = Px.sfx(n)
	p.pitch_scale = pitch
	p.volume_db = db
	add_child(p)
	p.play()
	p.finished.connect(p.queue_free)


func _time_of_day(t: String, sec: float) -> void:
	var d: Array = SKY[t]
	if sec <= 0.0:
		sun.rotation_degrees = d[0]
		sun.light_color = d[1]
		sun.light_energy = d[2]
		env.ambient_light_color = d[3]
		env.ambient_light_energy = d[4]
		env.fog_light_color = d[5]
		env.background_color = d[5]
		return
	var tw := create_tween().set_parallel().set_trans(Tween.TRANS_SINE)
	tw.tween_property(sun, "rotation_degrees", d[0], sec)
	tw.tween_property(sun, "light_color", d[1], sec)
	tw.tween_property(sun, "light_energy", d[2], sec)
	tw.tween_property(env, "ambient_light_color", d[3], sec)
	tw.tween_property(env, "ambient_light_energy", d[4], sec)
	tw.tween_property(env, "fog_light_color", d[5], sec)
	tw.tween_property(env, "background_color", d[5], sec)


## الجو: لوحة + شمس معاً. «indoor» و«rain» لوحتهما sunset/dawn
func sky(t: String, sec := 3.0, lift := 1.0) -> void:
	var pal: String = {"indoor": "sunset", "rain": "dawn"}.get(t, t)
	set_palette(pal, sec, lift)
	_time_of_day(t, sec)
	_amb_for_sky(t)


func _amb_name() -> String:
	return ""  # الفصول تستعمل خلفيات المكان (ambience) بدل الخلفية العامة



func fade_out(sec := 0.5) -> void:
	var tw := create_tween()
	tw.tween_property(_fade, "color:a", 1.0, sec)
	await tw.finished


func fade_in(sec := 0.6) -> void:
	var tw := create_tween()
	tw.tween_property(_fade, "color:a", 0.0, sec)
	await tw.finished


## مشهد حوار مركّز على نقطة (أو على الأخوين)
func scene(lines: Array, focus = null) -> void:
	dialog_focus = focus
	active.input_dir = Vector2.ZERO
	await dialog.play(lines)
	dialog_focus = null


func wait(sec: float) -> void:
	await get_tree().create_timer(sec).timeout


func zone(id: String, pos: Vector3, r: float, cb: Callable, who: Brother = null) -> void:
	zones.append({"id": id, "pos": pos, "r": r, "cb": cb, "who": who})


func objective(text: String) -> void:
	_obj_scrap.visible = text != ""
	_obj_label.text = text
	if text != "":  # القصاصة على مقاس الهدف
		var w := clampf(Px.font("kufi").get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x + 40, 140, 520)
		Hud.pin(_obj_scrap, Vector2(0.5, 0), Vector2(-w / 2, 6), Vector2(w, 30))
		_obj_label.size = Vector2(w, 30)


func place(b: Brother, pos: Vector3, yaw := 0.0) -> void:
	b.position = pos + Vector3(0, 0.1, 0)
	b.velocity = Vector3.ZERO
	b.goto_pos = null
	b.follow_target = null
	b.pivot.rotation.y = yaw


## شريط عدّاد صغير أعلى اليسار (الماء، الباب، الهدوء…)
func bar(id: String, label: String, v: float, color := Color("e1a62c")) -> void:
	if not _bars.has(id):
		var row := HBoxContainer.new()
		row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var l := Px.label(label, 11, Px.CREAM, "kufi", 3)
		l.custom_minimum_size = Vector2(54, 14)
		row.add_child(l)
		var bg := ColorRect.new()
		bg.color = Color(0.1, 0.08, 0.12, 0.8)
		bg.custom_minimum_size = Vector2(90, 9)
		bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var fg := ColorRect.new()
		fg.color = color
		fg.size = Vector2(90, 9)
		fg.mouse_filter = Control.MOUSE_FILTER_IGNORE
		bg.add_child(fg)
		row.add_child(bg)
		_bar_box.add_child(row)
		_bars[id] = [row, fg]
	var fg2: ColorRect = _bars[id][1]
	fg2.size = Vector2(90.0 * clampf(v, 0.0, 1.0), 9)


func clear_bars() -> void:
	for k in _bars:
		_bars[k][0].queue_free()
	_bars.clear()


## صخر غائب (مخطوف): يختفي ولا تبديل
func set_solo(on: bool, keep: Brother = null) -> void:
	solo = on
	var gone: Brother = sakhr if keep == null or keep == ghanim else ghanim
	if on:
		if active == gone:
			_set_active(_other())
		gone.visible = false
		gone.process_mode = Node.PROCESS_MODE_DISABLED
		gone.position = Vector3(0, -50, 0)
		gone.follow_target = null
	else:
		gone.visible = true
		gone.process_mode = Node.PROCESS_MODE_INHERIT
	for k in hud.faces:
		hud.faces[k].modulate.a = 0.0 if on and k == gone.who else 1.0


## يُلبس الأخ الثاني شكل شخص آخر (رضوى في أسوان)
func reskin(b: Brother, look: Dictionary, seed_ := 3) -> void:
	if b.model:
		b.model.visible = false
	for ph in b.placeholder:
		ph.visible = false
	var lp := LowPoly.new(seed_)
	if not kit("person", lp, [Vector3.ZERO, 0.0, 1.0, look]):
		lp.cyl(Vector3.ZERO, 1.1, 0.25, 0.15, look.get("robe", Color("3d6a8a")), 7)
		lp.blob(Vector3(0, 1.2, 0), Vector3(0.12, 0.13, 0.12), Color("8a5a3a"), 6, 4, 0.05, 0.02)
	var m := lp.mesh(LowPoly.material())
	m.rotation.y = PI / 2
	b.pivot.add_child(m)


func _make_arrow() -> Control:
	var c := Control.new()
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.draw.connect(func():
		if goal_pos == null or dialog.active:
			return
		var to: Vector3 = goal_pos - active.position
		if Vector2(to.x, to.z).length() < 7.0:
			return
		# السهم يتبع طريق المشي (يلف حول الجدار) لا الخط المستقيم
		if nav != null:
			_guide_t -= 0.05
			if _guide_t <= 0.0:
				_guide_t = 0.4
				_guide_aim = null
				var pth := nav.path(active.global_position, goal_pos)
				for p in pth:
					if Vector2(p.x - active.global_position.x, p.z - active.global_position.z).length() > 3.0:
						_guide_aim = p
						break
			if _guide_aim != null:
				to = _guide_aim - active.position
		var dir := Vector2(to.x, to.z * 0.65).rotated(-cam_yaw).normalized()
		var ctr := c.size * 0.5
		var p := ctr + Vector2(dir.x * c.size.x * 0.44, dir.y * c.size.y * 0.38)
		var pulse := 0.65 + 0.35 * sin(time * 3.0)
		var n := dir.orthogonal()
		c.draw_colored_polygon(PackedVector2Array([p + dir * 10, p - dir * 4 + n * 7, p - dir * 4 - n * 7]), Color(0.97, 0.82, 0.35, 0.9 * pulse)))
	var t := Timer.new()
	t.wait_time = 0.05
	t.autostart = true
	t.timeout.connect(c.queue_redraw)
	c.add_child(t)
	return c


## ضوء نار صغير (فانوس/موقد) يرتجف مع الأساس
func flame_light(pos: Vector3, energy := 1.2, rng_ := 5.0) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.light_color = Color(1, 0.62, 0.3)
	l.light_energy = energy
	l.omni_range = rng_
	l.position = pos
	level.add_child(l)
	return l


func mesh_of(lp: LowPoly) -> MeshInstance3D:
	var m := lp.mesh(LowPoly.material())
	level.add_child(m)
	return m


func end_chapter() -> void:
	finished = true
	clear_bars()
	objective("")
	goal_pos = null
	await wait(0.6)
	if is_inside_tree() and not Engine.has_meta("no_chapter_jump"):
		game.next_chapter()
