"""Proof scene: a reading nook at golden hour — real CC0 assets, PBR surfaces, sun through a
window into a CLOSED room (so the window is the motivated key light), atmosphere for light shafts,
40mm camera with DOF and an eased push-in.

Director's notes that shaped v2 (from reviewing v1 frames):
  * v1 had no ceiling -> the whole sky lit the room like an exterior = flat grey light. A room must be
    closed for window light to read as the key.
  * Props were placed by hard-coded coordinates -> books floated past the table edge.
    Now: place_on_surface() computes the table top and fits the footprint.
  * Polished parquet roughness map read as wet -> rough_range remap.
  * Composition: subject on a third, light source in frame, lower camera (seated eye-line ~1.0 m).

v4 (from reviewing v3 at 50% / 64 spp):
  * Upper 60% of the wide was empty plaster -> a framed picture on the back wall carries the eye.
  * Window showed a black band (sky texture has no ground) -> exterior ground plane + a tree outside
    that breaks the sun into dappled patches on the floor (motivated texture in the key).
  * The chair told no story -> throw pillow resting on the seat (ray-cast placement) and a rug.
  * Noise on walls at 64 spp -> finals at 100% / 160+ spp with OIDN (preview only for layout).
  * Coverage instead of one angle: --shot wide | medium | insert | window.

Run:  python reading_nook.py --out OUT_DIR [--preview] [--samples N] [--percent P] [--shot wide,medium,insert,window] [--frames]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import polyhaven as ph  # noqa: E402
import studio_bpy as S  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = argv[argv.index("--out") + 1] if "--out" in argv else "/tmp/nook"
PREVIEW = "--preview" in argv
CACHE = os.environ.get("STUDIO_ASSET_CACHE", os.path.expanduser("~/.cache/studio_assets"))
os.makedirs(OUT, exist_ok=True)

S.reset_scene()
def _arg(name, default):
    return type(default)(argv[argv.index(name) + 1]) if name in argv else default

S.setup_render("CYCLES", res=(1920, 1080), fps=24, samples=_arg("--samples", 64 if PREVIEW else 192),
               percent=_arg("--percent", 50 if PREVIEW else 100), look="AgX - Medium High Contrast", exposure=0.0)
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, 96
scene.cycles.max_bounces = 6

# ---------- closed room shell (6 x 6.2 x 3.0 m)
floor_mat = S.pbr_from_maps("Parquet", ph.get_texture("herringbone_parquet", CACHE, "2k"), scale=3.0,
                            rough_range=(0.38, 0.75))
wall_mat = S.pbr_from_maps("Plaster", ph.get_texture("beige_wall_001", CACHE, "2k"), scale=2.0,
                           rough_range=(0.7, 0.95), normal_strength=0.3)
ceil_mat = S.principled("Ceiling", base=(0.78, 0.76, 0.72), roughness=0.9, rough_variation=0.05)
trim_mat = S.preset("TrimPaint", "ceramic", base=(0.82, 0.80, 0.75), roughness=0.4)

S.plane("Floor", (6, 6.2), (0, -0.35, 0), floor_mat)
S.box("Ceiling", (6, 6.2, 0.1), (0, -0.35, 3.05), bevel=0.0, mat=ceil_mat)
S.box("BackWall", (6, 0.2, 3.0), (0, 2.75, 1.5), bevel=0.004, mat=wall_mat)
S.box("RightWall", (0.2, 6.2, 3.0), (3.0, -0.35, 1.5), bevel=0.004, mat=wall_mat)
S.box("FrontWall", (6, 0.2, 3.0), (0, -3.45, 1.5), bevel=0.004, mat=wall_mat)
left = S.box("LeftWall", (0.2, 6.2, 3.0), (-3.0, -0.35, 1.5), bevel=0.004, mat=wall_mat)

# tall window in the left wall (boolean) + frame, sill and mullions
bpy.ops.mesh.primitive_cube_add(location=(-3.0, 0.9, 1.55))
cutter = bpy.context.active_object
cutter.scale = (0.3, 0.8, 1.0)
mod = left.modifiers.new("Window", "BOOLEAN")
mod.object, mod.operation = cutter, "DIFFERENCE"
cutter.hide_render = cutter.hide_viewport = True
for z in (0.55, 2.55):
    S.box("WinRail", (0.24, 1.66, 0.06), (-3.0, 0.9, z), bevel=0.008, mat=trim_mat)
for y in (0.1, 0.9, 1.7):
    S.box("Mullion", (0.24, 0.05, 2.0), (-3.0, y, 1.55), bevel=0.006, mat=trim_mat)
S.box("Sill", (0.34, 1.8, 0.04), (-2.9, 0.9, 0.53), bevel=0.01, mat=trim_mat)
for name, size, loc in (("BaseBack", (6, 0.03, 0.12), (0, 2.635, 0.06)),
                        ("BaseRight", (0.03, 6.2, 0.12), (2.885, -0.35, 0.06))):
    S.box(name, size, loc, bevel=0.004, mat=trim_mat)

# ---------- real assets (Poly Haven CC0)
def asset(aid, loc, rot=0.0, scale=1.0):
    root, objs = S.import_gltf(ph.get_model(aid, CACHE, "1k", "gltf"), loc, rot, scale, name=aid)
    S.drop_to_floor(root, objs, 0.0)
    return root

chair = asset("ArmChair_01", (0.35, 1.55, 0), rot=180 + 25)
stand = asset("ClassicNightstand_01", (1.2, 2.3, 0), rot=180)
asset("potted_plant_02", (-1.9, 2.25, 0), rot=40)
asset("Lantern_01", (-0.6, 1.95, 0), rot=30)

stand_meshes = [o for o in S.group_objects(stand) if o.type == "MESH"]
vase = S.import_gltf(ph.get_model("ceramic_vase_01", CACHE, "1k", "gltf"), name="vase")[0]
S.place_on_surface(vase, stand_meshes, offset=(-0.12, 0.0), max_footprint=0.3)
books = S.import_gltf(ph.get_model("decorative_book_set_01", CACHE, "1k", "gltf"), name="books")[0]
S.place_on_surface(books, stand_meshes, offset=(0.1, 0.0), max_footprint=0.65)

# v4: rug under the chair (patterned fabric breaks the parquet), pillow on the seat, picture on the wall
rug_mat = S.pbr_from_maps("Rug", ph.get_texture("quatrefoil_jacquard_fabric", CACHE, "2k"), scale=1.5,
                          rough_range=(0.75, 0.95), normal_strength=0.6)
S.tint(rug_mat, hue=0.98, saturation=0.4, value=0.55)   # red -> muted teal: complement of the gold key
rug = S.box("Rug", (2.0, 1.4, 0.012), (0.15, 1.45, 0.006), bevel=0.004, mat=rug_mat)
rug.rotation_euler[2] = 0.436   # follow the chair's 25 deg turn
chair_meshes = [o for o in S.group_objects(chair) if o.type == "MESH"]
cmn, cmx = S.world_bbox(chair_meshes)
pillow = asset("throw_pillows_01", (0, 0, 0), rot=200)
pkids = S.group_objects(pillow)
pmn, pmx = S.world_bbox(pkids)
if max(pmx.x - pmn.x, pmx.y - pmn.y) > 0.5:      # the set may hold several pillows: keep it seat-sized
    pillow.scale *= 0.5 / max(pmx.x - pmn.x, pmx.y - pmn.y)
seat_x, seat_y = (cmn.x + cmx.x) / 2 - 0.12, (cmn.y + cmx.y) / 2 - 0.18   # toward the seat front
S.rest_on(pillow, seat_x, seat_y, from_z=cmx.z - 0.25)
frame = asset(argv[argv.index("--frame-asset") + 1] if "--frame-asset" in argv else "fancy_picture_frame_01",
              (0, 0, 0), rot=0)
frame.scale = (1.5, 1.5, 1.5)            # v4 test: 1.0 read as a postage stamp on a 6 m wall
bpy.context.view_layer.update()
fk = S.group_objects(frame)
fmn, fmx = S.world_bbox(fk)
frame.location = (-0.85, 2.65 - (fmx.y - fmn.y) / 2 - 0.005, 0)
S.drop_to_floor(frame, fk, 1.25)          # bottom edge 1.25 m: centre near eye-line

# v4: exterior so the window is a place, not a void; tree breaks the sun into dappled light
grass = S.principled("Ground", base=(0.16, 0.2, 0.09), roughness=0.95, rough_variation=0.1)
S.plane("Exterior", (60, 60), (-33.2, 0.9, -0.3), grass)
# Put the trunk BESIDE the sun ray through the window (not in it) so only the canopy edge cuts the beam.
_sv = S.sun_vector(16, 195)
_h = Vector((_sv.x, _sv.y, 0)).normalized()
_side = Vector((-_h.y, _h.x, 0))
_toff = _arg("--tree-offset", -3.0)   # -3: canopy reads through the window in the reverse shot
_tp = Vector((-3.1, 0.9, 0)) + _h * 6.5 + _side * _toff
asset("island_tree_01", (_tp.x, _tp.y, -0.3), rot=60, scale=1.0)

# sheer curtain beside the window: thin translucent fabric diffuses the sun and adds a depth layer
curtain_mat = S.principled("Sheer", base=(0.95, 0.92, 0.86), roughness=0.8, sheen=0.5, rough_variation=0.0)
cp = curtain_mat.node_tree.nodes["Principled BSDF"]
cp.inputs["Transmission Weight"].default_value = 0.6
cp.inputs["Alpha"].default_value = 0.85
bpy.ops.mesh.primitive_plane_add(size=1, location=(-2.82, 1.95, 1.5), rotation=(1.5708, 0, 1.5708))
curtain = bpy.context.active_object
curtain.name = "Curtain"
curtain.scale = (0.7, 2.9, 1)
bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.subdivide(number_cuts=40)
bpy.ops.object.mode_set(mode="OBJECT")
wave = curtain.modifiers.new("Folds", "WAVE")          # soft vertical folds
wave.use_x, wave.use_y = True, False
wave.height, wave.width, wave.speed = 0.035, 0.18, 0.0
curtain.modifiers.new("Thick", "SOLIDIFY").thickness = 0.002
for poly in curtain.data.polygons:
    poly.use_smooth = True
S.assign(curtain, curtain_mat)

# ---------- light: low golden sun through the window = KEY; sky = soft fill through the same opening
S.world_sky(sun_elevation=16, sun_rotation=195, strength=1.0, sun_lamp_strength=7.0, sun_angle=0.7)
S.volume_box(location=(0, -0.35, 1.5), size=(5.9, 6.1, 2.95), density=0.02, anisotropy=0.65)
S.point_light("LanternGlow", (-0.6, 1.95, 0.22), energy=6, radius=0.03, kelvin=1900)

# ---------- cameras: coverage. wide = 40mm seated eye-line with the push-in; others are stills for G4
focus = bpy.data.objects.new("FocusTarget", None)
scene.collection.objects.link(focus)
focus.location = (0.35, 1.5, 0.7)
SHOTS = {  # name: (lens mm, location, target, f-stop, focus point)
    "wide":   (40, (2.0, -2.2, 1.05), (-0.1, 1.4, 0.9), 2.8, (0.35, 1.5, 0.7)),
    "medium": (55, (1.55, -0.35, 0.95), (0.25, 1.6, 0.62), 2.0, (0.3, 1.5, 0.6)),
    "insert": (50, (-0.05, 0.9, 0.24), (-0.6, 1.95, 0.16), 2.0, (-0.6, 1.95, 0.2)),
    "window": (28, (1.1, 2.25, 1.15), (-3.0, 0.6, 1.2), 4.0, (-2.8, 1.2, 1.4)),   # reverse, against the light
}
shot_list = argv[argv.index("--shot") + 1].split(",") if "--shot" in argv else ["wide"]
cam = S.camera("Cam", lens=40, location=SHOTS["wide"][1], target=SHOTS["wide"][2], fstop=2.8, focus=focus)
aim = bpy.data.objects.new("CamAim", None)
scene.collection.objects.link(aim)
aim.location = SHOTS["wide"][2]

def set_shot(name):
    lens, loc, tgt, fstop, fpt = SHOTS[name]
    cam.data.lens, cam.data.dof.aperture_fstop = lens, fstop
    cam.location, aim.location, focus.location = loc, tgt, fpt
    S.look_at(cam, tgt)

S.enable_ai_passes()
print("SCENE_REPORT", S.scene_report())

if "--frames" in argv:
    S.animate_move(cam, [(1, (2.0, -2.2, 1.05)), (96, (1.6, -1.55, 1.0))], target=aim)
    S.handheld(cam, strength=0.002, scale=30)
    step = int(argv[argv.index("--step") + 1]) if "--step" in argv else 1
    S.render_frames(os.path.join(OUT, "frames"), 1, 96, step=step)
else:
    import time
    for name in shot_list:
        set_shot(name)
        t0 = time.time()
        S.render_still(os.path.join(OUT, f"nook_v4_{name}.png"), frame=1)
        print("RENDER_TIME", name, round(time.time() - t0, 1), "s", flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "reading_nook.blend"))
print("DONE", OUT)
