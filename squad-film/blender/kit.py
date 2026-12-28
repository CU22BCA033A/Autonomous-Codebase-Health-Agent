"""Modelling and material kit: procedural PBR, fractal trees, booleans, voxel stone, fracture."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix
R = random.Random(18)
D = bpy.data

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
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
    n1 = noise(scale, dis=.4); col = ramp(n1, .32, .68, c2, c1); h = noise(scale*5)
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
    L.new(rr, b.inputs["Roughness"])
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .04
    if bump:
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .02; L.new(h, bp.inputs["Height"])
        if puddles: L.new(ramp(noise(.55, 3), .47, .56, (.02,)*3, (bump,)*3), bp.inputs["Strength"])
        L.new(bp.outputs[0], b.inputs["Normal"])
    return m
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
    for _ in range(n):
        s = r.uniform(smin, smax)*r.random()**.5; m = D.meshes.new("rk"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=s)
        for v in bm.verts: v.co *= r.uniform(.72, 1.12); v.co.z *= .7
        bm.to_mesh(m); bm.free(); m.materials.append(mt); o = link(D.objects.new("rk", m)); o.location = (r.uniform(area[0], area[1]), r.uniform(area[2], area[3]), s*.3); o.rotation_euler = [r.uniform(0, 6) for _ in range(3)]; out.append(o)
    return out
def car(at, paint, rot=0, g_lights="B", rear=True):
    """Modular car: extruded profile, boolean wheel arches, bevels, glass, lamps."""
    P = [(-2.2, .32), (-2.25, .72), (-2.05, .93), (-1.25, 1.0), (-.55, 1.38), (.55, 1.42), (1.35, 1.06), (2.0, .98), (2.22, .8), (2.2, .32)]; W = .88
    v = [(x, s*W*(1-.2*max(0, z-.95)/.45), z) for s in (-1, 1) for x, z in P]; n = len(P); f = [tuple(range(n-1, -1, -1)), tuple(range(n, 2*n))] + [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    root = link(D.objects.new("car", None)); root.location = at; root.rotation_euler = (0, 0, rot); parts = []
    b = mesh("body", v, f, paint, smooth=True); q = b.modifiers.new("b", "BEVEL"); q.width = .07; q.segments = 4; parts.append(b)
    for x in (-1.38, 1.36):
        for s in (-1, 1):
            c = cyl((x, s*.9, .34), .41, .5, rot=(math.pi/2, 0, 0)); cut(b, c); parts.append(c)
            parts.append(cyl((x, s*.78, .33), .33, .24, TY(), (math.pi/2, 0, 0), bevel=.03)); parts.append(cyl((x, s*.89, .33), .2, .05, CH(), (math.pi/2, 0, 0), n=10))
    gl = GL()
    parts.append(mesh("side", [(-1.05, s*(W-.035), 1.02) if k == 0 else (-.5, s*(W*.83), 1.33) if k == 1 else (.5, s*(W*.83), 1.36) if k == 2 else (1.15, s*(W-.035), 1.05) for s in (-1.03, 1.03) for k in range(4)], [(0, 1, 2, 3), (7, 6, 5, 4)], gl))
    parts.append(mesh("wind", [(-1.2, -.72, 1.035), (-1.2, .72, 1.035), (-.58, .62, 1.385), (-.58, -.62, 1.385), (1.3, -.72, 1.1), (1.3, .72, 1.1), (.6, .62, 1.425), (.6, -.62, 1.425)], [(0, 1, 2, 3), (7, 6, 5, 4)], gl))
    for s in (-1, 1): parts.append(box((-2.2, s*.6, .74), (.08, .36, .1), glow("head", (.85, .93, 1), 9), g=g_lights)); parts.append(box((2.2, s*.6, .84), (.08, .4, .07), glow("tail", (1, .03, .015), 14), g=g_lights))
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
    t = bpy.context.scene.world.node_tree; e = t.nodes.new("ShaderNodeTexEnvironment"); e.image = D.images.load(bpy.utils.system_resource("DATAFILES", path="studiolights/world")+f"/{name}.exr", check_existing=True); m = t.nodes.new("ShaderNodeMapping"); m.inputs["Rotation"].default_value = (0, 0, math.radians(rot)); c = t.nodes.new("ShaderNodeTexCoord")
    b = next(n for n in t.nodes if n.type == "BACKGROUND"); t.links.new(c.outputs["Generated"], m.inputs[0]); t.links.new(m.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], b.inputs[0]); b.inputs[1].default_value = s
