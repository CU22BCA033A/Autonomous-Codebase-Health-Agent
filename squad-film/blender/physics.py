"""The Seal: Voronoi fracture + Bullet rigid bodies, and the missing piece on its own.  -> build/seq/{seal,relic}/####.jpg"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from kit import *; from kit import _memo; from render_sets import setup; import sets
ROOT = Path(__file__).resolve().parent.parent; test = "--test" in sys.argv
def pieces(sm, hot, n=44):
    r = random.Random(11); base = cyl((0, 0, 0), 1.5, .42, sm, (math.pi/2, 0, 0), n=72, bevel=.04)
    for rad, w in ((1.28, .035), (.62, .03)):   # carved rings and rays, cut with booleans
        bpy.ops.mesh.primitive_torus_add(major_radius=rad, minor_radius=w, major_segments=72, location=(0, -.215, 0), rotation=(math.pi/2, 0, 0)); cut(base, bpy.context.object)
    for k in range(18): a = k*math.pi/9; cut(base, box((.95*math.cos(a), -.215, .95*math.sin(a)), (.4, .05, .035), rot=(0, -a, 0)))
    dg = bpy.context.evaluated_depsgraph_get(); src = D.meshes.new_from_object(base.evaluated_get(dg)); src.transform(base.matrix_world)
    for o in list(bpy.context.scene.objects): 
        if o.name.startswith(("cyl", "box", "Torus")): D.objects.remove(o)
    pts = [Vector((0, 0, 0))]
    while len(pts) < n:
        a, d = r.uniform(0, 6.283), 1.5*r.random()**.5; q = Vector((d*math.cos(a), r.uniform(-.1, .1), d*math.sin(a)))
        if all((q-p).length > .24 for p in pts) and q.length > .42: pts.append(q)
    out = []
    for i, p in enumerate(pts):
        bm = bmesh.new(); bm.from_mesh(src)
        for j, q in enumerate(pts):
            if i == j or (q-p).length > 1.7: continue
            g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(p+q)/2-(q-p).normalized()*.004, plane_no=(q-p), clear_outer=True); e = [x for x in g["geom_cut"] if isinstance(x, bmesh.types.BMEdge)]
            if e: 
                f = bmesh.ops.holes_fill(bm, edges=e)["faces"]
                for x in f: x.material_index = 1
        if len(bm.verts) < 4: bm.free(); continue
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); m = D.meshes.new("pc"); bm.to_mesh(m); bm.free(); m.materials.append(sm); m.materials.append(hot); o = link(D.objects.new("piece%02d" % i, m)); c = sum((v.co for v in m.vertices), Vector())/len(m.vertices); m.transform(Matrix.Translation(-c)); o.location = c; out.append(o)
    return out
def hotmat(scale=5.5):
    """Freshly broken rock, molten along a web of thin cracks. scale: cracks per metre."""
    m = mat("hot", (.16, .12, .09), scale=6, rough=(.5, .9), bump=.6, dirt=False); t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); N = t.nodes.new; k = t.links.new
    co = N("ShaderNodeTexCoord").outputs["Object"]; w = N("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = scale*1.6; w.inputs["Detail"].default_value = 5; k(co, w.inputs["Vector"])
    ad = N("ShaderNodeVectorMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = (.55/scale,)*3; k(w.outputs["Color"], ad.inputs[0]); k(co, ad.inputs[2])
    def web(sc, wide):
        v = N("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = sc; k(ad.outputs[0], v.inputs["Vector"]); q = N("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs["From Max"].default_value = wide; q.inputs["To Min"].default_value = 1; q.inputs["To Max"].default_value = 0; k(v.outputs[0], q.inputs[0]); return q.outputs[0]
    def op(kind, x, y):
        o = N("ShaderNodeMath"); o.operation = kind; k(x, o.inputs[0]); k(y, o.inputs[1]) if hasattr(y, "links") else setattr(o.inputs[1], "default_value", y); return o.outputs[0]
    patchy = N("ShaderNodeTexNoise"); patchy.inputs["Scale"].default_value = scale*.6; k(co, patchy.inputs["Vector"]); pm = N("ShaderNodeMapRange"); pm.inputs["From Min"].default_value = .35; pm.inputs["From Max"].default_value = .62; pm.inputs["To Min"].default_value = .12; k(patchy.outputs[0], pm.inputs[0])
    heat = op("MULTIPLY", op("ADD", op("ADD", web(scale, .055), op("MULTIPLY", web(scale*2.7, .05), .3)), op("MULTIPLY", web(scale, .3), .16)), pm.outputs[0])
    r = N("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].color = (0, 0, 0, 1); e[1].color = (1, .42, .08, 1); x = r.color_ramp.elements.new(.3); x.color = (.32, .035, .002, 1); k(heat, r.inputs[0]); k(r.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 5; return m, b.inputs["Emission Strength"]
def cam(loc, at, lens, f, fs=2.2): c = D.cameras.new("c"); c.lens = lens; c.dof.use_dof = True; c.dof.focus_distance = f; c.dof.aperture_fstop = fs; o = link(D.objects.new("c", c)); o.location = loc; o.rotation_euler = (Vector(at)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.camera = o; return o
def frames(name, rng, s):
    d = ROOT/"build/seq"/name; d.mkdir(parents=True, exist_ok=True); s.render.image_settings.media_type = "IMAGE"; s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 94; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - High Contrast"
    for f in rng:
        s.frame_set(f); p = d/f"{f:04d}.jpg"
        if p.exists() and not test: continue
        s.render.filepath = str(p); bpy.ops.render.render(write_still=True); print(name, f, flush=True)
def seal():
    s = reset(); scans("Object", stone=("rock_boulder_dry", 1.1), hot=("rock_boulder_dry", .8), floor=("medieval_blocks_03", 2.4)); world((.02, .035, .07), .5); sm, ms = sets.stone(); hot, amp = hotmat(); ps = pieces(sm, hot); lift = 1.95
    for o in ps: o.location.z += lift
    key = ps[0]; D.objects.remove(key); ps = ps[1:]; fl = ground(16, mat("floor", (.16, .145, .125), (.07, .065, .06), 1.3, (.1, .6), bump=.5, puddles=True), .03, 120)
    bpy.context.view_layer.objects.active = fl; s.frame_start = 1; s.frame_end = 110; bpy.ops.rigidbody.world_add(); w = s.rigidbody_world; w.collection = D.collections.new("rb"); w.point_cache.frame_end = 110; w.substeps_per_frame = 20
    def rb(o, kind, shape): w.collection.objects.link(o); o.rigid_body.type = kind; o.rigid_body.collision_shape = shape; o.rigid_body.friction = .7; o.rigid_body.restitution = .15
    rb(fl, "PASSIVE", "MESH")
    r = random.Random(4)
    for o in ps:   # held until frame 14, then thrown outward and left to Bullet
        rb(o, "ACTIVE", "CONVEX_HULL"); o.rigid_body.mass = 3; o.rigid_body.use_margin = True; o.rigid_body.collision_margin = .002; k = o.rigid_body; k.kinematic = True; p0 = o.location.copy(); k.keyframe_insert("kinematic", frame=1); k.keyframe_insert("kinematic", frame=17); k.kinematic = False; k.keyframe_insert("kinematic", frame=18)
        d = Vector((p0.x, 0, p0.z-lift)); v = (d.normalized()*r.uniform(.02, .055)+Vector((0, -r.uniform(.01, .085), r.uniform(.0, .04)))); o.keyframe_insert("location", frame=1); o.keyframe_insert("location", frame=13); o.keyframe_insert("rotation_euler", frame=13); o.location = p0+v*4; o.rotation_euler = [r.uniform(-.25, .25) for _ in range(3)]; o.keyframe_insert("location", frame=17); o.keyframe_insert("rotation_euler", frame=17)
    amp.default_value = .8; amp.keyframe_insert("default_value", frame=1); amp.default_value = 9; amp.keyframe_insert("default_value", frame=13); amp.default_value = 3.2; amp.keyframe_insert("default_value", frame=30); amp.default_value = 1; amp.keyframe_insert("default_value", frame=96)
    core = lamp("POINT", (0, .0, lift), 0, (1, .5, .16), .25); L = core.data
    for f, e in ((1, 25), (12, 160), (14, 900), (30, 220), (96, 20)): L.energy = e; L.keyframe_insert("energy", frame=f)
    for s_ in (-1, 1): [rough_up(cyl((s_*3.4, 2.5+i*3, 2.6), .5, 5.4, sm, n=24), .09, .25, voxel=.05) for i in range(2)]
    lamp("SPOT", (-1.5, 1.5, 8), 1500, (.65, .8, 1), .15, (0, .2, 1.4), "A", 34, .4); lamp("AREA", (4, -3, 3.5), 60, (.5, .68, 1), 2, (0, 0, 1.8)); rubble((-5, 5, 1.5, 6), 30, sm, .06, .35)
    fog((0, 1.5, 2.5), (9, 6, 5), .02, .3); setup(s, 1024, 436, 10); s.cycles.max_bounces = 3; s.render.use_persistent_data = True; cam((.6, -7.2, 1.0), (0, 0, 1.62), 34, 7.1)
    for f in range(1, 98): s.frame_set(f)
    frames("seal", (1, 13, 20, 40, 90) if test else range(1, 97), s)
def relic():
    s = reset(); scans("Object", stone=("rock_boulder_dry", 1.1), hot=("rock_boulder_dry", .8), top=("rock_wall_08", 1.6)); world((.03, .05, .1), .35); sm, _ = sets.stone(); hot, amp = hotmat(); ps = pieces(sm, hot); key = ps[0]; [D.objects.remove(o) for o in ps[1:]]; amp.default_value = 2.6; key.scale = (.6,)*3; key.location = (0, 0, .46); key.rotation_euler = (.35, .3, 0)
    ground(9, mat("top", (.07, .065, .06), (.03, .03, .03), 2, (.05, .35), bump=.25, puddles=True), .008, 90); L = lamp("POINT", (0, -.1, .3), 14, (1, .5, .15), .12); lamp("AREA", (1.6, 1.8, 2), 60, (.5, .7, 1), .8, (0, 0, .4)); lamp("AREA", (-2, -1, 1.5), 8, (.6, .75, 1), 1, (0, 0, .4)); fog((0, 0, 1), (5, 5, 2), .03, .3)
    for f in (1, 121): key.rotation_euler = (.35, .3, (f-1)/120*2.6); key.keyframe_insert("rotation_euler", frame=f)
    setup(s, 1024, 436, 12); s.cycles.max_bounces = 3; s.render.use_persistent_data = True; c = cam((.35, -2.5, .75), (0, 0, .48), 62, 2.35, 1.4)
    for f in range(1, 122):   # slow push and drift, always looking at the shard
        u = (f-1)/120; u = u*u*(3-2*u); c.location = (.35-.5*u, -2.5+.45*u, .75-.13*u); v = Vector((0, 0, .47))-c.location; c.rotation_euler = v.to_track_quat("-Z", "Y").to_euler(); c.data.dof.focus_distance = v.length-.12; c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f); c.data.dof.keyframe_insert("focus_distance", frame=f)
    frames("relic", (1, 61, 121) if test else range(1, 122, 2), s)
def blur(s, sh=.5): s.render.use_motion_blur = True; s.render.motion_blur_shutter = sh
def move(o, a, b, n=97):
    for f, p in ((1, a), (n, b)): o.location = p; o.keyframe_insert("location", frame=f)
    for ad in [o.animation_data]:
        for fc in (ad.action.fcurves if hasattr(ad.action, "fcurves") else ad.action.layers[0].strips[0].channelbags[0].fcurves):
            for k in fc.keyframe_points: k.interpolation = "LINEAR"
def chase2(): chase("chase2", True)
def expressway(front=False, speed=190):
    """A wet elevated road that streams past whatever stands at the origin, travelling +x. Returns (scene, moving parent)."""
    s = reset(); scans("Object", road=("asphalt_02", 3.2), conc=("concrete_wall_006", 3), steel=("green_metal_rust", 1.5, .7)); hdri("moonless_golf", 40, .55); r = random.Random(3); road = mat("road", (.05, .05, .055), (.025, .025, .028), 5, (.06, .4), bump=.35, puddles=True); con = mat("conc", (.24, .23, .22), scale=.9, bump=.4); st = mat("steel", (.3, .3, .32), rough=(.3, .6), metal=.8, bump=.1); wh = mat("line", (.7, .7, .66), rough=(.4, .7), dirt=False)
    W = link(D.objects.new("W", None)); P = [box((190, 0, -.05), (860, 13, .1), road)]; [P.extend(prop("concrete_road_barrier", (i*3.2+r.uniform(-.1, .1), sd*6.05, 0), r.uniform(-.03, .03), .95)) for i in range(-6, 110) for sd in (-1, 1) if i % 9 < 5]
    for i in range(-3, 44): P.append(box((i*8, -1.9, .004), (3.2, .13, .006), wh)); P.append(box((i*8, 1.9, .004), (3.2, .13, .006), wh))
    for sd in (-1, 1): P.append(box((150, sd*5.7, .012), (420, .16, .012), wh)); P.append(box((150, sd*6.6, .45), (420, .3, .9), con)); [P.append(box((i*4, sd*6.42, .5), (.05, .05, 1), st)) for i in range(-6, 90)]
    for i in range(-1, 15):
        x = i*24
        for sd in (-1, 1): P.append(cyl((x, sd*7, 4), .09, 8, st, n=10)); P.append(box((x, sd*6, 8), (.3, 2.2, .1), st)); P.append(box((x, sd*5.2, 7.92), (.36, .9, .05), glow("so%d%d" % (i, sd), (1, .5, .13), 40))); P.append(lamp("SPOT", (x, sd*5.2, 7.85), 2600, (1, .5, .14), .3, (x, sd*4.4, 0), angle=130, blend=.7))
    for i in range(3): P.append(box((40+i*96, 0, 7.4), (.5, 15, 1.3), st)); P.append(box((39.7+i*96, 0, 7.4), (.06, 9, .9), glow("gan%d" % i, (.05, .5, .28), 1.3)))
    fc = [facade("fa", (.2, .17, .14)), facade("fb", (.12, .13, .15), .5, .8, 1.7, 3.3, "concrete_wall_008"), facade("fc", (.24, .19, .13), .28, 1.1, 3.2, 3.0, "painted_plaster_wall")]
    for _ in range(90):
        x, sd = r.uniform(-20, 380), r.choice([-1, 1]); y = sd*r.uniform(20, 95); h = r.uniform(10, 34)*(1.7 if abs(y) > 55 and r.random() < .4 else 1); w, d_ = r.uniform(10, 19), r.uniform(10, 18); P.append(box((x, y, h/2-3), (w, d_, h+6), r.choice(fc))); P.append(box((x, y, h+.5), (w+.3, d_+.3, 1.0), con)); q = r.uniform(-.25, .25); P.append(box((x+w*q, y-d_*q, h+2.2), (w*.3, d_*.3, 3), con)); r.random() < .5 and P.append(cyl((x-w*q, y+d_*q, h+2), 1.1, 2.4, con, n=16)); r.random() < .3 and (P.append(cyl((x, y, h+6), .06, 8, st, n=6)), P.append(box((x, y, h+10), (.3, .3, .3), _memo("avi2", lambda: glow("avi2", (1, .03, .02), 30)))))
    for p in P: p.parent = W
    move(W, (0, 0, 0), (-speed, 0, 0)); return s, W
def chase(name="chase", front=False):
    """The world streams past two cars on a wet expressway."""
    s, W = expressway(front)
    a = car((0, 0, 0), mat("red", (.32, .014, .01), (.2, .008, .006), 1, (.12, .2), .5, 0, coat=1, dirt=False), math.pi); b = car((0, 0, 0), mat("blk", (.015, .02, .028), rough=(.14, .24), metal=.6, bump=0, coat=1, dirt=False), math.pi)
    for c in (a, b):
        for k in c.children:
            if k.name.startswith("box"): pass
    for n, (o, keys) in enumerate(((a, ((1, 7, 1.2, 0), (34, 8.6, .4, .05), (62, 9.6, -2.6, -.06), (97, 13, -2.2, 0))), (b, ((1, 15.5, -2.4, 0), (34, 14, -2.2, 0), (62, 12.2, 1.6, .05), (97, 10, 1.9, 0))))):
        for f, x, y, t in keys: o.location = (x, y, 0); o.rotation_euler = (0, -.012*(n*2-1), math.pi+t); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        for sd in (-1, 1): l = lamp("SPOT", (0, 0, 0), 900, (.85, .93, 1), .08, None, angle=48, blend=.5); l.parent = o; l.location = (-2.35, sd*.6, .74); l.rotation_euler = (math.pi/2-.08, 0, math.pi/2); q = lamp("POINT", (0, 0, 0), 14, (1, .04, .02), .12); q.parent = o; q.location = (2.4, sd*.6, .8)
    setup(s, 1024, 436, 10); s.cycles.max_bounces = 3; s.render.use_persistent_data = True; blur(s)
    c = cam((0, .2, .62), (14, -.2, 1.15), 28, 9, 4); c.keyframe_insert("location", frame=1); c.keyframe_insert("rotation_euler", frame=1); c.location = (2.5, -.9, .55); c.rotation_euler = (Vector((14, .1, 1.0))-Vector((2.5, -.9, .55))).to_track_quat("-Z", "Y").to_euler(); c.rotation_euler.y += .05; c.keyframe_insert("location", frame=97); c.keyframe_insert("rotation_euler", frame=97)
    if front:   # the same chase from ahead, headlights filling the lens
        c.animation_data_clear(); c.data.lens = 40
        for f, l, a in ((1, (27, -.6, .5), (8, .3, .9)), (50, (24, -1.6, .6), (10, -.6, .85)), (97, (21, .9, .5), (11, 0, .8))): c.location = l; c.rotation_euler = (Vector(a)-Vector(l)).to_track_quat("-Z", "Y").to_euler(); c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
        c.data.dof.focus_distance = 15
    frames(name + ("_t" if test else ""), (12, 48, 84) if test else (range(1, 74) if front else range(1, 97)), s)
def trainyard():
    """The train and the country it runs through. Returns (scene, train parent, land parent)."""
    s = reset(); scans("Object", body=("blue_metal_plate", 2.2, .8), steel=("rusty_metal_02", 1.5, .6), bark=("bark_brown_02", 1.3)); world((.012, .022, .05), .7); r = random.Random(8); bd = mat("body", (.05, .06, .075), (.03, .035, .045), 2, (.2, .45), .6, .12, coat=.3); st = mat("steel", (.26, .26, .28), rough=(.3, .6), metal=.8, bump=.2); warm = glow("winw", (1, .66, .3), 6); soil = mat("soil", (.055, .05, .035), (.025, .028, .016), 1.5, (.7, 1), bump=1)
    ground(150, soil, .5, 200, (0, 20, -1.0), .12); T_ = link(D.objects.new("T", None)); G = link(D.objects.new("G", None)); P, Q = [], []
    for i in range(6):
        x = i*17.2; P.append(box((x, 0, 2.0), (16.6, 2.8, 2.5), bd, bevel=.22)); P.append(box((x, 0, 3.36), (16.2, 2.2, .3), bd, bevel=.12)); P.append(box((x, 0, .62), (15.6, 2.4, .35), st, bevel=.05)); P.append(box((x, -1.42, 1.42), (16.5, .02, .09), glow("stripe%d" % i, (1, .1, .06), 1.6)))
        for k in range(9): P.append(box((x-7+k*1.75, -1.41, 2.3), (1.2, .03, .78), warm)); P.append(box((x-7+k*1.75, -1.4, 2.3), (1.32, .03, .9), st))
        for k in (-6, -4.6, 4.6, 6): P.append(cyl((x+k, -1.0, .34), .42, .16, st, (math.pi/2, 0, 0), bevel=.03))
        P.append(lamp("AREA", (x, -1.7, 2.3), 260, (1, .62, .28), .7, (x, -8, -.6), size_y=.7)); P[-1].data.size = 14
    P.append(box((-8.7, 0, 1.9), (.7, 2.6, 2.3), bd, bevel=.3)); P.append(box((-9.02, 0, 2.45), (.1, 2.0, .72), GL(), bevel=.04)); P.append(box((-9.05, 0, 1.55), (.06, 2.2, .1), st, bevel=.02)); P.append(box((-9.0, 0, .62), (.3, 2.3, .4), st, bevel=.08)); [P.append(box((-9.1, sd*.8, 1.3), (.06, .32, .2), glow("hl%d" % sd, (.9, .95, 1), 60))) for sd in (-1, 1)]; P.append(lamp("SPOT", (-9.3, 0, 1.4), 26000, (.85, .93, 1), .1, (-40, 0, .3), angle=36, blend=.5))
    for p in P: p.parent = T_
    for sd in (-.75, .75): box((0, sd, -.02), (400, .08, .12), st)
    for i in range(130): Q.append(box((-150+i*1.7, 0, -.12), (.26, 2.6, .12), soil))
    bark = mat("bark", (.05, .04, .032), scale=7, rough=(.7, .95), bump=.8); seeds = [tree((0, 0, -60-i*20), 9+i, 50+i, bark, None, 6) for i in range(5)]
    for i in range(70):
        near = i < 16; o = link(D.objects.new("t", r.choice(seeds).data)); o.location = (-150+i*13.5 if near else r.uniform(-140, 130), -4.9-r.random()*1.2 if near else r.uniform(5, 45), -1.0); k = r.uniform(.7, 1.25); o.scale = (k,)*3; o.rotation_euler = (0, 0, r.uniform(0, 6)); Q.append(o)
    for i in range(14): x = -150+i*21; Q.append(cyl((x, 2.6, 3), .08, 7, st, n=8)); Q.append(box((x, 1.2, 6), (.08, 3, .08), st))
    for p in Q: p.parent = G
    lamp("SUN", (0, 0, 9), 1.4, (.5, .68, 1), .01, (5, -7, 0)); lamp("AREA", (-40, 50, 22), 26000, (.5, .7, 1), 10, (0, 0, 2)); fog((0, 14, 4), (150, 34, 10), .007, .6)
    return s, T_, G
def train():
    """The night train at full speed, tracked through moonlit fractal trees."""
    s, T_, G = trainyard()
    move(G, (0, 0, 0), (118, 0, 0)); T_.location = (4, 0, 0); T_.keyframe_insert("location", frame=1); T_.location = (-5, 0, 0); T_.keyframe_insert("location", frame=97)
    setup(s, 1024, 436, 10); s.cycles.max_bounces = 3; s.render.use_persistent_data = True; blur(s); c = cam((-13, -8.5, .5), (-2, 0, 2.2), 26, 11, 5.6); c.keyframe_insert("location", frame=1); c.keyframe_insert("rotation_euler", frame=1); c.location = (-15, -7.2, 1.7); c.rotation_euler = (Vector((-4, 0, 1.9))-Vector((-15, -7.2, 1.7))).to_track_quat("-Z", "Y").to_euler(); c.keyframe_insert("location", frame=97); c.keyframe_insert("rotation_euler", frame=97)
    frames("train", (10, 50, 88) if test else range(1, 97), s)
if __name__ == "__main__":
    ALL = dict(relic=relic, seal=seal, chase=chase, chase2=chase2, train=train); [f() for n, f in ALL.items() if n in sys.argv or not set(ALL) & set(sys.argv)]
