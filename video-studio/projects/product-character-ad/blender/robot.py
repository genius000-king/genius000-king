"""Look-match test driver.
  python robot.py --still OUT_DIR [--samples 96] [--percent 100] [--threads 4]
Writes hero.png (medium, 50 mm) and macro.png (85 mm on the display) at 720x1280 (9:16)."""
import bpy, sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/home/user/genius000-king/video-studio/tools/blender")
import studio_bpy as sb
import robot_set as rs

argv = sys.argv[1:]
def arg(flag, default=None):
    return argv[argv.index(flag) + 1] if flag in argv else default

t0 = time.time()
scene = sb.reset_scene()
sb.setup_render(res=(720, 1280), fps=24, samples=int(arg("--samples", 96)), look="AgX - Medium High Contrast",
                exposure=float(arg("--exposure", 0.0)), percent=int(arg("--percent", 100)), threads=int(arg("--threads", 0)))
cy = scene.cycles
cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 6, 3, 3, 2
cy.denoising_quality = "HIGH"
scene.view_settings.view_transform = arg("--view", "Khronos PBR Neutral")   # keeps saturated product reds red
if scene.view_settings.view_transform == "AgX":
    scene.view_settings.look = "AgX - Medium High Contrast"

face = arg("--face", os.path.join(rs.PROJ, "edit", "faces", "still_eyes.png"))
R = rs.build_robot(face)
rs.pose(R)
rs.build_room()
rs.build_light()
rs.build_props()
print(f"built in {time.time() - t0:.1f}s")

if "--still" in argv:
    out = arg("--still"); os.makedirs(out, exist_ok=True)
    head = R["head"]
    bpy.context.view_layer.update()
    hc = head.matrix_world.translation
    shots = {
        "hero": dict(lens=50, loc=(0.05, -0.98, 0.13), tgt=(-0.01, 0.02, 0.17), f=2.8, focus=head),
        "macro": dict(lens=85, loc=(hc.x + 0.12, hc.y - 0.40, hc.z - 0.02), tgt=tuple(hc), f=2.0, focus=head),
    }
    only = arg("--only")
    for name, s in shots.items():
        if only and name not in only.split(","):
            continue
        cam = sb.camera(name, lens=s["lens"], location=s["loc"], target=s["tgt"], fstop=s["f"], focus=s["focus"])
        t1 = time.time()
        sb.render_still(os.path.join(out, f"{name}.png"))
        print(f"{name} rendered in {time.time() - t1:.1f}s")

# ---------------------------------------------------------------- animation (motion test)
if "--anim" in argv or "--flip" in argv:
    import robot_anim as ra
    faces = os.path.join(rs.PROJ, "edit", "faces", "seq")
    ra.build(R, faces)
    s = bpy.context.scene
    flip = "--flip" in argv
    out = arg("--anim") or arg("--flip"); os.makedirs(out, exist_ok=True)
    s.render.resolution_x, s.render.resolution_y = (270, 480) if flip else (540, 960)
    cy.samples = 6 if flip else int(arg("--samples", 28))
    cy.diffuse_bounces, cy.glossy_bounces, cy.max_bounces = 2, 2, 4
    cy.denoising_quality = "BALANCED"; cy.adaptive_threshold = 0.03
    s.render.use_persistent_data = True
    s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.5
    s.render.image_settings.file_format = "PNG"
    step = int(arg("--step", 2 if flip else 1))
    frames = list(range(int(arg("--from", 1)), int(arg("--to", ra.END)) + 1, step))
    if "--reverse" in argv:
        frames.reverse()
    for f in frames:
        p = os.path.join(out, f"f{f:04d}.png")
        if os.path.exists(p):
            continue
        open(p, "wb").close()                      # claim (0 bytes) so a parallel worker skips it
        t1 = time.time()
        s.frame_set(f)
        s.render.filepath = p
        bpy.ops.render.render(write_still=True)
        print(f"FRAME {f} {time.time() - t1:.1f}s", flush=True)
