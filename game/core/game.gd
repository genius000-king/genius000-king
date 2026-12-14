extends Node
## حالة اللعبة كلها (autoload باسم Game): ترتيب الفصول، الحفظ عند بداية كل فصل، وبطاقة عنوان بين الفصول.
## كل فصل مشهد مستقل؛ ينهيه بـ Game.next_chapter() فقط.

const CHAPTERS := [
	{"id": "cave", "scene": "res://levels/ch0_cave.tscn", "num": "المقدمة", "title": "تحت"},
	{"id": "desert", "scene": "res://levels/ch1_desert.tscn", "num": "الفصل الأول", "title": "الفراغ"},
	{"id": "cairo", "scene": "res://levels/ch2_cairo.tscn", "num": "الفصل الثاني", "title": "دكان مِسعَر"},
	{"id": "alex", "scene": "res://levels/ch3_alex.tscn", "num": "الفصل الثالث", "title": "قصر ضرار"},
	{"id": "luxor", "scene": "res://levels/ch4_luxor.tscn", "num": "الفصل الرابع", "title": "المكانان"},
	{"id": "aswan", "scene": "res://levels/ch5_aswan.tscn", "num": "الفصل الخامس", "title": "بيت عفراء"},
	{"id": "return", "scene": "res://levels/ch6_return.tscn", "num": "الفصل السادس", "title": "الأمانة"},
	{"id": "chest", "scene": "res://levels/ch7_chest.tscn", "num": "الفصل السابع", "title": "الصندوق"},
	{"id": "home", "scene": "res://levels/ch8_home.tscn", "num": "الخاتمة", "title": "البيت"},
]
const SAVE := "user://save.json"

var chapter := "cave"
var flags := {}      # قرارات وأحداث القصة: gift_marzouq, consent_marzouq, ...
var statues := 0     # التماثيل التي أُعطيت برضا أصحابها
var stats := {"switches": 0, "play_time": 0.0}
var _busy := false


func _process(delta: float) -> void:
	stats.play_time += delta


func index_of(id: String) -> int:
	for i in CHAPTERS.size():
		if CHAPTERS[i].id == id:
			return i
	return -1


func has_save() -> bool:
	return FileAccess.file_exists(SAVE)


func save_game() -> void:
	var f := FileAccess.open(SAVE + ".tmp", FileAccess.WRITE)  # كتابة ذرية: ملف مؤقت ثم إعادة تسمية
	if f == null:
		return
	f.store_string(JSON.stringify({"v": 1, "chapter": chapter, "flags": flags, "statues": statues, "stats": stats}))
	f.close()
	DirAccess.rename_absolute(ProjectSettings.globalize_path(SAVE + ".tmp"), ProjectSettings.globalize_path(SAVE))


func load_game() -> bool:
	if not has_save():
		return false
	var d = JSON.parse_string(FileAccess.get_file_as_string(SAVE))
	if typeof(d) != TYPE_DICTIONARY:
		return false
	chapter = d.get("chapter", "cave")
	flags = d.get("flags", {})
	statues = int(d.get("statues", 0))
	stats.merge(d.get("stats", {}), true)
	return true


func new_game() -> void:
	chapter = "cave"
	flags = {}
	statues = 0
	stats = {"switches": 0, "play_time": 0.0}
	goto_chapter("cave")


func continue_game() -> void:
	if load_game():
		goto_chapter(chapter)
	else:
		new_game()


func next_chapter() -> void:
	var i := index_of(chapter)
	if i + 1 < CHAPTERS.size():
		goto_chapter(CHAPTERS[i + 1].id)
	else:
		_to_menu()


## بطاقة العنوان ثم المشهد. الفصل غير المبني بعد = بطاقة «يُتبع» ثم القائمة (لا انهيار).
func goto_chapter(id: String) -> void:
	if _busy:
		return
	_busy = true
	var i := index_of(id)
	if i < 0:
		_busy = false
		return
	chapter = id
	stats["reached"] = maxi(int(stats.get("reached", 0)), i)  # أبعد فصل وصلته: تفتح الفصول في القائمة
	var ch: Dictionary = CHAPTERS[i]
	var exists := ResourceLoader.exists(ch.scene)
	if exists:
		save_game()
	var layer := CanvasLayer.new()
	layer.layer = 100
	get_tree().root.add_child(layer)
	var black := ColorRect.new()
	black.color = Color(0.02, 0.015, 0.03, 0.0)
	black.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	black.mouse_filter = Control.MOUSE_FILTER_STOP
	layer.add_child(black)
	var box := VBoxContainer.new()
	box.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	box.modulate.a = 0.0
	black.add_child(box)
	var l1 := Px.label(ch.num, 18, Px.OCHRE, "kufi")
	var l2 := Px.label(ch.title if exists else "يُتبع…", 46, Px.CREAM, "ruqaa")
	var orn := TextureRect.new()  # عنخ صغير فوق الرقم
	orn.texture = Px.tex("ankh")
	orn.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	orn.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	orn.custom_minimum_size = Vector2(240, 30)
	orn.scale = Vector2.ONE
	box.add_child(orn)
	for l in [l1, l2]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		box.add_child(l)
	var br := TextureRect.new()  # ضربة فرشاة تحت العنوان
	br.texture = Px.tex("brush")
	br.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	br.stretch_mode = TextureRect.STRETCH_SCALE
	br.custom_minimum_size = Vector2(240, 10)
	box.add_child(br)
	box.position -= Vector2(120, 70)
	box.custom_minimum_size = Vector2(240, 140)
	var tw := create_tween()
	tw.tween_property(black, "color:a", 1.0, 0.6)
	tw.tween_property(box, "modulate:a", 1.0, 0.7)
	tw.tween_interval(2.0)
	tw.tween_callback(func():
		if exists:
			get_tree().change_scene_to_file(ch.scene)
		else:
			get_tree().change_scene_to_file("res://ui/main_menu.tscn"))
	tw.tween_property(box, "modulate:a", 0.0, 0.4)
	tw.tween_property(black, "color:a", 0.0, 0.7)
	tw.tween_callback(func():
		layer.queue_free()
		_busy = false)


func _to_menu() -> void:
	get_tree().change_scene_to_file("res://ui/main_menu.tscn")
