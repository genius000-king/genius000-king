extends Node
## Music director (autoload name: Music).
## play(cue, fade)   : cross-fade loops; one-shots play once.
## layer(cue_hi, a)  : intensity layer kept in sync with the main player's position.
## stinger(name)     : plays sting_*.ogg and ducks the music ~8 dB for its length.
## stop(fade), duck(on), current().
## Safe headless: with the Dummy audio driver players still "play" in real time; every
## call is guarded so nothing crashes if a cue file is missing.

const DIR := "res://assets/music/"
const LOOPS := ["menu", "cave_explore", "cave_tension", "chase", "desert_walk", "camp_day",
	"mission_herding", "mission_herding_hi", "night_camp", "cairo_market", "alexandria",
	"luxor", "aswan_nubian", "finale"]
const SILENT_DB := -60.0
const STINGER_DUCK_DB := -8.0
const DIALOGUE_DUCK_DB := -6.0

var _bus := &"Master"
var _cache := {}
var _main: AudioStreamPlayer      # currently audible main track
var _old: AudioStreamPlayer       # fading-out previous track
var _layer: AudioStreamPlayer
var _sting: AudioStreamPlayer
var _cur := ""
var _layer_cue := ""
var _layer_amount := 0.0
var _duck_dialogue := false
var _duck_sting := 0.0            # extra duck (dB, <= 0) while a stinger plays
var _duck_db := 0.0               # smoothed total duck applied to music players
var _tw_main: Tween
var _tw_old: Tween
var _tw_layer: Tween
var _main_level_db := 0.0         # fade level of main (without duck)
var _layer_level_db := SILENT_DB


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if AudioServer.get_bus_index("Music") != -1:
		_bus = &"Music"
	_main = _make_player()
	_old = _make_player()
	_layer = _make_player()
	_sting = _make_player()
	_main_level_db = SILENT_DB
	_layer_level_db = SILENT_DB


func _make_player() -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.bus = _bus
	p.volume_db = SILENT_DB
	add_child(p)
	return p


func _process(delta: float) -> void:
	# smooth ducking and apply the fade levels
	var target := (DIALOGUE_DUCK_DB if _duck_dialogue else 0.0) + _duck_sting
	_duck_db = lerpf(_duck_db, target, clampf(delta * 6.0, 0.0, 1.0))
	if _main != null:
		_main.volume_db = _main_level_db + _duck_db
	if _layer != null:
		_layer.volume_db = _layer_level_db + _duck_db
	# keep the layer in sync with the main player
	if _layer != null and _layer.playing and _main != null and _main.playing:
		var dt := _main.get_playback_position() - _layer.get_playback_position()
		var length := _main.stream.get_length() if _main.stream != null else 0.0
		if length > 0.0:
			if dt > length * 0.5:
				dt -= length
			elif dt < -length * 0.5:
				dt += length
		if absf(dt) > 0.06:
			_layer.seek(maxf(_main.get_playback_position(), 0.0))


# ------------------------------------------------------------------ API
func load_cue(cue: String) -> AudioStream:
	if _cache.has(cue):
		return _cache[cue]
	var path := DIR + cue + ".ogg"
	var s: AudioStream = null
	if ResourceLoader.exists(path):
		s = load(path)
	if s is AudioStreamOggVorbis:
		s = s.duplicate()
		(s as AudioStreamOggVorbis).loop = LOOPS.has(cue)
	_cache[cue] = s
	return s


func current() -> String:
	return _cur


func play(cue: String, fade := 1.5) -> void:
	if cue == _cur and _main != null and _main.playing:
		return
	var s := load_cue(cue)
	if s == null:
		push_warning("Music: missing cue '%s'" % cue)
		return
	_kill(_tw_old)
	_kill(_tw_main)
	# the current main becomes the outgoing player
	var tmp := _old
	_old = _main
	_main = tmp
	var old_level := _main_level_db
	_main.stop()
	_main.stream = s
	_main_level_db = SILENT_DB if fade > 0.0 else 0.0
	_main.volume_db = _main_level_db
	_main.play()
	_cur = cue
	if fade > 0.0:
		_tw_main = create_tween()
		_tw_main.tween_property(self, "_main_level_db", 0.0, fade)
	if _old.playing:
		if fade > 0.0:
			_old.volume_db = old_level + _duck_db
			_tw_old = create_tween()
			_tw_old.tween_property(_old, "volume_db", SILENT_DB, fade)
			_tw_old.tween_callback(_old.stop)
		else:
			_old.stop()
	# a layer belongs to the previous main track
	if _layer.playing:
		layer("", 0.0, 0.3)


func layer(cue_hi: String, amount: float, fade := 0.8) -> void:
	_kill(_tw_layer)
	amount = clampf(amount, 0.0, 1.0)
	if cue_hi == "" or amount <= 0.0:
		_layer_amount = 0.0
		if _layer.playing:
			if fade > 0.0:
				_tw_layer = create_tween()
				_tw_layer.tween_property(self, "_layer_level_db", SILENT_DB, fade)
				_tw_layer.tween_callback(_layer.stop)
			else:
				_layer.stop()
				_layer_level_db = SILENT_DB
		return
	var s := load_cue(cue_hi)
	if s == null:
		push_warning("Music: missing layer cue '%s'" % cue_hi)
		return
	if _layer_cue != cue_hi or not _layer.playing:
		_layer.stop()
		_layer.stream = s
		_layer_cue = cue_hi
		_layer_level_db = SILENT_DB
		_layer.volume_db = SILENT_DB
		var pos := 0.0
		if _main != null and _main.playing:
			pos = _main.get_playback_position()
		_layer.play(pos)
	_layer_amount = amount
	var target_db := linear_to_db(amount)
	if fade > 0.0:
		_tw_layer = create_tween()
		_tw_layer.tween_property(self, "_layer_level_db", target_db, fade)
	else:
		_layer_level_db = target_db


func stinger(sting_name: String) -> void:
	var cue := sting_name if sting_name.begins_with("sting_") else "sting_" + sting_name
	var s := load_cue(cue)
	if s == null:
		push_warning("Music: missing stinger '%s'" % cue)
		return
	_sting.stream = s
	_sting.volume_db = 0.0
	_sting.play()
	_duck_sting = STINGER_DUCK_DB
	var length := s.get_length()
	await get_tree().create_timer(length + 0.2).timeout
	# only release the duck if no newer stinger started meanwhile
	if not _sting.playing:
		_duck_sting = 0.0


func stop(fade := 2.0) -> void:
	_kill(_tw_main)
	_kill(_tw_old)
	_kill(_tw_layer)
	_cur = ""
	if fade <= 0.0:
		_main.stop()
		_old.stop()
		_layer.stop()
		_main_level_db = SILENT_DB
		_layer_level_db = SILENT_DB
		return
	_tw_main = create_tween().set_parallel(true)
	_tw_main.tween_property(self, "_main_level_db", SILENT_DB, fade)
	_tw_main.tween_property(self, "_layer_level_db", SILENT_DB, fade)
	_tw_main.tween_property(_old, "volume_db", SILENT_DB, fade)
	_tw_main.chain().tween_callback(_stop_all)


func _stop_all() -> void:
	_main.stop()
	_old.stop()
	_layer.stop()


func duck(on: bool) -> void:
	_duck_dialogue = on


func _kill(tw: Tween) -> void:
	if tw != null and tw.is_valid():
		tw.kill()
