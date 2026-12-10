@AGENTS.md

Claude Code specifics:
- Skills auto-load from `skills/` and subagents from `agents/` when this folder is installed as a plugin (`/plugin marketplace add genius000-king/genius000-king` then `/plugin install video-studio@genius000-studio`) or linked with `./install.sh`.
- Subagents use `model: sonnet`. Dispatch them with the contract format in `skills/studio-director/SKILL.md`.
- Slash commands: `/video-studio:new`, `/video-studio:produce`, `/video-studio:review`, `/video-studio:deliver`, `/video-studio:research` when installed as a plugin. When linked with `install.sh`, use `/new`, `/produce`, etc.
