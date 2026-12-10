---
description: Start a new video project — run gate G0 (brief) and G1 (concept + packaging) with the studio director.
argument-hint: <one-line idea> [platform] [duration] [language]
---
Load the `studio-director` skill and act as director/producer.

Request: $ARGUMENTS

1. Create `projects/<slug>/` in the current workspace using the layout in the skill (slug = short kebab-case of the idea).
2. Fill `projects/<slug>/brief.yaml` from `templates/brief.yaml` of the framework root. Infer what you can; list every assumption in `log.md`. Ask the user only for things that change the whole project (platform, duration, language/dialect) if they are missing.
3. G1: dispatch `scriptwriter` and `packaging-strategist` (or play both roles if you cannot spawn subagents) for 3 distinct angles, each with a title and a thumbnail concept.
4. Show the 3 angles to the user with your recommendation and the reason. Stop at this approval gate.
