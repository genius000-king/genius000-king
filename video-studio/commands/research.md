---
description: Add or update evidence in the studio knowledge base using the research method (graded claims, sources, contradictions).
argument-hint: <topic or question> [research file number]
---
Follow `00-methodology/RESEARCH-METHOD.md` of the framework root. Topic: $ARGUMENTS

1. Find the matching `research/NN-*.md` via `knowledge/TAXONOMY.md`.
2. Search primary sources first (vendor docs, standards, papers); test anything testable locally and tag it `[T]`.
3. Add claims as `C-NN-xxx` rows with tag `[E?·V?·YYYY-MM]` and URL. Log conflicts in `knowledge/CONTRADICTIONS.md` as `X-NNN` with a decision.
4. Rebuild: `python3 tools/kb/build_claims.py --root .` then, if a rule changed, update the skill that cites it.
