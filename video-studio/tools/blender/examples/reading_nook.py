"""Proof scene: a reading nook at golden hour — real CC0 assets, PBR surfaces, window light
through atmosphere, 35mm camera with DOF and an eased dolly-in.

Run:  python reading_nook.py --out OUT_DIR [--preview] [--frames]
(needs `pip install bpy==5.3.1`; or `blender -b -P reading_nook.py -- --out OUT_DIR`)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))                # tools/blender
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))  # tools

import bpy  # noqa: E402
import polyhaven as ph  # noqa: E402
import studio_bpy as S  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = argv[argv.index("--out") + 1] if "--out" in argv else "/tmp/nook"
PREVIEW = "--preview" in argv
CACHE = os.environ.get("STUDIO_ASSET_CACHE", os.path.expanduser("~/.cache/studio_assets"))
os.makedirs(OUT, exist_ok=True)

S.reset_scene()
S.setup_render("CYCLES", res=(1920, 1080), fps=24, samples=48 if PREVIEW else 160,
               percent=50 if PREVIEW else 100, look="AgX - Medium High Contrast", exposure=0.3)
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, 96  # 4 s @24fps

# ---------- room shell (PBR textures, bevelled edges)
floor_maps = ph.get_texture("herringbone_parquet", CACHE, "2k")
wall_maps = ph.get_texture("beige_wall_001", CACHE, "2k")
floor_mat = S.pbr_from_maps("Parquet", floor_maps, scale=3.0)
wall_mat = S.pbr_from_maps("Plaster", wall_maps, scale=2.0)
S.plane("Floor", (8, 8), (0, 0, 0), floor_mat)
S.box("BackWall", (8, 0.2, 3.2), (0, 2.6, 1.6), bevel=0.005, mat=wall_mat)
left = S.box("LeftWall", (0.2, 8, 3.2), (-2.6, 0, 1.6), bevel=0.005, mat=wall_mat)
# window opening via boolean
bpy.ops.mesh.primitive_cube_add(location=(-2.6, 0.9, 1.55))
cutter = bpy.context.active_object
cutter.scale = (0.4, 0.75, 0.85)
boolean = left.modifiers.new("Window", "BOOLEAN")
boolean.object = cutter
boolean.operation = "DIFFERENCE"
cutter.hide_render = cutter.hide_viewport = True
# window frame + mullions (thin bevelled boxes)
frame_mat = S.preset("FramePaint", "ceramic", base=(0.85, 0.83, 0.78), roughness=0.35)
for z in (0.7, 2.4):
    S.box("SillRail", (0.26, 1.56, 0.06), (-2.6, 0.9, z), bevel=0.008, mat=frame_mat)
for y in (0.15, 0.9, 1.65):
    S.box("Mullion", (0.26, 0.05, 1.7), (-2.6, y, 1.55), bevel=0.006, mat=frame_mat)
S.box("Baseboard", (8, 0.04, 0.12), (0, 2.48, 0.06), bevel=0.004, mat=frame_mat)

# ---------- real assets (Poly Haven CC0)
def place(aid, loc, rot=0.0, scale=1.0, on=0.0):
    path = ph.get_model(aid, CACHE, "1k", "gltf")
    root, objs = S.import_gltf(path, loc, rot, scale, name=aid)
    S.drop_to_floor(root, objs, on)
    return root, objs

place("ArmChair_01", (0.0, 1.35, 0), rot=180 + 18)
place("ClassicNightstand_01", (1.15, 1.85, 0), rot=180)
place("ceramic_vase_01", (1.05, 1.85, 0), on=0.0)  # re-dropped onto the stand below
place("decorative_book_set_01", (1.3, 1.85, 0))
place("Lantern_01", (-0.95, 1.7, 0), rot=30)

# put small props on top of the nightstand
bpy.context.view_layer.update()
stand = [o for o in bpy.data.objects if o.name.startswith("ClassicNightstand")]
_, top = S.world_bbox([o for o in stand if o.type == "MESH"] or stand)
for name in ("ceramic_vase_01", "decorative_book_set_01"):
    root = bpy.data.objects.get(name) or next(o for o in bpy.data.objects if o.name.startswith(name) and o.parent is None)
    kids = [root] + list(root.children_recursive)
    S.drop_to_floor(root, kids, top.z)

# ---------- light: golden-hour sun through the window + atmosphere + warm practical
S.world_sky(sun_elevation=14, sun_rotation=170, strength=0.35, sun_lamp_strength=6.0, sun_angle=0.8)
S.volume_box(location=(0, 0.5, 1.6), size=(5, 5, 3.2), density=0.035, anisotropy=0.7)
S.area_light("Bounce", (1.5, -2.5, 2.4), target=(0, 1.2, 0.8), energy=60, size=2.5, kelvin=6500)
S.point_light("LanternGlow", (-0.95, 1.7, 0.25), energy=8, radius=0.04, kelvin=1900)

# ---------- camera: 35mm, f/2.8, slow eased push-in (cinematic rate ~0.1 m/s)
focus = bpy.data.objects.new("FocusTarget", None)
scene.collection.objects.link(focus)
focus.location = (0.05, 1.3, 0.75)
cam = S.camera("Cam", lens=35, location=(2.0, -2.6, 1.25), target=(0, 1.3, 0.8), fstop=2.8, focus=focus)
S.animate_move(cam, [(1, (2.0, -2.6, 1.25)), (96, (1.55, -1.95, 1.18))], target=focus)
S.handheld(cam, strength=0.0025, scale=30)

S.enable_ai_passes()
rep = S.scene_report()
print("SCENE_REPORT", rep)

if "--frames" in argv:
    S.render_frames(os.path.join(OUT, "frames"), 1, 96, step=1)
else:
    for f in (1, 96):
        S.render_still(os.path.join(OUT, f"nook_f{f:03d}.png"), frame=f)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "reading_nook.blend"))
print("DONE", OUT)
