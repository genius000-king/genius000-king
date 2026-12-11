"""NASA/JPL-Caltech official 3D models (public, NASA 3D Resources): Perseverance and Ingenuity.
Imported as-is (geometry + PBR materials), re-rooted so: wheel bottoms at z = 0, front = +X.
Wheels are split into six spinning groups; each side's suspension can rotate for the sky-crane deploy."""
import math
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
import lib as L

NASA3D = L.ASSETS + "/nasa3d"


def _import(path, prefix):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    objs = [o for o in bpy.data.objects if o not in before]
    for o in objs:
        o.name = prefix + o.name
    return objs


def _split_loose(o):
    """Separate a mesh into loose parts; return the new objects (including o)."""
    for x in bpy.context.selected_objects:
        x.select_set(False)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.mesh.separate(type="LOOSE")
    bpy.context.view_layer.update()
    return list(bpy.context.selected_objects)


def _center(o):
    me = o.data; co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3); mw = np.array(o.matrix_world)
    w = co @ mw[:3, :3].T + mw[:3, 3]
    return Vector(w.mean(0)), Vector(w.min(0)), Vector(w.max(0))


def _reparent(o, parent):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy(); o.parent = parent; o.matrix_parent_inverse.identity(); o.matrix_world = mw


def build_perseverance():
    objs = _import(f"{NASA3D}/Perseverance.glb", "pv_")
    root = L.empty("pv_root")
    body = L.empty("pv_body", parent=root)
    top = [o for o in objs if o.parent is None]
    # NASA model: front = -Y, ground at z = 0. Rotate the whole thing so front = +X.
    holder = L.empty("pv_holder", parent=body); holder.rotation_euler = (0, 0, math.pi / 2)
    for o in top:
        o.parent = holder
    bpy.context.view_layer.update()
    P = {"root": root, "body": body, "objs": objs, "spins": []}
    byname = {o.name[3:]: o for o in objs}
    # ---- wheels: copy the single wheel mesh six times, keep only one wheel's faces in each (by position)
    wh = byname.get("Wheels_objs")
    if wh is not None:
        bpy.context.view_layer.update()
        me = wh.data; n = len(me.vertices)
        co = np.zeros(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        mw = np.array(wh.matrix_world); wco = co @ mw[:3, :3].T + mw[:3, 3]
        kx = np.where(wco[:, 0] > 0.45, 1, np.where(wco[:, 0] < -0.35, -1, 0)); ky = np.where(wco[:, 1] > 0, 1, -1)
        lab = (kx + 1) * 2 + (ky + 1) // 2
        pc = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", pc)
        lv = np.zeros(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv)
        plab = lab[lv[pc]]
        for g in np.unique(lab):
            ob = wh.copy(); ob.data = wh.data.copy(); L.link(ob)      # same parent / placement as the source wheel
            bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[f for i, f in enumerate(bm.faces) if plab[i] != g], context="FACES")
            bm.to_mesh(ob.data); bm.free()
            if ob.parent is not wh.parent:
                ob.parent = wh.parent; ob.matrix_parent_inverse = wh.matrix_parent_inverse.copy()
            bpy.context.view_layer.update()
            _, lo, hi = _center(ob); ctr = (lo + hi) / 2          # true world centre of this wheel (hub)
            pivot = L.empty(f"pv_wheel{g}", tuple(ctr), body)     # body is at the origin while building
            _reparent(ob, pivot)
            P["spins"].append(pivot)
        bpy.data.objects.remove(wh)
        P["objs"] = [o for o in bpy.data.objects if o.name.startswith("pv_")]
    # ---- mast (head + base) and suspension handles
    P["head"] = byname.get("head"); P["mast_base"] = byname.get("base")
    P["suspension"] = byname.get("suspension")
    return P


def build_ingenuity():
    objs = _import(f"{NASA3D}/Ingenuity.glb", "ig_")
    root = L.empty("ig_root")
    top = [o for o in objs if o.parent is None]
    for o in top:
        o.parent = root
    byname = {o.name[3:]: o for o in objs}
    P = {"root": root, "objs": objs, "rotors": [byname.get("rotors_01"), byname.get("rotors_02")]}
    return P


MAST_PARTS = ("head", "base", "probe")


def stow_mast(P, keys=None, angle=-88.0):
    """Fold the Remote Sensing Mast flat toward the rear, as it is stowed for cruise and landing.
    keys [(frame, amount 0..1)] animates the raise (1 = stowed, 0 = up)."""
    objs = [bpy.data.objects.get("pv_" + n) for n in MAST_PARTS]
    objs = [o for o in objs if o is not None and o.parent is not None and o.parent.name == "pv_holder"]
    if not objs:
        return None
    holder = objs[0].parent
    pivot = L.empty("pv_mast_pivot", (-0.55, -0.72, 1.24), holder)
    bpy.context.view_layer.update()
    for o in objs:
        mw = o.matrix_world.copy(); o.parent = pivot; o.matrix_parent_inverse = pivot.matrix_world.inverted(); o.matrix_world = mw
    pivot.rotation_euler = (math.radians(angle), 0, 0)
    if keys:
        for f, v in keys:
            pivot.rotation_euler = (math.radians(angle) * v, 0, 0); pivot.keyframe_insert("rotation_euler", frame=f)
    P["mast_pivot"] = pivot
    return pivot
