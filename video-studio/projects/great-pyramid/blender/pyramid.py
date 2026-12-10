"""«الهرم الأكبر» — scene driver.
  python pyramid.py --stills OUT            look stills (static cameras)
  python pyramid.py --anim --frames A B OUT  render frames (after animation is built)
  python pyramid.py --render-shots all OUT [--reverse] [--percent P] [--threads T]   final, resumable
  python pyramid.py --anchors OUT.json      export 2D label anchors per frame (for the overlay layer)
"""
import bpy, sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/home/user/genius000-king/video-studio/tools/blender")
import studio_bpy as sb
import pyramid_set as ps
import pyramid_env as pe
import pyramid_anim as pa

argv = sys.argv[1:]
def arg(flag, default=None):
    return argv[argv.index(flag) + 1] if flag in argv else default

t0 = time.time()
scene = sb.reset_scene()
sb.setup_render(res=(1280, 720), fps=24, samples=int(arg("--samples", 10)), look="AgX - Medium High Contrast", exposure=-0.2,
                percent=int(arg("--percent", 100)), threads=int(arg("--threads", 0)))
cy = scene.cycles
cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = 3, 1, 1, 1, 8
cy.denoising_quality = "BALANCED"
cy.volume_bounces = 0
scene.render.use_persistent_data = True
G = ps.build()
pe.build(G)
print(f"set built in {time.time() - t0:.1f}s; objects {len(bpy.data.objects)}")


def still_cam(name, loc, target, lens=35):
    return sb.camera(name, lens=lens, location=loc, target=target, fstop=11)


if "--stills" in argv:
    out = arg("--stills")
    os.makedirs(out, exist_ok=True)
    # section reveal state: east half gone, glows on
    if "--section" in argv:
        for o in G["tiers_e"] + [G["bed_e"]]:
            o.hide_render = True
        for o in list(G["glows"].values()):
            o["glow"] = 1.0
        for o in list(G["ghosts"].values()):
            o["glow"] = 1.0
        G["cap"]["glow"] = 1.0
    shots = {
        "aerial": ((560, 120, 170), (-150, -220, 40), 35),
        "macro": ((20, face_y_cam := ps.face_y(29.0) + 0.9, 29.4), (20, ps.face_y(29.0) - 1.0, 29.0), 35),
        "weight": ((166.5, 158.0, 0.55), (160.6, 150.3, 1.05), 40),
        "section": ((260, -20, 25), (0, 0, 30), 35),
        "desert": ((900, 1500, 60), (-200, -300, 30), 50),
        "sledge": ((158.5, 153.8, 1.3), (160.6, 150.3, 0.6), 28),
        "west": ((-700, 420, 45), (-300, 0, 10), 35),
        "chamber": ((22, -3, -27), (0, -5, -28.5), 30),
        "gallery": ((30, 10, 40), (0, 18, 33), 35),
    }
    want = arg("--only", ",".join(shots)).split(",")
    for nm in want:
        loc, tgt, lens = shots[nm]
        cam = still_cam("C_" + nm, loc, tgt, lens)
        cam.data.clip_start = 0.05; cam.data.clip_end = 8000
        scene.camera = cam
        if "--section" in argv and nm in ("chamber", "gallery"):     # close-up: torch-lit stone, glow nearly out
            key = "subterranean" if nm == "chamber" else "gallery"
            for k, o in G["glows"].items():
                o["glow"] = 0.12 if k.startswith(key[:7]) else 1.0
            G["torches"][key].data.energy = 400.0 if nm == "chamber" else 900.0
        for o in bpy.data.objects:          # persistent data: custom-prop edits need an explicit re-sync
            if "glow" in o.keys(): o.update_tag()
        t1 = time.time()
        sb.render_still(os.path.join(out, f"{nm}.png"))
        print(f"STILL {nm} {time.time() - t1:.1f}s")


def resumable(out, frames):
    """Render frames that do not exist yet; a 0-byte placeholder claims a frame so two processes can share a range."""
    os.makedirs(out, exist_ok=True)
    for f in frames:
        p = os.path.join(out, f"f{f:04d}.png")
        if os.path.exists(p):
            continue
        open(p, "wb").close()
        scene.frame_set(f)
        t1 = time.time()
        scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        print(f"FRAME {f} {time.time() - t1:.1f}s", flush=True)


if "--anim" in argv or "--anchors" in argv or "--flip" in argv:
    shots = pa.build(G)
    print(f"anim built: {len(shots)} shots, {time.time() - t0:.1f}s")
    if "--anchors" in argv:
        print("anchors ->", pa.export_anchors(G, arg("--anchors")))
    if "--flip" in argv:                    # quick framing check: listed frames only
        out = arg("--flip"); frames = [int(x) for x in arg("--frames-list").split(",")]
        resumable(out, frames)
    if "--anim" in argv:
        a, b = int(arg("--from", 1)), int(arg("--to", 1320))
        rng = list(range(a, b + 1))
        if "--reverse" in argv:
            rng.reverse()
        resumable(arg("--anim"), rng)
