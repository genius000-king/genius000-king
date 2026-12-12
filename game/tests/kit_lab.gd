extends LevelBase
## صالة عرض مكتبة البيئة (Kit + Ground): صف لكل فئة، ومشهد مخيم صحراوي. يعمل كمشهد لعب عادي
## (الأخوان يقفان كمقياس 1.8 م / 1.5 م). kit_shot.gd يحرك الكاميرا ويصوّر.

var look_name := "noon"
var view_t := Vector3(0, 1, 0)
var view_off := Vector3(0, 7.8, 7.8)
var view_ppm := 44.0
var sun: DirectionalLight3D
var spots := {}        # اسم القطعة -> موضعها
var grounds := {}      # اسم الكتلة -> Ground
var stats := {}        # اسم -> عدد المثلثات
var ground_fn: Callable
var _lp_seed := 1

# إضاءة المعرض مُعايَرة بالقياس: سطح علوي مضاء ≈ درجة اللوحة نفسها، والظل/الوجه الأمامي ≈ الدرجة التي تحتها.
const LOOKS := {
	"dawn": {"sun": Color(1.0, 0.86, 0.78), "e": 0.22, "rot": Vector3(-30, -110, 0), "amb": Color(0.88, 0.88, 1.0), "ae": 0.38, "bg": Color(0.55, 0.58, 0.75)},
	"noon": {"sun": Color(1.0, 0.99, 0.94), "e": 0.2, "rot": Vector3(-46, -108, 0), "amb": Color(0.92, 0.92, 1.0), "ae": 0.38, "bg": Color(0.62, 0.78, 0.85)},
	"sunset": {"sun": Color(1.0, 0.74, 0.5), "e": 0.26, "rot": Vector3(-24, -112, 0), "amb": Color(0.86, 0.78, 1.0), "ae": 0.36, "bg": Color(0.8, 0.5, 0.4)},
	"night": {"sun": Color(0.62, 0.7, 1.0), "e": 0.2, "rot": Vector3(-46, -108, 0), "amb": Color(0.5, 0.52, 0.9), "ae": 0.4, "bg": Color(0.05, 0.06, 0.16)},
	"cave": {"sun": Color(0.5, 0.45, 0.7), "e": 0.0, "rot": Vector3(-50, -108, 0), "amb": Color(0.6, 0.5, 0.8), "ae": 0.2, "bg": Color(0.03, 0.02, 0.05)},
}


func _palette() -> String:
	return "noon"


func _spawn_points() -> Array:
	return [Vector3(2, 0.1, 2), Vector3(1, 0.1, 3)]


func _cam_offset() -> Vector3:
	return view_off


func _ppm() -> float:
	return view_ppm


func _physics_process(d: float) -> void:
	_update_camera(d)


func final_viewport() -> SubViewport:
	# SubViewport الثاني = مرور اللوحة 320×180 (الصورة النهائية قبل التكبير)
	var n := 0
	for c in get_children():
		if c is SubViewport:
			n += 1
			if n == 2:
				return c
	return null


func _unhandled_input(_e: InputEvent) -> void:
	pass


func _update_camera(_d: float) -> void:
	cam.position = view_t + view_off
	cam.look_at(view_t, Vector3.UP)
	cam.size = LOW_H / view_ppm


func _fresh() -> LowPoly:
	_lp_seed += 1
	return LowPoly.new(_lp_seed)


func _add_lp(lp: LowPoly, nm: String) -> void:
	var mi := lp.mesh(LowPoly.material())
	mi.name = nm
	level.add_child(mi)
	stats[nm] = lp.tris


func apply_look(nm: String) -> void:
	look_name = nm
	var L: Dictionary = LOOKS[nm]
	sun.light_color = L["sun"]
	sun.light_energy = L["e"]
	sun.rotation_degrees = L["rot"]
	sun.visible = L["e"] > 0.0
	env.ambient_light_color = L["amb"]
	env.ambient_light_energy = L["ae"]
	env.background_color = L["bg"]
	fill.light_energy = 0.0
	torch.visible = nm == "cave"
	var pt: Texture2D = load("res://render/palette_%s.png" % nm)
	pal_mat.set_shader_parameter("pal_a", pt)
	pal_mat.set_shader_parameter("pal_b", pt)
	pal_mat.set_shader_parameter("pal_t", 0.0)
	pal_mat.set_shader_parameter("lift", 1.0)
	pal_name = nm


func look_at_spot(nm: String, ppm := 44.0, off := Vector3(0, 7.8, 7.8), dy := 1.0) -> void:
	view_t = spots[nm] + Vector3(0, dy, 0)
	view_off = off
	view_ppm = ppm


func place_ref(p: Vector3) -> void:
	# الأخوان كمقياس بشري
	ghanim.position = p + Vector3(0, 0.2, 0)
	sakhr.position = p + Vector3(0.9, 0.2, 0.3)
	ghanim.velocity = Vector3.ZERO


func hide_refs() -> void:
	ghanim.position = Vector3(-50, 0.2, -50)
	sakhr.position = Vector3(-52, 0.2, -50)


func _ground_block(nm: String, cfg: Dictionary, parent: Node3D) -> Ground:
	var g := Ground.new(cfg)
	g.build(parent)
	grounds[nm] = g
	stats["ground_" + nm] = g.tri_count
	return g


func _build_level() -> void:
	env.fog_enabled = false
	env.glow_enabled = false
	sun = DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 40.0
	sun.shadow_bias = 0.04
	sun.shadow_opacity = 1.0
	sun.light_angular_distance = 0.0
	world.add_child(sun)
	_showroom()
	call_deferred("apply_look", "noon")


func _level_start() -> void:
	hud.visible = false
	dialog.visible = false


# ---------- صالة العرض ----------

const ROW_GAP := 20.0
const ITEM_GAP := 7.5


## يبني صفاً: كتلة أرض بنمط معين، ودعائم متباعدة. items = [[اسم، Callable(lp, p)، عرض اختياري]]
func _row(idx: int, nm: String, gstyle: String, items: Array, gcfg := {}) -> void:
	var z0 := idx * ROW_GAP
	var width := 14.0
	for it in items:
		width += float(it[2]) if it.size() > 2 else ITEM_GAP
	var cfg := {"origin": Vector3(-6, 0, z0 - 7), "size": Vector2(width, 15.0), "cell": 0.9, "style": gstyle, "seed": 5 + idx, "amp": 0.0}
	cfg.merge(gcfg, true)
	var g := _ground_block(nm, cfg, level)
	var lp := _fresh()
	var x := 2.0
	for it in items:
		var w := float(it[2]) if it.size() > 2 else ITEM_GAP
		x += w * 0.5
		var pos := Vector3(x, g.height(x, z0), z0)
		spots[it[0]] = pos
		var before := lp.tris
		(it[1] as Callable).call(lp, pos)
		stats[it[0]] = lp.tris - before
		x += w * 0.5
	_add_lp(lp, "row_" + nm)


func _showroom() -> void:
	_row(0, "A1_camp", "camp_earth", [
		["goat_tent", func(lp, p): Kit.goat_tent(lp, p, 0.0, 1.0, 1), 10.0],
		["fire_pit", func(lp, p): Kit.fire_pit(lp, p, 0.0, 1.0, 1), 5.0],
		["stone_well", func(lp, p): Kit.stone_well(lp, p, 0.0, 1.0, 1), 6.0],
		["trough", func(lp, p): Kit.trough(lp, p, 0.0, 1.0, 1), 5.0],
		["dry_stone_wall", func(lp, p): Kit.dry_stone_wall(lp, p + Vector3(-2.5, 0, 0), p + Vector3(2.5, 0, 0.5), 0.9, 1), 7.0],
		["palm_rib_fence", func(lp, p): Kit.palm_rib_fence(lp, p + Vector3(-2.5, 0, 0), p + Vector3(2.5, 0, 0.3), 1.2, 1), 7.0],
		["saddle_bags", func(lp, p): Kit.saddle_bags(lp, p, 0.0, 1.0, 1), 3.5],
		["water_jar", func(lp, p): Kit.water_jar(lp, p, 0.0, 1.0, 1), 3.5],
	])
	_row(1, "A2_nature", "dunes", [
		["acacia", func(lp, p): Kit.acacia(lp, p, 0.0, 1.0, 1), 8.0],
		["shrub", func(lp, p): Kit.shrub(lp, p, 0.0, 1.0, 1), 4.0],
		["rock_s", func(lp, p): Kit.rock_cluster(lp, p, 0.0, 1.0, 1, "s"), 4.0],
		["rock_m", func(lp, p): Kit.rock_cluster(lp, p, 0.0, 1.0, 2, "m"), 5.0],
		["rock_l", func(lp, p): Kit.rock_cluster(lp, p, 0.0, 1.0, 3, "l"), 7.0],
		["cliff_outcrop", func(lp, p): Kit.cliff_outcrop(lp, p, 0.0, 1.0, 1), 15.0],
		["date_palm", func(lp, p): Kit.date_palm(lp, p, 0.0, 1.0, 1), 6.0],
		["spring_pool", func(lp, p): Kit.spring_pool(lp, p, 0.0, 1.0, 1), 8.0],
	], {"amp": 0.0})
	_row(2, "A3_people", "camp_earth", [
		["sheep", func(lp, p): Kit.sheep_mesh(lp, p, 0.0, 1.0, false, 1), 3.0],
		["sheep_stubborn", func(lp, p): Kit.sheep_mesh(lp, p, 0.6, 1.0, true, 2), 3.0],
		["dog", func(lp, p): Kit.dog(lp, p, 0.5, 1.0, 1), 3.0],
		["person_elder", func(lp, p): Kit.person(lp, p, 0.0, 1.0, {"robe": Color("a38c74"), "head": "turban", "beard": true, "staff": true, "height": 1.7}), 3.0],
		["person_woman", func(lp, p): Kit.person(lp, p, 0.0, 1.0, {"robe": Color(0.35, 0.28, 0.5), "head": "hijab", "trim": Color(0.3, 0.2, 0.3), "height": 1.6}), 3.0],
		["person_boy", func(lp, p): Kit.person(lp, p, 0.0, 1.0, {"robe": Color("ece2c0"), "head": "none", "height": 1.3}), 3.0],
		["person_shepherd", func(lp, p): Kit.person(lp, p, 0.0, 1.0, {"robe": Color(0.5, 0.36, 0.22), "head": "scarf", "trim": Color("ece2c0"), "staff": true, "beard": true}), 3.0],
	])
	_row(3, "B_cave", "cave_stone", [
		["broken_column", func(lp, p): Kit.broken_column(lp, p, 0.0, 1.0, 1), 6.0],
		["father_statue0", func(lp, p): Kit.father_statue(lp, p, 0.0, 1.0, 0), 5.0],
		["father_statue1", func(lp, p): Kit.father_statue(lp, p, 0.0, 1.0, 1), 5.0],
		["father_statue2", func(lp, p): Kit.father_statue(lp, p, 0.0, 1.0, 2), 5.0],
		["brazier", func(lp, p): Kit.brazier(lp, p, 0.0, 1.0, 1), 4.0],
		["chest_on_plinth", func(lp, p): Kit.chest_on_plinth(lp, p, 0.0, 1.0, 1), 6.0],
		["rubble_pile", func(lp, p): Kit.rubble_pile(lp, p, 0.0, 1.0, 1), 5.0],
		["glyph_wall", func(lp, p): Kit.glyph_wall(lp, p + Vector3(-4, 0, -1), p + Vector3(4, 0, -1), 2.6, 1), 10.0],
		["stairs", func(lp, p): Kit.stairs(lp, p + Vector3(0, 0, 2), 0.0, 1.0, 1), 6.0],
	])
	_row(4, "C_cairo", "street", [
		["mudbrick_house", func(lp, p): Kit.mudbrick_house(lp, p, 0.0, 5.0, 4.5, 2, 1), 9.0],
		["mudbrick_house3", func(lp, p): Kit.mudbrick_house(lp, p, 0.0, 4.2, 4.0, 3, 2), 8.0],
		["stall", func(lp, p): Kit.stall(lp, p, 0.0, 1.0, 1), 6.0],
		["stall_blue", func(lp, p): Kit.stall(lp, p, 0.0, 1.0, 2, Color(0.3, 0.45, 0.65)), 6.0],
		["crates_baskets", func(lp, p): Kit.crates_baskets(lp, p, 0.0, 1.0, 1), 4.0],
		["hanging_lamp", func(lp, p): Kit.hanging_lamp(lp, p + Vector3(0, 2.4, 0), 0.0, 1.0, 1), 3.0],
		["carpet_roll", func(lp, p): Kit.carpet_roll(lp, p, 0.0, 1.0, 1), 4.5],
		["mashrabiya", func(lp, p): Kit.mashrabiya(lp, p, 0.0, 1.0, 1), 3.5],
		["antique_shop_shelves", func(lp, p): Kit.antique_shop_shelves(lp, p, 0.0, 1.0, 1), 5.0],
	])
	_row(5, "D_alexandria", "street", [
		["quay_edge", func(lp, p): Kit.quay_edge(lp, p + Vector3(-4, 0, 0), p + Vector3(4, 0, 0), 0.7, 1), 10.0],
		["bollard", func(lp, p): Kit.bollard(lp, p, 0.0, 1.0, 1), 3.0],
		["felucca", func(lp, p): Kit.felucca(lp, p, 0.0, 1.0, 1), 7.0],
		["marble_column", func(lp, p): Kit.marble_column(lp, p, 0.0, 1.0, 1), 4.0],
		["fountain", func(lp, p): Kit.fountain(lp, p, 0.0, 1.0, 1), 6.0],
		["palace_arch", func(lp, p): Kit.palace_arch(lp, p, 0.0, 1.0, 1), 8.0],
	])
	_row(6, "E_luxor", "temple_paving", [
		["papyrus_column", func(lp, p): Kit.papyrus_column(lp, p, 0.0, 1.0, 1), 4.0],
		["pylon", func(lp, p): Kit.pylon(lp, p, 0.0, 1.0, 1), 16.0],
		["obelisk", func(lp, p): Kit.obelisk(lp, p, 0.0, 1.0, 1), 4.0],
		["sphinx_small", func(lp, p): Kit.sphinx_small(lp, p, 0.0, 1.0, 1), 5.0],
		["temple_wall", func(lp, p): Kit.temple_wall(lp, p + Vector3(-4, 0, -1), p + Vector3(4, 0, -1), 3.2, 1), 10.0],
	])
	_row(7, "F_nubian", "nile_bank", [
		["nubian_house_vault", func(lp, p): Kit.nubian_house(lp, p, 0.0, 1.0, 1, false), 8.0],
		["nubian_house_dome", func(lp, p): Kit.nubian_house(lp, p, 0.0, 1.0, 2, true), 8.0],
		["nile_edge", func(lp, p): Kit.nile_edge(lp, p + Vector3(-4, 0, 0), p + Vector3(4, 0, 0.5), 1), 10.0],
		["small_boat", func(lp, p): Kit.small_boat(lp, p, 0.0, 1.0, 1), 5.0],
	], {"amp": 0.4})
	_ground_gallery()
	_camp()


## معرض الأرضيات: ستة أنماط جنباً إلى جنب (16×16 م لكل نمط)
func _ground_gallery() -> void:
	var styles := ["dunes", "camp_earth", "cave_stone", "street", "temple_paving", "nile_bank"]
	for i in styles.size():
		var o := Vector3(i * 20.0, 0, -50.0)
		var cfg := {"origin": o, "size": Vector2(18, 18), "cell": 0.9, "style": styles[i], "seed": 40 + i, "amp": 1.0 if styles[i] == "dunes" else (0.3 if styles[i] == "nile_bank" else 0.0)}
		cfg["flats"] = [{"center": Vector2(o.x + 9, o.z + 9), "radius": 3.0, "y": 0.3}]
		cfg["paths"] = [PackedVector2Array([Vector2(o.x + 1, o.z + 15), Vector2(o.x + 8, o.z + 12), Vector2(o.x + 17, o.z + 4)])]
		_ground_block("gal_" + styles[i], cfg, level)
		spots["ground_" + styles[i]] = o + Vector3(9, 0.3, 11)


const CAMP_O := Vector3(0, 0, 150)


## مشهد مخيم صحراوي: كثبان، بساط مسطح للمخيم، دروب بآثار حوافر، خيمتان، نار، بئر، قطيع، نخيل ونبع، وجرف المغارة.
func _camp() -> void:
	var o := CAMP_O
	var cc := Vector2(o.x + 34, o.z + 24)
	var gcfg := {
		"origin": o, "size": Vector2(70, 46), "cell": 0.9, "style": "dunes", "seed": 77, "amp": 1.5,
		"flats": [{"center": cc, "radius": 7.0, "y": 0.35}, {"center": Vector2(o.x + 56, o.z + 22), "radius": 5.0, "y": 0.15}],
		"paths": [
			PackedVector2Array([Vector2(o.x + 1, o.z + 36), Vector2(o.x + 10, o.z + 33), Vector2(o.x + 20, o.z + 30), Vector2(o.x + 28, o.z + 27)]),
			PackedVector2Array([Vector2(o.x + 40, o.z + 21), Vector2(o.x + 48, o.z + 21), Vector2(o.x + 54, o.z + 22)]),
			PackedVector2Array([Vector2(o.x + 30, o.z + 20), Vector2(o.x + 26, o.z + 12), Vector2(o.x + 22, o.z + 4)]),
		],
	}
	var g := _ground_block("camp", gcfg, level)
	var lp := _fresh()
	var P := func(x: float, z: float) -> Vector3:
		return Vector3(o.x + x, g.height(o.x + x, o.z + z), o.z + z)
	var before := lp.tris
	Kit.goat_tent(lp, P.call(34, 19), 0.0, 1.0, 3)
	Kit.goat_tent(lp, P.call(42.5, 24.5), -0.5, 0.85, 4)
	Kit.fire_pit(lp, P.call(34.5, 26.5), 0.0, 1.0, 2)
	Kit.stone_well(lp, P.call(56, 21), 0.3, 1.0, 5)
	Kit.trough(lp, P.call(53, 25), 0.0, 1.0, 5)
	Kit.saddle_bags(lp, P.call(29.5, 23.5), 0.5, 1.0, 3)
	Kit.water_jar(lp, P.call(38.6, 28), 0.0, 1.0, 1)
	Kit.water_jar(lp, P.call(39.3, 28.4), 0.0, 0.85, 2)
	Kit.water_jar(lp, P.call(30.4, 27.2), 0.0, 1.0, 3)
	Kit.palm_rib_fence(lp, P.call(20, 4), P.call(20, 14), 1.2, 3)
	Kit.palm_rib_fence(lp, P.call(20, 14), P.call(30, 14), 1.2, 4)
	Kit.palm_rib_fence(lp, P.call(30, 14), P.call(30, 8), 1.2, 5)
	Kit.dry_stone_wall(lp, P.call(46, 28.5), P.call(52, 30), 0.9, 6)
	for i in 5:
		Kit.sheep_mesh(lp, P.call(22.5 + (i % 3) * 2.2, 6.0 + (i / 3) * 2.8), float(i) * 1.1, 1.0, false, i)
	Kit.sheep_mesh(lp, P.call(27, 11.5), 2.4, 1.0, true, 9)
	Kit.dog(lp, P.call(31, 18), 2.2, 1.0, 2)
	Kit.person(lp, P.call(36.6, 27.2), 3.5, 1.0, {"robe": Color("a38c74"), "head": "turban", "beard": true, "staff": true})
	Kit.person(lp, P.call(32.2, 25.6), 0.5, 1.0, {"robe": Color(0.35, 0.28, 0.5), "head": "hijab", "trim": Color(0.3, 0.2, 0.3), "height": 1.6})
	Kit.acacia(lp, P.call(10, 14), 0.0, 1.0, 4)
	Kit.acacia(lp, P.call(63, 38), 0.4, 0.9, 5)
	Kit.shrub(lp, P.call(14, 36), 0.0, 1.0, 1)
	Kit.shrub(lp, P.call(16, 38), 0.0, 1.0, 2)
	Kit.shrub(lp, P.call(48, 8), 0.0, 1.0, 3)
	Kit.rock_cluster(lp, P.call(6, 24), 0.0, 1.0, 4, "m")
	Kit.rock_cluster(lp, P.call(44, 6), 0.7, 1.0, 5, "s")
	Kit.rock_cluster(lp, P.call(64, 10), 0.2, 1.0, 6, "l")
	Kit.rock_cluster(lp, P.call(24, 42), 0.2, 1.0, 7, "l")
	Kit.cliff_outcrop(lp, P.call(46, 1.5), 0.0, 1.0, 3)
	Kit.spring_pool(lp, P.call(63, 24), 0.0, 1.0, 2, 2.0, 1.4)
	Kit.date_palm(lp, P.call(60, 18.5), 0.0, 1.0, 1)
	Kit.date_palm(lp, P.call(66, 21), 0.0, 1.0, 2)
	Kit.date_palm(lp, P.call(62.5, 28), 0.0, 0.9, 3)
	spots["camp_tents"] = P.call(36, 22)
	spots["camp_fire"] = P.call(34.5, 26.5)
	spots["camp_flock"] = P.call(25, 9)
	spots["camp_oasis"] = P.call(60, 22)
	spots["camp_cliff"] = P.call(46, 6)
	spots["camp_west"] = P.call(12, 28)
	_add_lp(lp, "camp_props")
	stats["camp_vignette_props"] = lp.tris - before
