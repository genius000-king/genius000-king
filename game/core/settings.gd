extends Node
## الإعدادات: تُحفظ في user://settings.cfg وتُطبَّق فوراً.
## الصوت: قناتان (Music و SFX). أي مشغل صوت يُضاف على Master يتحول تلقائياً لقناة المؤثرات.

const PATH := "user://settings.cfg"
var music := 0.8
var sfx := 0.9
var pad_scale := 1.0     # حجم أزرار اللمس: 0.85 / 1.0 / 1.2
var shake := true        # اهتزاز الشاشة
var pad_alpha := 1.0     # شفافية الأزرار


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_ensure_bus("Music")
	_ensure_bus("SFX")
	load_settings()
	apply()
	get_tree().node_added.connect(_on_node)


func _ensure_bus(n: String) -> void:
	if AudioServer.get_bus_index(n) == -1:
		AudioServer.add_bus()
		var i := AudioServer.bus_count - 1
		AudioServer.set_bus_name(i, n)
		AudioServer.set_bus_send(i, &"Master")


func _on_node(n: Node) -> void:
	if (n is AudioStreamPlayer or n is AudioStreamPlayer3D or n is AudioStreamPlayer2D) and n.bus == &"Master":
		n.bus = &"SFX"


func apply() -> void:
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Music"), linear_to_db(maxf(music, 0.0001)))
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("SFX"), linear_to_db(maxf(sfx, 0.0001)))
	AudioServer.set_bus_mute(AudioServer.get_bus_index("Music"), music <= 0.001)
	AudioServer.set_bus_mute(AudioServer.get_bus_index("SFX"), sfx <= 0.001)


func load_settings() -> void:
	var c := ConfigFile.new()
	if c.load(PATH) != OK:
		return
	music = c.get_value("audio", "music", music)
	sfx = c.get_value("audio", "sfx", sfx)
	pad_scale = c.get_value("touch", "pad_scale", pad_scale)
	pad_alpha = c.get_value("touch", "pad_alpha", pad_alpha)
	shake = c.get_value("view", "shake", shake)


func save() -> void:
	var c := ConfigFile.new()
	c.set_value("audio", "music", music)
	c.set_value("audio", "sfx", sfx)
	c.set_value("touch", "pad_scale", pad_scale)
	c.set_value("touch", "pad_alpha", pad_alpha)
	c.set_value("view", "shake", shake)
	c.save(PATH)


## من أي سكربت: Settings.get_node بلا اسم عام (يعمل حتى في اختبارات -s)
static func node(tree: SceneTree) -> Node:
	return tree.root.get_node_or_null("Settings")
