"""Interpenetration check for the separation shots: builds a shot, then for every frame tests whether the hardware
that separates ever passes through the hardware it leaves (mesh-mesh overlap with BVH trees, world space).

  python3 check_clearance.py SHOT [--step 2]

Groups are object-name tests applied to every mesh in the scene; plumes, smoke, puffs and glows are ignored."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
from mathutils.bvhtree import BVHTree
import film
import lib as L

SKIP = ("pl", "plume", "puff", "smoke", "glow", "shock", "wake", "vol", "trench", "column", "vent", "halo", "blur",
        "dust", "flame", "ring", "lab_", "spark", "cable", "bridle", "line", "umbil", "riser", "susp")


def under(names):
    """mesh objects whose own name or any ancestor's name starts with one of `names`"""
    def test(o):
        p = o
        while p is not None:
            if any(p.name.startswith(n) for n in names):
                return True
            p = p.parent
        return False
    return test


def default_skip(o):
    return bool(o.get("fx")) or any(k in o.name.lower() for k in SKIP)


def minus(a, b):
    return lambda o: a(o) and not b(o)


def anyof(*ts):
    return lambda o: any(t(o) for t in ts)


U = lambda *n: under(list(n))
CRAFT_INNER = U("ds_root", "pv_root")
# shot -> list of (label, moving-group test, other-group test)
PAIRS = {
    "s03_srb": [(f"srb{k}", U(f"srb{k}"), minus(U("atlas"), U("srb"))) for k in range(4)]
             + [("srb0-srb1", U("srb0"), U("srb1")), ("srb2-srb3", U("srb2"), U("srb3"))],
    "s04_fairing": [(f"fairing{k}", U(f"plf_hinge{k}"), anyof(U("centaur"), U("m2020_root"), U("atlas_core"))) for k in range(2)]
                   + [("fairing0-fairing1", U("plf_hinge0"), U("plf_hinge1"))],
    "s05_centaur": [("core-centaur", U("atlas_core"), U("centaur"))],
    "s06_sep": [("spacecraft-centaur", U("m2020_root"), minus(U("centaur"), U("m2020_root")))],
    "s08_approach": [("cruise-aeroshell", U("cruise_stage"), minus(U("m2020_root"), U("cruise_stage")), 745)]
                    + [(f"cbm{k}", U(f"cbm{k}"), minus(U("m2020_root"), U(f"cbm{k}"))) for k in range(2)],
    "s10_chute": [("rover-heatshield (mated)", U("pv_root"), U("heatshield")), ("descent-backshell (mated)", U("ds_root"), U("backshell")),
                  ("heatshield-rest", U("heatshield"), minus(anyof(U("m2020_root"), CRAFT_INNER), U("heatshield", "chute_root")), 1000)],
    "s11_powered": [("backshell-descent", minus(U("m2020_root"), anyof(CRAFT_INNER, U("chute_root"))), CRAFT_INNER, 1046)],
    "s12_skycrane": [("rover-descent", U("pv_root"), U("ds_root"))],
}


def bvh(objs, dg):
    verts, polys = [], []
    for o in objs:
        oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world
        base = len(verts)
        verts += [mw @ v.co for v in me.vertices]
        polys += [[base + i for i in p.vertices] for p in me.polygons]
        oe.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys) if polys else None


def main():
    a = sys.argv[1:]
    shot = a[0]; step = int(a[a.index("--step") + 1]) if "--step" in a else 2
    film.RES, film.SPP = (320, 180), 1
    L.reset(); L._M.clear(); film.BUILD[shot]()
    f0, f1 = film.SHOTS[shot]
    sc = bpy.context.scene
    meshes = [o for o in sc.objects if o.type == "MESH" and not default_skip(o)]
    worst = {}
    for f in range(f0, f1 + 1, step):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for lab, ta, tb, *after in PAIRS[shot]:
            if after and f < after[0]:
                continue          # still mated: parts touching at the interface is expected
            A = [o for o in meshes if ta(o) and not o.hide_render]; B = [o for o in meshes if tb(o) and not o.hide_render]
            ba, bb = bvh(A, dg), bvh(B, dg)
            if ba and bb:
                n = len(ba.overlap(bb))
                if n:
                    worst.setdefault(lab, []).append((f, n))
    if "--detail" in a:
        for f in [int(x) for x in a[a.index("--detail") + 1].split(",")]:
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
            for lab, ta, tb, *_ in PAIRS[shot]:
                A = [o for o in meshes if ta(o) and not o.hide_render]; B = [o for o in meshes if tb(o) and not o.hide_render]
                tb_ = {o.name: bvh([o], dg) for o in B}
                for oa in A:
                    t1 = bvh([oa], dg)
                    if not t1:
                        continue
                    for nb, t2 in tb_.items():
                        if t2 and t1.overlap(t2):
                            print(f"  f{f} {lab}: {oa.name} x {nb} ({len(t1.overlap(t2))})")
    if not worst:
        print(f"CLEAR {shot}: no interpenetration in {f0}-{f1}")
    for lab, ta, tb, *_ in PAIRS[shot]:
        print(f"  group {lab}: {sum(map(ta, meshes))} vs {sum(map(tb, meshes))} meshes")
    for lab, hits in worst.items():
        print(f"OVERLAP {shot} {lab}: {len(hits)} frames, first {hits[0][0]}, last {hits[-1][0]}, max {max(h[1] for h in hits)} tri pairs")


if __name__ == "__main__":
    main()
