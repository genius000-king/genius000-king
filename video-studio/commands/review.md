---
description: Director + QC review of any render or project cut — technical checks, contact-sheet vision review and timecoded notes.
argument-hint: <video path or project slug>
---
Load the `qc-review` skill (and `studio-director` for the creative rubric). Target: $ARGUMENTS

1. Run `python3 -I tools/qc/qc.py` on the file (framework-root path) and keep the JSON report.
2. Build contact sheets with `python3 -I tools/qc/contact_sheet.py sheet <video> <outdir>` and LOOK at every sheet.
3. Judge with the director's quality bar (composition, legibility, safe zones, continuity, motion, AI artifacts, characters on-model, color, Arabic rendering, loudness).
4. Write notes as `TC | shot | issue | fix | owner`, blocking notes first. Be blunt; no praise padding.
