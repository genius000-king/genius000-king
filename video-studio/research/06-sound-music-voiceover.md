# 06 — Sound Design, Music, and Voice-Over for AI-Directed Video Production

Audience: Claude Code acting as director/supervising sound editor, dispatching TTS, AI music, AI SFX, ffmpeg, and Python audio libraries. Languages: English plus Arabic (Gulf/Saudi dialect and MSA). Researched December 2026.

Confidence key: [H] = official doc or standard, or multiple agreeing sources; [M] = practitioner consensus or single reasonably credible source; [L] = vendor claim, unverified, or fast-moving. Prices and model names change monthly; always re-read the vendor pricing page before budgeting.

---

## 1. TL;DR — Operating Rules

1. **Priority order of the soundtrack: intelligible VO > story-critical SFX > music > ambience/detail.** When anything conflicts, the voice wins. [H]
2. **Deliver at platform spec, but master to -14 LUFS integrated / -1.0 dBTP for web/social** (YouTube, Spotify, Instagram, TikTok, X). Use **-23 LUFS (EBU R128, +/-0.5) / -1 dBTP for broadcast/EU TV**, and **-24 LKFS (+/-2) / -2 dBTP for US broadcast (ATSC A/85)**. Netflix: -27 LKFS dialogue-gated, -2 dBTP. [H]
3. **VO target before the final limiter: about -16 to -18 LUFS short-term (VO alone), peaks at -6 to -3 dBFS.** In the final mix VO sits at about -14 to -16 LUFS-S when music is under it; whole piece integrates -14. [M]
4. **Music bed under VO: 12-18 dB below the voice peak level (practically -20 to -26 LUFS-S alone on its track when VO is -16), with 3-6 dB of sidechain ducking on top.** Music in gaps with no VO rises to near its "full" level (-14 to -18 LUFS-S) for 0.4-0.8 s ramps. [M]
5. **Process VO in this order: HPF 80 Hz (12 dB/oct) -> denoise -> subtractive EQ (200-400 Hz, 2-3 dB) -> compressor (3:1, 10-20 ms attack, 80-150 ms release, 3-6 dB GR) -> de-esser (5-8 kHz) -> presence/air EQ (+2 dB at 3-5 kHz, +1.5 dB shelf at 10 kHz) -> limiter (-1 dBTP).** AI TTS output is already clean; skip heavy denoise and compress lightly (2-4 dB GR). [M]
6. **Every visual event of significance gets a sound; but not every visual event gets a loud sound.** Align SFX transients to the frame of the visual event (or 1-2 frames *before* for whooshes/risers that anticipate). Never stack more than 3 simultaneous SFX layers on one hit. Never place SFX on every cut for more than ~30 s straight (SFX fatigue). [M]
7. **Use silence as a tool:** 0.3-1.0 s of near-silence (music dropped, ambience at -40 dB) before the key line or the logo hit multiplies impact. Never leave true digital silence (-inf); keep room tone at -50 to -60 dBFS. [M]
8. **AI TTS: use ElevenLabs Eleven v3 or v4 for expressive English and Arabic; chunk scripts to <= 1,000-3,000 characters at paragraph boundaries; use `with-timestamps` endpoint for caption/animation sync; add tashkeel selectively to Arabic for ambiguous words; always listen in the target dialect with a native reviewer before final.** Arabic dialect TTS (Gulf/Najdi/Hijazi) is the weakest link industry-wide; MSA is good; "Saudi" voices from Azure (ar-SA Hamed/Zariyah) are MSA-leaning with a Saudi accent, not true dialect. [M]
9. **Music licensing: for client or monetized work, prefer (a) ElevenLabs Music (licensed-data, commercial rights table by plan), (b) royalty-free libraries with a license PDF/Content ID whitelisting (Artlist, Epidemic Sound, Musicbed), or (c) Suno/Udio only on a paid plan with commercial terms verified at time of use.** Post-2025 label settlements changed Suno and Udio terms (downloads restricted, licensed models phased in); verify current terms. [M]
10. **Religious/cultural sensitivity (Arabic): offer three music modes for Arabic content — (1) no music/ambience-only, (2) vocal-only a cappella/nasheed-style (no instruments), (3) percussion/daf-only. Default to (2) or (3) for religious, Ramadan-reverent, or conservative-audience content unless the brief explicitly authorizes instruments.** [M]
11. **QA gates (automated): integrated LUFS within +/-1 LU of target, true peak <= -1 dBTP, no clipping samples at 0 dBFS, no silence gap > 1.5 s unless intended, LRA < 10 LU for social, VO/music loudness difference >= 8 LU during speech.** [M]
12. **Always two-pass loudnorm** (measure, then apply with `linear=true`) for deliverables; single-pass dynamic mode pumps. [H]

---

## 2. The Role of Sound in Perceived Quality

### 2.1 Claims and evidence
- Practitioner maxim (George Lucas, widely repeated: "sound is half the experience"; Walter Murch's writing on "the sound of a film" and conceptual mixing) — audiences forgive soft or mediocre picture quicker than bad audio. [M — maxim, not a controlled study]
- Empirical support: studies on perceived video quality show audio quality interacts with and can bias perceived visual quality (the "audio-visual quality interaction" literature, e.g., Hands 1997 / ITU-T P.911-style multimedia studies; Storms & Zyda 2000 found high-quality audio raised perceived visual quality, and the inverse was weaker). [M]
- Social video: Poor audio (noise, clipping, uneven loudness, robotic VO) is the top "amateur tell" cited by editors on r/VideoEditing and r/audioengineering; viewers click away from bad audio faster than from soft focus. [M]
- Practical implication for the studio: allocate at least 25-35% of post effort to audio; for explainers/motion-graphics, VO clarity plus a sparse, well-timed SFX layer yields more perceived polish than extra visual effects.

### 2.2 Layers of a soundtrack
| Layer | Content | Typical level (final mix, short-term LUFS) | Priority |
|---|---|---|---|
| Dialogue / VO | Narration, speech | -14 to -16 (VO-forward web) | 1 |
| Hard FX | Specific synced sounds: hits, clicks, UI, impacts | peaks -10 to -6 dBFS; layers with VO gaps | 2 |
| Designed FX | Whooshes, risers, braams, sub drops, glitches | peaks -12 to -6 dBFS | 2-3 |
| Foley | Human-motion sounds (cloth, steps, handling) | -30 to -20 LUFS-S beneath VO | 3 |
| Music | Score/bed/stinger | -24 to -18 LUFS-S under VO; up to -14 in gaps | 3 |
| Ambience / room tone | Continuous bed (city, office, air) | -40 to -32 LUFS-S | 4 |

Practical rule: **frequency slotting.** VO occupies 100 Hz-8 kHz with core intelligibility 1-4 kHz. Cut music at 1-4 kHz by 2-4 dB (a broad "pocket" EQ) rather than only turning the entire bed down. Whooshes live 1-10 kHz; sub drops 30-60 Hz; impacts 40-200 Hz body + 2-5 kHz click. [M]

---

## 3. Voice-Over

### 3.1 Performance direction vocabulary (for prompts to AI TTS and human VO directors)
- **Pace:** "conversational 150 WPM", "brisk/urgent 170-190 WPM", "measured/authoritative 125-145 WPM", "intimate/slow 110-130 WPM".
- **Energy:** "bright, smiling" (smile in voice raises formants; audible even in audio), "low and warm", "confident and punchy", "hushed/ASMR close", "documentary gravitas".
- **Emphasis:** one stressed word per phrase; stress the new information; drop pitch at sentence end for finality, hold it up for continuation.
- **Pauses:** comma ~ 150-250 ms; sentence end ~ 350-600 ms; paragraph/beat ~ 700-1,200 ms; dramatic pause 1.2-2.0 s. Insert extra pause before a reveal number.
- **Direction notes for humans:** "Talk to one person", "start slightly under the energy you want and lift", "downward inflection on declaratives", "land the last word", "don't sell, tell".

### 3.2 WPM by genre
| Genre | WPM (English) | Notes |
|---|---|---|
| Audiobook/long-form narration | 150-160 | Slightly slower for complex material |
| Corporate explainer / e-learning | 140-160 | 130-150 for technical |
| Social short-form (TikTok/Reels/Shorts) | 160-190 | Fast, punchy, captions on screen |
| Commercial (30 s) | 150-175 (about 75-80 words/30 s) | Reserve 2 s for sting/logo |
| Documentary | 130-150 | Pauses carry weight |
| Trailer / hype | 120-150 w/ long pauses | Low pitch, pause-heavy |
| Meditation / ASMR | 90-120 | |
| News | 160-180 | |
Arabic: MSA narration ~ 110-140 words/min (words are longer morphologically; in syllables per second terms it matches English ~ 4-5 syll/s). Gulf conversational pace 140-170 words/min. Estimate duration from syllable count when budgeting: ~ 4.5 syllables/s for explainer pace. [M]

Word-budget formula: words = WPM x (seconds / 60) x 0.93 (to leave pauses). 60 s at 150 WPM -> about 140 words.

### 3.3 Human recording basics (when owner records)
- Mic: large-diaphragm condenser or dynamic (Shure SM7B, Rode PodMic, Electro-Voice RE20) 10-15 cm (4-6 in) from mouth, off-axis 15-30 degrees to dodge plosives, pop filter 5-8 cm out.
- Room: soft furnishings, blankets; record 48 kHz / 24-bit; peaks around -12 to -6 dBFS; no input clipping; 10 s room-tone capture at start.
- Take discipline: slate, 2-3 takes per paragraph, sentence-level punch-ins; leave 1 s handles.
- Gain staging: average speech about -24 to -18 dBFS RMS pre-processing. [H]

### 3.4 AI TTS state of the art (December 2026)

**Caveat.** The AI TTS market moves monthly. The table summarizes what was verifiable by fetch/search in Dec 2026 plus prior knowledge; unverified items are marked.

| Provider / model | English | Arabic MSA | Arabic Gulf/Saudi dialect | Emotion/style control | Cloning | Timestamps | Notes / pricing (verify) |
|---|---|---|---|---|---|---|---|
| **ElevenLabs Eleven v3 / Eleven v4** | Top-tier expressive [H] | Good, natural [M] | Passable; best done via cloned/designed dialect voice from native sample [M] | **Inline audio tags** ([whispers], [laughs], [excited], [sighs], [softly]); v4 pitched as "fastest and most emotive"; multi-speaker dialogue; 70+ (v3)/90+ (v4) languages including Arabic; 5,000-char request limit shown on v4 page [M] | Instant (1 min sample) + Professional (30+ min) | `/v1/text-to-speech/{voice_id}/with-timestamps` char-level alignment [H] | Plans (Dec 2026 page): Free 10k credits, Starter $6/mo, Creator $22/mo, Pro $99/mo; extra-usage per-minute ~ $0.17-0.36; API v3 listed ~ $40 per 1M chars via Vercel gateway (promo ended Nov 9, 2026) — sources conflict, confirm [L-M] |
| **ElevenLabs Multilingual v2 / Flash v2.5 / Turbo** | Very good, stable | Good | Fair | Stability/similarity/style sliders, no tags | Yes | Yes | Flash ~ 75-100 ms latency; half credit cost; use for drafts and real-time |
| **OpenAI gpt-4o-mini-tts (and realtime voices)** | Very good; `instructions` field steers tone/accent/pace | Good MSA, some dialect via instruction [M] | Fair | Natural-language "instructions" | No public cloning (custom voices limited to approved) | No native alignment; use Whisper/forced alignment afterwards | ~ $0.60/1M input text tokens + $12/1M audio output tokens (about $0.015/min) [M—check] |
| **Google Gemini TTS (2.5 Flash/Pro TTS)** | Very good; 30 voices (Kore, Charon, Zephyr...) | Arabic (Egypt) ar-EG listed GA [H]; 24 languages | Egyptian-leaning; Gulf not a listed locale [M] | Natural-language style prompts: accent, pace, tone, emotion [H]; multi-speaker | No | None native | Pro TTS for audiobooks/podcasts; Flash for low latency; token-based pricing |
| **Microsoft Azure Neural / HD voices** | Excellent, SSML-rich | ar-SA Hamed (M), Zariyah (F); ar-AE Hamdan (M), Fatima (F); ar-EG Salma/Shakir; ar-KW, ar-QA, ar-BH etc. exist [H]; diacritics handling improved (2024 post) [H] | Regional locales exist but speech is MSA-flavored with local accent [M] | SSML styles (limited for Arabic), prosody, break, say-as; viseme + word-boundary events [H] | Custom Neural Voice (gated) | **Word boundary events** (offset ms) [H] | ~ $15/1M chars neural; HD higher; free tier 0.5M chars/mo |
| **Fish Audio (S1/OpenAudio family)** | Very good, cheap | Supported [M] | Community voices incl. Arabic; quality varies [L] | Emotion markers `(excited)` etc. | Fast cloning from 10-30 s | Limited | Cheap per-char; strong for cloning experiments |
| **Cartesia Sonic (3)** | Excellent low-latency | Arabic support added in later Sonic releases [L] | Unknown | Speed/emotion controls | Instant cloning | Word timestamps in streaming | Best for real-time agents; ~ 90 ms |
| **Hume Octave** | Strong emotional acting; voice design by prompt | Limited [L] | No | Describe-the-voice prompts, acting instructions | Yes | Partial | Good for "performance" English |
| **MiniMax Speech (02/HD)** | Very good | Arabic supported [M] | Reasonable reports [L] | Emotion param | Yes | Subtitles output | Cheap, strong multilingual |
| **Open-source: Habibi-TTS (arXiv 2601.13802, Jan 2026)** | — | Yes | **Unified dialectal Arabic incl. Najdi, Hijazi, Khaliji; authors claim it beats a leading commercial system on six dialect test sets** [M — authors' claim] | Reference-audio prompting | Zero-shot via reference clip | Via forced alignment | Open weights; NAMAA-Saudi-TTS-V2 (MIT) is a Najdi fine-tune [M] |
| **Open-source: F5-TTS, XTTS-v2 (Coqui, community-maintained), Chatterbox (Resemble), Kokoro-82M, Orpheus, Dia** | Chatterbox/Kokoro/F5 are good for English; Chatterbox has emotion-exaggeration slider | XTTS-v2 supports Arabic (quality mediocre); F5 community Arabic fine-tunes | Poor-fair unless fine-tuned | Varies | Zero-shot cloning (F5, XTTS, Chatterbox) | Via forced alignment (WhisperX/MFA) | Free; self-host GPU; license check (XTTS: CPML non-commercial unless licensed) |

**Recommendation matrix**
- English hero VO: ElevenLabs v3/v4 (expressive) or Multilingual v2 (stable). Backup: OpenAI gpt-4o-mini-tts with instructions; Gemini Pro TTS.
- Arabic MSA narration (news, explainers): ElevenLabs v3 (cloned or library Arabic voice) or Azure ar-SA/ar-AE Neural/HD; compare 2 samples blind.
- Arabic Gulf conversational/dialect: (1) ElevenLabs Instant/Professional voice clone from a native Khaleeji speaker's consented sample, then run text *written in dialect orthography* (not MSA); (2) Habibi-TTS or NAMAA Saudi fine-tune self-hosted; (3) hire human. Always have a native speaker approve. [M]
- Real-time/interactive: Cartesia Sonic, ElevenLabs Flash.
- Cheap bulk drafts: Kokoro, Flash v2.5, Fish.

### 3.5 Controlling ElevenLabs output
**Settings (Multilingual v2 / Flash):**
- Stability: 0.35-0.50 for expressive storytelling; 0.55-0.70 for steady corporate; <0.30 gets erratic. 
- Similarity boost: 0.70-0.85 (higher can reproduce artifacts from poor reference).
- Style exaggeration: 0.0-0.25 (above 0.4 slows and destabilizes); Speaker boost on for clones.
- Speed: 0.9-1.1 (the API permits 0.7-1.2); prefer adjusting the script to speeding artificially.
**Eleven v3/v4:** stability is a discrete "Creative / Natural / Robust" setting. **Creative** gives most tag responsiveness, but hallucinates; **Natural** balanced default; **Robust** most consistent but least responsive to tags. Use Natural for production, Creative for hero lines with regeneration. [M]
**Audio tags (v3/v4):** place right before the phrase they modify. Examples: `[excited] We just hit one million users!`, `[whispers] But here is the secret.`, `[sighs]`, `[laughs]`, `[pause]`/ellipses `...` for pause, `[sarcastic]`, `[curious]`, `[short pause]`, `[long pause]`. Tags are billed as input characters [M]. Don't stack more than 2 tags per sentence. Capitalization and punctuation (!, ?, ...) also steer prosody. Tags work best when the cloned voice's reference sample has comparable emotion range; flat reference -> flat tags. Voices designed for narration may ignore [laughs].
**Avoid robotic delivery:**
1. Write for the ear: contractions, short sentences (8-16 words), varied length, rhetorical questions.
2. Use punctuation as direction: commas for micro-pauses, em dashes for pivots, ellipses for trailing, line breaks between beats.
3. Generate per sentence-group of 1-3 sentences, then assemble with controlled gaps; regenerate the weak line rather than the whole script.
4. Provide previous_text/next_text (ElevenLabs request-stitching params) or `previous_request_ids` so prosody continues across chunks. [H]
5. Normalize numbers/units to spoken words ("twenty twenty-six", "ثلاثة ملايين").
6. Add 3-8% random WPM variation between paragraphs only via script, not time-stretch; if time-stretching, stay within 0.92-1.08 (rubberband / ffmpeg `atempo`).
7. Don't over-process: AI TTS does not need strong compression; limit to 2-4 dB GR.
8. A/B test 2-3 takes (seed variation) and choose; lock the voice, model, seed, and settings in the project manifest for consistency.

### 3.6 Pronunciation, SSML, tashkeel
- **ElevenLabs pronunciation dictionaries**: upload PLS (.pls) with `<lexeme><grapheme>` and `<phoneme>` (IPA) or `<alias>` entries; attach via `pronunciation_dictionary_locators` (max 3 per request). Phoneme tags work on v2/Turbo/Flash but are **not supported on v3**, where you use aliases, phonetic respelling, or tags. [M]
- **SSML**: Azure and Google support full SSML (`<break time="400ms"/>`, `<prosody rate="-5%" pitch="+2st">`, `<say-as interpret-as="cardinal">`, `<sub alias="">`, `<phoneme alphabet="ipa">`). ElevenLabs supports `<break time="1.0s" />` (max 3 s) and phoneme tags on older models; many `<break>` tags in one request can destabilize.
- **Arabic tashkeel (diacritics):**
  - Fully diacritized text reduces mispronunciation of homographs (e.g., كَتَبَ vs كُتُب) and proper nouns; over-diacritizing (every letter) can sound stilted on some engines. Strategy: **auto-diacritize (Mishkal, CAMeL Tools, Farasa, or an LLM) then spot-fix ambiguous words, names, and numbers; keep sukun/shadda where needed.** Azure improved Arabic pronunciation with diacritic handling (Dec 2024) so MSA input works with or without tashkeel; ElevenLabs reads undiacritized MSA well but benefits on rare words. [M]
  - For **Gulf dialect**: write in dialect orthography (e.g., "شلونك", "وش تبي", "ابغى", "زين", "يالله"), do NOT diacritize heavily; use phonetic spelling for sounds like ج as /y/ (Gulf) only if the engine supports; test per word. Mixed English brand names: spell in Latin script inside Arabic text and check; if mispronounced, use Arabic transliteration alias.
  - Numbers: write Arabic-Indic or Western digits? Many engines read Western digits in Arabic context in MSA fine; safest is writing numbers out as words.
  - Remove tatweel (ـ), normalize alef variants, strip emoji, split bidi markers.
- **Names/acronyms:** use dictionary aliases ("ChatGPT" -> "شات جي بي تي").

### 3.7 Chunking long scripts
- Chunk at paragraph/sentence boundaries to <= 800-1,500 characters for v2 stability, up to 3,000-5,000 for v3/v4 (request limit varies; check). Always chunk on a *full stop*, never mid-clause.
- Use previous/next text conditioning or request IDs for continuity; keep the same voice settings and seed.
- Normalize loudness of each chunk to a common target (-20 LUFS) before concatenation; join with crossfades of 5-15 ms and inserted silence per punctuation plan (see 3.1).
- Cache by hash(text+voice+settings+model); re-render only changed chunks.

### 3.8 Timestamps / alignment for captions and animation
- ElevenLabs `with-timestamps` returns `alignment` {characters[], character_start_times_seconds[], character_end_times_seconds[]} -> group into words by spaces. Arabic works at character level; join by whitespace; mind combining marks.
- Azure: `WordBoundary` events (audio_offset in 100-ns ticks, duration, text) and `Viseme` events (for mouth shapes). Use ticks / 10,000,000 = seconds.
- Providers without alignment: run forced alignment — **WhisperX** (word-level timestamps via wav2vec2 alignment; has Arabic aligner model), **Montreal Forced Aligner** (needs Arabic dictionary), or **stable-ts**. Accuracy typically +/-30-60 ms. 
- Snap caption/animation triggers to **frame boundaries** (round to nearest 1/fps). Caption cue lead: show text 2-4 frames (~ 80-130 ms @30 fps) before audio onset for natural reading; keyword-highlight on word start time exactly.
- Output both SRT/VTT and a JSON word-timing file for motion-graphics code (Remotion/After Effects).

### 3.9 Voice cloning etiquette & safety
Only clone with documented consent; ElevenLabs requires verification for Professional clones; keep a consent record in the manifest. Don't clone public figures or religious scholars. [H]

---

## 4. VO Processing Chain (exact settings)

Order and typical values for a human or AI voice (English/Arabic similar). [M]

| # | Stage | Setting |
|---|---|---|
| 1 | Trim/clean | Remove breaths > -30 dB below speech peak or reduce by 6-10 dB (don't delete all); crossfade 5 ms; fix clicks |
| 2 | High-pass | 80 Hz, 12 dB/oct (male 70-80 Hz; female 90-100 Hz); for AI TTS 60-80 Hz |
| 3 | Denoise | Only human recordings: RNNoise / `afftdn=nr=12:nf=-50` or noise-profile gating; 6-12 dB reduction max; avoid artifacts |
| 4 | Subtractive EQ | Bell -2 to -3 dB at 200-300 Hz (Q 1.0-1.5) for mud; -2 dB at 400-500 Hz if boxy; notch hum 50/60 Hz if present |
| 5 | Compressor 1 (leveling) | Ratio 3:1, attack 10-20 ms, release 80-150 ms (auto), threshold for 3-6 dB GR on peaks, soft knee 6 dB, makeup to -18 LUFS-S |
| 6 | De-esser | Centre 6-8 kHz (female 7-9 kHz; Arabic has strong /s/, /sh/, /x/ - check 4-8 kHz), 3-6 dB reduction, only on sibilant |
| 7 | Presence EQ | +2 dB bell at 3-4 kHz (Q 1); +1.5 to +3 dB high shelf at 10 kHz for air (only if clean); optional +1 dB at 120 Hz for warmth |
| 8 | Optional parallel/saturation | Subtle tape/tube 5-10% for AI voices to add harmonic "life" |
| 9 | Compressor 2 (peak) / Limiter | Limiter ceiling -1.0 dBTP, lookahead 5 ms, release 50-100 ms, 1-3 dB GR |
| 10 | Loudness | Normalize VO stem to -16 to -18 LUFS-S before mixing |
| 11 | Reverb (optional) | Short room/plate 0.3-0.6 s decay, pre-delay 10-20 ms, 8-12% wet; high-cut reverb return at 6 kHz, low-cut 200 Hz |

### 4.1 ffmpeg filter-chain equivalent
```bash
ffmpeg -y -i vo_raw.wav -af "\
highpass=f=80:poles=2,\
afftdn=nr=10:nf=-50:tn=1,\
equalizer=f=250:t=q:w=1.2:g=-2.5,\
equalizer=f=3500:t=q:w=1.0:g=2,\
acompressor=threshold=-20dB:ratio=3:attack=15:release=120:makeup=4:knee=6,\
deesser=i=0.4:m=0.5:f=0.5,\
treble=g=1.5:f=10000:t=s,\
alimiter=limit=0.89:attack=5:release=60:level=disabled" \
-ar 48000 -c:a pcm_s24le vo_clean.wav
```
Notes: `acompressor` threshold is linear 0-1 in older builds (use `threshold=0.1` ~ -20 dB if the dB suffix errors); `alimiter limit=0.89` approx -1 dBFS (sample peak; follow with true-peak check). `deesser` is ffmpeg >= 5.0 (`i` intensity, `f` frequency 0-1 normalized).

### 4.2 Python (pedalboard) recipe
```python
# pip install pedalboard soundfile numpy pyloudnorm
from pedalboard import (Pedalboard, HighpassFilter, PeakFilter, HighShelfFilter,
                        Compressor, Limiter, Gain, NoiseGate, Reverb)
from pedalboard.io import AudioFile
import pyloudnorm as pyln, numpy as np

def process_vo(inp, outp, target_lufs=-17.0):
    with AudioFile(inp) as f:
        audio = f.read(f.frames); sr = f.samplerate
    board = Pedalboard([
        HighpassFilter(cutoff_frequency_hz=80),
        NoiseGate(threshold_db=-55, ratio=1.5, attack_ms=2, release_ms=150),  # human mics only
        PeakFilter(cutoff_frequency_hz=250, gain_db=-2.5, q=1.2),
        Compressor(threshold_db=-20, ratio=3.0, attack_ms=15, release_ms=120),
        PeakFilter(cutoff_frequency_hz=3500, gain_db=2.0, q=1.0),
        HighShelfFilter(cutoff_frequency_hz=10000, gain_db=1.5),
        Limiter(threshold_db=-1.5, release_ms=60),
    ])
    y = board(audio, sr)                       # shape (channels, samples)
    meter = pyln.Meter(sr)                     # BS.1770-4
    loud = meter.integrated_loudness(y.T)
    y = y * 10 ** ((target_lufs - loud) / 20)
    y = np.clip(y, -0.98, 0.98)
    with AudioFile(outp, "w", sr, y.shape[0]) as o:
        o.write(y)
```
(Pedalboard has no dedicated de-esser; use a `PeakFilter` dynamic via split-band compressor, or call ffmpeg `deesser`, or a VST3 de-esser loaded via `pedalboard.load_plugin`.)

---

## 5. Music

### 5.1 Choosing music by emotion/genre/BPM
| Intent | Genre / instrumentation | BPM | Key/mode | Mix notes |
|---|---|---|---|---|
| Corporate / explainer, optimistic | Light pop-electronic, plucks, soft kick, claps | 100-120 | major | sparse mids so VO sits |
| Tech / SaaS | Minimal electronic, pulses, arps | 110-128 | minor/major ambiguous | ducked 6 dB |
| Product launch / hype | Cinematic electronic, big drums, risers | 120-140 | minor | big build, drop |
| Emotional / charity | Piano + strings, ambient pad | 60-80 | minor | long swells, no drums |
| Luxury / real-estate | Slow deep house, lounge, ambient | 90-110 | any | warm, wide pads |
| Gaming / energetic social | Trap, drum & bass, phonk | 130-175 (or 65-88 half-time) | minor | high-energy, loud |
| Documentary / history | Orchestral, textures, hybrid | 70-100 | minor | pad + sparse motif |
| Kids / playful | Ukulele, marimba, whistle | 110-130 | major | bright |
| Arabic cultural/Gulf feel | Oud, qanun, nay, riq/daf, tabla/darbuka; maqam Hijaz/Nahawand/Bayati | 80-110 (maqsum 4/4 ~ 90-100; saudi khaleeji 6/8 ~ 100-120) | maqam | check cultural fit; avoid cliché "Arabian nights" |
| Religious/respectful | Vocal-only nasheed-style, ambient pad w/o instruments, or daf | 60-90 | - | see 8.3 |

Match BPM to the cut rhythm: choose BPM so that beat length divides the average shot length. At 120 BPM, one beat = 0.5 s = 15 frames @30 fps (12 @24); a bar of 4/4 = 2.0 s. Cuts landing on beats or bar downbeats feel intentional. [M]

### 5.2 Structure and editing music to picture
- Typical cue: **intro (2-4 bars) -> build -> drop/main -> breakdown -> outro/tail.** Place the hook/drop at the reveal; the outro on the CTA/logo.
- Editing recipe: (1) identify hit points (scene changes, reveal, CTA); (2) choose loop points at bar boundaries (zero-crossings, same phase); (3) cut on downbeats with 10-50 ms crossfade, or 1-2 bar equal-power crossfade for sustained music; (4) end with a natural tail or a manufactured ending: last downbeat + reverb tail + 1-2 s fade; (5) avoid fading music on a high note in the middle of a phrase.
- **Fades:** in 0.3-1.5 s; out 1-3 s (logo end 2-4 s with exponential/log curve); never a linear fade over < 0.5 s.
- **Beat detection:** use librosa `beat_track` / madmom for downbeats; align cuts using the snap-to-beat function (see 12.4).
- **Stems:** request/export stems (drums, bass, harmony, melody) from Suno/ElevenLabs/Udio-style tools, or split with Demucs (htdemucs_ft) / Moises. Use stems to remove the melody during VO (keep pads), or the drums during a quiet beat. 
- **Music arcs mirror story arcs:** Hook (high energy or intriguing minimal) -> problem (tension: lower, filtered, minor, no drums) -> turning point (silence/stop-time 0.3-1 s) -> solution (open up: full drums, major lift/modulation) -> CTA (resolve, hold on tonic). Increase energy by at most +3 dB LUFS and 1 layer per section; reduce high-pass-filtered music (500 Hz HPF) for "tension in the dark".

### 5.3 Ducking under VO
- **Static balance first:** with VO at about -16 LUFS-S, set the music bed alone at about -26 LUFS-S so that music-under-VO sits 10-12 LU below the voice (before ducking adds 4-8 dB more during speech). Use ears: you must be able to understand VO on phone speakers.
- **Dynamic ducking (sidechain):** reduce music 4-8 dB while VO is present; attack 20-60 ms (fast enough to not mask first syllable; use lookahead 50-100 ms by delaying music), hold 100-200 ms, release 400-800 ms (use 600 ms for smoothness), ratio 4:1-8:1, threshold set so VO triggers but breaths don't. Smooth envelopes beat gated pumping.
- **Spectral ducking:** a dynamic EQ cutting music 3-5 dB at 1-4 kHz on VO (better than broadband ducking; preserves energy and avoids audible pumping).
- ffmpeg: see 10.2 (`sidechaincompress=threshold=0.04:ratio=8:attack=30:release=600:makeup=1`).
- For instrumentals with vocals (songs), duck 8-12 dB or avoid entirely under VO. Never put lyric music under speech in the same language.

### 5.4 AI music generation (state as of Dec 2026)
| Tool | Quality | Prompt control | Stems | Commercial status | Notes (price/date — verify) |
|---|---|---|---|---|---|
| **ElevenLabs Music (Eleven Music v1, API since 2025)** | Good, clean, instrumentals + vocals, multi-language | Text prompt + composition plans (sections with durations, styles) | Not full stems [L] | **Trained on licensed data (labels/publishers partnerships); commercial rights per plan via a "Music Commercial Rights Table"; self-serve generally covers online/offline commercial use except film, TV, radio, studio games; Enterprise broader.** Terms updated Oct 9, 2026 [M]. Prohibits artist names/song titles/lyrics as inputs. | Credits shared with plan; API available |
| **Suno (v4.5 / v5 era)** | Highest "hit-song" polish, strong vocals; instrumentals less consistent | Style tags + lyrics, persona, extend, cover; stems export (up to 12 stems on paid) [M] | Yes | After Nov 2025 Warner settlement: Suno to launch "new, more advanced and licensed models" and phase out current ones; downloads limited to paid accounts; Universal/Sony status unresolved in sources I found. Paid plans historically grant commercial rights for songs made while subscribed; free-tier outputs are non-commercial. **Verify current ToS and whether licensed models shipped.** [M-L] | Pro ~$10-24/mo historically |
| **Udio** | Strong, high fidelity; vocals great | Prompt + lyrics, inpainting/remix | Stems | UMG and WMG settlements (Oct-Nov 2025): pivot to a licensed walled-garden platform; **downloads disabled/restricted** — this was a user outcry; practical use for external video is limited [M] | Re-check; do not plan around Udio exports |
| **Stable Audio 2.5 (Stability)** | Good for instrumentals, loops, sound design; trained on licensed (AudioSparx) data; up to ~3 min | Text prompt, audio-to-audio, inpainting | No | Licensed-data; commercial per Stability license (check revenue thresholds) | API available; good for stingers/beds [M] |
| **Google Lyria 2 / Lyria RealTime (Vertex/AI Studio)** | Good instrumentals; 30 s clips (Lyria 2) | Text | No | Commercial via Google Cloud terms, SynthID watermark | Check availability |
| **MusicGen / Stable Audio Open / ACE-Step / YuE (open-source)** | Lower fidelity but free, local | Text/melody conditioning | No | MusicGen weights CC-BY-NC (non-commercial); Stable Audio Open has its own license; ACE-Step Apache-2.0 [M] | For prototyping only unless license verified |
| **Mubert / Soundraw / AIVA / Beatoven.ai** | Production-music style AI, license-friendly | Mood/genre sliders | Some | Built for commercial use with license certificates | Good for safe loops; less "wow" |

**Prompt template (instrumental bed):**
`[genre/mood], [BPM] BPM, [key], [instrumentation: 3-5 items], [structure: 4-bar intro, build, main groove, 4-bar outro], no vocals, clean ending/natural tail, mix: sparse mid-range to leave space for voiceover, dynamic range moderate, 60 seconds`
Example: `Uplifting corporate electronic, 112 BPM, C major, soft plucks, warm pad, light claps, subtle bass, 4-bar intro then build to full groove, no vocals, sparse mids for voiceover, 45 s with natural ending.`
Tips: request multiple durations (15/30/60 s) or "stinger" variants; specify "no vocals" and "no melody lead" for beds; generate 4-6 candidates, select by spectral balance and ending; add negative/avoid text where supported ("no drums, no brass"); for Arabic cultural: "oud and riq, maqam Nahawand, restrained, modern cinematic, no vocals". Verify output isn't an obvious sound-alike of a known song (Content ID risk, see 5.6).

### 5.5 Libraries
| Library | Model | Notes |
|---|---|---|
| **Artlist** | Subscription (≈ $9.99-$16.60/mo annual, unlimited downloads; perpetual license to projects made during subscription), YouTube whitelisting via channel claim form; also now resells AI voice (ElevenLabs v3) | Strong cinematic/indie catalog [M] |
| **Epidemic Sound** | Subscription (Personal ≈ $9.99-$14.99; Commercial ≈ $19-$49+/mo); per-channel YouTube/social connection; stems and SFX included; has Arabic/MENA content | Covered while subscribed; content published stays safe if channel connected [M] |
| **Musicbed** | Per-project licensing (premium indie/sync tracks) $ hundreds+; or Pro subscription | Best for brand/film; costlier [M] |
| **Pond5 / AudioJungle / Soundstripe / Uppbeat / YouTube Audio Library** | per-track or subscription / free | Uppbeat and YouTube Audio Library free tiers with attribution rules |

### 5.6 Content ID pitfalls
- Libraries register tracks in Content ID; videos using them can receive **claims** unless the channel is whitelisted/connected. Always keep the license PDF/ID and use the library's claim-release form.
- Recycled tracks across many channels can trigger **duplicate claims**; whitelist both.
- AI-generated music has been wrongly claimed (ID systems matching generic loops) and, separately, AI tracks that echo copyrighted melodies risk legitimate claims. Mitigation: avoid prompting with artist/title references; generate fresh; keep generation logs and timestamps.
- Beware **third-party "claim" distributors** registering AI music in Content ID — avoid distributing AI tracks via aggregator Content ID services you also use in videos.
- YouTube monetization: a claim usually re-routes ad revenue, not a strike; but strikes accrue for unlicensed music takedowns. [H]
- Instagram/Facebook: Meta Sound Collection for business accounts; commercial accounts cannot use popular commercial music. TikTok: Commercial Music Library for business accounts. [H]

---

## 6. Sound Effects (SFX)

### 6.1 Taxonomy for motion graphics
| Type | Function | Length | Spectral character | Typical level (peak dBFS) |
|---|---|---|---|---|
| **Whoosh / swish** | Movement of object/transition/wipe | 150-600 ms (swish 80-250 ms; long whoosh 0.6-1.2 s) | noise sweep 500 Hz-8 kHz | -12 to -8 |
| **Riser / sweep up** | Build tension before reveal/cut | 1-4 s (bar-synced) | rising pitched/noisy 200 Hz-10 kHz | -14 to -10, rising 6-10 dB |
| **Downer / reverse** | Release | 0.5-2 s | falling | -14 |
| **Impact / hit / boom** | Emphasis at reveal, text slam, logo | 0.5-2.5 s incl. tail | body 40-120 Hz + transient 2-5 kHz | -8 to -4 |
| **Sub drop** | Low-end weight under impact | 0.8-2 s | 30-60 Hz sine fall | -10 (don't exceed headroom; check small speakers) |
| **Braam** | Cinematic trailer blast | 1-3 s | brass/synth low-mid | -6 |
| **UI click / tick / tap** | Interface interaction | 20-120 ms | 1-6 kHz | -18 to -12 |
| **Pop / bubble** | Element appears | 50-200 ms | 500 Hz-3 kHz | -16 to -12 |
| **Glitch / digital stutter** | Tech/error transitions | 100-500 ms | broadband bit-crushed | -14 to -10 |
| **Reverse cymbal** | Pre-impact swell | 1-3 s | high-freq noise swell | -16 -> peak at hit |
| **Sparkle/shimmer, chime** | Success/positive | 0.3-1.5 s | 2-10 kHz | -16 |
| **Cash/notification/ping** | Pay-off | 0.2-1 s | | -14 |
| **Foley** | cloth, footsteps, typing | varies | | -30 to -20 LUFS-S |
| **Ambience** | room tone/air/city | continuous | | -40 to -32 LUFS-S |

### 6.2 Placement rules with frame timings (assume 30 fps; 1 frame = 33.3 ms; at 24 fps = 41.7 ms; 25 fps = 40 ms; 60 fps = 16.7 ms)
1. **Hit/impact:** transient exactly on the frame of visual impact (frame 0). Acoustic perceptual sync tolerance: audio may lead video by up to ~45 ms and lag by ~125 ms (ITU-R BT.1359) before noticed; so aim at 0 to -1 frame lead (sound 0-33 ms early feels tighter). [H]
2. **Whoosh:** peak (loudest point) aligned to the **midpoint of the transition/motion**, or to the moment the object is fastest. Whoosh onset begins 3-8 frames before peak for a 0.3 s whoosh. For wipe transitions: start 4-6 frames before the cut; peak at cut; tail 6-10 frames over next scene. Pitch the whoosh up for moves up/right, down for down/left (optional).
3. **Riser:** end exactly **at the cut/hit frame** (riser's last sample = frame before hit; hit on frame). Length = n beats. Add a 1-3 frame gap of silence (or lowpass-ducked music) immediately before the hit for "inhale" (dropout 50-120 ms) — dramatic. 
4. **Reverse cymbal / reverse reverb:** peak ends 0-2 frames before the impact so the impact's first transient is clean.
5. **UI click:** on the frame the button depresses or element snaps into place; hover sounds 1 frame before. Use 1-3 pitch variations (+/-2 semitone) to avoid machine-gun repetition.
6. **Text reveals:** typing ticks synced per character at reading speed (average 40-80 ms per char; for fast text use every 2nd-3rd char); a pop on the first word, swoosh for slide-in, soft tick at settle.
7. **Counter/number roll:** ticking loop with pitch rising with value, final hit on the last number frame.
8. **Cut-on-action:** sound the cut with a 2-4 frame "L-cut" or "J-cut" (audio leads/lags picture) for smoothness (see 7).
9. **Sub drop:** begin on hit frame, 30-60 Hz, 1-1.5 s decay; high-pass music underneath at 120 Hz for 1 s to avoid mud (side-stepping).
10. **Layering a hit:** (a) low body (sub/boom), (b) mid thump/slam, (c) high transient/crack, (d) optional tail/reverb. Offsets: layers aligned within +/-5 ms; high-pass the mid layer at 100 Hz, the transient at 2 kHz; low-pass the sub at 120 Hz. Phase check: sum to mono, ensure no loss > 3 dB.
11. **Variation:** two to four variants per SFX type; random pitch +/-3% and level +/-1.5 dB; never repeat the identical sample twice in a row.
12. **Panning/stereo:** whooshes follow motion (L->R pan automation along the object's screen x); hits/UI center; ambience wide; keep VO and sub center.
13. **Ducking SFX against VO:** SFX peaks during speech at least 6-10 dB below VO peaks; place whoosh/hits in gaps between words (use alignment timestamps to find gaps > 150 ms).
14. **Density:** a motion-graphics explainer: ~ 1 SFX per 1.5-3 s average during active animation, with silence in between; at most 2 simultaneous distinct SFX; reserve the big impact (-6 dBFS) for 1-3 key moments. SFX fatigue if the same whoosh is used on every transition: rotate 4+ whooshes; alternate "no SFX" transitions (rely on music) every third cut.
15. **Reverb on SFX:** a shared short "room" reverb send (decay 0.4-0.8 s, 6-10% wet) glues SFX to music; long tail only on hits at scene ends.
16. **Ambience beds:** continuous at -40 to -32 LUFS-S; crossfade 12-24 frames (0.4-0.8 s) between scene ambiences; match bed to the scene's physical space; a low "room tone" in all VO gaps hides edits.

### 6.3 AI SFX generation and video-to-audio models
| Tool | Type | Strengths | Limits / notes |
|---|---|---|---|
| **ElevenLabs Sound Effects (v2)** | text -> SFX, up to 30 s, loopable option, 48 kHz | Excellent for specific one-shots, ambiences; prompt-influence param (0.3 default) | credits ~ 40/generation for auto duration; commercial per plan [M] |
| **MMAudio (CVPR 2025, open-source)** | video(+text) -> synchronized audio | Strong sync, 8 s clips by default; local GPU | Quality good for foley-like; not music; mono/stereo 44.1k variants |
| **HunyuanVideo-Foley (Tencent, 2025)** | video+text -> 48 kHz foley | High fidelity, multi-scene sync | heavy GPU; license check |
| **ThinkSound / Kling-Foley / Veo 3-style native audio / Sora 2 audio / Seedance & Wan 2.5 native audio** | video generators with synchronized audio | Quick drafts with sync | Not controllable; mix quality variable [L] |
| **Stable Audio Open / AudioLDM2 / Tango** | text->SFX | Free | Lower quality |
| **Freesound (CC0/CC-BY), Sonniss GDC bundles (royalty-free), Zapsplat, Epidemic SFX, Envato, Soundly/Boom Library packs** | libraries | Best for transients with known quality | CC-BY requires attribution; check per-file license |
Practice: for motion-graphic hits/whooshes, **library or layered-synth samples are still more reliable than AI one-shots**; use AI for ambiences, bespoke impacts, foley-like sounds and when a unique palette is needed. Normalize generated SFX to peak -6 dBFS, trim silence head to < 5 ms, fade tails 20-50 ms, then catalog with tags (type, length, peak-time offset) so the cue-sheet agent can align peaks (store `peak_offset_ms` per file).

---

## 7. Silence, Contrast, Sound Bridges, Audio-Led Transitions

- **Silence:** before a key reveal, drop music 0.3-0.8 s (cut to -inf on music bus with 20-40 ms fade, leave room tone), then hit. After the climactic line, hold 0.5-1.0 s of music tail/silence before the next section. Use "inhale" gaps of 2-4 frames before big hits.
- **Contrast:** dynamics (loud after quiet), timbre (dark -> bright), density (sparse -> full), stereo width (mono -> wide at the drop; narrow at tension), frequency (low-pass music at 1 kHz during tension then open to 20 kHz at release: a 2-beat filter sweep).
- **Sound bridge:** carry the previous scene's ambience or a musical sustain 12-24 frames over the cut into the next scene, or begin the next scene's sound before the picture cut (J-cut) 6-15 frames (0.2-0.5 s); an L-cut lets VO continue over the next visual 6-15 frames. Dialogue J-cut default: 8 frames @24-30 fps.
- **Audio-led transitions:** let a riser/whoosh set the cut time (cut on the riser's end), match pitch of a sweep to the next scene's key; use a "reverse reverb" of the last word into the next scene; the "record scratch/tape-stop" for comedic pivots (200-400 ms). 
- **Time-remap sound:** slow-mo moments pair with low-pass + pitch-down by 20-40% and a sub swell; freeze-frame with a hard muffle of music (lowpass at 800 Hz, 20 ms).
- **Mono-compat:** wide effects collapse on phones; check mono sum; keep VO center, sub mono.

---

## 8. Arabic-Language Audio Considerations

### 8.1 TTS quality by provider (Arabic) — summary [M]
- **MSA:** good in ElevenLabs (v3/v4/Multilingual v2), Azure Neural (ar-SA/ar-AE/ar-EG; strong diacritics handling), Google (Gemini TTS ar-EG, Cloud WaveNet/Neural2 Arabic), MiniMax. Good for news-style narration.
- **Gulf/Saudi dialect:** industry-wide gap. Azure ar-SA voices speak Saudi-accented MSA. ElevenLabs voice library includes Gulf voices (user-shared) and cloned voices can carry dialect phonology; text must be dialect-orthography. Open-source **Habibi-TTS** (arXiv Jan 2026; unified dialectal Arabic including Najdi/Hijazi/Khaliji) and NAMAA-Saudi-TTS-V2 (Najdi) are promising; run local or via HF. Arabic TTS arenas/benchmarks: SawtArabi (HUMAIN/SDAIA, Interspeech 2025), Navid's Arabic TTS Arena, Habibi's benchmark — consult for current ranking. [L-M]
- **Process:** (1) write dialect script with a native editor; (2) generate 3 candidate voices from 2 providers on a 30-second test paragraph; (3) native reviewer scores: dialect authenticity, pronunciation of loanwords, rhythm, emotion (1-5); (4) lock the voice; (5) human spot-check each final render. Keep English brand terms phonetically consistent.
- **Code-switching (Arabic+English):** supported by multilingual models; set the language code to Arabic and spell English terms in Latin; if mispronounced use alias in Arabic script.
- **Arabic-specific processing:** strong /s/ /ʃ/ /χ/ and pharyngeals; de-ess 5-8 kHz gently (2-4 dB); VO of Arabic often benefits from +1 dB at 2-3 kHz less than English because emphatic consonants carry intelligibility; test on phone speakers.
- **Direction:** Arabic reads right-to-left; for captions (RTL), ensure the caption renderer supports Arabic shaping (libass + HarfBuzz; Remotion with proper `direction: rtl`); sync words by timestamp but order RTL.

### 8.2 Music cultural fit
- Gulf/Saudi: khaleeji rhythm (6/8, 'ayyala, sameri, liwa), oud, mirwas/doff, tabl; maqam Hijaz (dramatic), Bayati (warm, spiritual), Rast (heroic/noble), Nahawand (soft/romantic), Saba (sad). For modern Saudi (Vision 2030-style) corporate: cinematic hybrid with subtle oud/qanun textures at 90-110 BPM; avoid generic "Aladdin" tropes.
- National Day / Founding Day: strong percussion + orchestral; use of recognised national melodies requires licensing.
- Tools: Arabic-focused libraries (Epidemic Sound MENA, Artlist Arabic collections, regional libraries — verify licensing individually) and prompts with maqam names for Suno/ElevenLabs Music (maqam adherence is weak; review by a musician).

### 8.3 Religious-content sensitivities
- Opinions on instrumental music differ among Muslim scholars and audiences; for Quran/hadith/Islamic educational content, Ramadan reverence, Hajj/Umrah, mosques, funerals, content for conservative audiences: **default to no musical instruments**.
- Offer three alternatives and ask the owner at brief time:
  1. **Ambience-only** (wind, desert, soft room tone, nature, water) with SFX restricted to non-musical sounds.
  2. **Vocal-only/nasheed-style** (a cappella, harmony vocals, optional **duff/daf** frame drum). Many accepted by conservative audiences. Use ElevenLabs Music/Suno with prompts "a cappella nasheed, male vocal harmonies, no instruments, no music, reverb hall, spiritual, 70 BPM" and an optional "daf only" variant; verify the generated result has no hidden instruments; consider lyric content carefully (avoid generating religious lyrics via AI without scholar review; use instrumental-vocalise "ooh/aah" or wordless).
  3. **Percussion-only** (daf, riq, hand claps, darbuka) for energetic content without melodic instruments.
- Never use music under Quran recitation; never AI-synthesize Quran/azan recitation or imitate a known reciter's voice; use licensed recordings with permission. Avoid sound effects with comedic tones over religious subjects. 
- Ramadan campaigns: soft, warm tone; iftar ambience (distant gathering, clinking) SFX; no loud hits.
- Keep a `music_policy` field per project: `none | ambience | vocal_only | percussion_only | instrumental_ok`.

---

## 9. Mixing

### 9.1 Target levels (working)
| Element | Level target |
|---|---|
| VO stem (processed) | -18 to -16 LUFS-S, peaks <= -3 dBFS |
| Music bed alone | about -26 to -22 LUFS-S (under VO), -20 to -16 in no-VO sections |
| SFX hits | peaks -10 to -4 dBFS; short-term loudness contribution low |
| Ambience | -40 to -32 LUFS-S |
| Master (pre-limiter) | integrated about -16 to -15 LUFS; limiter ceiling -1.0 dBTP; final integrated -14 |
| VO-to-music loudness difference during speech | >= 8 LU (comfortable 10-14) |
| LRA | 3-8 LU for social explainers; <= 15 for broadcast; <= 20 cinematic |
Rules of thumb: VO peaks about 6 dB above the loudest music peaks; check on phone speaker, laptop, earbuds, and a car sim. [M]

### 9.2 Panning/space
- VO: mono center (or dual-mono). Music: stereo, width 100-130%, low end < 120 Hz mono. SFX: placed by screen position; ambience wide stereo. Use mid/side EQ: cut S channel below 200 Hz.
- Reverb: shared "scene" reverb (small room 0.4-0.7 s) on VO 5-10% wet to blend with music (only if VO dry); music has its own hall 1.5-2.5 s; SFX plate 0.8 s. Pre-delay 15-30 ms on VO reverb to keep intelligibility. For intimate VO keep nearly dry.
- Stereo mix of mono VO: ensure no phase issues; do not use stereo widening on VO.

### 9.3 Loudness deliverables
| Platform / spec | Integrated | True peak | Notes | Conf. |
|---|---|---|---|---|
| **YouTube** | -14 LUFS (normalizes down if louder; does not boost quieter) | -1 dBTP (advised) | Master to -14 to -13 for fidelity; AAC/Opus re-encode needs headroom | H |
| **Spotify / podcasts on Spotify** | -14 LUFS (Normal), -11 (Loud), -19 (Quiet) | -1 dBTP (-2 for loud tracks) | Podcasts commonly -16 LUFS | H |
| **Apple Music / Sound Check; Apple Podcasts** | -16 LUFS (music), podcasts -16 +/-1 | -1 dBTP | | M |
| **TikTok / Instagram Reels / Facebook / X / LinkedIn** | about -14 LUFS (no official normalization; deliver -14 to -12) | -1 dBTP | Phone speaker playback; slightly hotter VO OK; avoid exceeding -12 | M |
| **EBU R128 (EU broadcast)** | -23 LUFS +/-0.5 (live +/-1) | -1 dBTP | LRA about 15-20 | H |
| **ATSC A/85 (US TV, CALM Act)** | -24 LKFS +/-2 (dialogue-gated) | -2 dBTP | | H |
| **ARIB TR-B32 (Japan)** | -24 LKFS | -1 dBTP | | H |
| **Netflix** | -27 LKFS +/-2 dialogue-gated (-24 for some) | -2 dBTP | 5.1/stereo, 24-bit 48 kHz WAV, LRA < 20 | H |
| **Cinema** | Not LUFS-based (Dolby: dialogue at 85 dBSPL reference) | | | M |
| **Amazon Prime / Disney+** | -24 (similar to ATSC A/85) | -2 | | M |
| **Saudi broadcast (GCAM/KSA TV)** | commonly follow EBU R128 (-23) [L] | -1 | Confirm per channel | L |
| **Audiobooks (ACX)** | RMS -23 to -18 dB, peak <= -3 dB, noise floor <= -60 dB RMS | -3 dBFS | | H |
Deliver social at -14 and keep a broadcast-compliant alt version at -23/-24 when needed.

### 9.4 Two-pass ffmpeg loudnorm
```bash
# Pass 1: measure
ffmpeg -hide_banner -i mix_premaster.wav -af loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json -f null - 2> measure.txt
# Pass 2: use measured values (replace with parsed numbers)
ffmpeg -y -i mix_premaster.wav -af "loudnorm=I=-14:TP=-1.0:LRA=11:\
measured_I=-17.8:measured_TP=-3.2:measured_LRA=6.4:measured_thresh=-28.3:offset=0.4:\
linear=true:print_format=summary" -ar 48000 -c:a pcm_s24le mix_final.wav
```
Caveats: loudnorm up-samples internally to 192 kHz so output may need `-ar 48000`; `linear=true` only works if the needed gain does not push TP over the limit (else it falls back to dynamic); for AAC delivery leave TP at -1.5 for codec overshoot; check after encoding. The `loudnorm` TP is not a brickwall limiter; follow with `alimiter=limit=0.89` if QA finds overs.

### 9.5 Measure/verify
```bash
ffmpeg -hide_banner -nostats -i final.wav -filter_complex ebur128=peak=true:framelog=quiet -f null - 2>&1 | tail -n 20
# Summary shows: I (integrated LUFS), LRA, True peak (dBFS)
# Short-term/momentary time series:
ffmpeg -i final.wav -af ebur128=metadata=1,ametadata=print:key=lavfi.r128.S:file=short_term.txt -f null -
# Clipping/peaks
ffmpeg -i final.wav -af astats=metadata=1:reset=1 -f null - 2>&1 | grep -E "Peak_level|Number of samples"
# Silence gaps
ffmpeg -i final.wav -af silencedetect=noise=-50dB:d=1.0 -f null - 2>&1 | grep silence
```

---

## 10. Code Recipes

### 10.1 ElevenLabs TTS with timestamps (Python, requests)
```python
import os, base64, json, requests

API = "https://api.elevenlabs.io/v1"
H = {"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"}

def tts_chunk(text, voice_id, model="eleven_v3", prev=None, nxt=None, lang=None, out="chunk.mp3"):
    body = {
        "text": text,
        "model_id": model,
        "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.0, "use_speaker_boost": True},
    }
    if prev: body["previous_text"] = prev        # not supported with v3 in some versions; remove if 400
    if nxt:  body["next_text"] = nxt
    if lang: body["language_code"] = lang        # "ar", "en"
    r = requests.post(f"{API}/text-to-speech/{voice_id}/with-timestamps?output_format=mp3_44100_128",
                      headers=H, json=body, timeout=180)
    r.raise_for_status()
    j = r.json()
    open(out, "wb").write(base64.b64decode(j["audio_base64"]))
    return j["alignment"]            # characters, character_start_times_seconds, character_end_times_seconds

def words_from_alignment(al, t0=0.0):
    words, cur, s, e = [], "", None, None
    for ch, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch.isspace():
            if cur: words.append({"w": cur, "start": t0 + s, "end": t0 + e}); cur, s = "", None
        else:
            if s is None: s = a
            cur += ch; e = b
    if cur: words.append({"w": cur, "start": t0 + s, "end": t0 + e})
    return words
```
Use `output_format=pcm_44100` or `wav` where available for lossless chain; verify model ID strings (`eleven_v3`, `eleven_multilingual_v2`, `eleven_flash_v2_5`; v4 ID per docs) before use.

### 10.2 Ducking and mixing in ffmpeg
```bash
# vo.wav (mono/stereo), music.wav, sfx_bus.wav (pre-rendered from cue sheet), amb.wav
ffmpeg -y -i vo.wav -i music.wav -i sfx_bus.wav -i amb.wav -filter_complex "\
[0:a]aformat=channel_layouts=stereo,asplit=2[vo][vo_sc];\
[1:a]volume=-24dB,aformat=channel_layouts=stereo[mus];\
[mus][vo_sc]sidechaincompress=threshold=0.03:ratio=6:attack=30:release=600:makeup=1[mus_d];\
[3:a]volume=-36dB[amb];\
[vo][mus_d][2:a][amb]amix=inputs=4:normalize=0:duration=longest,\
alimiter=limit=0.89[mix]" -map "[mix]" -ar 48000 -c:a pcm_s24le premaster.wav
```
`amix normalize=0` (ffmpeg >= 4.4) prevents automatic gain division. Sidechain threshold is linear (0.03 about -30 dBFS); tune so gain reduction on music is 4-8 dB during VO (verify with `astats` or by listening).

### 10.3 Pedalboard sidechain-style ducking via envelope (more control)
```python
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
def duck_envelope(vo, sr, depth_db=-6, attack=0.03, release=0.6, lookahead=0.06, thresh_db=-45):
    env = np.abs(vo if vo.ndim==1 else vo.mean(1))
    # smooth RMS ~ 20 ms
    w = int(sr*0.02); env = np.sqrt(np.convolve(env**2, np.ones(w)/w, mode="same"))
    active = (20*np.log10(env+1e-9) > thresh_db).astype(float)
    # hold: dilate 150 ms
    h = int(sr*0.15); active = np.convolve(active, np.ones(h), mode="same") > 0
    g = np.zeros_like(active, dtype=float); cur = 0.0
    a = np.exp(-1/(sr*attack)); r = np.exp(-1/(sr*release))
    for i, x in enumerate(active):               # (vectorize/numba for speed)
        cur = a*cur + (1-a) if x else r*cur
        g[i] = cur
    g = np.roll(g, -int(sr*lookahead))           # lookahead: duck begins before VO
    return 10 ** ((depth_db * g) / 20)           # gain curve 0..-6 dB
```
Apply `music *= gain[:, None]`.

### 10.4 Music edit to length and beat snap
```python
import librosa, numpy as np
y, sr = librosa.load("music.wav", sr=None, mono=False)
tempo, beats = librosa.beat.beat_track(y=librosa.to_mono(y), sr=sr, units="time")
def snap(t, beats): return float(beats[np.argmin(np.abs(beats - t))])
# snap cut times to beats
cuts = [3.2, 7.9, 12.4]
snapped = [snap(t, beats) for t in cuts]
```
Fit to duration: choose a track with a natural ending near target length; otherwise loop at bar boundaries (`beats[::4]` downbeat guess) with 1/4-note crossfade, apply a final 2 s exponential fade (`afade=t=out:st=T-2:d=2:curve=exp`), or ffmpeg `atempo` within +/-4% (tempo change rarely audible) to hit exact length. Pitch-preserving stretch beyond 6% sounds artifacted.

### 10.5 SFX cue sheet from edit decisions (EDL/JSON -> placement)
```python
import json, numpy as np, soundfile as sf
FPS = 30
def f2s(f): return f / FPS
# edit decisions: transitions and events with frame numbers
edl = json.load(open("edit_decisions.json"))
# {"events":[{"type":"transition_whoosh","frame":90,"dur_frames":12},
#            {"type":"text_pop","frame":120},{"type":"hit","frame":240,"riser_beats":4},...]}
LIB = json.load(open("sfx_library.json"))   # {"whoosh_a":{"file":"...", "peak_ms":120,"gain_db":-10}, ...}
RULES = {
  "transition_whoosh": lambda e: [("whoosh_*", f2s(e["frame"]) + 0.0, "peak")],  # peak at transition midpoint frame
  "text_pop":          lambda e: [("pop_*",   f2s(e["frame"]), "onset")],
  "ui_click":          lambda e: [("click_*", f2s(e["frame"]), "onset")],
  "hit":               lambda e: [("impact_*", f2s(e["frame"]), "onset"),
                                  ("subdrop_*", f2s(e["frame"]), "onset"),
                                  ("riser_*", f2s(e["frame"]) - e.get("riser_beats",4)*60/ e.get("bpm",120), "end")],
}
def place(buf, sr, key, t, anchor, rng):
    name = rng.choice([k for k in LIB if k.startswith(key.rstrip("*"))])
    x, _ = sf.read(LIB[name]["file"]); g = 10**((LIB[name]["gain_db"] + rng.uniform(-1.5,1.5))/20)
    x = x * g
    if anchor == "peak":  start = t - LIB[name]["peak_ms"]/1000
    elif anchor == "end": start = t - len(x)/sr
    else:                 start = t
    i = max(0, int(start*sr)); buf[i:i+len(x)] += x[:len(buf)-i]
```
Generation rules for the cue-sheet agent: (1) scan edit decisions; (2) map each cut type to an SFX class (hard cut -> none/soft tick; whip/slide -> whoosh; zoom -> riser+hit; text/kinetic -> pop/tick; logo -> impact+sub+shimmer); (3) enforce spacing: min 250 ms between SFX of the same class, skip if the VO word onset within 60 ms and SFX louder than -14 dBFS (shift to gap); (4) density cap; (5) emit a CSV cue sheet (`timecode, frame, class, file, gain_db, pan, anchor`), then render the SFX bus.

### 10.6 Full pipeline (script -> final)
Stages and artifacts:
1. **Script prep:** normalize text; language tag; tashkeel (Arabic MSA) or dialect orthography; split into beats with intended pauses; estimate durations (WPM). Output `script.json`.
2. **TTS:** per-chunk render with cache; store audio + alignment JSON; loudness-match chunks (-20 LUFS) and concatenate with gap plan -> `vo_raw.wav`, `vo_words.json`, `captions.srt/vtt`.
3. **Alignment check:** if provider lacks timestamps, run WhisperX; compare ASR transcript to script (WER > 10% flags mispronunciation -> regenerate or add pronunciation fix). *This is a free automatic QA for TTS errors.*
4. **Edit sync:** animation/edit timeline built from `vo_words.json` word times (snap to frames); output `edit_decisions.json` (events with frames).
5. **Music:** select from library by tags (mood, BPM, length) or generate via API 3-4 candidates with brief prompt; auto-score: duration fit, spectral centroid in VO band, ending quality, loudness range; pick; edit to length (10.4).
6. **SFX cue sheet** (10.5) -> SFX bus render.
7. **VO process** (4.2) -> **mix** (10.2) with ducking -> premaster.
8. **Loudness normalize** (9.4) -> final per-platform variants (-14 social; -23/-24 broadcast).
9. **QA** (10.7) -> report; if fail, auto-adjust (gain, limiter) or flag.
10. **Mux:** `ffmpeg -i video.mp4 -i final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart out.mp4` (use 320k for AAC when music-forward; Opus or PCM for masters).

```python
# skeleton orchestrator
def build_audio(project):
    script = prepare_script(project)                   # normalize, tashkeel, beats
    vo, words = synth_all(script, voice=project.voice) # chunk, cache, timestamps
    vo = process_vo(vo)                                # pedalboard chain
    music = pick_or_generate_music(project, duration=vo.duration + project.tail)
    music = fit_music(music, duration, hit_points=project.hit_points)
    sfx = render_sfx_bus(project.edl, project.sfx_library)
    mix = mix_stems(vo, music, sfx, amb=project.ambience, duck_db=-6)
    final = two_pass_loudnorm(mix, I=project.lufs, TP=-1.0)
    report = qa(final, project)
    assert report["pass"], report
    return final
```

### 10.7 QA script
```python
import subprocess, json, re, numpy as np, soundfile as sf, pyloudnorm as pyln
def qa(path, target_lufs=-14.0, tol=1.0, tp_max=-1.0):
    y, sr = sf.read(path); meter = pyln.Meter(sr)
    lufs = meter.integrated_loudness(y)
    peak = 20*np.log10(np.max(np.abs(y)) + 1e-12)
    # true peak via ffmpeg
    out = subprocess.run(["ffmpeg","-nostats","-i",path,"-af","ebur128=peak=true","-f","null","-"],
                         capture_output=True, text=True).stderr
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", out)[-1])
    lra = float(re.findall(r"LRA:\s+([\d.]+) LU", out)[-1])
    clipped = int(np.sum(np.abs(y) >= 0.999))
    sil = subprocess.run(["ffmpeg","-i",path,"-af","silencedetect=noise=-50dB:d=1.5","-f","null","-"],
                         capture_output=True, text=True).stderr
    gaps = re.findall(r"silence_duration: ([\d.]+)", sil)
    return {"lufs": lufs, "true_peak": tp, "sample_peak": peak, "lra": lra, "clipped": clipped, "silence_gaps": gaps,
            "pass": abs(lufs-target_lufs)<=tol and tp<=tp_max and clipped==0 and not gaps}
```

---

## 11. Tool Comparison Tables (consolidated)

### 11.1 TTS pricing snapshot (Dec 2026; verify)
| Provider | Entry | Mid | Notes |
|---|---|---|---|
| ElevenLabs | Free 10k credits; Starter $6/mo | Creator $22/mo; Pro $99/mo | 1 credit about 1 char (v2/v3), Flash half; v3 API list about $40/1M chars via a gateway; Black Friday promos ended Dec 1, 2026 |
| OpenAI TTS | ~ $0.015/min (gpt-4o-mini-tts) | tts-1-hd $30/1M chars | Token-based |
| Azure Neural | $15/1M chars | HD voices higher; 0.5M chars free monthly | Arabic voices ar-SA/AE/EG... |
| Google Cloud Gemini TTS | token-based; Flash cheaper than Pro | | ar-EG GA |
| Fish Audio / MiniMax / Cartesia | $/1M chars lower; subscription tiers | | confirm |
| Open-source | GPU time only | | |

### 11.2 Music/SFX tooling snapshot
(see tables in 5.4, 5.5, 6.3)

---

## 12. Checklists

### 12.1 Pre-mix checklist
- [ ] Script approved; language/dialect noted; `music_policy` decided (Arabic religious content).
- [ ] VO takes chosen; mispronunciations fixed (dictionary/aliases/tashkeel).
- [ ] VO word timings exported; captions generated.
- [ ] Music chosen/generated with correct BPM, mood, license record saved (license PDF, plan, prompt, date).
- [ ] SFX palette defined (4+ whooshes, 2-3 hits, UI set) and library normalized.
- [ ] Frame rate and sample rate fixed (48 kHz, 24-bit internal).

### 12.2 Final QA checklist
- [ ] Integrated loudness within +/-1 LU of target; true peak <= -1 dBTP (post-encode).
- [ ] No clipping, no digital silence, no gaps > 1.5 s unless intended; room tone continuous.
- [ ] VO intelligible on phone speaker and earbuds; music not fighting VO at 1-4 kHz.
- [ ] Mono-compatibility: sum to mono, no cancellation (> 3 dB drop).
- [ ] No SFX on VO plosives/sibilants collisions; SFX not repetitive.
- [ ] Music ending is clean; fades smooth; no audible loop seam.
- [ ] Sync check: hits within +/-1 frame; VO-to-caption alignment within 2 frames.
- [ ] Pronunciation check (ASR WER vs script < 5%); native review for Arabic.
- [ ] Licensing documented; Content ID safe; AI disclosure if required by platform.
- [ ] Platform variants exported (social -14, broadcast -23/-24).

### 12.3 Common amateur mistakes
1. Music too loud/bed with lyrics under VO. 2. VO uncompressed with inconsistent level. 3. Mud at 200-400 Hz. 4. Harsh sibilance from AI/cheap TTS. 5. Whoosh on every cut at the same level/same sample. 6. SFX late (after the visual event) — audio must hit on or just before. 7. Clipping at export / loudnorm TP overs after AAC. 8. Over-limiting (LRA < 2) making flat sound. 9. No room tone: dead-silence gaps between sentences. 10. Fading music abruptly mid-phrase. 11. Ignoring mono/phone playback. 12. Single-pass loudnorm pumping. 13. TTS reading long text in one go with flat prosody; no pauses. 14. Time-stretching VO > 8%. 15. Using unlicensed/AI music without license record -> claims. 16. Arabic: MSA script spoken by a "Gulf" voice (stilted); missing diacritics for ambiguous words; religious content scored with instruments inadvertently. 17. Mixing only on headphones. 18. Not checking at the delivery codec.

---

## 13. Agent Instructions (operational)

1. **Intake:** record language (en/ar-MSA/ar-Gulf), platform, duration, fps, tone, religious sensitivity (`music_policy`), voice (clone/library), budget.
2. **Voice:** default ElevenLabs v3/v4 (Natural stability) for expressive; Multilingual v2 for stable long-form; Azure ar-SA/ar-AE for MSA Arabic fallback. Render in chunks with `with-timestamps`; store per-chunk hash cache. For Arabic Gulf: dialect orthography, native-voice clone with consent, 2 candidate voices, human review flagged in the report ("needs native check").
3. **Timing:** compute video timeline from word timestamps; reserve 0.4-0.8 s lead-in and 1.5-3 s tail; snap to frames.
4. **Music:** honor `music_policy`; choose BPM per 5.1; produce 3 candidates; select via scoring; edit to length on bar boundaries; write license/prompt log. Do not use Suno/Udio output for client work unless the current ToS for the user's plan allows commercial use and the account is paid; prefer ElevenLabs Music, Stable Audio, or library music.
5. **SFX:** generate cue sheet by rules in 6.2/10.5; enforce density caps; align peaks using `peak_offset_ms`; keep SFX under VO by >= 6 dB in speech.
6. **Mix:** VO -17 LUFS-S, music -26 alone (duck 4-8 dB), ambience -36, hits peaks -8; limiter -1 dBTP; two-pass loudnorm to platform target.
7. **QA:** run `qa()` + WhisperX WER check; produce a JSON report; if failing, fix automatically at most 2 loops, then flag to the user.
8. **Output:** `final_audio.wav` (48k/24-bit), `final.mp4`, `captions.srt`, `cue_sheet.csv`, `audio_report.json`, `licenses.json`.
9. **Never:** clone voices without consent; imitate reciters; use artist names in music prompts; ship without listening-check flags for Arabic; exceed -1 dBTP; leave unlicensed music.
10. **Fallbacks:** if API fails -> retry w/ backoff (3x), then fall back to Azure/Google TTS or the cached last-good chunk; if the music API fails -> library track; if timestamps absent -> forced alignment.

---

## 14. Open Questions / Disagreements / Verification Needed
- ElevenLabs v3/v4 API pricing: sources disagree ($40/1M chars on a gateway; $0.12/1K chars on one review); official price page governs. Tag billing (tags count as characters) is not definitively documented.
- Whether Suno's "licensed" models have shipped and what the commercial terms are for output after the Warner settlement; UMG/Sony vs Suno status unresolved in available sources. Udio downloads restricted after UMG/WMG deals.
- Gemini TTS Arabic: only ar-EG confirmed in docs; no Gulf locale.
- Cartesia/Fish/MiniMax Arabic dialect quality: no independent head-to-head found; run own blind test.
- Habibi-TTS claims are author-reported; confirm via arena.
- Platform loudness: YouTube -14 is a reference (applies only down-normalization); TikTok/Instagram have no published spec (practitioner values).
- Saudi broadcast loudness spec not verified.

---

## 15. Sources
Fetched/searched in this session (Dec 2026):
- ElevenLabs Eleven v4 page: https://elevenlabs.io/blog/create-realistic-transatlantic-accent-text-to-speech
- ElevenLabs v3 blog / audio tags: https://elevenlabs.io/blog/eleven-v3 ; https://elevenlabs.io/blog/v3-audiotags
- ElevenLabs v3 cost help-center: https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-much-does-it-cost-to-generate-using-eleven-v3-alpha
- ElevenLabs API pricing: https://elevenlabs.io/pricing/api
- Vercel AI gateway eleven v3 listing: https://vercel.com/ai-gateway/models/eleven-v3
- Inworld review of v3: https://inworld.ai/resources/elevenlabs-v3-review
- Artlist on Eleven v3: https://artlist.io/blog/new-eleven-v3/
- Eleven Music terms: https://elevenlabs.io/eleven-music-model-specific-terms ; https://elevenlabs.io/music-terms
- Eleven Music API announcement: https://elevenlabs.io/blog/eleven-music-now-available-in-the-api
- Billboard, Suno-Warner settlement: https://billboard.com/pro/suno-warner-music-sign-ai-licensing-deal-settle-lawsuit/
- Rolling Stone, Suno-WMG: https://www.rollingstone.com/music/music-features/suno-warner-music-group-AI-music-settlement-lawsuit-1235472868/
- CTV/BNN, Warner-Udio settlement: https://www.bnnbloomberg.ca/business/artificial-intelligence/2025/11/19/warner-music-group-udio-settle-copyright-case-plan-new-ai-song-creation-platform/
- Engadget, Warner drops Suno suit: https://www.engadget.com/entertainment/music/warner-music-drops-lawsuit-against-ai-music-platform-suno-in-exchange-for-licensing-agreement-224619025.html
- Google Cloud Gemini TTS: https://cloud.google.com/text-to-speech/docs/gemini-tts
- Google blog on Gemini 2.5 TTS: https://blog.google/technology/developers/gemini-2-5-text-to-speech/
- Gemini API 2.5 Flash TTS model: https://ai.google.dev/gemini-api/docs/models/gemini-2.5-flash-preview-tts
- Azure Speech language support: https://learn.microsoft.com/en-my/AZURE/ai-services/speech-service/language-support
- Azure Arabic improved pronunciation: https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/azure-ai-voices-in-arabic-improved-pronunciation/4360306
- Azure ar-SA Zariyah voice listing: https://json2video.com/ai-voices/azure/voices/ar-sa-zariyahneural/
- Habibi-TTS paper: https://arxiv.org/html/2601.13802v2
- NAMAA Saudi TTS V2: https://huggingface.co/NAMAA-Space/NAMAA-Saudi-TTS-V2
- HUMAIN SawtArabi benchmark: https://www.middleeastainews.com/p/humain-sawtarabi-arabic-tts-benchmark
- Arabic TTS Arena (Navid): https://www.middleeastainews.com/p/saudi-ai-firm-launches-community
- ReadSpeaker Arabic TTS: https://readspeaker.com/blog/arabic-text-to-speech

Standards and background (from established knowledge; not re-fetched this session — confidence H unless noted):
- EBU R128 and EBU Tech 3341/3342: https://tech.ebu.ch/docs/r/r128.pdf
- ITU-R BS.1770-4: https://www.itu.int/rec/R-REC-BS.1770
- ITU-R BT.1359 (A/V sync tolerance): https://www.itu.int/rec/R-REC-BT.1359
- ATSC A/85: https://www.atsc.org/atsc-documents/a85-techniques-establishing-maintaining-audio-loudness-digital-television/
- Netflix sound specs: https://partnerhelp.netflixstudios.com/hc/en-us/articles/360001794307
- YouTube loudness normalization: https://support.google.com/youtube/answer/9005562 (note: -14 LUFS reference is practitioner-documented)
- Spotify loudness: https://support.spotify.com/us/artists/article/loudness-normalization/
- ACX audio requirements: https://www.acx.com/help/acx-audio-submission-requirements/
- ffmpeg filters (loudnorm, sidechaincompress, ebur128): https://ffmpeg.org/ffmpeg-filters.html
- Spotify Pedalboard: https://github.com/spotify/pedalboard
- pyloudnorm: https://github.com/csteinmetz1/pyloudnorm
- WhisperX: https://github.com/m-bain/whisperX
- MMAudio: https://github.com/hkchengrex/MMAudio
- HunyuanVideo-Foley: https://github.com/Tencent-Hunyuan/HunyuanVideo-Foley
- Stable Audio: https://stability.ai/stable-audio
- Freesound: https://freesound.org ; Sonniss GameAudioGDC: https://sonniss.com/gameaudiogdc
- Communities consulted for practitioner norms (general knowledge): r/audioengineering, r/sounddesign, r/VideoEditing, r/ElevenLabs, r/SunoAI.

---

## 16. Production test log: POC `poc-shot-length` (2026-12-10)

First end-to-end run of the framework (projects/poc-shot-length). Every row is measured in this container.

| ID | Claim | Value | Tag | Source |
|---|---|---|---|---|
| C-06-001 | Piper 1.9 `ar_JO-kareem-medium` speaking rate on diacritized MSA | 91–106 WPM per beat, 96 WPM over 71 words at `length_scale` 0.78; ~85 WPM at 1.0 | [T·V2·2026-12] | qc/vo_check.json of the POC |
| C-06-002 | `length_scale` is not linear in duration for this voice | 0.85 → 38.3 s, 0.78 → 36.4 s for the same 5 lines (−5 % for −8 % scale) | [T·V2·2026-12] | POC A/B in scratch |
| C-06-003 | Stripping harakat barely changes Piper ar_JO duration | 6.56 s vs 6.42 s (−2 %) on the hook line | [T·V2·2026-12] | POC A/B |
| C-06-004 | Piper ar_JO mispronounces «فيلم/فيلمك» and «هوليوود» | Whisper-small hears «في المك», «منه اليوت»; line CER 0.098 vs 0.020 after rewording to «أفلامُكَ … أمريكيًّا» | [T·V2·2026-12] | POC; tools/audio/vo_check.py |
| C-06-005 | Back-transcription CER is a usable automatic VO-intelligibility gate | clean beats CER 0.000–0.015; mispronounced beats 0.04–0.10; numbers trigger false alarms because Whisper writes digits | [T·V2·2026-12] | POC |
| C-06-006 | Music bed at −26 LUFS under −17 LUFS VO with sidechain duck does not mask speech | ASR CER on the final −14 LUFS mix 0.015 vs dry VO equivalent | [T·V2·2026-12] | qc of master_v001 |
| C-06-007 | A 155-WPM estimate under-predicts Arabic TTS duration | ailint estimated 29.4 s; real VO 36.4 s (+24 %), final cut 42.1 s (+43 %) | [T·V2·2026-12] | POC log.md |

Rules derived (now in `skills/sound-design`): calibrate WPM on the first real TTS beats before locking durations; run `tools/audio/vo_check.py` on every TTS beat (gate CER ≤ 0.05; digits → listen); reword, never re-roll, when a word is consistently misread.
