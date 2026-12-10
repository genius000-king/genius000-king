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

argv = sys.argv[1:]
def arg(flag, default=None):
    return argv[argv.index(flag) + 1] if flag in argv else default

t0 = time.time()
scene = sb.reset_scene()
sb.setup_render(res=(1280, 720), fps=24, samples=16, look="AgX - Medium High Contrast", exposure=-0.2,
                percent=int(arg("--percent", 100)), threads=int(arg("--threads", 0)))
cy = scene.cycles
cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = 4, 2, 1, 2, 8
cy.volume_bounces = 0
scene.render.use_persistent_data = True
G = ps.build()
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
        "chamber": ((22, -3, -27), (0, -5, -28.5), 30),
        "gallery": ((30, 10, 40), (0, 18, 33), 35),
    }
    want = arg("--only", ",".join(shots)).split(",")
    for nm in want:
        loc, tgt, lens = shots[nm]
        cam = still_cam("C_" + nm, loc, tgt, lens)
        cam.data.clip_start = 0.05; cam.data.clip_end = 8000
        scene.camera = cam
        t1 = time.time()
        sb.render_still(os.path.join(out, f"{nm}.png"))
        print(f"STILL {nm} {time.time() - t1:.1f}s")
