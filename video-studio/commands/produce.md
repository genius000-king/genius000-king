---
description: Advance a studio project through its next gate(s) until the next user-approval gate (G1, G2, G4) or delivery.
argument-hint: <project slug> [target gate, e.g. G4]
---
Load the `studio-director` skill. Project: `projects/$1/` (target gate: ${2:-next approval gate}).

1. Read `manifest.json`, `log.md` and the gate table; find the first gate whose exit criterion is not TRUE.
2. For each gate up to the target: write a contract per expert (inputs, skill, outputs, acceptance, budget), dispatch, merge receipts into `manifest.json`, then check the exit criterion yourself by looking at real outputs (frames, contact sheets, measurements).
3. Never skip a gate. On the 3rd failed generation of a shot, change the METHOD, not the prompt.
4. Stop at a user-approval gate and show the actual images or video, not descriptions.
