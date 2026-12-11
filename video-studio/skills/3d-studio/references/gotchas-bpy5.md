# bpy 5.x headless gotchas met in production (each cost at least one re-render)

| Symptom | Cause | Fix |
|---|---|---|
| `action.fcurves` missing | 5.x layered actions | iterate `action.layers → strips → channelbags → fcurves` (`rig_kit.fcurves`) |
| `constant_offset_displacement` AttributeError | wrong name | the Array modifier uses `constant_offset_displace` |
| A wall or box appears in front of the camera | `sb.box` / `sb.plane` call `transform_apply`, which bakes location into the mesh | build at the origin, then set `.location` / `.rotation_euler` |
| Array of discs steps along the wrong axis | object rotated but not applied | `transform_apply(rotation=True)` after `primitive_circle_add(rotation=...)` |
| Boolean holes wreck a bevelled shell | booleans on curved, modified geometry | real perforated panel (bmesh rings + Solidify) placed in front of the shell |
| EEVEE aborts (exit 134) | no GL/EGL | Cycles CPU; probe EEVEE only in a subprocess |
| Compositor crash | GPU compositor default | `scene.render.compositor_device = 'CPU'`, or finish in numpy/ffmpeg instead |
| `scene.cycles` missing in pip bpy | add-on not enabled | `addon_utils.enable("cycles")` (setup_render does it) |
| Sky texture has no NISHITA | renamed | `MULTIPLE_SCATTERING`; `sun_elevation` in radians; `aerosol_density` |
| Draco GLB fails to import | pip build lacks Draco | non-compressed glTF from Poly Haven |
| Image sequence shows frame 1 only | image user not set | `img.source='SEQUENCE'`, `image_user.frame_duration=N`, `use_auto_refresh=True` |
| Texture colours shifted | data maps set to sRGB | roughness, normal and masks Non-Color; diffuse sRGB |
| Hidden shadow-casters show in reflections | only camera visibility off | also `visible_glossy=False` |
| A jump key smears under motion blur | the jump sits inside the shutter interval | put the jump at f + 0.5, or turn motion blur off for that frame range |
| Sun aimed at the north (pyramid) | the helper takes a math angle (CCW from +X), not a compass bearing | convert: math = 90 − compass |
| Parallel workers render the same frame | no claim | 0-byte claim file before rendering (`render_loop`) |
