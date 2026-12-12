extends SceneTree
## godot --headless -s tests/music_test.gd   (run from game/)
const LOOPS := ["menu", "cave_explore", "cave_tension", "chase", "desert_walk", "camp_day",
	"mission_herding", "mission_herding_hi", "night_camp", "cairo_market", "alexandria",
	"luxor", "aswan_nubian", "finale"]
const ONESHOTS := ["dawn_ney", "sunset_story", "ending_home", "sting_statue", "sting_win",
	"sting_fail", "sting_discover", "sting_danger"]
var fails := 0


func check(ok: bool, msg: String) -> void:
	if not ok:
		fails += 1
		print("FAIL: ", msg)


func _init() -> void:
	var music = load("res://audio/music.gd").new()
	root.add_child(music)
	await process_frame
	for c in LOOPS + ONESHOTS:
		var s: AudioStream = music.load_cue(c)
		check(s != null, "load " + c)
		if s == null:
			continue
		var length := s.get_length()
		var want_loop := LOOPS.has(c)
		check(length > 0.5, c + " length")
		if want_loop:
			check(length >= 30.0 and length <= 100.0, c + " loop length %.1f" % length)
			check((s as AudioStreamOggVorbis).loop, c + " loop=true")
		else:
			check(not (s as AudioStreamOggVorbis).loop, c + " one-shot not looping")
		if c.begins_with("sting_"):
			check(length >= 1.0 and length <= 4.2, c + " sting length %.1f" % length)
		print("%-20s %6.1f s loop=%s" % [c, length, str((s as AudioStreamOggVorbis).loop)])
	# same tempo/length for vertical layers
	var a: float = music.load_cue("mission_herding").get_length()
	var b: float = music.load_cue("mission_herding_hi").get_length()
	check(absf(a - b) < 0.05, "herding layers same length %.3f vs %.3f" % [a, b])
	# API
	music.play("menu", 0.2)
	check(music.current() == "menu", "current after play")
	await create_timer(0.5).timeout
	music.play("cave_explore", 0.3)
	check(music.current() == "cave_explore", "current after crossfade")
	music.layer("cave_tension", 0.7, 0.2)
	await create_timer(0.5).timeout
	music.play("mission_herding", 0.2)
	music.layer("mission_herding_hi", 1.0, 0.2)
	await create_timer(0.5).timeout
	music.layer("", 0.0, 0.2)
	music.duck(true)
	await create_timer(0.3).timeout
	music.duck(false)
	music.stinger("sting_win")
	music.stinger("statue")
	music.play("nonexistent_cue")
	music.play("dawn_ney", 0.0)
	await create_timer(0.3).timeout
	music.stop(0.3)
	await create_timer(0.6).timeout
	check(music.current() == "", "current after stop")
	music.stop(0.0)
	print("MUSIC_DONE fails=", fails)
	quit(1 if fails > 0 else 0)
