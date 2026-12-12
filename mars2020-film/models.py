"""Hardware models built from published dimensions (metres).
Atlas V 541 · Mars 2020 aeroshell + cruise stage · descent stage · Perseverance · Ingenuity · DGB parachute."""
import math, os
import numpy as np
import bpy
from mathutils import Vector
import lib as L
from lib import M

TAU = 2 * math.pi


def nozzle(name, throat_r, exit_r, length, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), m="nozzle", segs=48, lip=True):
    """Bell nozzle hanging down from z=0 (throat) to z=-length (exit), thin wall via Solidify."""
    prof = []
    for i in range(13):
        t = i / 12
        r = throat_r + (exit_r - throat_r) * (1 - (1 - t) ** 1.8)
        prof.append((r, -length * t))
    prof = prof[::-1]
    o = L.lathe(name, prof, segs, parent, cap_bottom=False, cap_top=False)
    s = o.modifiers.new("sol", "SOLIDIFY"); s.thickness = max(exit_r * 0.03, 0.006)
    o.location = loc; o.rotation_euler = rot
    L.set_mat(o, M(m))
    # dark inner throat glow surface for when the engine is lit
    return o


# ======================================================================== Atlas V 541
def build_atlas():
    root = L.empty("atlas_root")
    P = {"root": root}
    # --- Atlas common core booster (3.81 m x 32.5 m), RD-180
    core = L.empty("atlas_core", parent=root); P["core"] = core
    # top: the RL10 nozzle hangs ~2 m down inside the interstage, so the visible top of the core is a dished
    # bulkhead below it (a flat cap at 33.3 m would put the nozzle inside solid tank)
    body = L.lathe("ccb", [(1.70, 0.0), (1.905, 0.9), (1.905, 32.5), (1.905, 33.3), (1.5, 31.9), (0.9, 31.0), (0.0, 30.7)], 96, core,
                   cap_top=False)
    L.set_mat(body, M("atlas_orange"))
    # tank weld rings + aft skirt (dark bands)
    for z in (1.0, 2.6, 21.9, 32.3):
        r = L.lathe(f"ccb_ring{z}", [(1.915, z - 0.06), (1.918, z), (1.915, z + 0.06)], 96, core, cap_bottom=False, cap_top=False)
        L.set_mat(r, M("dark_metal"))
    aft = L.lathe("ccb_aft", [(1.55, -0.25), (1.72, 0.0), (1.72, 0.05)], 96, core); L.set_mat(aft, M("black"))
    # raceway (cable tunnel) along +Y, and LO2 feedline fairing
    rw = L.box("raceway", (0.22, 0.16, 29.5), (0, 1.98, 17.2), core, bev=0.03); L.set_mat(rw, M("atlas_orange"))
    fl = L.cyl("feedline", 0.12, 20.0, (0.55, 1.88, 11.0), core, 24); L.set_mat(fl, M("atlas_orange"))
    # RD-180: two bells, gimballed, 1.43 m exit each
    for i, x in enumerate((-0.72, 0.72)):
        n = nozzle(f"rd180_{i}", 0.22, 0.71, 2.6, core, (x, 0, -0.25)); P[f"rd180_{i}"] = n
        h = L.cyl(f"rd180_pump{i}", 0.28, 0.6, (x, 0, 0.05), core, 24); L.set_mat(h, M("dark_metal"))
    # --- boattail / interstage up to the 5.4 m fairing
    isa = L.lathe("isa", [(1.905, 33.3), (1.905, 33.9), (2.70, 35.6)], 96, core, cap_bottom=False, cap_top=False)   # open ring: the Centaur leaves through it
    isa.modifiers.new("sol", "SOLIDIFY").thickness = 0.04; L.set_mat(isa, M("fairing"))
    isa_ring = L.lathe("isa_ring", [(2.71, 35.45), (2.73, 35.55), (2.71, 35.65)], 96, core, cap_bottom=False, cap_top=False)
    L.set_mat(isa_ring, M("dark_metal"))
    # --- 4 x AJ-60A solid rocket boosters (1.58 m x 20 m), nozzles canted 3 deg
    P["srbs"] = []
    for k, az in enumerate((40, 140, 220, 320)):
        a = math.radians(az); rr = 1.905 + 0.79 + 0.06
        srb = L.empty(f"srb{k}", (rr * math.cos(a), rr * math.sin(a), 0), root)
        srb.rotation_euler = (0, 0, a)
        prof = [(0.70, 1.3), (0.79, 1.7), (0.79, 17.6)]
        for i in range(1, 9):  # ogive nose, slanted look via aft-facing cone
            t = i / 8; prof.append((0.79 * math.cos(t * math.pi / 2) ** 0.85, 17.6 + 2.7 * math.sin(t * math.pi / 2)))
        b = L.lathe(f"srb_body{k}", prof, 48, srb); L.set_mat(b, M("white_paint"))
        tip = L.lathe(f"srb_tip{k}", [(0.42, 19.4), (0.30, 19.9), (0.0, 20.32)], 32, srb); L.set_mat(tip, M("dark_metal"))
        n = nozzle(f"srb_noz{k}", 0.24, 0.62, 1.6, srb, (0.0, 0, 1.35), (0, math.radians(-3), 0), m="dark_metal")
        for z in (5.5, 12.0):
            st = L.lathe(f"srb_band{k}_{z}", [(0.80, z - 0.08), (0.81, z), (0.80, z + 0.08)], 48, srb, cap_bottom=False, cap_top=False)
            L.set_mat(st, M("dark_metal"))
        strut = L.box(f"srb_strut{k}", (0.5, 0.18, 0.18), (-0.45, 0, 17.0), srb, 0.02); L.set_mat(strut, M("dark_metal"))
        strut2 = L.box(f"srb_strut_b{k}", (0.5, 0.25, 0.25), (-0.45, 0, 2.2), srb, 0.02); L.set_mat(strut2, M("dark_metal"))
        P["srbs"].append(srb); srb["nozzle"] = n.name
    # --- Centaur upper stage (3.05 m x 12.7 m) + RL10C-1 inside the fairing
    cen = L.empty("centaur", (0, 0, 0), root); P["centaur"] = cen
    cb = L.lathe("centaur_body", [(1.2, 33.4), (1.525, 33.9), (1.525, 45.6), (1.25, 46.2)], 96, cen)
    L.set_mat(cb, M("silver_mli"))
    fwd = L.lathe("centaur_fwd", [(1.535, 44.8), (1.54, 45.6), (1.535, 45.7)], 96, cen, cap_bottom=False, cap_top=False)
    L.set_mat(fwd, M("dark_metal"))
    P["rl10"] = nozzle("rl10", 0.12, 0.73, 2.2, cen, (0, 0, 33.4), m="nozzle")
    paf = L.lathe("paf", [(1.25, 46.2), (0.85, 46.9)], 64, cen, cap_top=False)   # hollow adapter cone: the cruise
    paf.modifiers.new("sol", "SOLIDIFY").thickness = 0.03; L.set_mat(paf, M("dark_metal"))   # stage hub nests in it
    # --- 5-m payload fairing: two shells that hinge open at the base
    prof = [(2.70, 35.65), (2.70, 46.4)]
    for i in range(1, 15):
        t = i / 14
        prof.append((2.70 * math.cos(t * math.pi / 2) ** 0.75 + 0.0001, 46.4 + 10.3 * math.sin(t * math.pi / 2)))
    P["fairing"] = []
    for k, (a0, a1) in enumerate(((-math.pi / 2, math.pi / 2), (math.pi / 2, 3 * math.pi / 2))):
        mid = (a0 + a1) / 2
        hinge = L.empty(f"plf_hinge{k}", (2.70 * math.cos(mid), 2.70 * math.sin(mid), 35.65), root)
        sh = L.lathe(f"plf{k}", [(r, z - 35.65) for r, z in prof], 48, hinge, cap_bottom=False, cap_top=False, a0=a0, a1=a1)
        sh.location = (-2.70 * math.cos(mid), -2.70 * math.sin(mid), 0)
        so = sh.modifiers.new("sol", "SOLIDIFY"); so.thickness = 0.06; so.offset = -1
        L.set_mat(sh, M("fairing"))
        seam = L.lathe(f"plf_seam{k}", [(2.715, 8.0), (2.72, 8.1), (2.715, 8.2)], 48, hinge, cap_bottom=False, cap_top=False, a0=a0, a1=a1)
        seam.location = sh.location; L.set_mat(seam, M("dark_metal"))
        P["fairing"].append(hinge)
    return P


# ======================================================================== Mars 2020 flight system
def build_cruise_stage(parent, z0):
    """MSL-heritage cruise stage, 4 m: solar array annulus on top, radiator rim, propellant tanks, MGA."""
    cs = L.empty("cruise_stage", (0, 0, z0), parent)
    ring = L.lathe("cs_rim", [(1.98, 0.0), (2.0, 0.04), (2.0, 0.5), (1.98, 0.55)], 96, cs, cap_bottom=False, cap_top=False)
    L.set_mat(ring, M("white_paint"))
    # radiator panels on the rim (10 of them)
    for k in range(10):
        a = TAU * k / 10
        p = L.box(f"cs_rad{k}", (0.012, 0.75, 0.38), (2.01 * math.cos(a), 2.01 * math.sin(a), 0.28), cs, 0.004,
                  rot=(0, 0, a)); L.set_mat(p, M("alu"))
    deck = L.lathe("cs_deck", [(0.0, 0.05), (1.98, 0.05)], 96, cs, cap_bottom=False, cap_top=False); L.set_mat(deck, M("gold_mli"))
    # solar array annulus (top face, faces the Sun in cruise)
    sa = L.lathe("cs_solar", [(0.85, 0.555), (1.97, 0.555)], 120, cs, cap_bottom=False, cap_top=False, smooth=False)
    L.set_mat(sa, M("solar"))
    for k in range(10):   # gold trim between array sectors + diagonal sub-panel strips (as in JPL imagery)
        a = TAU * k / 10
        L.set_mat(L.box(f"cs_gold{k}", (1.14, 0.035, 0.012), (1.41 * math.cos(a), 1.41 * math.sin(a), 0.562), cs, 0.003,
                        rot=(0, 0, a)), M("gold_mli"))
        a2 = a + TAU / 20
        L.set_mat(L.box(f"cs_goldd{k}", (0.8, 0.02, 0.01), (1.45 * math.cos(a2), 1.45 * math.sin(a2), 0.561), cs, 0.003,
                        rot=(0, 0, a2 + 0.5)), M("gold_mli"))
    for r in (0.86, 1.965):
        L.set_mat(L.lathe(f"cs_edge{r}", [(r - 0.02, 0.556), (r + 0.02, 0.556), (r + 0.02, 0.575), (r - 0.02, 0.575)], 96, cs,
                          cap_bottom=False, cap_top=False), M("gold_mli"))
    for k in range(24):   # rim fastener holes / vents
        a = TAU * (k + 0.5) / 24
        L.set_mat(L.cyl(f"cs_hole{k}", 0.035, 0.02, (2.005 * math.cos(a), 2.005 * math.sin(a), 0.12), cs, 12,
                        rot=(0, math.pi / 2, a)), M("black"))
    hub = L.cyl("cs_hub", 0.84, 0.5, (0, 0, 0.3), cs, 64); L.set_mat(hub, M("white_paint"))
    L.set_mat(L.lathe("cs_hubtop", [(0.0, 0.555), (0.84, 0.555)], 64, cs, cap_bottom=False, cap_top=False), M("white_paint"))
    for k in range(3):
        a = TAU * k / 3 + 0.3
        L.set_mat(L.cyl(f"cs_hubcan{k}", 0.13, 0.28, (0.48 * math.cos(a), 0.48 * math.sin(a), 0.69), cs, 24), M("white_paint"))
    for k in range(2):
        t = L.sphere(f"cs_tank{k}", 0.24, ((-1) ** k * 0.42, 0.18, 0.7), cs, 32, 16); L.set_mat(t, M("titanium"))
    mga = L.cyl("cs_mga", 0.13, 0.42, (0, -0.4, 0.78), cs, 32, r2=0.18); L.set_mat(mga, M("white_paint"))
    st = L.box("cs_startracker", (0.16, 0.16, 0.2), (0.55, -0.35, 0.65), cs, 0.01); L.set_mat(st, M("black"))
    for k in range(8):   # cruise thrusters around the rim
        a = TAU * (k + 0.5) / 8
        n = nozzle(f"cs_thr{k}", 0.012, 0.03, 0.07, cs, (1.85 * math.cos(a), 1.85 * math.sin(a), 0.6), (math.pi, 0, 0), m="dark_metal", segs=12)
    return cs


def build_m2020(with_cruise=True, with_inside=True):
    """Descent orientation: heat-shield nose at z = -0.85, shoulder at z = 0 (r 2.25 = 4.5 m), backshell up to 2.08,
    cruise stage on top. Rotate the root 180 deg for launch/cruise attitude."""
    root = L.empty("m2020_root")
    P = {"root": root}
    # heat shield: 70-deg sphere-cone, 4.5 m, PICA tiles
    hs = L.empty("heatshield", parent=root); P["heatshield"] = hs
    prof = [(0.0, -0.86)]
    for i in range(1, 7):   # spherical nose cap, radius 1.125
        a = math.radians(20) * i / 6; prof.append((1.125 * math.sin(a), -0.86 + 1.125 * (1 - math.cos(a))))
    prof += [(2.18, -0.06), (2.245, -0.02), (2.25, 0.02), (2.20, 0.05), (1.6, 0.05)]
    sh = L.lathe("hs_shell", prof, 128, hs, cap_bottom=False, cap_top=True); L.set_mat(sh, M("pica"))
    rim = L.lathe("hs_rim", [(2.252, -0.01), (2.262, 0.02), (2.252, 0.05)], 128, hs, cap_bottom=False, cap_top=False)
    L.set_mat(rim, M("dark_metal"))
    P["hs_shell"] = sh
    # backshell: 40-deg cone + parachute cone + lid
    bs = L.empty("backshell", parent=root); P["backshell"] = bs
    b1 = L.lathe("bs_cone", [(2.24, 0.05), (2.22, 0.09), (1.07, 1.43), (1.05, 1.47)], 128, bs, cap_bottom=False, cap_top=False)
    so = b1.modifiers.new("sol", "SOLIDIFY"); so.thickness = 0.04; so.offset = 1
    L.set_mat(b1, M("backshell"))
    pc = L.lathe("bs_chutecone", [(1.05, 1.47), (1.0, 2.0), (0.95, 2.08)], 96, bs, cap_bottom=False); L.set_mat(pc, M("backshell"))
    lid = L.lathe("bs_lid_ring", [(0.96, 2.06), (0.97, 2.09), (0.9, 2.10)], 96, bs, cap_bottom=False, cap_top=False)
    L.set_mat(lid, M("dark_metal"))
    # backshell details: antennas, RCS thruster pods, balance-mass bays
    for k in range(4):
        a = TAU * k / 4 + 0.4
        r = 1.65; z = 0.62
        pod = L.box(f"bs_rcs{k}", (0.22, 0.32, 0.18), (r * math.cos(a), r * math.sin(a), z), bs, 0.03, rot=(0, math.radians(40), a))
        L.set_mat(pod, M("dark_metal"))
    for k in range(6):
        a = TAU * k / 6 + 0.1
        r = 2.05; z = 0.28
        bm = L.box(f"bs_ebm{k}", (0.12, 0.2, 0.08), (r * math.cos(a), r * math.sin(a), z), bs, 0.01, rot=(0, math.radians(40), a))
        L.set_mat(bm, M("titanium"))
    for k in range(8):    # RCS thruster ports (black circles)
        a = TAU * k / 8 + 0.2
        r = 1.935; z = 0.40
        port = L.cyl(f"bs_port{k}", 0.11, 0.06, (r * math.cos(a), r * math.sin(a), z), bs, 20, rot=(0, math.radians(50), a))
        L.set_mat(port, M("black"))
    for k in range(3):
        a = TAU * k / 3 + 1.0
        port = L.cyl(f"bs_port_hi{k}", 0.07, 0.06, (1.36 * math.cos(a), 1.36 * math.sin(a), 1.12), bs, 16, rot=(0, math.radians(50), a))
        L.set_mat(port, M("black"))
    L.set_mat(L.lathe("bs_gold_top", [(0.95, 2.08), (0.6, 2.13), (0.0, 2.15)], 48, bs, cap_bottom=False), M("gold_mli"))
    pl = L.box("bs_antenna", (0.3, 0.3, 0.02), (1.3 * math.cos(2.4), 1.3 * math.sin(2.4), 1.05), bs, 0.01,
               rot=(0, math.radians(40), 2.4)); L.set_mat(pl, M("black"))
    # cruise balance masses (2 x 77 kg tungsten), jettisoned before entry
    P["cbm"] = []
    for k in range(2):
        a = math.pi * k + 1.2
        c = L.box(f"cbm{k}", (0.16, 0.16, 0.16), (1.18 * math.cos(a), 1.18 * math.sin(a), 1.62), root, 0.015)
        L.set_mat(c, M("titanium")); P["cbm"].append(c)
    if with_cruise:
        P["cruise"] = build_cruise_stage(root, 2.1)
    if with_inside:
        ds = build_descent_stage(); ds["root"].parent = root; ds["root"].location = (0, 0, 0.72)
        rv = build_rover(); rv["root"].parent = ds["root"]; rv["root"].location = (0, 0, -1.48)
        P["ds"] = ds; P["rover"] = rv
    return P


# ======================================================================== descent stage
def build_descent_stage():
    """Powered descent stage after JPL photos (PIA22342, KSC 2020): octagonal aluminium truss, three propellant
    spheres (two in silver MLI, one gold), two helium spheres, four engine modules with two Mars Lander Engines each,
    terminal descent radar pallet, avionics in silver blankets, feed lines, and the bridle/umbilical device below."""
    root = L.empty("ds_root"); P = {"root": root}
    AL, SV, GD, DK, TI = M("alu"), M("silver_mli"), M("gold_mli"), M("dark_metal"), M("titanium")
    top_r, bot_r = 1.02, 1.22
    top = [(top_r * math.cos(TAU * k / 8 + math.pi / 8), top_r * math.sin(TAU * k / 8 + math.pi / 8), 0.62) for k in range(8)]
    bot = [(bot_r * math.cos(TAU * k / 8 + math.pi / 8), bot_r * math.sin(TAU * k / 8 + math.pi / 8), 0.10) for k in range(8)]
    tr = []
    for k in range(8):
        k2 = (k + 1) % 8
        tr += [(top[k], top[k2]), (bot[k], bot[k2]), (bot[k], top[k]), (bot[k], top[k2])]
        tr += [(top[k], (0.35 * math.cos(TAU * k / 8), 0.35 * math.sin(TAU * k / 8), 0.66))]
    for i, (p0, p1) in enumerate(tr):
        L.tube_between(f"ds_tr{i}", p0, p1, 0.022, root, 8, AL)
    for k in range(8):
        L.set_mat(L.sphere(f"ds_node{k}", 0.04, top[k], root, 12, 6), DK)
        L.set_mat(L.sphere(f"ds_nodeb{k}", 0.045, bot[k], root, 12, 6), DK)
    deck = L.lathe("ds_deck", [(0.0, 0.64), (0.62, 0.64), (0.62, 0.70), (0.0, 0.70)], 8, root, smooth=False)
    deck.rotation_euler = (0, 0, math.pi / 8); L.set_mat(deck, SV)
    bdeck = L.lathe("ds_bdeck", [(0.0, 0.06), (0.7, 0.06), (0.7, 0.10), (0.0, 0.10)], 8, root, smooth=False)
    bdeck.rotation_euler = (0, 0, math.pi / 8); L.set_mat(bdeck, AL)
    # propellant + pressurant spheres
    for k in range(3):
        a = TAU * k / 3 + 0.5
        t = L.sphere(f"ds_tank{k}", 0.33, (0.6 * math.cos(a), 0.6 * math.sin(a), 0.38), root, 40, 20)
        L.set_mat(t, GD if k == 0 else SV)
        L.set_mat(L.lathe(f"ds_tankring{k}", [(0.34, -0.03), (0.35, 0.0), (0.34, 0.03)], 40, None, cap_bottom=False, cap_top=False), DK)
        bpy.data.objects[f"ds_tankring{k}"].parent = root; bpy.data.objects[f"ds_tankring{k}"].location = (0.6 * math.cos(a), 0.6 * math.sin(a), 0.38)
    for k in range(2):
        a = TAU * k / 2 + 1.6
        L.set_mat(L.sphere(f"ds_press{k}", 0.17, (0.42 * math.cos(a), 0.42 * math.sin(a), 0.86), root, 32, 16), TI)
    # avionics boxes on the upper deck (silver blankets) + UHF antenna
    for k, (x, y, sx, sy, sz) in enumerate([(0.2, 0.2, 0.32, 0.24, 0.16), (-0.25, 0.05, 0.28, 0.3, 0.12), (0.05, -0.32, 0.36, 0.2, 0.14)]):
        L.set_mat(L.box(f"ds_avx{k}", (sx, sy, sz), (x, y, 0.70 + sz / 2), root, 0.02), SV)
    L.set_mat(L.cyl("ds_uhf", 0.06, 0.28, (-0.15, -0.45, 0.85), root, 16), M("white_paint"))
    # four engine modules, 2 throttleable MLEs each, canted outward 25 deg
    P["engines"] = []; P["engine_dirs"] = []
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        rad = Vector((math.cos(a), math.sin(a), 0)); tan = Vector((-math.sin(a), math.cos(a), 0))
        c = rad * 1.42 + Vector((0, 0, 0.12))
        L.tube_between(f"ds_out{k}a", tuple(rad * 1.0 + Vector((0, 0, 0.62))), tuple(c + Vector((0, 0, 0.16))), 0.03, root, 8, AL)
        L.tube_between(f"ds_out{k}b", tuple(rad * 1.1 + tan * 0.3 + Vector((0, 0, 0.1))), tuple(c + tan * 0.18), 0.026, root, 8, AL)
        L.tube_between(f"ds_out{k}c", tuple(rad * 1.1 - tan * 0.3 + Vector((0, 0, 0.1))), tuple(c - tan * 0.18), 0.026, root, 8, AL)
        pod = L.box(f"ds_pod{k}", (0.30, 0.56, 0.24), tuple(c + Vector((0, 0, 0.08))), root, 0.035, rot=(0, 0, a)); L.set_mat(pod, SV)
        L.set_mat(L.box(f"ds_podvalve{k}", (0.14, 0.2, 0.12), tuple(c + Vector((0, 0, 0.26))), root, 0.02, rot=(0, 0, a)), GD)
        cant = rad * math.sin(math.radians(25)) + Vector((0, 0, -1)) * math.cos(math.radians(25))
        for j in (-1, 1):
            p = c + tan * 0.15 * j
            e = nozzle(f"ds_mle{k}{j}", 0.035, 0.105, 0.26, root, tuple(p), (0, 0, 0), m="nozzle", segs=24)
            e.rotation_euler = Vector((0, 0, -1)).rotation_difference(cant).to_euler()
            L.set_mat(L.cyl(f"ds_mlec{k}{j}", 0.06, 0.12, tuple(p + Vector((0, 0, 0.05))), root, 16), DK)
            P["engines"].append(e); P["engine_dirs"].append(cant.copy())
        # feed line from the nearest tank to the module
        L.tube_between(f"ds_feed{k}", (0.45 * math.cos(a), 0.45 * math.sin(a), 0.2), tuple(c + Vector((0, 0, 0.2))), 0.014, root, 6, GD)
    # terminal descent sensor (Ka-band radar): 6 antennas on an angled pallet
    pal = L.empty("ds_tds", (0.0, -0.95, 0.0), root); pal.rotation_euler = (math.radians(22), 0, 0)
    L.set_mat(L.box("ds_tds_plate", (0.6, 0.34, 0.05), (0, 0, 0), pal, 0.01), DK)
    for k in range(6):
        L.set_mat(L.cyl(f"ds_tds_ant{k}", 0.055, 0.05, (-0.2 + 0.2 * (k % 3), -0.08 + 0.16 * (k // 3), -0.05), pal, 20), BLK())
    # bridle umbilical device (BUD) under the centre
    L.set_mat(L.cyl("ds_bud", 0.2, 0.2, (0, 0, -0.02), root, 32), DK)
    L.set_mat(L.cyl("ds_bud_spool", 0.12, 0.24, (0, 0, -0.04), root, 24, rot=(math.pi / 2, 0, 0)), TI)
    return P


def BLK():
    return M("black")


# ======================================================================== Perseverance
def wheel_mat():
    if "wheel_alu" in bpy.data.materials:
        return bpy.data.materials["wheel_alu"]
    m = L.mat("wheel_alu", (0.55, 0.53, 0.50), metal=0.85, rough=0.5, bump=(400, 0.15, 0.0005))
    return m


def wheel(name, parent, loc, side=1):
    """52.5 cm aluminium wheel, 48 curved grousers, 6 titanium flexure spokes. Axis along Y."""
    w = L.empty(name, loc, parent)
    spin = L.empty(name + "_spin", (0, 0, 0), w)
    R, Wd = 0.2625, 0.30
    sh = L.lathe(name + "_shell", [(R - 0.006, -Wd / 2), (R, -Wd / 2 + 0.01), (R, Wd / 2 - 0.01), (R - 0.006, Wd / 2)], 64, spin,
                 cap_bottom=False, cap_top=False)
    so = sh.modifiers.new("sol", "SOLIDIFY"); so.thickness = 0.008; so.offset = -1
    sh.rotation_euler = (math.pi / 2, 0, 0); L.set_mat(sh, wheel_mat())
    # grousers: one mesh
    verts, faces = [], []
    for k in range(48):
        a0 = TAU * k / 48
        for s in range(6):   # gently curved: angle shifts across the width
            pass
        base = len(verts)
        for yy in (-Wd / 2 + 0.01, Wd / 2 - 0.01):
            a = a0 + 0.06 * (yy / (Wd / 2)) ** 2
            for rr in (R, R + 0.012):
                for da in (-0.012, 0.012):
                    verts.append(((rr) * math.cos(a + da / R), yy, (rr) * math.sin(a + da / R)))
        # 8 verts: [y0: (R,-),(R,+),(R+,-),(R+,+)], [y1: ...]
        q = lambda i: base + i
        faces += [(q(0), q(1), q(3), q(2)), (q(4), q(6), q(7), q(5)), (q(0), q(2), q(6), q(4)),
                  (q(1), q(5), q(7), q(3)), (q(2), q(3), q(7), q(6)), (q(0), q(4), q(5), q(1))]
    g = L.mesh_obj(name + "_grousers", verts, faces, spin, smooth=False); L.set_mat(g, wheel_mat())
    hub = L.cyl(name + "_hub", 0.065, 0.12, (0, side * 0.04, 0), spin, 24, rot=(math.pi / 2, 0, 0)); L.set_mat(hub, M("titanium"))
    for k in range(6):   # curved flexure spokes
        a = TAU * k / 6
        p0 = Vector((0.06 * math.cos(a), side * 0.05, 0.06 * math.sin(a)))
        pm = Vector((0.16 * math.cos(a + 0.35), side * 0.02, 0.16 * math.sin(a + 0.35)))
        p1 = Vector(((R - 0.01) * math.cos(a + 0.55), -side * 0.03, (R - 0.01) * math.sin(a + 0.55)))
        L.tube_between(f"{name}_sp{k}a", p0, pm, 0.009, spin, 6, M("titanium"))
        L.tube_between(f"{name}_sp{k}b", pm, p1, 0.009, spin, 6, M("titanium"))
    return w, spin


def rover_white():
    """Rover thermal paint: white, satin, with a light dust film on upward faces."""
    if "rover_white" in bpy.data.materials:
        return bpy.data.materials["rover_white"]
    m = L.mat("rover_white", (0.86, 0.85, 0.82), rough=0.48, bump=(160, 0.04, 0.0008)); nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    geo = L.node(nt, "ShaderNodeNewGeometry", -900, 400); sz = L.node(nt, "ShaderNodeSeparateXYZ", -700, 400)
    nt.links.new(geo.outputs["Normal"], sz.inputs[0])
    tc = L.node(nt, "ShaderNodeTexCoord", -1100, 600)
    nz = L.node(nt, "ShaderNodeTexNoise", -900, 650, Scale=9.0, Detail=6.0); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ad = L.node(nt, "ShaderNodeMath", -550, 450, _operation="MULTIPLY"); nt.links.new(sz.outputs["Z"], ad.inputs[0]); nt.links.new(nz.outputs["Fac"], ad.inputs[1])
    mr = L.node(nt, "ShaderNodeMapRange", -400, 450); mr.inputs["From Min"].default_value = 0.35; mr.inputs["From Max"].default_value = 0.7
    mr.inputs["To Max"].default_value = 0.45; nt.links.new(ad.outputs[0], mr.inputs["Value"])
    mx = L.node(nt, "ShaderNodeMix", -200, 300, _data_type="RGBA"); nt.links.new(mr.outputs["Result"], mx.inputs[0])
    mx.inputs[6].default_value = (0.86, 0.85, 0.82, 1); mx.inputs[7].default_value = (0.62, 0.40, 0.25, 1)
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return m


def build_rover():
    """Perseverance, deployed: wheel bottoms at z = 0, front = +X. Rocker-bogie with stow/deploy pivots.
    Proportions from JPL drawings: 3.0 m long, 2.7 m wide, 2.2 m tall at the mast head."""
    root = L.empty("rover_root"); P = {"root": root, "spins": [], "steer": []}
    W = rover_white(); DK = M("dark_metal"); BL = M("black"); GD = M("gold_mli"); AL = M("alu")
    body = L.empty("rv_body", (0, 0, 0), root); P["body"] = body
    # warm electronics box: main block + sloped nose + side rails + rib detail
    L.set_mat(L.box("rv_web", (1.80, 1.30, 0.50), (-0.05, 0, 0.91), body, 0.02), W)
    nose = L.box("rv_nose", (0.32, 1.30, 0.36), (0.93, 0, 0.98), body, 0.02, rot=(0, math.radians(-28), 0)); L.set_mat(nose, W)
    L.set_mat(L.box("rv_deck", (2.02, 1.42, 0.045), (0.0, 0, 1.18), body, 0.012), W)
    for y in (-0.655, 0.655):
        for z in (0.78, 0.92, 1.06):
            L.set_mat(L.box(f"rv_rib{y}{z}", (1.7, 0.012, 0.018), (-0.05, y, z), body, 0.004), DK)
        L.set_mat(L.box(f"rv_rail{y}", (1.9, 0.05, 0.06), (0, y * 1.02, 1.15), body, 0.01), DK)
        L.set_mat(L.box(f"rv_cable{y}", (1.6, 0.03, 0.03), (-0.1, y * 1.03, 0.70), body, 0.01), BL)
    L.set_mat(L.box("rv_belly", (1.75, 1.2, 0.03), (-0.05, 0, 0.645), body, 0.01), DK)
    # front: hazcams on a dark bracket, sample-handling bay door
    L.set_mat(L.box("rv_bumper", (0.10, 1.1, 0.12), (1.03, 0, 0.74), body, 0.02), DK)
    for y in (-0.32, -0.2, 0.2, 0.32):
        L.set_mat(L.cyl(f"rv_haz{y}", 0.028, 0.05, (1.09, y, 0.80), body, 16, rot=(0, math.pi / 2, 0)), BL)
    L.set_mat(L.box("rv_bay", (0.03, 0.5, 0.22), (0.88, 0.25, 0.86), body, 0.01, rot=(0, math.radians(-28), 0)), M("silver_mli"))
    # deck hardware
    kit = [((-0.15, 0.30), (0.75, 0.50, 0.12), "rover_white"), ((0.40, -0.32), (0.45, 0.42, 0.09), "gold_mli"),
           ((-0.55, -0.38), (0.40, 0.32, 0.16), "silver_mli"), ((0.38, 0.38), (0.22, 0.22, 0.06), "black"),
           ((-0.05, -0.05), (0.18, 0.5, 0.05), "dark_metal")]
    for i, ((x, y), sz, mn) in enumerate(kit):
        L.set_mat(L.box(f"rv_kit{i}", sz, (x, y, 1.20 + sz[2] / 2), body, 0.012), W if mn == "rover_white" else M(mn))
    for i in range(3):
        L.set_mat(L.cyl(f"rv_tank{i}", 0.05, 0.36, (-0.2 + 0.13 * i, -0.45, 1.27), body, 16, rot=(0, math.pi / 2, 0)), GD)
    L.set_mat(L.box("rv_caltarget", (0.09, 0.09, 0.02), (0.55, 0.62, 1.22), body, 0.004), BL)
    # MMRTG at the rear: finned drum tilted up ~ 30 deg, flanked by two white heat-exchanger panels
    rtg = L.empty("rv_rtg", (-1.22, 0, 1.08), body); rtg.rotation_euler = (0, math.radians(-60), 0)
    L.set_mat(L.cyl("rtg_core", 0.17, 0.66, (0, 0, 0), rtg, 32), DK)
    for k in range(8):
        a = TAU * k / 8
        L.set_mat(L.box(f"rtg_fin{k}", (0.17, 0.010, 0.62), (0.25 * math.cos(a), 0.25 * math.sin(a), 0), rtg, 0.003, rot=(0, 0, a)), BL)
    for k, z in enumerate((-0.33, 0.33)):
        L.set_mat(L.cyl(f"rtg_cap{k}", 0.2, 0.05, (0, 0, z), rtg, 32), DK)
    L.set_mat(L.box("rtg_mount", (0.35, 0.5, 0.1), (-0.98, 0, 1.05), body, 0.01), DK)
    for y in (-0.6, 0.6):
        L.set_mat(L.box(f"rv_hx{y}", (0.62, 0.025, 0.46), (-1.12, y, 1.12), body, 0.008, rot=(math.radians(8 if y > 0 else -8), math.radians(-30), 0)), W)
        for k in range(5):
            L.set_mat(L.box(f"rv_hxt{y}{k}", (0.6, 0.03, 0.012), (-1.12, y * 1.02, 0.95 + 0.08 * k), body, 0.003,
                            rot=(0, math.radians(-30), 0)), DK)
    # high-gain antenna (hexagonal) on a 2-axis gimbal + UHF + MEDA booms
    L.set_mat(L.cyl("rv_hga_post", 0.035, 0.24, (-0.55, -0.56, 1.32), body, 12), DK)
    hga = L.lathe("rv_hga", [(0.0, 0.0), (0.17, 0.0), (0.17, 0.035), (0.0, 0.035)], 6, body, smooth=False)
    hga.location = (-0.55, -0.56, 1.46); hga.rotation_euler = (math.radians(70), 0, math.radians(20)); L.set_mat(hga, W)
    L.set_mat(L.cyl("rv_uhf", 0.055, 0.22, (-0.72, 0.42, 1.31), body, 16), W)
    # Remote Sensing Mast (front-left from the rover's view = +Y), pivot at the deck, stowed flat toward the rear
    mast = L.empty("rv_mast", (0.70, 0.50, 1.22), body); P["mast"] = mast
    L.set_mat(L.cyl("mast_tube", 0.055, 1.02, (0, 0, 0.51), mast, 24), W)
    L.set_mat(L.cyl("mast_collar", 0.075, 0.08, (0, 0, 0.06), mast, 24), DK)
    for k, z in enumerate((0.45, 0.62)):
        L.tube_between(f"meda{k}", (0, 0, z), (0.0, -0.26 if k else 0.26, z + 0.02), 0.012, mast, 6, DK)
    head = L.empty("rv_head", (0, 0, 1.02), mast); P["head"] = head
    L.set_mat(L.box("head_box", (0.26, 0.46, 0.22), (0.02, 0, 0.11), head, 0.025), W)
    L.set_mat(L.cyl("supercam", 0.08, 0.06, (0.16, 0, 0.15), head, 32, rot=(0, math.pi / 2, 0)), BL)
    L.set_mat(L.cyl("supercam_rim", 0.092, 0.035, (0.145, 0, 0.15), head, 32, rot=(0, math.pi / 2, 0)), DK)
    for y in (-0.16, 0.16):
        L.set_mat(L.cyl(f"mcz{y}", 0.05, 0.16, (0.12, y, 0.05), head, 24, rot=(0, math.pi / 2, 0)), DK)
        L.set_mat(L.cyl(f"mcz_l{y}", 0.034, 0.02, (0.205, y, 0.05), head, 24, rot=(0, math.pi / 2, 0)), BL)
    for y in (-0.07, 0.07):
        L.set_mat(L.cyl(f"navcam{y}", 0.024, 0.08, (0.12, y, -0.035), head, 16, rot=(0, math.pi / 2, 0)), BL)
    # robotic arm (2.1 m) stowed across the front; turret with drill, PIXL, SHERLOC/WATSON
    arm = L.empty("rv_arm", (1.04, -0.52, 0.98), body); P["arm"] = arm
    L.set_mat(L.cyl("arm_shoulder", 0.08, 0.14, (0, 0, 0), arm, 20), DK)
    L.tube_between("arm_up", (0, 0, 0), (0.14, 0.98, 0.06), 0.048, arm, 16, W)
    L.set_mat(L.cyl("arm_elbow", 0.07, 0.12, (0.14, 0.98, 0.06), arm, 20), DK)
    L.tube_between("arm_fore", (0.14, 0.98, 0.06), (0.22, 0.2, -0.06), 0.042, arm, 16, W)
    tur = L.empty("arm_turret", (0.24, 0.12, -0.14), arm)
    L.set_mat(L.cyl("tur_hub", 0.12, 0.16, (0, 0, 0), tur, 24), DK)
    L.set_mat(L.box("tur_pixl", (0.16, 0.14, 0.14), (0.12, 0.1, 0.0), tur, 0.02), W)
    L.set_mat(L.box("tur_sherloc", (0.14, 0.12, 0.18), (-0.1, 0.12, -0.02), tur, 0.02), DK)
    L.set_mat(L.cyl("tur_drill", 0.045, 0.32, (0.0, -0.14, -0.08), tur, 16), M("steel"))
    L.set_mat(L.cyl("tur_bit", 0.016, 0.14, (0.0, -0.14, -0.29), tur, 12), M("steel"))
    L.set_mat(L.cyl("tur_watson", 0.035, 0.07, (0.2, 0.0, -0.05), tur, 16, rot=(0, math.pi / 2, 0)), BL)
    # rocker-bogie (left/right). rocker pivot, bogie pivot; deploy rotates rocker/bogie about Y
    P["rockers"], P["bogies"] = [], []
    TI = M("titanium")
    for side, yy in ((1, 0.98), (-1, -0.98)):
        piv = L.empty(f"rocker{side}", (0.2, yy, 0.82), body)
        L.set_mat(L.cyl(f"diff{side}", 0.07, 0.16, (0, 0, 0), piv, 20, rot=(math.pi / 2, 0, 0)), DK)
        L.tube_between(f"diffbar{side}", (0, -side * 0.3, 0.36), (0, -side * 0.02, 0.0), 0.02, piv, 8, DK)
        fw = Vector((0.82, 0, -0.27))
        L.tube_between(f"rk_f{side}", (0, 0, 0), fw, 0.04, piv, 12, TI)
        bp = Vector((-0.65, 0, -0.27))
        L.tube_between(f"rk_b{side}", (0, 0, 0), bp, 0.04, piv, 12, TI)
        st = L.empty(f"steer_f{side}", tuple(fw), piv); P["steer"].append(st)
        L.set_mat(L.cyl(f"stm_f{side}", 0.055, 0.12, (0, 0, 0), st, 16), DK)
        L.tube_between(f"st_f{side}", (0, 0, 0), (0, side * 0.12, -0.3), 0.032, st, 10, TI)
        w, sp = wheel(f"wf{side}", st, (0, side * 0.17, -0.82 + 0.2625 + 0.27), side); P["spins"].append(sp)
        bog = L.empty(f"bogie{side}", tuple(bp), piv)
        L.set_mat(L.cyl(f"bpiv{side}", 0.05, 0.12, (0, 0, 0), bog, 16, rot=(math.pi / 2, 0, 0)), DK)
        L.tube_between(f"bg_m{side}", (0, 0, 0), (0.5, 0, -0.1), 0.034, bog, 10, TI)
        L.tube_between(f"bg_r{side}", (0, 0, 0), (-0.55, 0, -0.1), 0.034, bog, 10, TI)
        for nm, x in (("m", 0.5), ("r", -0.55)):
            s2 = L.empty(f"steer_{nm}{side}", (x, 0, -0.1), bog)
            if nm == "r":
                P["steer"].append(s2)
                L.set_mat(L.cyl(f"stm_r{side}", 0.05, 0.1, (0, 0, 0), s2, 16), DK)
            L.tube_between(f"st_{nm}{side}", (0, 0, 0), (0, side * 0.12, -0.2), 0.03, s2, 10, TI)
            w, sp = wheel(f"w{nm}{side}", s2, (0, side * 0.17, -0.82 + 0.27 + 0.1 + 0.2625), side); P["spins"].append(sp)
        P["rockers"].append(piv); P["bogies"].append(bog)
    # Ingenuity stowed under the belly
    ing = build_ingenuity(); ing["root"].parent = body; ing["root"].location = (-0.1, 0.0, 0.12)
    P["ingenuity"] = ing
    P["attach"] = [L.empty(f"rv_attach{k}", (0.5 * math.cos(TAU * k / 3), 0.5 * math.sin(TAU * k / 3), 1.22), body) for k in range(3)]
    return P


# ======================================================================== Ingenuity
def build_ingenuity():
    root = L.empty("ing_root"); P = {"root": root}
    body = L.box("ing_body", (0.136, 0.195, 0.163), (0, 0, 0.13 + 0.08), root, 0.01)
    fm = L.mat("ing_film", (0.55, 0.42, 0.33), metal=0.6, rough=0.32); L.add_noise_bump(fm, 30, 0.3, 0.004)
    L.set_mat(body, fm)
    for k in range(4):   # legs splayed out
        a = TAU * k / 4 + math.pi / 4
        L.tube_between(f"ing_leg{k}", (0.05 * math.cos(a), 0.05 * math.sin(a), 0.16),
                       (0.25 * math.cos(a), 0.25 * math.sin(a), 0.0), 0.006, root, 6, M("carbon"))
        L.set_mat(L.sphere(f"ing_foot{k}", 0.015, (0.25 * math.cos(a), 0.25 * math.sin(a), 0.008), root, 12, 6), M("carbon"))
    L.set_mat(L.cyl("ing_mast", 0.012, 0.28, (0, 0, 0.43), root, 12), M("carbon"))
    P["rotors"] = []
    for k, z in enumerate((0.34, 0.40)):
        rot = L.empty(f"ing_rotor{k}", (0, 0, z), root)
        hub = L.cyl(f"ing_hub{k}", 0.03, 0.03, (0, 0, 0), rot, 16); L.set_mat(hub, M("dark_metal"))
        for b in (0, 1):
            vs, fs = [], []
            n = 8
            for i in range(n + 1):
                t = i / n; x = 0.03 + 0.57 * t; ch = 0.075 * (1 - 0.45 * t) if t > 0.15 else 0.045 + 0.2 * t
                tw = math.radians(16 * (1 - t))
                for s in (-1, 1):
                    vs.append((x, s * ch / 2 * math.cos(tw), s * ch / 2 * math.sin(tw)))
            for i in range(n):
                fs.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
            bl = L.mesh_obj(f"ing_blade{k}{b}", vs, fs, rot, smooth=True); bl.rotation_euler = (0, 0, math.pi * b)
            so = bl.modifiers.new("sol", "SOLIDIFY"); so.thickness = 0.004
            L.set_mat(bl, M("carbon"))
        P["rotors"].append(rot)
    sp = L.box("ing_solar", (0.425, 0.165, 0.01), (0, 0, 0.475), root, 0.003); L.set_mat(sp, M("solar"))
    return P


# ======================================================================== parachute
DGB_TEX = "/tmp/claude-0/s/249633818188/scratchpad/assets/dgb_gores.png"


def make_gore_texture(path=DGB_TEX):
    """80 gores. Disk rings (outer->inner) THINGS / MIGHTY / DARE, band = 34 11 58 N 118 10 31 W, each symbol as
    a 7-bit pattern + 3 white gores, orange = 1 (the encoding scheme used on the real canopy)."""
    from PIL import Image
    W, H = 800, 400   # u: 80 gores x 10 px; v: 0..1 along the profile (band bottom -> vent)
    im = np.ones((H, W, 3), np.float32)
    orange = np.array([0.93, 0.33, 0.06])

    def ring(v0, v1, word, digits=False):
        bits = []
        for ch in word:
            if digits:
                val = int(ch) if ch.isdigit() else (10 + "NW".index(ch))
            else:
                val = ord(ch) - 64 + 64
            bits += [int(b) for b in format(val, "07b")] + [0, 0, 0]
        bits = (bits + [0] * 80)[:80]
        for g, b in enumerate(bits):
            if b:
                im[int(v0 * H):int(v1 * H), g * 10:(g + 1) * 10] = orange
    ring(0.00, 0.30, "3411 58N")           # band (lower part of profile)
    ring(0.40, 0.60, "THINGS")
    ring(0.60, 0.80, "MIGHTY")
    ring(0.80, 0.97, "DARE")
    im[int(0.30 * H):int(0.40 * H)] = 0.0  # gap region (transparent in the shader)
    for g in range(80):                     # radial tapes (darker seams)
        im[:, g * 10] *= 0.75
    Image.fromarray((im * 255).astype(np.uint8)).save(path)
    return path


def build_parachute(D_proj=15.0):
    """Disk-gap-band, 21.5 m nominal (≈15 m inflated). Origin at the confluence point; canopy above (+Z).
    Lines: 80 suspension lines to the confluence; the riser goes from the origin down to the backshell."""
    root = L.empty("chute_root"); P = {"root": root}
    can = L.empty("canopy", (0, 0, 22.0), root); P["canopy"] = can
    R = D_proj / 2
    # one profile: band (cylindrical) -> gap -> disk dome to the vent; gap rendered transparent via texture
    prof = [(R * 0.98, 0.0), (R, 1.3), (R * 1.0, 2.6),        # band
            (R * 0.99, 2.75), (R * 0.985, 3.5),               # gap
            ]
    for i in range(1, 11):
        a = (math.pi / 2) * i / 10
        prof.append((R * 0.985 * math.cos(a) + R * 0.06 * (i == 10), 3.5 + 3.2 * math.sin(a)))
    prof[-1] = (R * 0.06, 6.7)
    # remap v so that texture v matches: band 0-0.30, gap 0.30-0.40, disk 0.40-1.0 (texture rows)
    o = L.lathe("canopy_mesh", prof, 160, can, cap_bottom=False, cap_top=False)
    # override v by profile index fractions
    me = o.data; uv = me.uv_layers[0]
    n = 160
    vfr = [0.0, 0.15, 0.30, 0.31, 0.40] + [0.40 + 0.6 * i / 10 for i in range(1, 11)]
    for poly in me.polygons:
        for li, vi in zip(poly.loop_indices, poly.vertices):
            j = vi // n; i = vi % n
            uv.data[li].uv = (uv.data[li].uv[0], vfr[min(j, len(vfr) - 1)])
    make_gore_texture()
    m = bpy.data.materials.new("canopy"); nt = L._p(m); b = nt.nodes["Principled BSDF"]
    t = L.tex_node(nt, DGB_TEX, -900, 0, interp="Closest")
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.65; b.inputs["Sheen Weight"].default_value = 0.4
    # translucency so the sun glows through the nylon
    tl = L.node(nt, "ShaderNodeBsdfTranslucent", -300, -300)
    nt.links.new(t.outputs["Color"], tl.inputs["Color"])
    mx = L.node(nt, "ShaderNodeMixShader", 200, 0); mx.inputs[0].default_value = 0.35
    out = nt.nodes["Material Output"]
    nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tl.outputs[0], mx.inputs[2])
    # gap -> transparent (texture black)
    bw = L.node(nt, "ShaderNodeRGBToBW", -500, 300); nt.links.new(t.outputs["Color"], bw.inputs[0])
    gt = L.node(nt, "ShaderNodeMath", -300, 300, _operation="GREATER_THAN"); gt.inputs[1].default_value = 0.05
    nt.links.new(bw.outputs[0], gt.inputs[0])
    tp = L.node(nt, "ShaderNodeBsdfTransparent", 200, 300)
    mx2 = L.node(nt, "ShaderNodeMixShader", 400, 0)
    nt.links.new(gt.outputs[0], mx2.inputs[0]); nt.links.new(tp.outputs[0], mx2.inputs[1]); nt.links.new(mx.outputs[0], mx2.inputs[2])
    nt.links.new(mx2.outputs[0], out.inputs["Surface"])
    L.set_mat(o, m); P["canopy_mesh"] = o
    # gore bulge between radial tapes: small displacement via a wave texture would cost; use scalloped rim instead
    # suspension lines: 40 visible lines (pairs merge at this distance) from band skirt to the confluence
    pairs = []
    for k in range(40):
        a = TAU * k / 40
        pairs.append(((R * 0.98 * math.cos(a), R * 0.98 * math.sin(a), 22.0), (0, 0, 0)))
        # gap tapes: radial lines across the gap
    lines = L.ribbon_lines("chute_lines", pairs, 0.02, root, M("cable")); P["lines"] = lines
    return P
