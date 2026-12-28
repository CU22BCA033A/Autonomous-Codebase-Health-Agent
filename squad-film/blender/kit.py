"""Modelling and material kit: procedural PBR, fractal trees, booleans, voxel stone, fracture."""
import bpy, bmesh, math, random; from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
R = random.Random(18)
D = bpy.data
SCANS = Path(__file__).resolve().parent.parent/"build/scans"; PH, SPACE, _tpl = {}, ["Position"], {}
def scans(space="Position", **k):
    """Name the photo-scanned surface behind each material: steel=("rusty_metal_02", metres[, strength of the photo's own colour])."""
    PH.clear(); PH.update(k); SPACE[0] = space
def prop(name, at, rot=0, scale=1., pick=None, tilt=(0, 0), size=None):
    """A real photo-scanned object, standing on `at`. Repeats share one mesh."""
    if name not in _tpl:
        old = set(D.objects); bpy.ops.import_scene.gltf(filepath=str(SCANS/"models"/name/f"{name}.gltf")); bpy.context.view_layer.update(); new = [o for o in D.objects if o not in old]
        _tpl[name] = [(o.data, o.matrix_world.copy()) for o in sorted(new, key=lambda o: o.name) if o.type == "MESH"]; [D.objects.remove(o) for o in new]
    T = [_tpl[name][i] for i in pick] if pick is not None else _tpl[name]; P = []
    for m, w in T: c = np.empty(len(m.vertices)*3, "f4"); m.vertices.foreach_get("co", c); c = c.reshape(-1, 3)[::max(1, len(m.vertices)//4000)]; P.append(c @ np.array(w)[:3, :3].T + np.array(w)[:3, 3])
    P = np.concatenate(P); lo, hi = P.min(0), P.max(0); scale = size/float(max(hi-lo)) if size else scale; base = Matrix.Translation(Vector(at)) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Rotation(tilt[0], 4, "X") @ Matrix.Rotation(tilt[1], 4, "Y") @ Matrix.Scale(scale, 4) @ Matrix.Translation(Vector((-(lo[0]+hi[0])/2, -(lo[1]+hi[1])/2, -lo[2]))); out = []
    for m, w in T: o = link(D.objects.new(name, m)); o.matrix_world = base @ w; out.append(o)
    return out

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); PH.clear(); _tpl.clear(); SPACE[0] = "Position"
    s = bpy.context.scene; s.world = D.worlds.new("W"); s.world.use_nodes = True; return s
def link(o, g=None, col=None):
    (col or bpy.context.scene.collection).objects.link(o)
    if g: o["g"] = g
    return o
def mesh(name, v, f, mat=None, g=None, smooth=False):
    m = D.meshes.new(name); m.from_pydata(v, [], f); m.update()
    if smooth: m.polygons.foreach_set("use_smooth", [True]*len(m.polygons))
    o = D.objects.new(name, m)
    if mat: m.materials.append(mat)
    return link(o, g)
def box(c, s, mat=None, rot=(0, 0, 0), g=None, bevel=0):
    x, y, z = (k/2 for k in s); v = [(a*x, b*y, d*z) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    o = mesh("box", v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, g); o.location = c; o.rotation_euler = rot
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2
    return o
def cyl(c, r, h, mat=None, rot=(0, 0, 0), g=None, n=32, r2=None, bevel=0):
    r2 = r if r2 is None else r2; a = [2*math.pi*i/n for i in range(n)]
    v = [(r*math.cos(t), r*math.sin(t), -h/2) for t in a] + [(r2*math.cos(t), r2*math.sin(t), h/2) for t in a]
    f = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)] + [tuple(range(n-1, -1, -1)), tuple(range(n, 2*n))]
    o = mesh("cyl", v, f, mat, g); o.location = c; o.rotation_euler = rot
    for p in o.data.polygons[:n]: p.use_smooth = True
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2
    return o

# ---- materials: noise drives colour, roughness, normal and wear
def mat(name, c1, c2=None, scale=4, rough=(.5, .8), metal=0, bump=.3, wear=None, coat=0, detail=8, disp=0, dirt=True, brick=None, puddles=False):
    m = D.materials.new(name); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    c2 = c2 or tuple(k*.55 for k in c1); co = N.new("ShaderNodeTexCoord"); src = co.outputs["Object"]
    def noise(sc, dt=detail, dis=0.):
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = dt; n.inputs["Distortion"].default_value = dis; L.new(src, n.inputs["Vector"]); return n.outputs[0]
    def ramp(i, a, b_, ca, cb):
        r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[1].position = a, b_; e[0].color, e[1].color = (*ca, 1), (*cb, 1); L.new(i, r.inputs[0]); return r.outputs[0]
    def mul(a, b_, mode="MULTIPLY", fac=1.):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = mode; s = {i.identifier: i for i in x.inputs}
        s["Factor_Float"].default_value = fac if isinstance(fac, float) else 0
        if not isinstance(fac, float): L.new(fac, s["Factor_Float"])
        for k, q in (("A_Color", a), ("B_Color", b_)):
            if isinstance(q, tuple): s[k].default_value = (*q, 1)
            else: L.new(q, s[k])
        return next(o for o in x.outputs if o.identifier == "Result_Color")
    n1 = noise(scale, dis=.4); col = ramp(n1, .32, .68, c2, c1); h = noise(scale*5); ph = PH.get(name); rtex = None
    if ph and not (SCANS/"tex"/f"{ph[0]}_diff.jpg").exists(): ph = None
    if ph:   # photographed colour, roughness and height, box-projected in real metres and matched to the brightness the lighting was built for
        tx, size, keep = (*ph, 1.)[:3]; g = N.new("ShaderNodeNewGeometry"); vm = N.new("ShaderNodeVectorMath"); vm.operation = "SCALE"; vm.inputs["Scale"].default_value = 1/size; L.new(g.outputs["Position"] if SPACE[0] == "Position" else src, vm.inputs[0])
        def pic(k, cs):
            i = N.new("ShaderNodeTexImage"); i.image = D.images.load(str(SCANS/"tex"/f"{tx}_{k}.jpg"), check_existing=True); i.image.colorspace_settings.name = cs; i.projection = "BOX"; i.projection_blend = .2; L.new(vm.outputs[0], i.inputs[0]); return i.outputs[0]
        from PIL import Image; q = np.asarray(Image.open(SCANS/"tex"/f"{tx}_diff.jpg").convert("RGB").resize((32, 32)))/255.; q = float((q**2.2).mean()); k = min(4, (sum(c1)+sum(c2))/6*1.25/q)
        big = ramp(noise(.35, 3), .3, .7, (.72,)*3, (1.15,)*3); photo = mul(mul(pic("diff", "sRGB"), (k,)*3), big); col = mul(col, photo, "MIX", float(keep)); h = pic("disp", "Non-Color"); rtex = pic("rough", "Non-Color"); brick = None
    if brick:
        k = N.new("ShaderNodeTexBrick"); k.inputs["Scale"].default_value = brick; k.inputs["Mortar Size"].default_value = .018; k.inputs["Color1"].default_value = (1, 1, 1, 1); k.inputs["Color2"].default_value = (.55, .5, .5, 1); k.inputs["Mortar"].default_value = (.22, .2, .2, 1)
        mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (math.pi/2, 0, 0) if name.endswith("X") else (math.pi/2, 0, math.pi/2); L.new(src, mp.inputs[0]); L.new(mp.outputs[0], k.inputs["Vector"]); col = mul(col, k.outputs[0]); h = mul(k.outputs[0], h, "MULTIPLY", .5)
    if dirt:
        ao = N.new("ShaderNodeAmbientOcclusion"); ao.samples = 4; ao.inputs["Distance"].default_value = .35; col = mul(col, ramp(ao.outputs["AO"], .25, .95, (.22, .19, .16), (1, 1, 1)))
    if wear:
        ge = N.new("ShaderNodeNewGeometry"); pw = ramp(ge.outputs["Pointiness"], .515, .56, (0, 0, 0), (1, 1, 1)); w2 = mul(pw, ramp(noise(scale*2.3), .4, .6, (0, 0, 0), (1, 1, 1))); col = mul(col, wear, "MIX", w2)
    L.new(col, b.inputs["Base Color"]); b.inputs["Metallic"].default_value = metal
    if puddles: rr = ramp(noise(.55, 3), .47, .56, (.025,)*3, (rough[1],)*3)
    else: rr = ramp(noise(scale*1.7), .3, .7, (rough[0],)*3, (rough[1],)*3)
    if rtex and not puddles: rr = mul(rr, rtex, "MIX", .65)
    elif rtex: wet = ramp(noise(.55, 3), .47, .56, (0, 0, 0), (1, 1, 1)); rr = mul((.025,)*3, mul(rtex, (rough[1]*1.4,)*3), "MIX", wet); col = mul(mul(col, (.5,)*3), col, "MIX", wet); L.new(col, b.inputs["Base Color"])
    L.new(rr, b.inputs["Roughness"])
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .04
    if bump:
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .02*(ph[1] if ph else 1); L.new(h, bp.inputs["Height"])
        if puddles: L.new(ramp(noise(.55, 3), .47, .56, (.02,)*3, (bump,)*3), bp.inputs["Strength"])
        L.new(bp.outputs[0], b.inputs["Normal"])
    return m
def facade(name="fac", col=(.16, .15, .14), lit=.34, power=1., bay=2.6, floor=3.1, tex="concrete_wall_006"):
    """A whole building front in one material: storeys, piers, recessed glazing with mullions, rooms with their own lamp colour, curtains and furniture, rain streaks, and the street light washing up from below."""
    m = D.materials.new(name); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    def M(op, x, y=0., z=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, q in enumerate((x, y, z)):
            if q is None: continue
            if hasattr(q, "links"): L.new(q, n.inputs[i])
            else: n.inputs[i].default_value = q
        return n.outputs[0]
    def sep(v): n = N.new("ShaderNodeSeparateXYZ"); L.new(v, n.inputs[0]); return n.outputs
    def comb(x, y, z):
        n = N.new("ShaderNodeCombineXYZ")
        for i, q in enumerate((x, y, z)): L.new(q, n.inputs[i]) if hasattr(q, "links") else setattr(n.inputs[i], "default_value", q)
        return n.outputs[0]
    def rgb(a, b_, f): n = N.new("ShaderNodeMix"); n.data_type = "RGBA"; s = {i.identifier: i for i in n.inputs}; [L.new(q, s[k]) if hasattr(q, "links") else setattr(s[k], "default_value", (*q, 1) if isinstance(q, tuple) else q) for k, q in (("A_Color", a), ("B_Color", b_), ("Factor_Float", f))]; return next(o for o in n.outputs if o.identifier == "Result_Color")
    def step(e, x, w=.012): n = N.new("ShaderNodeMapRange"); n.inputs["From Min"].default_value = e-w; n.inputs["From Max"].default_value = e+w; L.new(x, n.inputs[0]); return n.outputs[0]
    ge = N.new("ShaderNodeNewGeometry"); tc = N.new("ShaderNodeTexCoord"); oi = N.new("ShaderNodeObjectInfo"); nx, ny, nz_ = sep(tc.outputs["Normal"]); ox, oy, _ = sep(tc.outputs["Object"]); _, _, wz = sep(ge.outputs["Position"]); side = M("GREATER_THAN", M("ABSOLUTE", nx), .5); top = M("GREATER_THAN", M("ABSOLUTE", nz_), .5); u = M("ADD", M("ADD", M("MULTIPLY", oy, side), M("MULTIPLY", ox, M("SUBTRACT", 1., side))), 300.); v = M("ADD", wz, 60.)
    cu, cv = M("DIVIDE", u, bay), M("DIVIDE", v, floor); fu, fv = M("FRACT", cu), M("FRACT", cv); cid = comb(M("FLOOR", cu), M("FLOOR", cv), M("ADD", M("MULTIPLY", oi.outputs["Random"], 97.), M("MULTIPLY", side, 13.))); wn = N.new("ShaderNodeTexWhiteNoise"); L.new(cid, wn.inputs["Vector"]); r1, r2, r3 = sep(wn.outputs["Color"])
    win = M("MULTIPLY", M("MULTIPLY", step(.16, fu), M("SUBTRACT", 1., step(.84, fu))), M("MULTIPLY", step(.27, fv), M("SUBTRACT", 1., step(.86, fv)))); mull = M("MAXIMUM", M("SUBTRACT", 1., step(.013, M("ABSOLUTE", M("SUBTRACT", fu, .5)), .004)), M("SUBTRACT", 1., step(.011, M("ABSOLUTE", M("SUBTRACT", fv, .68)), .004))); pane = M("MULTIPLY", M("MULTIPLY", win, M("SUBTRACT", 1., mull)), M("SUBTRACT", 1., top))
    on = M("LESS_THAN", r1, M("MULTIPLY", lit, M("ADD", .45, M("MULTIPLY", oi.outputs["Random"], 1.1)))); lampc = N.new("ShaderNodeValToRGB"); e = lampc.color_ramp.elements; e[0].color = (1, .47, .16, 1); e[1].color = (.62, .82, 1, 1); q = e.new(.55); q.color = (1, .66, .34, 1); q = e.new(.8); q.color = (1, .86, .68, 1); L.new(r2, lampc.inputs[0])
    ceil = M("POWER", M("MAXIMUM", M("DIVIDE", M("SUBTRACT", fv, .2), .66), .02), 1.5); fur = N.new("ShaderNodeTexNoise"); fur.inputs["Scale"].default_value = 1.7; fur.inputs["Detail"].default_value = 2; L.new(comb(M("MULTIPLY", u, 1.6), M("MULTIPLY", v, .5), M("MULTIPLY", r3, 50.)), fur.inputs["Vector"]); room = M("MULTIPLY", M("ADD", .10, ceil), step(.43, fur.outputs[0], .09)); curt = M("ADD", .55, M("MULTIPLY", .45, M("SINE", M("MULTIPLY", u, 34.)))); isc = M("GREATER_THAN", r3, .62); shown = M("ADD", M("MULTIPLY", room, M("SUBTRACT", 1., isc)), M("MULTIPLY", M("MULTIPLY", curt, .34), isc)); inten = M("MULTIPLY", M("POWER", r3, 2.), 3.4); em = M("MULTIPLY", M("MULTIPLY", M("MULTIPLY", shown, on), M("ADD", .35, inten)), M("MULTIPLY", pane, 1.5*power))
    ti = N.new("ShaderNodeTexImage"); ti.image = D.images.load(str(SCANS/"tex"/f"{tex}_diff.jpg"), check_existing=True); vm = N.new("ShaderNodeVectorMath"); vm.operation = "SCALE"; vm.inputs["Scale"].default_value = .22; L.new(comb(u, v, 0.), vm.inputs[0]); L.new(vm.outputs[0], ti.inputs[0]); st = N.new("ShaderNodeTexNoise"); st.inputs["Scale"].default_value = 1.; st.inputs["Detail"].default_value = 6; L.new(comb(M("MULTIPLY", u, 2.4), M("MULTIPLY", v, .11), 0.), st.inputs["Vector"]); streak = M("ADD", .35, M("MULTIPLY", st.outputs[0], 1.1)); slab = M("SUBTRACT", 1., step(.07, fv)); tint = rgb(tuple(col), tuple(k*1.6 for k in col), oi.outputs["Random"])
    mu = N.new("ShaderNodeVectorMath"); mu.operation = "MULTIPLY"; L.new(tint, mu.inputs[0]); L.new(ti.outputs[0], mu.inputs[1]); sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; L.new(mu.outputs[0], sc.inputs[0]); L.new(M("MULTIPLY", M("MULTIPLY", streak, 3.), M("ADD", 1., M("MULTIPLY", slab, .5))), sc.inputs["Scale"]); wall = sc.outputs[0]; L.new(rgb(wall, (.006, .008, .011), pane), b.inputs["Base Color"]); L.new(M("SUBTRACT", .82, M("MULTIPLY", pane, .76)), b.inputs["Roughness"])
    wash = M("MULTIPLY", M("POWER", 2.718, M("MULTIPLY", M("MAXIMUM", wz, 0.), -.17)), .085); w2 = N.new("ShaderNodeVectorMath"); w2.operation = "MULTIPLY"; L.new(wall, w2.inputs[0]); w2.inputs[1].default_value = (1, .56, .24); w3 = N.new("ShaderNodeVectorMath"); w3.operation = "SCALE"; L.new(w2.outputs[0], w3.inputs[0]); L.new(M("MULTIPLY", wash, M("MULTIPLY", 22., M("SUBTRACT", 1., pane))), w3.inputs["Scale"]); w4 = N.new("ShaderNodeVectorMath"); w4.operation = "SCALE"; L.new(lampc.outputs[0], w4.inputs[0]); L.new(em, w4.inputs["Scale"]); ad = N.new("ShaderNodeVectorMath"); L.new(w3.outputs[0], ad.inputs[0]); L.new(w4.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .9; bp.inputs["Distance"].default_value = .22; L.new(M("ADD", M("SUBTRACT", 1., win), M("ADD", M("MULTIPLY", slab, .6), M("MULTIPLY", st.outputs[0], .1))), bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"]); m.cycles.emission_sampling = "NONE"; return m
def glow(name, c, s):
    m = D.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = s; o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(e.outputs[0], o.inputs[0]); return m
def glass(name="glass", c=(.75, .85, .9), rough=.02):
    m = D.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); g, tr, mx, fr, o = (t.nodes.new("ShaderNode"+k) for k in ("BsdfGlossy", "BsdfTransparent", "MixShader", "Fresnel", "OutputMaterial"))
    g.inputs["Roughness"].default_value = rough; tr.inputs[0].default_value = (*c, 1); t.links.new(fr.outputs[0], mx.inputs[0]); t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(g.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0]); return m
def fog(c, s, dens, aniso=.45, col=(1, 1, 1)):
    m = D.materials.new("fog"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); v = t.nodes.new("ShaderNodeVolumeScatter"); v.inputs["Density"].default_value = dens; v.inputs["Anisotropy"].default_value = aniso; v.inputs["Color"].default_value = (*col, 1); o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(v.outputs[0], o.inputs["Volume"]); b = box(c, s, m); b["fog"] = 1; return b

# ---- lights
def lamp(kind, loc, power, col=(1, 1, 1), size=.3, aim=None, g="A", angle=60, blend=.4, size_y=None):
    l = D.lights.new(kind, kind); l.energy = power; l.color = col
    if kind == "AREA":
        l.size = size
        if size_y: l.shape = "RECTANGLE"; l.size_y = size_y
    elif kind == "SUN": l.angle = size
    else: l.shadow_soft_size = size
    if kind == "SPOT": l.spot_size = math.radians(angle); l.spot_blend = blend
    o = link(D.objects.new(kind, l), g); o.location = loc
    if aim is not None: o.rotation_euler = (Vector(aim)-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
def world(col, s=1.):
    b = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = s
def sky(elev, rot, s=.1):
    t = bpy.context.scene.world.node_tree; k = t.nodes.new("ShaderNodeTexSky"); k.sun_elevation = math.radians(elev); k.sun_rotation = math.radians(rot); k.sun_disc = True; k.sun_size = math.radians(1.2)
    b = next(n for n in t.nodes if n.type == "BACKGROUND"); t.links.new(k.outputs[0], b.inputs[0]); b.inputs[1].default_value = s

# ---- organic and broken things
def tree(at, h=6, seed=1, bark=None, leaf=None, levels=7, lean=0):
    """Fractal tree: each branch spawns smaller copies of itself. Leaves are alpha-masked cards."""
    r = random.Random(seed); cu = D.curves.new("tree", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1; cu.bevel_resolution = 2; tips = []
    def grow(p, d, ln, rad, k):
        n = 5; sp = cu.splines.new("POLY"); sp.points.add(n-1); q = p.copy()
        for i in range(n):
            f = i/(n-1); sp.points[i].co = (*q, 1); sp.points[i].radius = rad*(1-f*.42)
            if i < n-1: d = (d + Vector((r.gauss(0, .13), r.gauss(0, .13), r.gauss(.03, .07)))).normalized(); q = q + d*ln/(n-1)
        if k <= 2: tips.append((q.copy(), d.copy()))
        if k == 0: return
        for i in range(3 if k > levels-2 or r.random() < .3 else 2):
            ax = d.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))).normalized(); grow(q, Matrix.Rotation(r.uniform(.3, .85), 3, ax) @ d, ln*r.uniform(.68, .84), rad*.58, k-1)
    grow(Vector((0, 0, 0)), Vector((lean, 0, 1)).normalized(), h*.27, h*.026, levels); o = link(D.objects.new("tree", cu)); o.location = at
    if bark: cu.materials.append(bark)
    if leaf:
        v, f, uv = [], [], []
        for p, d in tips:
            for _ in range(3):
                a = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); b = a.cross(Vector((r.random(), r.random(), 1))).normalized(); s = r.uniform(.07, .15)*h/6; c = p + a*r.uniform(0, .25); i = len(v)
                v += [c-a*s-b*s*.5, c+a*s-b*s*.5, c+a*s+b*s*.5, c-a*s+b*s*.5]; f.append((i, i+1, i+2, i+3)); uv += [(0, 0), (1, 0), (1, 1), (0, 1)]
        l = mesh("leaves", v, f, leaf); l.location = at; u = l.data.uv_layers.new(); u.data.foreach_set("uv", [x for q in uv for x in q])
    return o
def leafmat(c=(.05, .1, .03)):
    m = D.materials.new("leaf"); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .55; b.inputs["Transmission Weight"].default_value = .15
    uv = t.nodes.new("ShaderNodeTexCoord"); vm = t.nodes.new("ShaderNodeVectorMath"); vm.operation = "MULTIPLY_ADD"; vm.inputs[1].default_value = (2, 2.4, 0); vm.inputs[2].default_value = (-1, -1.2, 0); ln = t.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; lt = t.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = .85
    t.links.new(uv.outputs["UV"], vm.inputs[0]); t.links.new(vm.outputs[0], ln.inputs[0]); t.links.new(ln.outputs["Value"], lt.inputs[0]); t.links.new(lt.outputs[0], b.inputs["Alpha"]); return m
def rough_up(o, amt=.05, size=.35, voxel=0, sub=0):
    """Voxel remesh, then noise displacement: cut stone that has stood for centuries."""
    if voxel: q = o.modifiers.new("vox", "REMESH"); q.mode = "VOXEL"; q.voxel_size = voxel; q.use_smooth_shade = True
    if sub: q = o.modifiers.new("sub", "SUBSURF"); q.subdivision_type = "SIMPLE"; q.levels = q.render_levels = sub
    t = D.textures.new("n", "CLOUDS"); t.noise_scale = size; t.noise_depth = 5; d = o.modifiers.new("disp", "DISPLACE"); d.texture = t; d.strength = amt; d.texture_coords = "GLOBAL"; return o
def cut(o, cutter): b = o.modifiers.new("cut", "BOOLEAN"); b.object = cutter; b.operation = "DIFFERENCE"; b.solver = "EXACT"; cutter.hide_render = True; cutter.display_type = "WIRE"
def join(obs):
    bm = bmesh.new()
    for o in obs: m = o.data.copy(); m.transform(o.matrix_basis); bm.from_mesh(m); D.objects.remove(o)
    m = D.meshes.new("joined"); bm.to_mesh(m); return link(D.objects.new("joined", m))
def ground(size, mt, amp=.0, n=160, at=(0, 0, 0), freq=.35):
    from mathutils import noise as nz
    v = [((i/n-.5)*size, (j/n-.5)*size, 0) for j in range(n+1) for i in range(n+1)]; v = [(x, y, amp*(nz.fractal(Vector((x*freq, y*freq, 3)), 1, 2, 5))) for x, y, _ in v]
    f = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)]; o = mesh("ground", v, f, mt, smooth=True); o.location = at; return o
def rubble(area, n, mt, smin=.06, smax=.3, seed=3):
    r = random.Random(seed); out = []
    if (SCANS/"models/boulder_01").exists() and SPACE[0] == "Position":   # real scanned rocks
        kinds = [("rock_moss_set_01", [i]) for i in range(6)]+[("rock_moss_set_02", [i]) for i in range(7)]+[("boulder_01", None)]*4+[("moon_rock_01", [i]) for i in range(4)]
        for _ in range(n): k, pk = r.choice(kinds); q = r.uniform(smin, smax)*r.random()**.5*2.2; out += prop(k, (r.uniform(area[0], area[1]), r.uniform(area[2], area[3]), -q*.12), r.uniform(0, 6), pick=pk, size=q, tilt=(r.uniform(-.3, .3), r.uniform(-.3, .3)))
        return out
    for _ in range(n):
        s = r.uniform(smin, smax)*r.random()**.5; m = D.meshes.new("rk"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=s)
        for v in bm.verts: v.co *= r.uniform(.72, 1.12); v.co.z *= .7
        bm.to_mesh(m); bm.free(); m.materials.append(mt); o = link(D.objects.new("rk", m)); o.location = (r.uniform(area[0], area[1]), r.uniform(area[2], area[3]), s*.3); o.rotation_euler = [r.uniform(0, 6) for _ in range(3)]; out.append(o)
    return out
def car(at, paint, rot=0, g_lights="B", rear=True):
    """Modular car: lofted, subdivided body with flared wings, boolean wheel arches, a separate glasshouse, spoked wheels, grille, mirrors and lamps."""
    root = link(D.objects.new("car", None)); root.location = at; root.rotation_euler = (0, 0, rot); parts = []; blk = mat("trim", (.012, .012, .014), rough=(.35, .6), bump=0, dirt=False); gl = GL()
    def loft(st, sec, mt, lv=2):
        n = len(sec(*st[0][1:])); v = [(x, y, z) for x, *q in st for y, z in sec(*q)]; f = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(st)-1) for j in range(n)]+[tuple(range(n)), tuple(range((len(st)-1)*n, len(st)*n))[::-1]]
        o = mesh("body", v, f, mt, smooth=True); q = o.modifiers.new("s", "SUBSURF"); q.levels = q.render_levels = lv; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
    def low(w, h, b):   # half-width, bonnet height, sill height
        half = [(0, h), (w*.55, h-.005), (w*.84, h-.03), (w*.95, h-.11), (w, h*.72), (w*.97, h*.55), (w*.98, b+.1), (w*.9, b)]; return half+[(-y, z) for y, z in half[::-1][:-1]]
    b = loft([(-2.27, .66, .62, .34), (-2.22, .76, .74, .27), (-1.95, .87, .83, .22), (-1.4, .93, .9, .21), (-.9, .9, .95, .21), (0, .9, .97, .21), (.9, .91, .99, .21), (1.4, .945, 1.0, .22), (1.95, .89, .98, .26), (2.2, .8, .93, .34), (2.26, .7, .82, .42)], low, paint); parts.append(b)
    cab = lambda w, h: (lambda q: q+[(-y, z) for y, z in q[::-1][:-1]])([(0, h), (w*.5, h-.005), (w*.76, h-.045), (w*.84, h-.12), (w*.93, .5*h+.48), (w, .9)])
    g = loft([(-1.12, .74, .94), (-.95, .78, 1.03), (-.35, .8, 1.32), (.2, .8, 1.375), (.75, .79, 1.34), (1.35, .77, 1.1), (1.62, .74, .97)], cab, gl); parts.append(g)
    rf = loft([(-.3, .8, 1.345), (-.1, .8, 1.37), (.2, .8, 1.388), (.6, .8, 1.37), (.78, .79, 1.345)], lambda w, h: (lambda q: q+[(-y, z) for y, z in q[::-1]])([(w*.45, h), (w*.72, h-.04), (w*.8, h-.1), (w*.72, h-.12)]), paint); parts.append(rf)
    for s in (-1, 1):
        for p0, p1, w in (((-1.0, .7, .94), (-.3, .605, 1.285), .05), ((.12, .725, .94), (.16, .625, 1.31), .07), ((1.42, .69, .97), (.72, .605, 1.285), .12)):
            a0, a1 = Vector((p0[0], s*p0[1], p0[2])), Vector((p1[0], s*p1[1], p1[2])); o = box((a0+a1)/2, (w, .05, (a1-a0).length), paint if w > .05 else blk, bevel=.012); o.rotation_euler = (a1-a0).to_track_quat("Z", "Y").to_euler(); parts.append(o)
        parts.append(box((-.78, s*.99, .98), (.13, .2, .12), paint, bevel=.045)); parts.append(box((-.05, s*.905, .27), (2.1, .06, .09), blk, bevel=.02)); parts.append(box((.42, s*.925, .8), (.17, .025, .025), blk, bevel=.008))
        for x in (-1.38, 1.36):
            c = cyl((x, s*.88, .34), .4, .5, rot=(math.pi/2, 0, 0), n=48); cut(b, c); parts.append(c); parts.append(cyl((x, s*.79, .335), .335, .22, TY(), (math.pi/2, 0, 0), n=48, bevel=.035)); parts.append(cyl((x, s*.872, .335), .235, .05, blk, (math.pi/2, 0, 0), n=40)); parts.append(cyl((x, s*.89, .335), .05, .06, CH(), (math.pi/2, 0, 0), n=16))
            for k in range(5): a = k*math.tau/5+x; parts.append(box((x+math.cos(a)*.125, s*.9, .335+math.sin(a)*.125), (.2, .025, .05), CH(), (0, -a, 0), bevel=.008))
            rim = mesh("rim", [(x+math.cos(t)*rr, s*yy, .335+math.sin(t)*rr) for rr, yy in ((.215, .885), (.215, .91), (.245, .91), (.245, .885)) for t in np.linspace(0, math.tau, 41)[:-1]], [(k*40+i, k*40+(i+1) % 40, ((k+1) % 4)*40+(i+1) % 40, ((k+1) % 4)*40+i) for k in range(4) for i in range(40)], CH(), smooth=False); parts.append(rim)
        parts.append(box((-2.2, s*.56, .655), (.09, .34, .085), glow("head", (.85, .93, 1), 9), (0, 0, s*.2), g=g_lights, bevel=.03)); parts.append(box((2.225, s*.53, .82), (.08, .42, .055), glow("tail", (1, .03, .015), 14), (0, 0, -s*.13), g=g_lights, bevel=.02))
    parts.append(box((-2.25, 0, .47), (.07, .95, .15), blk, bevel=.03)); parts.append(box((2.25, 0, .5), (.06, 1.0, .16), blk, bevel=.03)); parts.append(box((-2.24, 0, .3), (.12, 1.35, .05), blk, bevel=.02))
    for p in parts: p.parent = root
    return root
_c = {}
def _memo(k, f):
    if k not in _c or _c[k] not in [m for m in D.materials]: _c[k] = f()
    return _c[k]
def TY():
    return mat("tyre", (.02, .02, .02), rough=(.7, .9), dirt=False)
def CH(): return mat("chrome", (.5, .5, .52), rough=(.15, .35), metal=1, bump=.05, dirt=False)
def GL(): return mat("carglass", (.006, .008, .01), rough=(.02, .05), bump=0, coat=1, dirt=False)
def hdri(name, rot=0, s=1.):
    """High-dynamic-range photographed sky (CC0, Poly Haven, bundled with Blender): lights the scene and appears in every reflection."""
    t = bpy.context.scene.world.node_tree; e = t.nodes.new("ShaderNodeTexEnvironment"); p = SCANS/"sky"/f"{name}.hdr"; e.image = D.images.load(str(p) if p.exists() else bpy.utils.system_resource("DATAFILES", path="studiolights/world")+f"/{name}.exr", check_existing=True); m = t.nodes.new("ShaderNodeMapping"); m.inputs["Rotation"].default_value = (0, 0, math.radians(rot)); c = t.nodes.new("ShaderNodeTexCoord")
    b = next(n for n in t.nodes if n.type == "BACKGROUND"); t.links.new(c.outputs["Generated"], m.inputs[0]); t.links.new(m.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], b.inputs[0]); b.inputs[1].default_value = s
