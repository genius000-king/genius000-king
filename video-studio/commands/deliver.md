---
description: Final gate G7–G8 — QC must pass, then platform exports, captions, thumbnails, metadata and the post-mortem.
argument-hint: <project slug>
---
Load `studio-director`, `qc-review` and `packaging-retention`. Project: `projects/$1/`.

1. G7: `qc.py` must PASS and there must be no open blocking note. If either fails, stop and list the fixes with owners.
2. Export one master per platform using the platform table in `packaging-retention` (re-verify V3 specs first) and the color-tagged export in `color-typography`.
3. Put captions (SRT/VTT), thumbnail options and `metadata.json` in `deliver/`.
4. G8: append a post-mortem to `log.md`: what worked, what failed, measured numbers (render times, costs, re-roll counts).
