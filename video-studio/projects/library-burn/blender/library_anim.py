"""Animation + fire for «ما تبقّى». Called by library.py as build(globals()).

Everything is a pure function of the frame number, written as keyframes (every KSTEP frames, Bezier between),
so any frame range renders on its own and re-renders identically.

Beats (global frames, 24 fps):
  S2  110-150  the desk page turns by itself
  S3  185-240  shelf books tremble; one slides out
  S4  244-330  books launch from the shelves and join a vortex (centre C); 70 of them flap their covers
  S4  250-262  the wind blows the candle sconces out
  S4+ 255-     loose pages tear out of the flock and swirl faster
  S5  383      page P0 brushes the lamp chimney; 388 it ignites
  S6  433-560  fire spreads through the flock; fire lights orbit with it; embers
  S7  577-720  aftermath: flock gone, shelves empty, ash falls, the desk book and the lamp remain
"""
import math
import random

KSTEP = 2


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def build(G):
    bpy, S, Vector, Matrix = G["bpy"], G["S"], G["Vector"], G["Matrix"]
    from mathutils import Quaternion, Euler
    scene, END = G["scene"], G["END"]
    rng = random.Random(1234)
    C = Vector((0.0, 0.3, 0.0))                     # vortex axis (x, y); z varies

    # ------------------------------------------------------------ keyframe helpers (fast path)
    def fcurves(obj, path, n):
        ad = obj.animation_data or obj.animation_data_create()
        if ad.action is None:
            ad.action = bpy.data.actions.new(obj.name + "_act")
        act = ad.action
        try:
            return [act.fcurve_ensure_for_datablock(obj, path, index=i) for i in range(n)]
        except AttributeError:
            return [act.fcurves.new(path, index=i) for i in range(n)]

    def keys(obj, path, frames, values):
        """values: list of tuples (one per frame) or floats. Writes all keys in one foreach_set per channel."""
        vals = [v if isinstance(v, (tuple, list)) else (v,) for v in values]
        n = len(vals[0])
        for i, fc in enumerate(fcurves(obj, path, n)):
            fc.keyframe_points.add(len(frames))
            co = []
            for f, v in zip(frames, vals):
                co += [f, v[i]]
            fc.keyframe_points.foreach_set("co", co)
            fc.update()

    def toggle(obj_or_coll, prop, pairs):
        """pairs: [(frame, value)] with CONSTANT interpolation (visibility switches)."""
        for f, v in pairs:
            setattr(obj_or_coll, prop, v)
            obj_or_coll.keyframe_insert(prop, frame=f)
        ad = obj_or_coll.animation_data
        try:
            for fc in ad.action.layers[0].strips[0].channelbags[0].fcurves:
                if fc.data_path == prop:
                    for k in fc.keyframe_points:
                        k.interpolation = "CONSTANT"
        except (AttributeError, IndexError):
            for fc in ad.action.fcurves:
                if fc.data_path == prop:
                    for k in fc.keyframe_points:
                        k.interpolation = "CONSTANT"

    def frames(a, b, step=KSTEP):
        fr = list(range(a, b + 1, step))
        if fr[-1] != b:
            fr.append(b)
        return fr

    def quat_track(qs):
        out, prev = [], None
        for q in qs:
            q = q.copy()
            if prev is not None and prev.dot(q) < 0:
                q.negate()
            out.append(tuple(q))
            prev = q
        return out

    # ------------------------------------------------------------ burn shader (wraps any material)
    def burnable(src, name, edge=(1.0, 0.42, 0.08), strength=28.0, scale=22.0, front=0.45):
        """Copy `src` and add a burn front driven by the object's custom property 'burn' (0 -> 1):
        m = noise mixed with a linear front across the object; m < burn-0.05 -> gone (transparent),
        burn-0.05..burn -> glowing edge, burn..burn+0.12 -> charred."""
        m = src.copy()
        m.name = name
        nt = m.node_tree
        p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        L = nt.links

        def mth(op, a, b=None):
            n = nt.nodes.new("ShaderNodeMath")
            n.operation = op
            for k, v in enumerate((a, b)):
                if v is None:
                    continue
                if isinstance(v, (int, float)):
                    n.inputs[k].default_value = v
                else:
                    L.new(v, n.inputs[k])
            return n.outputs[0]
        attr = nt.nodes.new("ShaderNodeAttribute")
        attr.attribute_type, attr.attribute_name = "OBJECT", "burn"
        burn = attr.outputs["Fac"]
        info = nt.nodes.new("ShaderNodeObjectInfo")
        co = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.noise_dimensions = "4D"
        noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = scale, 6.0
        L.new(co.outputs["Object"], noise.inputs["Vector"])
        L.new(mth("MULTIPLY", info.outputs["Random"], 50.0), noise.inputs["W"])
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        L.new(co.outputs["Object"], sep.inputs[0])
        # linear front along the object's X+Z (pages: across the sheet; books: across the cover)
        fr = mth("MULTIPLY", mth("ADD", sep.outputs["X"], sep.outputs["Z"]), 3.0)
        nmr = nt.nodes.new("ShaderNodeMapRange")
        nmr.inputs["From Min"].default_value, nmr.inputs["From Max"].default_value = 0.3, 0.7
        L.new(noise.outputs["Fac"], nmr.inputs["Value"])
        mval = mth("ADD", mth("MULTIPLY", nmr.outputs["Result"], 1 - front), mth("MULTIPLY", mth("FRACT", fr), front))
        gone = mth("LESS_THAN", mval, mth("SUBTRACT", burn, 0.05))
        glow_lo = mth("GREATER_THAN", mval, mth("SUBTRACT", burn, 0.05))
        glow_hi = mth("LESS_THAN", mval, burn)
        glow = mth("MULTIPLY", glow_lo, glow_hi)
        charz = mth("MULTIPLY", mth("GREATER_THAN", mval, burn),
                    mth("LESS_THAN", mval, mth("ADD", burn, 0.12)))
        active = mth("GREATER_THAN", burn, 0.001)                  # nothing changes before ignition
        glow = mth("MULTIPLY", glow, active)
        charz = mth("MULTIPLY", charz, active)
        gone = mth("MULTIPLY", gone, active)
        # char: darken base colour
        base_sock = p.inputs["Base Color"]
        mixc = nt.nodes.new("ShaderNodeMix")
        mixc.data_type = "RGBA"
        if base_sock.links:
            L.new(base_sock.links[0].from_socket, mixc.inputs[6])
        else:
            mixc.inputs[6].default_value = base_sock.default_value
        mixc.inputs[7].default_value = (0.015, 0.011, 0.008, 1)
        L.new(mth("MAXIMUM", charz, glow), mixc.inputs["Factor"])
        L.new(mixc.outputs[2], base_sock)
        p.inputs["Emission Color"].default_value = (*edge, 1)
        L.new(mth("MULTIPLY", glow, strength), p.inputs["Emission Strength"])
        # cut-out
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mixs = nt.nodes.new("ShaderNodeMixShader")
        surf = out.inputs["Surface"].links[0].from_socket
        L.new(gone, mixs.inputs["Fac"])
        L.new(surf, mixs.inputs[1])
        L.new(tr.outputs[0], mixs.inputs[2])
        L.new(mixs.outputs[0], out.inputs["Surface"])
        return m

    paper_burn = burnable(G["paper"], "PaperBurn", strength=9.0, scale=30.0, front=0.5)
    cover_burn = burnable(G["cover_mat"], "CoverBurn", edge=(1.0, 0.35, 0.06), strength=7.0, scale=14.0, front=0.35)
    pages_burn = burnable(G["pages_mat"], "PageEdgeBurn", strength=7.0, scale=30.0, front=0.3)

    def set_burn_mats(o, mats):
        for slot, mt in zip(o.material_slots, mats):
            slot.link = "OBJECT"
            slot.material = mt

    def burn_curve(o, start, dur, end_value=1.0):
        o["burn"] = 0.0
        fr = [1, start] + frames(start + 1, min(END, start + dur))
        vals = [0.0, 0.0] + [end_value * smooth((f - start) / dur) ** 0.8 for f in fr[2:]]
        keys(o, '["burn"]', fr, vals)

    # ------------------------------------------------------------ flame cards (upright, follow a target)
    flame = bpy.data.materials.new("FlameCard")
    flame.use_nodes = True
    nt = flame.node_tree
    nt.nodes.clear()
    L = nt.links
    o_ = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexCoord")
    sepu = nt.nodes.new("ShaderNodeSeparateXYZ")
    L.new(tex.outputs["UV"], sepu.inputs[0])
    info = nt.nodes.new("ShaderNodeObjectInfo")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.noise_dimensions = "4D"
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 4.0, 4.0
    wv = nt.nodes.new("ShaderNodeValue")                      # time, driven by the frame
    drv = wv.outputs[0].driver_add("default_value").driver
    drv.type, drv.expression = "SCRIPTED", "frame * 0.11"
    wadd = nt.nodes.new("ShaderNodeMath"); wadd.operation = "MULTIPLY_ADD"
    L.new(info.outputs["Random"], wadd.inputs[0]); wadd.inputs[1].default_value = 40.0; L.new(wv.outputs[0], wadd.inputs[2])
    L.new(wadd.outputs[0], n1.inputs["W"])
    # scroll the noise upward: v' = v - time*0.6
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    vsc = nt.nodes.new("ShaderNodeMath"); vsc.operation = "MULTIPLY_ADD"
    L.new(wv.outputs[0], vsc.inputs[0]); vsc.inputs[1].default_value = -0.6; L.new(sepu.outputs["Y"], vsc.inputs[2])
    L.new(sepu.outputs["X"], comb.inputs["X"]); L.new(vsc.outputs[0], comb.inputs["Y"])
    L.new(comb.outputs[0], n1.inputs["Vector"])
    # teardrop mask: width(v) = 0.42*(1-v)^0.8, distorted by noise
    def m2(op, a, b):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for k, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[k].default_value = v
            else:
                L.new(v, n.inputs[k])
        return n.outputs[0]
    dist = m2("MULTIPLY", m2("SUBTRACT", n1.outputs["Fac"], 0.5), 0.6)         # ragged, not a cone
    u = m2("ABSOLUTE", m2("SUBTRACT", m2("ADD", sepu.outputs["X"], dist), 0.5), 0.0)
    v = m2("ADD", sepu.outputs["Y"], m2("MULTIPLY", dist, 0.8))
    width = m2("MULTIPLY", m2("POWER", m2("MAXIMUM", m2("SUBTRACT", 1.0, v), 0.0), 0.8), 0.42)
    body = m2("MULTIPLY", m2("SUBTRACT", width, u), 3.0)          # soft edge
    body = m2("MINIMUM", m2("MAXIMUM", body, 0.0), 1.0)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.0, (0.4, 0.04, 0.0, 1)
    cr.elements[1].position, cr.elements[1].color = 1.0, (1.0, 0.72, 0.32, 1)
    mid = cr.elements.new(0.5); mid.color = (0.95, 0.25, 0.02, 1)
    L.new(body, ramp.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission")
    L.new(ramp.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 2.6
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    L.new(body, mx.inputs["Fac"])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], o_.inputs["Surface"])
    card_mesh = bpy.data.meshes.new("FlameCardMesh")
    vs = [(-0.5, 0, 0), (0.5, 0, 0), (0.5, 0, 1), (-0.5, 0, 1), (0, -0.5, 0), (0, 0.5, 0), (0, 0.5, 1), (0, -0.5, 1)]
    card_mesh.from_pydata(vs, [], [(0, 1, 2, 3), (4, 5, 6, 7)])
    uv = card_mesh.uv_layers.new()
    for poly in card_mesh.polygons:
        for li, (uu, vv) in zip(poly.loop_indices, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            uv.data[li].uv = (uu, vv)
    card_mesh.materials.append(flame)
    fire_coll = bpy.data.collections.new("Fire")
    scene.collection.children.link(fire_coll)

    def flame_card(target, start, dur, size):
        c = bpy.data.objects.new("Flame", card_mesh)
        fire_coll.objects.link(c)
        c.visible_shadow = False
        cl = c.constraints.new("COPY_LOCATION")
        cl.target = target
        c.rotation_euler[2] = rng.uniform(0, math.pi)
        fr = [1, start] + frames(start + 1, min(END, start + dur))
        sc = [0.0, 0.0] + [size * math.sin(math.pi * min(1, (f - start) / dur)) ** 0.6 for f in fr[2:]]
        keys(c, "scale", fr, [(s * 0.8, s * 0.8, s * 1.3) for s in sc])
        return c

    # ------------------------------------------------------------ S2: the page turns
    W_, H_ = 0.158, 0.228
    nx, ny, NK = 32, 4, 14
    def profile(u):                       # top of the page stacks (same curve as library.page_stack)
        return 0.018 * math.sin(u * math.pi * 0.9) + 0.012 * (1 - u) ** 3

    def page_shape(k):
        """Page curled at phase k (0 = flat on the right stack, 1 = flat on the left). Each point at arc
        length s from the gutter turns by phi(s); the outer edge lags, so the sheet curls, never folds."""
        lag = 0.55
        pts = []
        for i in range(nx + 1):
            s_ = W_ * i / nx
            pts.append(s_)
        xs, zs = [0.0], [0.0]
        for i in range(1, nx + 1):
            sm = (pts[i - 1] + pts[i]) / 2 / W_
            phi = math.pi * smooth(k * (1 + lag) - lag * sm)
            ds = pts[i] - pts[i - 1]
            xs.append(xs[-1] + ds * math.cos(phi))
            zs.append(zs[-1] + ds * math.sin(phi))
        out = []
        for j in range(ny + 1):
            y = H_ * (j / ny - 0.5)
            for i in range(nx + 1):
                sm = pts[i] / W_
                phi = math.pi * smooth(k * (1 + lag) - lag * sm)
                base = profile(abs(xs[i]) / W_) * math.cos(phi) ** 2 + 0.0008
                out.append((xs[i], y, zs[i] + base))
        return out

    me = bpy.data.meshes.new("TurnPage")
    faces = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)
             for j in range(ny) for i in range(nx)]
    me.from_pydata(page_shape(0.0), [], faces)
    me.materials.append(G["paper"])
    page = bpy.data.objects.new("TurnPage", me)
    scene.collection.objects.link(page)
    page.modifiers.new("Thick", "SOLIDIFY").thickness = 0.0005
    for poly in me.polygons:
        poly.use_smooth = True
    page.shape_key_add(name="Basis")
    for n in range(1, NK + 1):
        sk = page.shape_key_add(name=f"K{n}")
        for v, co in zip(sk.data, page_shape(n / NK)):
            v.co = co
    BOOK_C = G["BOOK_C"]
    page.location = BOOK_C + Vector((0, 0, 0.004))
    page.rotation_euler = (0, 0, math.radians(-8))
    fr = frames(100, 168, 1)
    weights = {n: [] for n in range(1, NK + 1)}
    for f in fr:
        k = smooth((f - 110) / 40.0) * NK
        lo = int(math.floor(k))
        a = k - lo
        for n in range(1, NK + 1):
            w = 0.0
            if n == lo:
                w = 1 - a
            if n == lo + 1:
                w = a
            weights[n].append(w)
    for n in range(1, NK + 1):
        keys(me.shape_keys, f'key_blocks["K{n}"].value', fr, weights[n])

    # ------------------------------------------------------------ choose the flock
    books = G["shelf_books"]
    for sb in books:
        p0 = sb["m0"].translation
        sb["vis"] = abs(p0.x) > 3.0 and -4.5 < p0.y < 3.0                      # side runs near the action
    cand = [sb for sb in books if sb["row"] <= 6 and (sb["vis"] or sb["run"] in ("RunBL", "RunBR"))]
    rng.shuffle(cand)
    fliers = cand[:440]
    flier_set = set(id(sb) for sb in fliers)
    hero = fliers[:60]                                                          # these flap their covers
    fl_coll = bpy.data.collections.new("Flock")
    scene.collection.children.link(fl_coll)
    shelf_coll = G["books_coll"]
    survivors = bpy.data.collections.new("Survivors")
    scene.collection.children.link(survivors)

    def orbit_path(p0, out, L0, params, f_end):
        """World positions + headings from launch L0 to f_end for one object."""
        r_t, z_t, w0, phase, pop = params
        th0 = math.atan2(p0.y - C.y, p0.x - C.x)
        r0 = math.hypot(p0.x - C.x, p0.y - C.y)
        th, res = th0, []
        fr = frames(L0, f_end)
        prev_f = L0
        for f in fr:
            t = f - L0
            # angular speed ramps up after launch and again when the fire takes (S6)
            w = w0 * (0.25 + 0.75 * smooth(t / 40.0)) * (1 + 0.35 * smooth((f - 440) / 80.0))
            th += w * (f - prev_f)
            prev_f = f
            r = r0 + (r_t - r0) * smooth(t / 55.0)
            r *= 1 - 0.3 * smooth((f - 440) / 110.0)          # S6: the flock tightens into a column of fire
            z = p0.z + (z_t + 0.35 * math.sin(0.045 * f + phase) - p0.z) * smooth(t / 60.0) + 0.6 * smooth((f - 440) / 130.0)
            orb = Vector((C.x + r * math.cos(th), C.y + r * math.sin(th), z))
            launch = p0 + out * (pop * smooth(t / 12.0)) + Vector((0, 0, 0.12 * smooth(t / 12.0)))
            pos = launch.lerp(orb, smooth((t - 6) / 34.0))
            res.append((f, pos, th))
        return res

    pre = {}                                   # id(sb) -> (frames, locs, quats) before launch (S3 trembling)

    def fly(o, sb, L0, f_end, spin, pre_keys=None):
        """Animate object o (world space) from its shelf matrix sb['m0'] along an orbit."""
        m0 = sb["m0"]
        params = (rng.uniform(0.9, 2.4), rng.uniform(0.8, 4.4), rng.uniform(0.04, 0.062) * (1 if rng.random() > 0.08 else -1),
                  rng.uniform(0, 6.28), rng.uniform(0.35, 0.8))
        path = orbit_path(m0.translation, sb["out"], L0, params, f_end)
        q0 = m0.to_quaternion()
        fr, locs, qs = [1, L0], [tuple(m0.translation)] * 2, [q0, q0]
        if pre_keys:
            pf, pl, pq = pre_keys
            keep = [i for i, f in enumerate(pf) if f < L0]
            fr = [1] + [pf[i] for i in keep] + [L0]
            locs = [tuple(m0.translation)] + [pl[i] for i in keep] + [tuple(m0.translation)]
            qs = [q0] + [pq[i] for i in keep] + [q0]
        ax = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
        for f, pos, th in path[1:]:
            t = f - L0
            heading = Quaternion((0, 0, 1), th + math.pi / 2)                    # nose along the orbit
            tumble = Quaternion(ax, spin * t)
            qf = heading @ tumble
            qs.append(q0.slerp(qf, smooth(t / 30.0)))
            fr.append(f)
            locs.append(tuple(pos))
        o.rotation_mode = "QUATERNION"
        keys(o, "location", fr, locs)
        keys(o, "rotation_quaternion", fr, quat_track(qs))
        return path

    # hinged halves for hero books (one pair of meshes per book-mesh variant)
    half_cache = {}

    def half_meshes(t, h, d):
        key = (round(t, 3), round(h, 3), round(d, 3))
        if key in half_cache:
            return half_cache[key]
        import bmesh
        res = []
        for sgn in (1, -1):
            me = bpy.data.meshes.new("HalfBook")
            bm = bmesh.new()
            c = 0.003

            def slab(x0, x1, y0, y1, z0, z1, mi):
                r = bmesh.ops.create_cube(bm, size=1.0)
                vs = r["verts"]
                bmesh.ops.scale(bm, vec=(abs(x1 - x0), abs(y1 - y0), z1 - z0), verts=vs)
                bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=vs)
                for f in {f for v in vs for f in v.link_faces}:
                    f.material_index = mi
            slab(sgn * (t / 2 - c), sgn * t / 2, -d, 0, 0, h, 0)              # cover, hinge at y=0
            slab(0, sgn * (t / 2 - c), -d + 0.004, -c, 0.004, h - 0.004, 1)   # half the page block
            bm.to_mesh(me)
            bm.free()
            me.materials.append(G["cover_mat"])
            me.materials.append(G["pages_mat"])
            res.append(me)
        half_cache[key] = res
        return res

    # S3: trembling shelf books (visible in the S3 frame and the S4 opening) + the one that slides out
    near = [sb for sb in books if sb["run"] == "RunL" and -0.8 < sb["m0"].translation.y < 1.6 and 1 <= sb["row"] <= 4]
    for k, sb in enumerate(near):
        o = sb["obj"]
        fr = frames(180, 330, 1)
        m0 = sb["m0"]
        base_loc = m0.translation.copy()
        q0 = m0.to_quaternion()
        locs, qs = [], []
        ph1, ph2 = rng.uniform(0, 6.28), rng.uniform(0, 6.28)
        slide = 0.035 if k == len(near) // 2 else 0.0
        for f in fr:
            amp = smooth((f - 185) / 50.0)
            jit = amp * 0.012 * math.sin(f * 1.9 + ph1)
            ang = amp * 0.035 * math.sin(f * 2.3 + ph2)
            s_out = slide * smooth((f - 200) / 10.0)
            locs.append(tuple(base_loc + sb["out"] * (s_out + abs(jit) * 0.3) + Vector((0, 0, abs(jit) * 0.4))))
            qs.append(q0 @ Quaternion((0, 1, 0), ang))
        if id(sb) in flier_set and sb not in hero:
            pre[id(sb)] = (fr, locs, qs)     # merged into its flight keys (launch cuts the trembling)
            continue
        o.parent = None
        o.matrix_world = m0
        if o.name in shelf_coll.objects:
            shelf_coll.objects.unlink(o)
            fl_coll.objects.link(o)
        o.rotation_mode = "QUATERNION"
        keys(o, "location", fr, locs)
        keys(o, "rotation_quaternion", fr, quat_track(qs))
        if id(sb) not in flier_set:
            toggle(o, "hide_render", [(1, False), (577, True)])     # bare shelves in S7

    launch_of = {}
    flier_paths = []
    for i, sb in enumerate(fliers):
        o = sb["obj"]
        p0 = sb["m0"].translation
        # books nearest the S4 camera's view go first; the rest ripple outward
        L0 = int(246 + 70 * rng.random() ** 1.4 + (4 if sb["row"] > 3 else 0))
        launch_of[id(sb)] = L0
        b_start = int(rng.uniform(445, 520))
        b_dur = int(rng.uniform(55, 95))
        if i < len(hero):
            # replace the shelf book by a hinged one at launch
            toggle(o, "hide_render", [(1, False), (L0, True)])
            root = bpy.data.objects.new("HeroBook", None)
            fl_coll.objects.link(root)
            m_hinge = sb["m0"] @ Matrix.Translation((0, sb["d"] / 2, 0))
            hb = {"m0": m_hinge, "out": sb["out"]}
            path = fly(root, hb, L0, 576, rng.uniform(0.0, 0.02))
            ma, mb = half_meshes(sb["t"], sb["h"], sb["d"])
            flap_f = rng.uniform(7, 11)
            for sgn, mesh in ((1, ma), (-1, mb)):
                hobj = bpy.data.objects.new("HeroHalf", mesh)
                fl_coll.objects.link(hobj)
                hobj.parent = root
                set_burn_mats(hobj, [cover_burn, pages_burn])
                hobj.pass_index = 1
                fr = frames(1, 576)
                angs = []
                for f in fr:
                    t = f - L0
                    open_ = smooth(t / 10.0)
                    a = open_ * (math.radians(55) + math.radians(38) * math.sin(2 * math.pi * t / flap_f))
                    angs.append((0, 0, sgn * a))
                keys(hobj, "rotation_euler", fr, angs)
                toggle(hobj, "hide_render", [(1, True), (L0, False), (min(END, b_start + b_dur), True)])
                burn_curve(hobj, b_start, b_dur)
            flier_paths.append((root, path))
            if rng.random() < 0.35:
                flame_card(root, b_start, b_dur, rng.uniform(0.3, 0.5))
        else:
            shelf_coll.objects.unlink(o)
            fl_coll.objects.link(o)
            o.parent = None
            o.matrix_world = sb["m0"]
            set_burn_mats(o, [cover_burn, pages_burn])
            path = fly(o, sb, L0, 576, rng.uniform(0.04, 0.16), pre.get(id(sb)))
            toggle(o, "hide_render", [(1, False), (min(END, b_start + b_dur), True)])
            burn_curve(o, b_start, b_dur)
            flier_paths.append((o, path))
            if rng.random() < 0.18:
                flame_card(o, b_start, b_dur, rng.uniform(0.25, 0.45))

    # S7: the shelves are bare. Keep ~4 % of the books, the rest of the collection hides at the cut.
    for sb in books:
        if id(sb) in flier_set:
            continue
        if rng.random() < 0.04 and sb["obj"].name in shelf_coll.objects:
            shelf_coll.objects.unlink(sb["obj"])
            survivors.objects.link(sb["obj"])
    for o in list(shelf_coll.objects):                 # collection visibility is not animatable: per object
        toggle(o, "hide_render", [(1, False), (577, True)])

    # ------------------------------------------------------------ loose pages
    page_me = []
    for (w, h) in ((0.16, 0.23), (0.15, 0.21), (0.19, 0.27)):
        me = bpy.data.meshes.new("LoosePage")
        nx, ny = 8, 10
        me.from_pydata([(w * i / nx, h * (j / ny - 0.5), 0) for j in range(ny + 1) for i in range(nx + 1)], [],
                       [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)
                        for j in range(ny) for i in range(nx)])
        me.materials.append(paper_burn)
        page_me.append(me)
    pages = []
    for i in range(230):
        src_o, src_path = flier_paths[rng.randrange(len(flier_paths))]
        f_birth, pos0, th0 = src_path[min(len(src_path) - 1, rng.randrange(4, 12))]
        f_birth = max(f_birth, 252)
        pg = bpy.data.objects.new("Page", page_me[rng.randrange(3)])
        fl_coll.objects.link(pg)
        pg.modifiers.new("Thick", "SOLIDIFY").thickness = 0.0005
        bd = pg.modifiers.new("Flutter", "SIMPLE_DEFORM")
        bd.deform_method, bd.deform_axis = "BEND", "Y"
        out = Vector((pos0.x - C.x, pos0.y - C.y, 0)).normalized()
        sb = {"m0": Matrix.Translation(pos0) @ Euler((rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6))).to_matrix().to_4x4(),
              "out": out}
        path = fly(pg, sb, f_birth, 576, rng.uniform(0.12, 0.3))
        fr = frames(f_birth, 576)
        ph, fq = rng.uniform(0, 6.28), rng.uniform(0.25, 0.45)
        keys(pg, 'modifiers["Flutter"].angle', fr, [math.radians(55) * math.sin(fq * f + ph) for f in fr])
        b_start = int(rng.uniform(433, 520)) if rng.random() < 0.9 else int(rng.uniform(520, 560))
        b_dur = int(rng.uniform(40, 80))
        burn_curve(pg, b_start, b_dur)
        toggle(pg, "hide_render", [(1, True), (f_birth, False), (min(END, b_start + b_dur + 2), True)])
        pages.append(pg)
        if rng.random() < 0.22:
            flame_card(pg, b_start, b_dur, rng.uniform(0.16, 0.28))

    # ------------------------------------------------------------ S5: P0 brushes the lamp and catches
    LAMP = G["LAMP"]
    p0_obj = bpy.data.objects.new("PageP0", page_me[0])
    fl_coll.objects.link(p0_obj)
    p0_obj.modifiers.new("Thick", "SOLIDIFY").thickness = 0.0005
    bd = p0_obj.modifiers.new("Flutter", "SIMPLE_DEFORM")
    bd.deform_method, bd.deform_axis = "BEND", "Y"
    # bezier-ish path: enters top-left, skims the chimney at 383, exits up-right
    A = LAMP + Vector((-0.9, -0.25, 0.75))
    B = LAMP + Vector((-0.06, -0.05, 0.05))
    B2 = LAMP + Vector((0.08, -0.02, 0.24))
    Cc = LAMP + Vector((0.9, 0.3, 0.9))
    D = Vector((1.6, 1.0, 2.6))
    fr = frames(361, 576, 1)
    locs, rots, angs = [], [], []
    for f in fr:
        if f <= 383:
            k = smooth((f - 361) / 22.0)
            pos = A.lerp(B, k)
        elif f <= 418:
            k = smooth((f - 383) / 35.0)                  # caught: it hangs in the lamp's updraft, burning
            pos = B.lerp(B2, k)
        elif f <= 432:
            pos = B2.lerp(Cc, smooth((f - 418) / 14.0) * 0.35)
        else:
            pos = B2.lerp(Cc, 0.35).lerp(D, smooth((f - 432) / 60.0))
        locs.append(tuple(pos))
        rots.append((0.4 * math.sin(f * 0.15), 0.8 + 0.3 * math.sin(f * 0.11), f * 0.03))
        angs.append(math.radians(40) * math.sin(f * 0.3))
    keys(p0_obj, "location", fr, locs)
    keys(p0_obj, "rotation_euler", fr, rots)
    keys(p0_obj, 'modifiers["Flutter"].angle', fr, angs)
    burn_curve(p0_obj, 388, 150)
    toggle(p0_obj, "hide_render", [(1, True), (361, False), (540, True)])
    flame_card(p0_obj, 392, 140, 0.28)
    p0_light = S.point_light("P0Fire", (0, 0, 0), energy=0.0, radius=0.05, kelvin=1700)
    p0_light.constraints.new("COPY_LOCATION").target = p0_obj
    fr = [1, 386] + frames(388, 540, 1)
    keys(p0_light.data, "energy", fr, [0.0, 0.0] + [min(1, (f - 388) / 20) * 22 * (0.8 + 0.4 * rng.random()) for f in fr[2:]])

    # ------------------------------------------------------------ fire light, sconces out, moon fill down
    for i in range(6):
        lt = S.point_light(f"FireLight{i}", (0, 0, 2.5), energy=0.0, radius=0.35, kelvin=1650)
        th0 = i * math.pi / 3
        fr = frames(420, 600)
        locs, en = [], []
        for f in fr:
            th = th0 + 0.055 * (f - 420)
            r = 1.7 - 0.3 * smooth((f - 440) / 100)
            locs.append((C.x + r * math.cos(th), C.y + r * math.sin(th), 2.2 + 0.8 * math.sin(f * 0.05 + i)))
            env = smooth((f - 433) / 60.0) * (1 - smooth((f - 556) / 22.0))
            peak = 1 + 0.6 * math.exp(-((f - 540) / 8.0) ** 2)                # the boom
            en.append(env * peak * 95 * (0.75 + 0.5 * rng.random()))
        keys(lt, "location", fr, locs)
        keys(lt.data, "energy", fr, en)
    for k, (lt, fl) in enumerate(G["sconces"]):
        f_out = 250 + 2 * k
        keys(lt.data, "energy", [1, f_out, f_out + 6], [lt.data.energy, lt.data.energy * 1.4, 0.0])
        toggle(fl, "hide_render", [(1, False), (f_out + 6, True)])
    fill = bpy.data.objects["MoonFill"]
    keys(fill.data, "energy", [1, 420, 470, 576, 590], [fill.data.energy, fill.data.energy, fill.data.energy * 0.45,
                                                     fill.data.energy * 0.45, fill.data.energy * 0.8])

    # ------------------------------------------------------------ particles: embers (S5-S6) and ash (S6-S7)
    ember_m = S.principled("Ember", base=(0, 0, 0), emission=(1.0, 0.45, 0.1), emission_strength=45.0, rough_variation=0.0)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0, location=(0, 0, -20))
    ember = bpy.context.active_object
    ember.name = "EmberInst"
    S.assign(ember, ember_m)
    bpy.ops.mesh.primitive_cylinder_add(radius=2.3, depth=3.6, location=(C.x, C.y, 2.4))
    em_src = bpy.context.active_object
    em_src.name = "EmberEmitter"
    em_src.hide_render = False
    pm = em_src.modifiers.new("Embers", "PARTICLE_SYSTEM")
    ps = em_src.particle_systems[0].settings
    ps.count, ps.frame_start, ps.frame_end = 2600, 436, 580
    ps.lifetime, ps.lifetime_random = 55, 0.6
    ps.emit_from = "VOLUME"
    ps.normal_factor, ps.factor_random = 0.0, 0.6
    ps.object_align_factor = (0.0, 0.0, 0.9)
    ps.effector_weights.gravity = 0.0
    ps.brownian_factor, ps.drag_factor = 1.2, 0.2
    ps.render_type, ps.instance_object = "OBJECT", ember
    ps.particle_size, ps.size_random = 0.006, 0.7
    em_src.show_instancer_for_render = False
    em_src.particle_systems[0].seed = 11

    ash_m = S.principled("Ash", base=(0.32, 0.3, 0.28), roughness=0.9, sheen=0.6, rough_variation=0.0)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, -20))
    flake = bpy.context.active_object
    flake.name = "AshFlake"
    flake.scale = (1, 0.6, 1)
    bpy.ops.object.transform_apply(scale=True)
    S.assign(flake, ash_m)
    DESK = G["DESK"]
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(DESK.x, DESK.y - 0.4, 3.4))
    ash_src = bpy.context.active_object
    ash_src.name = "AshEmitter"
    ash_src.scale = (4.0, 3.8, 1)
    bpy.ops.object.transform_apply(scale=True)
    ash_src.modifiers.new("Ash", "PARTICLE_SYSTEM")
    pa = ash_src.particle_systems[0].settings
    pa.count, pa.frame_start, pa.frame_end = 2600, 470, 700
    pa.lifetime, pa.lifetime_random = 320, 0.2
    pa.emit_from = "FACE"
    pa.normal_factor, pa.factor_random = 0.0, 0.08
    pa.effector_weights.gravity = 0.035
    pa.brownian_factor, pa.drag_factor = 0.18, 0.5
    pa.render_type, pa.instance_object = "OBJECT", flake
    pa.particle_size, pa.size_random = 0.02, 0.7
    pa.use_rotations, pa.rotation_mode, pa.rotation_factor_random = True, "VEL", 1.0
    pa.phase_factor_random, pa.angular_velocity_mode, pa.angular_velocity_factor = 1.0, "RAND", 2.0
    ash_src.show_instancer_for_render = False
    ash_src.particle_systems[0].seed = 5
    for o in (em_src, ash_src):
        o.visible_camera = o.visible_shadow = True
    with bpy.context.temp_override(scene=scene):
        for o in (em_src, ash_src):
            pc = o.particle_systems[0].point_cache
            pc.frame_start, pc.frame_end = 1, END
        bpy.ops.ptcache.bake_all(bake=True)

    # ------------------------------------------------------------ smoke under the ceiling (S6), haze after (S7)
    bpy.ops.mesh.primitive_cube_add(location=(0, -0.5, 3.6))
    smk = bpy.context.active_object
    smk.name = "Smoke"
    smk.scale = (3.9, 6.4, 2.35)
    sm = bpy.data.materials.new("SmokeVol")
    sm.use_nodes = True
    snt = sm.node_tree
    snt.nodes.clear()
    vol = snt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.35, 0.33, 0.31, 1)
    vol.inputs["Anisotropy"].default_value = 0.4
    so = snt.nodes.new("ShaderNodeOutputMaterial")
    stc = snt.nodes.new("ShaderNodeTexCoord")
    sn = snt.nodes.new("ShaderNodeTexNoise")
    sn.noise_dimensions = "4D"
    sn.inputs["Scale"].default_value, sn.inputs["Detail"].default_value = 1.2, 3.0
    snt.links.new(stc.outputs["Object"], sn.inputs["Vector"])
    tv = snt.nodes.new("ShaderNodeValue")
    d2 = tv.outputs[0].driver_add("default_value").driver
    d2.type, d2.expression = "SCRIPTED", "frame * 0.004"
    snt.links.new(tv.outputs[0], sn.inputs["W"])
    sep2 = snt.nodes.new("ShaderNodeSeparateXYZ")
    snt.links.new(stc.outputs["Generated"], sep2.inputs[0])
    hgt = snt.nodes.new("ShaderNodeMath"); hgt.operation = "POWER"          # denser toward the ceiling
    snt.links.new(sep2.outputs["Z"], hgt.inputs[0]); hgt.inputs[1].default_value = 1.6
    amt = snt.nodes.new("ShaderNodeValue")                                    # keyed: overall density
    mul = snt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    snt.links.new(sn.outputs["Fac"], mul.inputs[0]); snt.links.new(hgt.outputs[0], mul.inputs[1])
    mul2 = snt.nodes.new("ShaderNodeMath"); mul2.operation = "MULTIPLY"
    snt.links.new(mul.outputs[0], mul2.inputs[0]); snt.links.new(amt.outputs[0], mul2.inputs[1])
    snt.links.new(mul2.outputs[0], vol.inputs["Density"])
    snt.links.new(vol.outputs[0], so.inputs["Volume"])
    smk.data.materials.append(sm)
    smk.visible_shadow = False
    toggle(smk, "hide_render", [(1, True), (433, False)])      # a zero-density volume still costs ray marching
    amt.outputs[0].default_value = 0.0
    for f, v in ((1, 0.0), (440, 0.0), (520, 0.32), (576, 0.38), (577, 0.12), (720, 0.1)):
        amt.outputs[0].default_value = v
        amt.outputs[0].keyframe_insert("default_value", frame=f)

    # ------------------------------------------------------------ S7: charred remnants on the floor and desk
    rem_m = burnable(G["paper"], "Remnant", scale=30.0, front=0.5)
    for i in range(36):
        pg = bpy.data.objects.new("Remnant", page_me[rng.randrange(3)])
        survivors.objects.link(pg)
        set_burn_mats(pg, [rem_m])
        pg["burn"] = rng.uniform(0.45, 0.75)
        ang = rng.uniform(0, 6.28)
        rr = rng.uniform(0.6, 3.2)
        pg.location = (C.x + rr * math.cos(ang), DESK.y - 1.6 + rr * 0.6 * math.sin(ang), 0.002)
        pg.rotation_euler = (0, 0, rng.uniform(0, 6.28))
        toggle(pg, "hide_render", [(1, True), (577, False)])

    # ------------------------------------------------------------ cameras
    cams = G["cams"]

    def cam_move(name, pts, target_pts):
        cam = cams[name]
        aim = bpy.data.objects.new(name + "_aim", None)
        scene.collection.objects.link(aim)
        for f, p in target_pts:
            aim.location = p
            aim.keyframe_insert("location", frame=f)
        for f, p in pts:
            cam.location = p
            cam.keyframe_insert("location", frame=f)
        c = cam.constraints.new("TRACK_TO")
        c.target, c.track_axis, c.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
        return cam

    cam_move("S1_wide", [(1, (0.0, -6.2, 1.5)), (96, (0.0, -5.0, 1.45))], [(1, (0.0, 4.5, 1.9)), (96, (0.0, 4.5, 1.85))])
    c2 = cams["S2_insert"].location.copy()
    cam_move("S2_insert", [(97, tuple(c2)), (168, tuple(c2 + Vector((-0.03, 0.04, -0.02))))],
             [(97, tuple(BOOK_C + Vector((0.04, 0.02, 0.03)))), (168, tuple(BOOK_C + Vector((0.02, 0.02, 0.05))))])
    cam_move("S3_shelf", [(169, (-1.2, -0.6, 1.55)), (240, (-1.3, -0.45, 1.52))], [(169, (-3.7, 0.4, 1.45)), (240, (-3.7, 0.55, 1.42))])
    S.handheld(cams["S3_shelf"], strength=0.003, scale=18)
    cam_move("S4_burst", [(241, (0.6, -4.8, 0.4)), (360, (0.5, -4.4, 0.45))], [(241, (0.0, 1.0, 1.9)), (360, (0.0, 1.0, 3.3))])
    c5 = cams["S5_lamp"].location.copy()
    c5 = LAMP + Vector((-0.75, -1.15, -0.02))
    cam_move("S5_lamp", [(361, tuple(c5)), (432, tuple(c5 + Vector((0.05, 0.1, 0.03))))],
             [(361, tuple(LAMP + Vector((0, 0, -0.1)))), (432, tuple(LAMP + Vector((0.05, 0.02, 0.0))))])
    orbit = []
    for f in frames(433, 576, 6):
        k = smooth((f - 433) / 143.0)
        a = math.radians(-54 - 40 * k)          # sweeps toward the front wall: stays inside the room
        r = 5.2
        orbit.append((f, (C.x + r * math.cos(a), C.y + r * math.sin(a), 1.2 + 1.0 * k)))
    cam_move("S6_hero", orbit, [(433, (0.0, 0.6, 2.3)), (576, (0.0, 0.5, 2.9))])
    cams["S7_ash"].data.lens = 32
    cams["S7_ash"].data.dof.focus_object = page                     # focus stays on the turned page
    # book at about -13 deg below centre (lower third), window sill at the centre line, 32 mm (half vFOV 20.6 deg)
    c7 = Vector((-0.6, 2.8, 0.95))
    cam_move("S7_ash", [(577, tuple(c7)), (720, tuple(c7 + Vector((0.1, 0.32, -0.02))))],
             [(577, (0.0, 6.0, 1.41)), (720, (-0.02, 6.0, 1.36))])

    vs = scene.view_settings
    base_exp = vs.exposure
    for f, e in ((1, base_exp), (432, base_exp), (433, base_exp - 0.7), (576, base_exp - 0.7), (577, base_exp)):
        vs.exposure = e
        vs.keyframe_insert("exposure", frame=f)
    try:
        for fc in scene.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for k in fc.keyframe_points:
                if "exposure" in fc.data_path:
                    k.interpolation = "CONSTANT"
    except (AttributeError, IndexError):
        pass

    print("ANIM_REPORT", {"fliers": len(fliers), "hero": len(hero), "pages": len(pages), "trembling": len(near),
                          "flames": len(fire_coll.objects)}, flush=True)
