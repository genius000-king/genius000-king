class_name Scribe
extends RefCounted
## إيقاع الكتابة: الحرف 32 ملّي ثانية، والفاصلة وقفة قصيرة، والنقطة والسؤال وقفة أطول،
## و«…» تردد طويل. وصوت قصير لكل حرفين بنبرة الشخصية (غانم أعمق، صخر أعلى).

const CHAR_T := 0.032
const PAUSES := {"،": 0.16, ",": 0.16, ".": 0.3, "!": 0.3, "؟": 0.32, "?": 0.32, "…": 0.45, ":": 0.2}

var text := ""
var shown := 0
var _wait := 0.0
var player: AudioStreamPlayer
var voice := ""


func start(t: String, who: String, p: AudioStreamPlayer) -> void:
	text = t
	shown = 0
	_wait = 0.12
	player = p
	voice = {"غانم": "blip_ghanim", "صخر": "blip_sakhr"}.get(who, "")
	if player and voice != "":
		player.stream = Px.sfx(voice)


func done() -> bool:
	return shown >= text.length()


func finish() -> void:
	shown = text.length()


## تُستدعى كل إطار، وترجع عدد الحروف الظاهرة.
func step(delta: float) -> int:
	if done():
		return shown
	_wait -= delta
	while _wait <= 0.0 and not done():
		var ch := text[shown]
		shown += 1
		_wait += CHAR_T + PAUSES.get(ch, 0.0)
		if player and voice != "" and ch != " " and not PAUSES.has(ch) and shown % 2 == 0:
			player.pitch_scale = randf_range(0.92, 1.08)
			player.play()
	return shown
