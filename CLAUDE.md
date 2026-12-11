# Game project: 2D pixel-art game (Godot 4.8)

Partner mode: the user (Abdullah) wants a critical co-designer, not a yes-man. Challenge weak ideas,
propose bold ones, and explain trade-offs. Reply in Arabic unless asked otherwise.

## Fresh container? Run this first
```bash
tools/setup-toolchain.sh      # Godot 4.8 + templates, Blender 5.3.1, Android SDK 36, XFCE, Pillow
tools/desktop.sh start        # virtual XFCE desktop on DISPLAY=:1 (GUI apps + screenshots)
tools/desktop.sh shot /path/x # screenshot -> /path/x.png
```

## Pipeline (in order; do not skip ahead)
1. **Design**: vision → pillars → core loop → systems → narrative → aesthetic → GDD (`docs/`).
2. **Art direction**: palette, resolution, sprite scale, UI style locked *before* mass asset production.
3. **Vertical slice**: one level that proves the core loop is fun, with placeholder art allowed.
4. **Production**: assets (pixel-art-studio / Blender → pixel renders), levels, audio, UI.
5. **Ship**: Linux x86_64 + Android APK (arm64-v8a), verified by actually running the build.

## Skill map (`.claude/skills/`)
| Phase | Skills |
|---|---|
| Vision & pitch | `game-vision-architect`, `high-concept-pitch-writer`, `game-market-analyst`, `design-pillars-architect` |
| Mechanics | `core-loop-designer`, `rules-formalizer`, `systems-interaction-mapper`, `economy-progression-designer`, `game-balance-analyst` |
| Story & world | `narrative-systems-designer`, `world-logic-checker`, `dialogue-systems` |
| Look & feel | `aesthetic-direction-framework`, `ui-ux-systems-designer`, `game-ui-ux`, `game-feel` |
| Scope & docs | `prototype-scope-definer`, `scope-feature-prioritizer`, `gdd-author`, `game-docs`, `design-coherence-engine`, `technical-design-bridge` |
| Levels & playtests | `level-encounter-planner`, `level-design`, `player-experience-modeler`, `playtest-protocol-designer`, `design-iteration-tracker` |
| Genre playbooks | `platformer`, `roguelike`, `rpg`, `puzzle`, `survival-crafting`, `tower-defense`, `visual-novel`, `card-game` |
| Pixel art | `pixel-art-studio` (Python/Pillow; build script → preview → critique loop), `create-game-assets` |
| Godot code | `godot-gdscript`, `godot-nodes-scenes`, `godot-signals-groups`, `godot-resources`, `godot-2d-movement`, `godot-physics`, `godot-tilemap`, `godot-animation`, `godot-shaders`, `godot-ui-control`, `godot-gdscript-headless-testing` |
| Audio & input | `godot-audio`, `audio-design`, `input-systems` (keyboard + gamepad + touch) |
| Systems | `camera-systems`, `save-systems`, `game-ai`, `procedural-gen`, `physics-tuning`, `performance-optimization` |
| Ship | `godot-export`, `itch-publish`, `prototype-fast` |

Sources and licenses: `.claude/skills/_licenses/`.

## Verified facts about this toolchain
- Godot 4.8 Android export needs **build-tools 36.1.0** (35.x fails with a config error). targetSdk = 36.
- Non-Gradle APK export works with the prebuilt template; debug keystore at
  `~/.local/share/godot/keystores/debug.keystore`. A release keystore must be created and kept
  **outside git** before any public release.
- Editor GUI runs on Xvfb with `--rendering-driver opengl3` (llvmpipe software GL; slow but usable).
- Use the **Mobile** renderer (or Compatibility) so one project targets both Linux and Android.
- Linux smoke test: `./build/linux/<game>.x86_64 --headless --quit-after 300`.
- An APK cannot be run in this container (no emulator / KVM): the user tests it on a phone.
