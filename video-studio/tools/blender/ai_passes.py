#!/usr/bin/env python
"""ai_passes.py - export AI-control passes from a Blender scene (TESTED on Blender 5.3.1, headless bpy).

Passes: depth, normal, clay, lineart, mask, camera, pose, beauty_first
Usage (bpy module python or `blender -b -P`):
  python ai_passes.py scene.blend --out DIR --passes depth,normal,clay,lineart,mask,camera \
      [--res 832x480] [--fps 16] [--start 1 --end 81] [--near 0.5 --far 30] [--depth-mode linear|inverse]
      [--engine CYCLES|BLENDER_EEVEE] [--armature NAME --pose-map map.json] [--mp4]
  blender -b scene.blend -P ai_passes.py -- --out DIR --passes depth     (no .blend positional in this mode)

Design notes (all verified in 5.3.1):
 * Uses view_layer.material_override (not the compositor: the compositor API changed in 5.x, scene.node_tree is gone).
 * depth/normal/mask are written with view_transform 'Raw' so PNG value == linear value (Standard would apply the sRGB curve).
 * Cycles needs addon_utils.enable("cycles") when using the bpy module headless.
 * Output: DIR/<pass>/<pass>_0001.png ... and, with --mp4, DIR/<pass>.mp4 (libx264 crf 12, yuv420p) via ffmpeg.
"""
import sys, os, json, math, argparse, subprocess, shutil
import bpy
import mathutils
from bpy_extras.object_utils import world_to_camera_view

# ---------------------------------------------------------------- setup helpers
def _engine(scene, name):
    if name == "CYCLES":
        try:
            import addon_utils
            addon_utils.enable("cycles")
        except Exception:
            pass
    scene.render.engine = name
    if name == "CYCLES":
        scene.cycles.device = "CPU"
        scene.cycles.samples = 1
        scene.cycles.use_denoising = False
        scene.cycles.use_adaptive_sampling = False
        scene.cycles.filter_width = 0.01   # ~aliased: crisp edges, no grey halos in ID/depth

def _output(scene, w, h, fps, start, end, color="RGB"):
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.fps = fps
    scene.frame_start, scene.frame_end = start, end
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = color
    r.image_settings.color_depth = "8"
    r.film_transparent = False

def _transform(scene, raw):
    vs = scene.view_settings
    vs.view_transform = "Raw" if raw else "Standard"
    vs.look = "None"
    vs.exposure, vs.gamma = 0.0, 1.0
    scene.display_settings.display_device = "sRGB"

def _world(scene, rgb=(0, 0, 0), strength=1.0):
    if scene.world is None:
        scene.world = bpy.data.worlds.new("AIP_World")
    scene.world.use_nodes = True
    nt = scene.world.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (*rgb, 1)
    bg.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs["Surface"])

def _emission_mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m

def make_depth_material(near, far, mode="linear"):
    """near -> white (1.0), far -> black (0.0). mode 'inverse' = disparity-like (1/z), closer to Depth-Anything output."""
    m = bpy.data.materials.new("AIP_DEPTH")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    cam = nt.nodes.new("ShaderNodeCameraData")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    em = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    src = cam.outputs["View Z Depth"]            # planar depth along camera axis
    if mode == "inverse":
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "DIVIDE"
        inv.inputs[0].default_value = 1.0
        nt.links.new(src, inv.inputs[1])
        src = inv.outputs[0]
        mr.inputs["From Min"].default_value = 1.0 / far
        mr.inputs["From Max"].default_value = 1.0 / near
        mr.inputs["To Min"].default_value = 0.0
        mr.inputs["To Max"].default_value = 1.0
    else:
        mr.inputs["From Min"].default_value = near
        mr.inputs["From Max"].default_value = far
        mr.inputs["To Min"].default_value = 1.0
        mr.inputs["To Max"].default_value = 0.0
    nt.links.new(src, mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m

def make_normal_material():
    """Camera-space normal, OpenGL convention (x right, y up, z toward camera), packed n*0.5+0.5."""
    m = bpy.data.materials.new("AIP_NORMAL")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    vt = nt.nodes.new("ShaderNodeVectorTransform")
    vt.vector_type, vt.convert_from, vt.convert_to = "NORMAL", "WORLD", "CAMERA"
    mp = nt.nodes.new("ShaderNodeVectorMath")
    mp.operation = "MULTIPLY_ADD"
    mp.inputs[1].default_value = (0.5, 0.5, 0.5)
    mp.inputs[2].default_value = (0.5, 0.5, 0.5)
    em = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(geo.outputs["Normal"], vt.inputs["Vector"])
    nt.links.new(vt.outputs["Vector"], mp.inputs[0])
    nt.links.new(mp.outputs["Vector"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m

def make_clay_material(grey=0.6):
    m = bpy.data.materials.new("AIP_CLAY")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (grey, grey, grey, 1)
    b.inputs["Roughness"].default_value = 0.9
    return m

PALETTE = [(1, 0, 0), (0, 0.6, 1), (0, 1, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 0.5, 0), (0.5, 0, 1),
           (0.5, 1, 0), (1, 0, 0.5), (0, 0.5, 0.5), (0.6, 0.4, 0.2), (0.8, 0.8, 0.8), (0.3, 0.3, 0.9)]

def _render_anim(scene, out_dir, prefix):
    os.makedirs(out_dir, exist_ok=True)
    scene.render.filepath = os.path.join(out_dir, prefix + "_")
    bpy.ops.render.render(animation=True)
    return sorted(f for f in os.listdir(out_dir) if f.startswith(prefix + "_") and f.endswith(".png"))

def _mp4(scene, d, prefix, out_mp4):
    if not shutil.which("ffmpeg"):
        print("ffmpeg not found; skipping mp4"); return
    # Blender names files prefix_0001.png (frame number, 4 digits); start_number = first frame
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(scene.render.fps),
                    "-start_number", str(scene.frame_start), "-i", os.path.join(d, prefix + "_%04d.png"),
                    "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", out_mp4], check=True)

# ---------------------------------------------------------------- passes
def render_override(scene, mat, out, name, raw, world_rgb, mp4):
    _transform(scene, raw)
    _world(scene, world_rgb)
    vl = scene.view_layers[0]
    old = vl.material_override
    vl.material_override = mat
    try:
        _render_anim(scene, os.path.join(out, name), name)
    finally:
        vl.material_override = old
    if mp4:
        _mp4(scene, os.path.join(out, name), name, os.path.join(out, name + ".mp4"))

def render_mask(scene, out, mp4):
    """Flat unique colour per mesh object (by sorted name); writes mask_legend.json. Restores original materials."""
    _transform(scene, True)
    _world(scene, (0, 0, 0))
    objs = sorted([o for o in scene.objects if o.type in ("MESH", "CURVE", "SURFACE", "META", "FONT")
                   and not o.hide_render], key=lambda o: o.name)
    legend, saved = {}, {}
    for i, o in enumerate(objs):
        rgb = PALETTE[i % len(PALETTE)]
        legend[o.name] = [round(c * 255) for c in rgb]
        saved[o] = [s.material for s in o.material_slots]
        mat = _emission_mat("AIP_ID_" + o.name, rgb)
        if o.material_slots:
            for s in o.material_slots:
                s.material = mat
        else:
            o.data.materials.append(mat)
    try:
        _render_anim(scene, os.path.join(out, "mask"), "mask")
    finally:
        for o, mats in saved.items():
            for s, m in zip(o.material_slots, mats):
                s.material = m
            if not mats:
                o.data.materials.clear()
    json.dump({"legend_rgb_255": legend, "background": [0, 0, 0]}, open(os.path.join(out, "mask_legend.json"), "w"), indent=1)
    if mp4:
        _mp4(scene, os.path.join(out, "mask"), "mask", os.path.join(out, "mask.mp4"))

def render_lineart(scene, out, mp4, thickness=1.5, invert=False):
    """Freestyle lines. Default black lines on white. invert=True -> white lines on black (canny-style)."""
    bg, fg = ((0, 0, 0), (1, 1, 1)) if invert else ((1, 1, 1), (0, 0, 0))
    _transform(scene, True)
    _world(scene, bg)
    scene.render.use_freestyle = True
    vl = scene.view_layers[0]
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("AIP_L")
    ls.select_silhouette = ls.select_border = ls.select_crease = True
    ls.select_by_visibility = True
    if ls.linestyle is None:                      # 5.x: new linesets can have no linestyle
        ls.linestyle = bpy.data.linestyles.new("AIP_LS")
    ls.linestyle.color = fg
    ls.linestyle.thickness = thickness
    mat = _emission_mat("AIP_LA_FILL", bg)         # fill matches background so only lines remain
    old = vl.material_override
    vl.material_override = mat
    try:
        _render_anim(scene, os.path.join(out, "lineart"), "lineart")
    finally:
        vl.material_override = old
        scene.render.use_freestyle = False
        vl.use_freestyle = False
    if mp4:
        _mp4(scene, os.path.join(out, "lineart"), "lineart", os.path.join(out, "lineart.mp4"))

def export_camera(scene, out):
    """Per-frame intrinsics + extrinsics. OpenCV convention: x right, y down, z forward.
    Blender camera looks down -Z with +Y up, so c2w_cv = c2w_blender @ diag(1,-1,-1,1)."""
    cam = scene.camera
    W = scene.render.resolution_x * scene.render.resolution_percentage / 100.0
    H = scene.render.resolution_y * scene.render.resolution_percentage / 100.0
    d = cam.data
    fit = d.sensor_fit
    if fit == "AUTO":
        fit = "HORIZONTAL" if W >= H else "VERTICAL"
    if fit == "HORIZONTAL":
        fx = d.lens / d.sensor_width * W
    else:
        fx = d.lens / d.sensor_height * H
    fy = fx * (scene.render.pixel_aspect_y / scene.render.pixel_aspect_x) if False else fx
    cx = W / 2.0 - d.shift_x * (W if fit == "HORIZONTAL" else H)
    cy = H / 2.0 + d.shift_y * (W if fit == "HORIZONTAL" else H)
    flip = mathutils.Matrix(((1, 0, 0, 0), (0, -1, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)))
    frames = []
    cur = scene.frame_current
    for f in range(scene.frame_start, scene.frame_end + 1):
        scene.frame_set(f)
        c2w = cam.matrix_world @ flip
        w2c = c2w.inverted()
        frames.append({"frame": f, "lens_mm": d.lens,
                       "K": [[fx, 0, cx], [0, fy, cy], [0, 0, 1]],
                       "c2w_opencv": [list(r) for r in c2w], "w2c_opencv": [list(r) for r in w2c],
                       "c2w_blender": [list(r) for r in cam.matrix_world],
                       "location": list(cam.matrix_world.translation),
                       "euler_xyz_deg": [math.degrees(a) for a in cam.matrix_world.to_euler("XYZ")]})
    scene.frame_set(cur)
    data = {"width": int(W), "height": int(H), "fps": scene.render.fps, "convention": "OpenCV (x right, y down, z forward), 4x4 row-major, world = Blender world (Z up)",
            "note": "For models expecting RealEstate10K-style rows use w2c_opencv[:3] flattened; normalise relative to frame 0 via w2c_i @ inv(w2c_0) if required.",
            "frames": frames}
    p = os.path.join(out, "camera.json")
    json.dump(data, open(p, "w"), indent=1)
    # RealEstate10K / CameraCtrl style text (used by ComfyUI-WanVideoWrapper Fun-camera nodes): per line
    # "idx fx fy cx cy 0 0 <12 floats = row-major 3x4 world-to-camera, OpenCV>", intrinsics normalised by W/H.
    # Relative-to-first-frame normalisation is done by the consumer (get_relative_pose); we keep absolute w2c.
    with open(os.path.join(out, "camera_re10k.txt"), "w") as fh:
        fh.write("synthetic_blender\n")
        for fr in frames:
            K = fr["K"]
            row = [fr["frame"] - scene.frame_start, K[0][0] / W, K[1][1] / H, K[0][2] / W, K[1][2] / H, 0, 0]
            row += [v for r in fr["w2c_opencv"][:3] for v in r]
            fh.write(" ".join("%.9g" % v for v in row) + "\n")
    return p

# OpenPose COCO-18
LIMBS = [(1, 2), (1, 5), (2, 3), (3, 4), (5, 6), (6, 7), (1, 8), (8, 9), (9, 10), (1, 11), (11, 12), (12, 13),
         (1, 0), (0, 14), (14, 16), (0, 15), (15, 17)]
COLORS = [(255, 0, 0), (255, 85, 0), (255, 170, 0), (255, 255, 0), (170, 255, 0), (85, 255, 0), (0, 255, 0), (0, 255, 85),
          (0, 255, 170), (0, 255, 255), (0, 170, 255), (0, 85, 255), (0, 0, 255), (85, 0, 255), (170, 0, 255),
          (255, 0, 255), (255, 0, 170), (255, 0, 85)]
# default map: keypoint index -> [bone, 'head'|'tail'] ; names match the generated test armature / simple rigs. EDIT per rig.
DEFAULT_POSE_MAP = {
    "0": ["head", "tail"], "1": ["neck", "head"],
    "2": ["upper_arm.R", "head"], "3": ["forearm.R", "head"], "4": ["forearm.R", "tail"],
    "5": ["upper_arm.L", "head"], "6": ["forearm.L", "head"], "7": ["forearm.L", "tail"],
    "8": ["thigh.R", "head"], "9": ["shin.R", "head"], "10": ["shin.R", "tail"],
    "11": ["thigh.L", "head"], "12": ["shin.L", "head"], "13": ["shin.L", "tail"],
    "14": ["eyeR", "obj"], "15": ["eyeL", "obj"], "16": ["earR", "obj"], "17": ["earL", "obj"]}
# eyes/ears have no bones in most rigs: parent small empties named eyeR/eyeL/earR/earL to the head bone ("obj" = use object position).
# Missing keypoints are skipped (limbs touching them are not drawn).

def _kp_world(arm, spec):
    name, which = spec
    if which == "obj":                              # world position of an object (e.g. an empty parented to the head bone)
        o = bpy.data.objects.get(name)
        return o.matrix_world.translation.copy() if o else None
    pb = arm.pose.bones.get(name)
    if pb is None:
        return None
    return arm.matrix_world @ (pb.head if which == "head" else pb.tail)

def render_pose(scene, out, armature, pose_map, mp4):
    """Draw OpenPose-style skeleton PNGs (black bg) by projecting bone positions through the scene camera. Needs numpy + cv2."""
    import numpy as np, cv2
    arm = bpy.data.objects[armature]
    cam = scene.camera
    W, H = scene.render.resolution_x, scene.render.resolution_y
    d = os.path.join(out, "pose")
    os.makedirs(d, exist_ok=True)
    s = max(2, int(H / 120))
    cur = scene.frame_current
    for f in range(scene.frame_start, scene.frame_end + 1):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        pts = {}
        for k, spec in pose_map.items():
            p = _kp_world(arm, spec)
            if p is None:
                continue
            v = world_to_camera_view(scene, cam, p)
            if v.z > 0:
                pts[int(k)] = (v.x * W, (1 - v.y) * H)
        img = np.zeros((H, W, 3), np.uint8)
        for i, (a, b) in enumerate(LIMBS):
            if a in pts and b in pts:
                (x1, y1), (x2, y2) = pts[a], pts[b]
                L = math.hypot(x1 - x2, y1 - y2)
                ang = math.degrees(math.atan2(y1 - y2, x1 - x2))
                poly = cv2.ellipse2Poly((int((x1 + x2) / 2), int((y1 + y2) / 2)), (max(1, int(L / 2)), s), int(ang), 0, 360, 1)
                cv2.fillConvexPoly(img, poly, tuple(int(c * 0.6) for c in COLORS[i][::-1]))
        for k, (x, y) in pts.items():
            cv2.circle(img, (int(x), int(y)), s, COLORS[k][::-1], -1)
        cv2.imwrite(os.path.join(d, "pose_%04d.png" % f), img)
    scene.frame_set(cur)
    if mp4:
        _mp4(scene, d, "pose", os.path.join(out, "pose.mp4"))

def render_beauty_first(scene, out, samples=32):
    scene.frame_set(scene.frame_start)
    _transform(scene, False)
    vl = scene.view_layers[0]
    vl.material_override = None
    scene.render.use_freestyle = False
    scene.render.filepath = os.path.join(out, "first_frame.png")
    if scene.render.engine == "CYCLES":
        scene.cycles.samples = samples
        scene.cycles.use_denoising = True
    bpy.ops.render.render(write_still=True)

# ---------------------------------------------------------------- driver
def run(passes, out, res=(832, 480), fps=16, start=None, end=None, near=0.5, far=30.0, depth_mode="linear",
        engine="CYCLES", armature=None, pose_map=None, mp4=True, line_thickness=1.5, line_invert=False):
    scene = bpy.context.scene
    os.makedirs(out, exist_ok=True)
    start = scene.frame_start if start is None else start
    end = scene.frame_end if end is None else end
    _engine(scene, engine)
    _output(scene, res[0], res[1], fps, start, end)
    for p in passes:
        if p == "depth":
            render_override(scene, make_depth_material(near, far, depth_mode), out, "depth", True, (0, 0, 0), mp4)
        elif p == "normal":
            render_override(scene, make_normal_material(), out, "normal", True, (0.5, 0.5, 1.0), mp4)  # bg = +Z facing camera
        elif p == "clay":
            # soft light: world grey 0.8 gives ambient clay look w/o lights (Cycles 1 spp is noisy -> use 16 spp + denoise)
            if scene.render.engine == "CYCLES":
                scene.cycles.samples, scene.cycles.use_denoising = 16, True
            render_override(scene, make_clay_material(), out, "clay", False, (0.8, 0.8, 0.8), mp4)
            if scene.render.engine == "CYCLES":
                scene.cycles.samples, scene.cycles.use_denoising = 1, False
        elif p == "mask":
            render_mask(scene, out, mp4)
        elif p == "lineart":
            render_lineart(scene, out, mp4, line_thickness, line_invert)
        elif p == "camera":
            print("camera ->", export_camera(scene, out))
        elif p == "pose":
            if not armature:
                raise SystemExit("--armature required for pose")
            render_pose(scene, out, armature, pose_map or DEFAULT_POSE_MAP, mp4)
        elif p == "beauty_first":
            render_beauty_first(scene, out)
        else:
            raise SystemExit("unknown pass " + p)
    json.dump({"res": res, "fps": fps, "start": start, "end": end, "near": near, "far": far, "depth_mode": depth_mode,
               "engine": engine, "passes": passes, "blender": bpy.app.version_string},
              open(os.path.join(out, "passport.json"), "w"), indent=1)

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--" in argv:                                   # blender -b x.blend -P ai_passes.py -- args
        argv = argv[argv.index("--") + 1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("blend", nargs="?")
    ap.add_argument("--out", required=True)
    ap.add_argument("--passes", default="depth,camera")
    ap.add_argument("--res", default="832x480")
    ap.add_argument("--fps", type=int, default=16)
    ap.add_argument("--start", type=int)
    ap.add_argument("--end", type=int)
    ap.add_argument("--near", type=float, default=0.5)
    ap.add_argument("--far", type=float, default=30.0)
    ap.add_argument("--depth-mode", default="linear", choices=["linear", "inverse"])
    ap.add_argument("--engine", default="CYCLES")
    ap.add_argument("--armature")
    ap.add_argument("--pose-map")
    ap.add_argument("--no-mp4", action="store_true")
    ap.add_argument("--line-thickness", type=float, default=1.5)
    ap.add_argument("--line-invert", action="store_true")
    a = ap.parse_args(argv)
    if a.blend:
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend))
    w, h = (int(x) for x in a.res.lower().split("x"))
    pm = json.load(open(a.pose_map)) if a.pose_map else None
    run([p.strip() for p in a.passes.split(",") if p.strip()], a.out, (w, h), a.fps, a.start, a.end, a.near, a.far,
        a.depth_mode, a.engine, a.armature, pm, not a.no_mp4, a.line_thickness, a.line_invert)

if __name__ == "__main__":
    main()
