"""The Titans in motion: every player has his own way through the night, and the 12th Man Army is on every corner.
-> build/seq/<shot>/####.jpg and build/seq/<shot>/track.json (where names, faces on screens and lights sit in each frame).
   --test renders a few small frames into <shot>_t"""
import sys, json, time; from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from kit import *; import sets; from render_sets import setup; import physics; from physics import cam, blur, move, expressway, ROOT, test, hotmat; from journeys import path, aim
from actor import Actor, gait, _memo; from bpy_extras.object_utils import world_to_camera_view as w2c
RED, GOLD, STONE = (.50, .042, .02), (1, .55, .12), (1, .42, .1)
sm_ = lambda a, b, x: (lambda k: k*k*(3-2*k))(max(0, min(1, (x-a)/(b-a))))
lerp = lambda a, b, k: a+(b-a)*k
V3 = lambda *a: Vector(a)

ALT = {   # frames, camera from, camera to, look at, lens, which way is forward
    "p01": (24, 74, (-2.3, 1.0, -1.12), (-1.5, 1.25, -1.0), (.9, 0, -.75), 24, (1, 0)), "p02": (20, 66, (2.6, -.9, -.3), (2.0, .8, .1), (0, 0, -.35), 30, (13, 21)),
    "p03": (4, 50, (4.6, 1.5, -.95), (4.0, -1.4, -.75), (0, 0, -.7), 26, (1, 0)),
    "p07": (30, 78, (3.6, 1.5, .2), (3.0, -1.0, .5), (0, 0, -.2), 30, (0, -1)), "p09": (16, 64, (1.7, .5, -1.25), (2.0, .3, -1.15), (0, 0, -.6), 24, (0, -1)),
    "a_cup": (20, 80, (1.6, -4.6, 1.1), (2.2, -2.4, 1.7), (9, 1.4, 1.5), 27, (0, 1)), "a_roar": (40, 100, (3.4, -1.6, 2.5), (3.9, 1.0, 2.9), (6.6, .1, 3.0), 34, (0, 1)), "a_lights": (6, 66, (3.3, 1.0, 1.55), (3.7, .35, 1.75), (5, .1, 1.72), 38, (0, 1)), "a_block": (36, 86, (-4.2, 12.6, 2.5), (1.6, 13.8, 3.1), (.4, 21, 2.0), 32, (0, 1)),
    "p12": (14, 60, (-.6, 1.3, .9), (-.5, 1.1, 1.3), (.1, 0, -.2), 26, (0, 1)),}
def run(name, s, N, tick, shots=(.1, .5, .9), screens=(), who=None, step=1, res=(1024, 436), smp=10, bounces=3):
    """Pose, render, and write down where things are on screen. tick(f) poses everything for frame f."""
    alt = ALT.get(name) if "--alt" in sys.argv else None; screens = () if alt else screens; name += "b" if alt else ""
    setup(s, *((640, 272, 8) if test else (*res, smp))); s.cycles.max_bounces = bounces; s.render.use_persistent_data = True; s.render.image_settings.media_type = "IMAGE"; s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 94; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - High Contrast"
    [setattr(o, "hide_viewport", True) for o in s.objects if "fog" in o.keys() or o.name.startswith(("smoke", "fl", "mist", "spray"))]
    d = ROOT/"build/seq"/(name+("_t" if test else "")); d.mkdir(parents=True, exist_ok=True); T = dict(n=N, who=[], screens=[[] for _ in screens])
    def spot(p): q = w2c(s, s.camera, p); return [round(q.x, 4), round(1-q.y, 4), round(q.z, 2)]
    for f in range(1, N+1):
        s.frame_set(f); tick(f); bpy.context.view_layer.update()
        if who: T["who"].append(spot(who()))
        dg = bpy.context.evaluated_depsgraph_get() if screens and not test else None
        for k, o in enumerate(screens): M = o.matrix_world; vs = [M @ v.co for v in o.data.vertices[:4]]; nr = (vs[1]-vs[0]).cross(vs[3]-vs[0]); T["screens"][k].append([spot(v) for v in vs]+[1 if nr.dot(s.camera.matrix_world.translation-vs[0]) > 0 else 0]); q = T["screens"][k][-1]; dg and q[4] and all(p[2] > .1 for p in q[:4]) and hide(s, dg, o, d/f"m{k}_{f:04d}.png")
    (d/"track.json").write_text(json.dumps(T, separators=(",", ":")))
    if alt:   # a second angle on the same action. offsets: ahead of him, to his right, up
        f0, f1, A, B_, ta, lens, fw = alt; ac = cam((0, 0, 0), (0, 1, 0), lens, 3, 2.8); fw = Vector((*fw, 0)).normalized(); rt = Vector((fw.y, -fw.x, 0)); W3 = lambda q: fw*q[0]+rt*q[1]+V3(0, 0, q[2])
        for f in ([f0+2, (f0+f1)//2, f1-2] if test else range(f0, f1+1)):
            p = d/f"{f-f0+1:04d}.jpg"
            if p.exists() and not test: continue
            s.frame_set(f); tick(f); bpy.context.view_layer.update(); k = (f-f0)/(f1-f0); h = who() if who else V3(0, 0, 0); q = h+W3([lerp(x, y, k) for x, y in zip(A, B_)]); s.camera = ac; look(ac, q, h+W3(ta)); key(ac, f, "location", "rotation_euler"); s.render.filepath = str(p); bpy.ops.render.render(write_still=True); print(name, f, flush=True)
        return
    for f in [max(1, round(N*k)) for k in shots] if test else range(1, N+1, step):
        p = d/f"{f:04d}.jpg"
        if p.exists() and not test: continue
        s.frame_set(f); tick(f); s.render.filepath = str(p); bpy.ops.render.render(write_still=True); print(name, f, flush=True)
def hide(s, dg, o, out, nx=96, ny=64):
    """What stands in front of a display: rays from the camera to every part of it."""
    from PIL import Image; M = o.matrix_world; a, b, _, e = [M @ v.co for v in o.data.vertices[:4]]; c = s.camera.matrix_world.translation; im = np.full((ny, nx), 255, "u1"); mine = {o.name}|{q.name for q in o.children}
    for j in range(ny):
        for i in range(nx):
            p = a+(e-a)*((i+.5)/nx)+(b-a)*((j+.5)/ny); d = p-c; L = d.length; d.normalize(); q = c.copy(); left = L-.04
            hit, loc, _, _, ob_, _ = s.ray_cast(dg, q, d, distance=left)
            if hit and ob_.name not in mine: im[j, i] = 0
    Image.fromarray(im).save(out)
def screen(at, w, h, rot=(math.pi/2, 0, 0), parent=None, frame=True):
    """A dark display. The film puts a face on it afterwards, so new photos never need a new render. Corners: TL, BL, BR, TR."""
    m = _memo("lcd", lambda: mat("lcd", (.006, .007, .009), rough=(.5, .65), bump=0, dirt=False)); o = mesh("screen", [(-w/2, h/2, 0), (-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0)], [(0, 1, 2, 3)], m); o.location = at; o.rotation_euler = rot
    if parent: o.parent = parent
    if frame: b = box((0, 0, -.06*max(1, w/4)), (w*1.05, h*1.03, .1*max(1, w/4)), _memo("bez", lambda: mat("bez", (.03, .03, .034), rough=(.3, .5), metal=.5, dirt=False)), bevel=.02); b.parent = o
    return o
def gem(k=1.):
    """The shard of the Seal: a burning stone small enough to carry, with its own light."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=.075*k); o = bpy.context.object; o.scale = (.8, .9, 1.35); o.data.materials.append(_memo("gemm", lambda: glow("gemm", (1, .27, .035), 4.6))); l = lamp("POINT", (0, 0, 0), 26*k*k, STONE, .08); l.parent = o; return o
def ob(sm, *loc): sm.location = loc; return sm

def bike(at=(0, 0, 0), paint=None):
    """Modular motorbike, nose down -Y. Returns (root, wheels, bars)."""
    root = link(D.objects.new("bike", None)); root.location = at; P = []; blk = _memo("trim", lambda: mat("trim", (.012, .012, .014), rough=(.35, .6), bump=.05, dirt=False)); ch = _memo("chrome", CH); pt = paint or mat("bpaint", RED, (.2, .008, .006), 1, (.1, .18), .4, 0, coat=1, dirt=False)
    def soft(o, lv=2): q = o.modifiers.new("s", "SUBSURF"); q.levels = q.render_levels = lv; [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o
    def loft(st, m, n=12):   # stations: y, z, half-width, half-height
        v = [(math.cos(a)*w, y, z+math.sin(a)*h) for y, z, w, h in st for a in np.linspace(0, math.tau, n+1)[:-1]]; f = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(st)-1) for j in range(n)]+[tuple(range(n))[::-1], tuple(range((len(st)-1)*n, len(st)*n))]; return soft(mesh("loft", v, f, m, smooth=True), 1)
    def rod(a, b, r, m): a, b = Vector(a), Vector(b); o = cyl((a+b)/2, r, (b-a).length, m, n=16); o.rotation_euler = (b-a).to_track_quat("Z", "Y").to_euler(); return o
    W = []
    for y in (-.72, .72):
        w = link(D.objects.new("wheel", None)); w.location = (0, y, .32); w.parent = root; W.append(w)
        bpy.ops.mesh.primitive_torus_add(major_radius=.255, minor_radius=.068, major_segments=56, minor_segments=14, rotation=(0, math.pi/2, 0)); t = bpy.context.object; t.scale = (1.15 if y > 0 else .95, 1, 1); t.data.materials.append(_memo("tyre", TY)); [setattr(p, "use_smooth", True) for p in t.data.polygons]; Q = [t, cyl((0, 0, 0), .045, .13, ch, (0, math.pi/2, 0), n=20)]
        bpy.ops.mesh.primitive_torus_add(major_radius=.2, minor_radius=.014, major_segments=48, rotation=(0, math.pi/2, 0)); t = bpy.context.object; t.data.materials.append(_memo("gold", lambda: mat("gold", (.8, .45, .1), rough=(.2, .35), metal=.7, bump=0, dirt=False))); Q.append(t)
        for k in range(5): a = k*math.tau/5; Q.append(box((0, math.cos(a)*.11, math.sin(a)*.11), (.03, .19, .035), blk, (a, 0, 0), bevel=.008))
        for sd in (-1, 1): Q.append(cyl((sd*.06, 0, 0), .13, .006, ch, (0, math.pi/2, 0), n=36))
        for q in Q: q.parent = w
    for sd in (-1, 1): P += [rod((sd*.09, -.72, .32), (sd*.1, -.42, .98), .026, ch), rod((sd*.1, .72, .32), (sd*.12, .12, .42), .028, blk), rod((sd*.12, -.34, .9), (sd*.13, .1, .5), .024, blk), rod((sd*.1, -.42, .97), (sd*.34, -.33, 1.0), .014, blk), cyl((sd*.33, -.325, 1.0), .021, .13, blk, (0, math.pi/2, .25), n=14), box((sd*.17, .22, .36), (.1, .05, .02), blk, bevel=.006), rod((sd*.2, -.42, 1.02), (sd*.33, -.46, 1.12), .008, blk), box((sd*.35, -.47, 1.14), (.12, .02, .06), blk, bevel=.015)]
    P += [loft([(-.36, .9, .06, .06), (-.3, .93, .14, .1), (-.1, .95, .165, .115), (.12, .88, .12, .08), (.22, .84, .07, .04)], pt), loft([(.1, .8, .07, .03), (.25, .82, .13, .045), (.5, .86, .13, .045), (.62, .92, .09, .04)], blk), loft([(.5, .84, .1, .07), (.75, .95, .08, .06), (.95, 1.03, .03, .03)], pt)]
    P += [loft([(-.86, .82, .03, .04), (-.8, .86, .13, .12), (-.62, .93, .18, .16), (-.42, .95, .17, .1)], pt), loft([(-.3, .52, .1, .12), (-.12, .5, .16, .2), (.14, .48, .16, .18), (.28, .5, .08, .1)], blk), loft([(-.45, .42, .05, .08), (-.25, .36, .17, .12), (.1, .33, .16, .1), (.32, .38, .08, .06)], pt), rod((.17, .1, .33), (.2, .74, .56), .05, ch)]
    ws = loft([(-.74, 1.0, .06, .02), (-.62, 1.1, .11, .05), (-.45, 1.17, .12, .02)], _memo("carglass", GL)); P.append(ws); P.append(cyl((.215, .8, .58), .038, .03, _memo("trim2", lambda: glow("ex", (.3, .06, .02), .6)), (math.pi/2-.3, 0, 0)))
    for sd in (-1, 1): P.append(box((sd*.07, -.85, .87), (.09, .03, .035), glow("bh%d" % sd, (.85, .93, 1), 22), (0, sd*.25, sd*.25), bevel=.01))
    P.append(box((0, .97, 1.0), (.12, .02, .025), glow("bt", (1, .03, .015), 18)))
    for p in P: p.parent = root
    for sd, c_, e in ((1, (1, .55, .2), 230), (-1, (.4, .62, 1), 290)): l = lamp("AREA", (sd*2.6, .9, 3.0), e, c_, 1.2, (0, 0, .9)); l.parent = root      # travels with the bike like a camera-car light
    l = lamp("SPOT", (0, -.95, .88), 1500, (.85, .93, 1), .05, (0, -9, .1), angle=52, blend=.6); l.parent = root; l = lamp("POINT", (0, 1.1, 1.0), 9, (1, .05, .02), .06); l.parent = root; return root, W
RIDE = dict(hip=(0, .93, -.27), lean=.72, head=(0, -.42), L=(-.32, 1.03, .3), R=(.32, 1.03, .3), lf=(-.17, .4, -.22), rf=(.17, .4, -.22), ep=(0, -.3, -.5), kp=(0, .4, 1))

def p01_bike():
    """Player one: a motorbike at full lean. He never stops; the faces are on the gantry screens he passes under."""
    s, W = expressway(speed=170); N = 96; root, wh = bike(); a = Actor(head="helmet", number=1); a.o.parent = root; a.pose(**RIDE); g = gem(.62); g.parent = root; g.location = (.17, .52, .72)
    root.rotation_euler = (0, 0, math.pi/2); sc = [screen((78, 0, 9.0), 9, 5.2, (math.pi/2, 0, -math.pi/2), W)]; box((78.4, 0, 9), (.5, 12, .5)).parent = W
    c = cam((0, 0, 1), (5, 0, 1), 32, 4, 4)
    def pos(f): k = f/N; return V3(1+9*k, 1.6*math.cos(k*5.2)-.3, 0), -.5*math.sin(k*5.2)
    def tick(f):
        p, ln = pos(f); root.location = p; root.rotation_euler = (0, 0, 0); root.rotation_mode = "QUATERNION"; root.rotation_quaternion = (Matrix.Rotation(ln*.35, 3, "X") @ Matrix.Rotation(math.pi/2+ln*.12, 3, "Z")).to_quaternion()
        root.rotation_quaternion = (Matrix.Rotation(-ln, 3, "X") @ Matrix.Rotation(math.pi/2+ln*.12, 3, "Z")).to_quaternion()
        for w in wh: w.rotation_euler = (f*2.2, 0, 0)
        a.pose(**{**RIDE, "side": -ln*.25, "head": (0, -.42)}); k = sm_(1, N, f); l = V3(lerp(4.6, 3.4, k)+p.x-1, lerp(-2.6, 2.4, k), lerp(.42, 1.0, k)); at = p+V3(lerp(0, 3, k*k), 0, .85)
        l = p+V3(math.cos(lerp(-.55, -2.75, k))*4.6, math.sin(lerp(-.55, -2.75, k))*3.5, lerp(.45, 1.5, k)); c.location = l; aim(c, p+V3(.3, 0, lerp(.75, 1.15, k))); c.data.dof.focus_distance = (p+V3(0, 0, .9)-l).length
        for o in (c, root): o.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_quaternion", frame=f); c.keyframe_insert("rotation_euler", frame=f); [w.keyframe_insert("rotation_euler", frame=f) for w in wh]
    blur(s, .4); run("p01", s, N, tick, screens=sc, who=lambda: root.matrix_world @ V3(0, .1, 1.5))

# ---- helpers for the crowd scenes
from dust import cloud
def key(o, f, *w): [o.keyframe_insert(x, frame=f) for x in w or ("location",)]
def mesh_live(name, m): o = link(D.objects.new(name, D.meshes.new(name))); o.data.materials.append(m); return o
def fill(o, v, f):
    m = D.meshes.new("live"); m.from_pydata(v, [], f); [m.materials.append(q) for q in o.data.materials]; old = o.data; o.data = m; D.meshes.remove(old)
class Spray:
    """Ballistic particles: water, sparks, dust and leaves. born: (frame, position, velocity m/s, size)."""
    def __init__(s, m, born, g=9.8, life=40, drag=0.): s.o = mesh_live("spray", m); s.b = born; s.g = g; s.l = life; s.d = drag
    def tick(s, f):
        v, q = [], []
        for t0, p, u, z in s.b:
            t = (f-t0)/24
            if 0 <= t < s.l/24: k = (1-math.exp(-s.d*t))/s.d if s.d else t; c = Vector(p)+Vector(u)*k+V3(0, 0, -.5*s.g*t*t); r = z*.55*(1-.5*t*24/s.l); i = len(v); st = (Vector(u)+V3(0, 0, -s.g*t))*.02; v += [c+V3(r, 0, -r*.6), c+V3(-r, r*.6, -r*.6), c+V3(-r, -r*.6, -r*.6), c+st+V3(0, 0, r)]; q += [(i, i+1, i+2), (i, i+1, i+3), (i+1, i+2, i+3), (i+2, i, i+3)]
        fill(s.o, v or [V3(0, 0, -99)]*3, q or [(0, 1, 2)])
def flagmat():
    """the team's own flag: the band and stripes of the jersey"""
    p = ROOT/"build/people/flag.jpg"
    if not p.exists(): from PIL import Image; Image.open(ROOT/"cast/brand/jersey_front.png").convert("RGB").crop((474, 322, 866, 580)).resize((1176, 774), Image.LANCZOS).save(p, quality=94)
    m = D.materials.new("cloth"); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); i = t.nodes.new("ShaderNodeTexImage"); i.image = D.images.load(str(p), check_existing=True); i.extension = "EXTEND"; t.links.new(i.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .75; b.inputs["Sheen Weight"].default_value = .2; return m
class Flag:
    """A cloth flag on a pole, rippled by a travelling wave (a small flow map: the wind grows towards the free edge)."""
    def __init__(s, w=1.6, h=1.05, pole=2.6, col=RED, parent=None, seed=0):
        s.w, s.h, s.k = w, h, seed; s.root = link(D.objects.new("flag", None)); s.root.parent = parent; c = cyl((0, 0, pole/2), .018, pole, _memo("polem", lambda: mat("polem", (.3, .25, .18), dirt=False)), n=10); c.parent = s.root; s.z = pole-h; s.n, s.m = 22, 10
        f = [(j*(s.n+1)+i, j*(s.n+1)+i+1, (j+1)*(s.n+1)+i+1, (j+1)*(s.n+1)+i) for j in range(s.m) for i in range(s.n)]; s.o = mesh("cloth", [(i/s.n, 0, j/s.m) for j in range(s.m+1) for i in range(s.n+1)], f, _memo("cloth", flagmat), smooth=True); s.o.parent = s.root
        l = s.o.data.uv_layers.new(name="UV"); [setattr(l.data[i], "uv", s.o.data.vertices[q.vertex_index].co.xz) for i, q in enumerate(s.o.data.loops)]
        s.tick(1)
    def tick(s, f):
        t = f/24*7+s.k; X = np.array([(i/s.n, j/s.m) for j in range(s.m+1) for i in range(s.n+1)]); x, z = X[:, 0], X[:, 1]; a = .2*x**.8*s.h; y = a*np.sin(x*7-t+z*1.2)+.35*a*np.sin(x*15-t*1.9+z*3); s.o.data.vertices.foreach_set("co", np.stack([x*s.w*.95, y, s.z+z*s.h-.12*x*x*s.h+.05*np.sin(x*6-t)], -1).ravel().astype("f4")); s.o.data.update()
KIT = ["tee", "f1", "m11", "tee", "m1", "f5", "m9", "tee", "f8", "m2", "m6", "tee", "f13", "m3", "m14", "m1"]   # supporters: ordinary clothes and team shirts
def blackout(k=.06):
    """Vesper has switched the city off: only a few windows still burn."""
    for m in D.materials:
        if m.name.startswith("w0.") or m.name.startswith("w0"): next(n for n in m.node_tree.nodes if n.type == "EMISSION").inputs[1].default_value *= k
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT" and o.data.energy == 5200 and o.location.y > 60: o.data.energy *= .25
    lamp("AREA", (40, -30, 60), 60000, (.45, .62, 1), 20, (0, 40, 5))
class Army:
    """The 12th Man Army: a few posed supporters, copied hundreds of times, each copy moving on its own beat."""
    def __init__(s, spots, kinds=("phone", "cheer", "phone", "clap"), seed=3, light=2.2, face=None):
        r = random.Random(seed); s.T = [Actor(colors=KIT[(i+seed) % len(KIT)], seed=i) for i in range(max(8, len(kinds)*2))]; s.kinds = [kinds[i % len(kinds)] for i in range(len(s.T))]; s.I = []
        ph = _memo("phone", lambda: glow("phone", (.85, .93, 1), light))
        for t in s.T: t.o.location = (0, 0, -60)
        for x, y, z, a in spots:
            i = r.randrange(len(s.T)); o = link(D.objects.new("fan", s.T[i].me)); k = r.uniform(.92, 1.05); o.scale = (k,)*3; o.rotation_euler = (0, 0, a+r.uniform(-.25, .25)); o.location = (x, y, z); q = None
            if s.kinds[i] == "phone": q = box((0, 0, 0), (.068, .012, .135), ph); q.parent = o
            s.I.append((o, i, q, r.uniform(0, 1), r.uniform(0, 6)))
    def tick(s, f, hype=1., on=None):
        for i, (t, k) in enumerate(zip(s.T, s.kinds)):
            q = f/24*math.tau*.95+i*1.7; b = abs(math.sin(q))*hype; h = (0, .93+.03*b, 0)
            if k == "phone": t.pose(hip=h, L=(-.3, 1.05, .16), R=(.26+.12*math.sin(q*.5), 1.95+.05*b, .26), side=.05*math.sin(q*.5), lean=.02, head=(.1*math.sin(q*.4), -.12))
            elif k == "cheer": t.pose(hip=h, L=(-.42-.06*b, 1.72+.36*b, .12), R=(.42+.06*b, 1.75+.36*b, .10), lean=-.05, head=(0, -.2), lf=(-.13, .06+.1*b*hype, 0), rf=(.13, .06, .05))
            elif k == "clap": g = .05+.13*abs(math.sin(q*2)); t.pose(hip=h, L=(-g, 1.42, .38), R=(g, 1.42, .38), lean=.05, head=(0, -.1))
            elif k == "pull": g = .12*math.sin(q); t.pose(hip=(0, .78, -.12), L=(-.06, 1.12, .52+g), R=(.06, 1.1, .3+g), lean=-.42+g*.5, lf=(-.14, .06, .28), rf=(.14, .06, -.12))
            elif k == "push": g = .05*math.sin(q); t.pose(hip=(0, .84+g*.4, -.3), L=(-.2, 1.34, .52), R=(.2, 1.34, .52), lean=.62, lf=(-.13, .06+max(0, g), -.25), rf=(.13, .06+max(0, -g), -.75), head=(0, .2))
        for o, i, q, ph, b0 in s.I:
            if "z0" not in o: o["z0"] = o.location.z
            o.location.z = o["z0"]+max(0, math.sin(f/24*math.tau*1.05+b0))*.09*hype
            if q: q.location = Actor.B(np.array(s.T[i].sock[1])+[0, .09, .0]).tolist(); q.hide_render = on is not None and not on(o, ph)
def stick(o, f, *a): key(o, f, *a)
def rim(root, at=(0, 0, 1), k=1.): return [setattr(lamp("AREA", (sd*2.8, 1.4, 3.2), e*k, c, 1.3, at), "parent", root) for sd, c, e in ((1, (1, .55, .2), 110), (-1, (.4, .62, 1), 140))]
def look(c, p, at, fst=None): c.location = p; aim(c, Vector(at)); c.data.dof.focus_distance = (Vector(at)-Vector(p)).length
def fires(name="fl"):
    show, m = cloud(name, .9, (.12, .1, .09), 2.0, .07, 3.2); r = np.random.default_rng(5); P = r.random((70, 5))
    def tick(f, src):   # src: (x, y, z, size)
        out, rad = [], []
        for n, (x, y, z, k) in enumerate(src):
            if k <= 0: continue
            a = (P[:, 0]+f/24*(1.1+.5*P[:, 1])+n*.37) % 1; w = (1-a)**.8*.34*k; th = P[:, 2]*6.28+a*3; out.append(np.stack([x+np.cos(th)*w*P[:, 3], y+np.sin(th)*w*P[:, 3], z+a*1.35*k], -1)); rad.append((.05+.19*(1-a)**1.2)*k)
        show(np.concatenate(out) if out else np.zeros((0, 3)), np.concatenate(rad) if rad else np.zeros(0), f*.09)
    return tick

def p02_zip():
    """Player two: down a cable, over the river, straight at the city."""
    s = reset(); sets.city(); blackout(); N = 90; A, B = V3(-9, 4, 17), V3(17, 46, 6); d = (B-A).normalized(); st = _memo("chrome", CH); cb = cyl((A+B)/2+d*8, .025, (B-A).length+40, st, n=8); cb.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    root = link(D.objects.new("r", None)); root.rotation_euler = (0, 0, math.atan2(d.x, -d.y)); a = Actor(number=2); a.o.parent = root; a.o.location = (0, 0, -2.32); t = box((0, 0, .02), (.09, .34, .12), st, bevel=.02); t.parent = root; b = cyl((0, 0, -.25), .018, .62, st, (0, math.pi/2, 0), n=10); b.parent = root; q = cyl((0, 0, -.12), .012, .26, st, n=8); q.parent = root; g = gem(.8); g.parent = a.o; rim(root, (0, 0, -1), 1.2); sc = [screen((9, 63, 17), 13, 17)]
    sp = Spray(glow("spk", (1, .5, .12), 40), [(f0, A+d*(3+f0*.27)+V3(0, 0, .04), (random.Random(f0*9+i).uniform(-1.4, 1.4)-d.x*2, random.Random(f0*7+i).uniform(-1, 1)-d.y*2, random.Random(f0+i).uniform(0, 1.6)), .014) for f0 in range(1, N) for i in range(5)], life=16); c = cam((0, 0, 1), (5, 0, 1), 30, 4, 4)
    def tick(f):
        k = f/N; p = A+d*(3+k*24); root.location = p; w = math.sin(f*.17)*.16; a.pose(hip=(0, .93, .14*w), L=(-.24, 2.07, 0), R=(.24, 2.07, 0), lean=.06, lf=(-.1, .2+.1*k, -.42-w), rf=(.12, .42, .12-w), head=(.2, -.25), ep=(0, -.4, -.5)); a.o.rotation_euler = (-.24+w*.4, 0, 0); g.location = (.23, .2, 1.0); sp.tick(f)
        l = p+V3(lerp(2.4, -1.6, k), lerp(5.2, -4.6, sm_(.12, .8, k)), lerp(-2.6, .9, k)) if False else p+V3(lerp(-3.4, -1.0, k), lerp(-1.6, -4.4, k), lerp(-2.6, .3, k)); look(c, l, p+V3(.4, 1.2, lerp(-.8, -1.2, k))); key(root, f); key(c, f, "location", "rotation_euler")
    blur(s, .4); run("p02", s, N, tick, screens=sc, who=lambda: root.matrix_world @ V3(0, 0, -.6))

def footbridge(x, W, st, con):
    P = [box((x, 0, 6.2), (3, 17, .35), con, bevel=.03)]+[box((x-1.45, y*1.0, 6.95), (.05, .05, 1.1), st) for y in range(-8, 9)]+[box((x-1.45, 0, 7.5), (.07, 17, .07), st)]+[box((x, sd*7.6, 3), (1.6, .8, 6), con, bevel=.05) for sd in (-1, 1)]
    for p in P: p.parent = W
def p03_drift():
    """Player three: sideways under the supporters' bridge, at full speed."""
    s, W = expressway(speed=120); N = 92; con = D.materials["conc"]; st = D.materials["steel"]; X = 84; footbridge(X, W, st, con); ar = Army([(X-1.0+.7*(i % 2), -6.6+i*.42, 6.38, -math.pi/2) for i in range(32)], ("cheer", "phone", "phone", "cheer")); [setattr(o, "parent", W) for o, *_ in ar.I]; L = lamp("AREA", (X-5, 0, 8.4), 900, (1, .75, .5), 6, (X, 0, 7)); L.parent = W; fl = [Flag(1.5, 1, 2.5, parent=W, seed=i) for i in range(4)]
    for i, q in enumerate(fl): q.root.location = (X-1.5, -5.6+i*3.4, 6.7); q.root.rotation_euler = (0, .2, -math.pi/2)
    sc = [screen((X-1.62, 0, 5.2), 6.4, 1.9, (math.pi/2, 0, -math.pi/2), W, False), screen((X-1.2, 0, 11.4), 9, 6.4, (math.pi/2, 0, -math.pi/2), W)]
    a = car((0, 0, 0), mat("red", RED, (.2, .008, .006), 1, (.12, .2), .5, 0, coat=1, dirt=False), math.pi); rim(a, (0, 0, .6), 3); num = D.curves.new("n", "FONT"); num.body = "3"; num.size = 1.1; num.align_x = "CENTER"; num.align_y = "CENTER"; num.materials.append(mat("gold", (.8, .45, .1), rough=(.2, .35), metal=.7, bump=0, dirt=False)); no = link(D.objects.new("n", num)); no.parent = a; no.location = (-1.3, 0, 1.0); no.rotation_euler = (0, -.07, -math.pi/2)
    for sd in (-1, 1): l = lamp("SPOT", (0, 0, 0), 1500, (.85, .93, 1), .08, None, angle=48, blend=.5); l.parent = a; l.location = (-2.35, sd*.6, .74); l.rotation_euler = (math.pi/2-.08, 0, math.pi/2)
    show, _ = cloud("smoke", .5, (.75, .72, .7)); r = np.random.default_rng(2); Q = r.random((700, 5)); c = cam((0, 0, 1), (5, 0, 1), 30, 6, 5)
    def st_(f): k = f/N; return V3(6+2*k, -1.6*math.sin(k*3.4+.2), 0), math.pi+1.15*sm_(.16, .42, k)*(1-sm_(.68, .95, k))
    def tick(f):
        p, y = st_(f); a.location = p; a.rotation_euler = (.02*math.sin(f*.9), 0, y); ar.tick(f, 1.2); [q.tick(f) for q in fl]; k = f/N; look(c, V3(lerp(-1.2, 0, k), lerp(1.8, -2.6, k), lerp(.55, .85, k)), p+V3(0, 0, lerp(.9, 1.5, k)))
        born = 12+Q[:, 0]*66; t = (f-born)/24; ok = (t > 0) & (t < 1.3); P = []
        for q, tt, b in zip(Q[ok], t[ok], born[ok]): pp, yy = st_(b); rr = Matrix.Rotation(yy, 3, "Z") @ V3(1.36, .8 if q[1] > .5 else -.8, .15); P.append([pp.x+rr.x-tt*30/2.6, pp.y+rr.y+(q[2]-.5)*tt*2.4, .2+q[3]*tt*1.5])
        show(np.array(P).reshape(-1, 3), .16+t[ok]*.62, f*.03); key(a, f, "location", "rotation_euler"); key(c, f, "location", "rotation_euler")
    blur(s, .4); run("p03", s, N, tick, screens=sc, who=lambda: a.matrix_world @ V3(0, 0, 1.5))

def rickshaw(at, rot=0, body=(.62, .33, .015)):
    """A yellow auto-rickshaw, nose down -Y, with a poster panel on its back, as on every auto in Karnataka."""
    root = link(D.objects.new("auto", None)); root.location = at; root.rotation_euler = (0, 0, rot); P = []; y_ = _memo("ay%.2f" % body[0], lambda: mat("ay", body, tuple(q*.75 for q in body), 2, (.2, .35), .1, .05, coat=.7)); bk = _memo("abk", lambda: mat("abk", (.012, .013, .014), rough=(.5, .8), bump=.35)); gr = _memo("agr", lambda: mat("agr", (.02, .12, .04), rough=(.3, .5), coat=.4)); ch = _memo("chrome", CH); ty = _memo("tyre", TY)
    def shell(st, m, lv=2):
        n = 14; v = [(x, y, z) for y, w, z0, z1 in st for x, z in [(math.copysign(abs(math.cos(a))**.45, math.cos(a))*w, (z0+z1)/2+math.copysign(abs(math.sin(a))**.45, math.sin(a))*(z1-z0)/2) for a in np.linspace(0, math.tau, n+1)[:-1]]]; f = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(st)-1) for j in range(n)]+[tuple(range(n))[::-1], tuple(range((len(st)-1)*n, len(st)*n))]; o = mesh("sh", v, f, m, smooth=True); q = o.modifiers.new("s", "SUBSURF"); q.levels = q.render_levels = lv; return o
    P += [shell([(.2, .64, .3, .78), (.6, .68, .28, .82), (1.15, .66, .3, .86), (1.25, .6, .36, .8)], y_), shell([(-1.42, .2, .42, .8), (-1.36, .34, .34, 1.0), (-1.12, .5, .3, 1.02), (-1.02, .52, .3, .98)], y_), box((0, -.35, .33), (1.16, 1.6, .08), bk, bevel=.02)]
    P += [shell([(-1.02, .5, 1.62, 1.72), (-.6, .62, 1.62, 1.84), (.3, .66, 1.62, 1.88), (1.0, .64, 1.6, 1.84), (1.2, .58, 1.5, 1.74)], bk), box((0, 1.17, 1.22), (1.2, .06, .86), bk, bevel=.03), box((0, .62, .92), (1.1, .5, .12), bk, bevel=.05), box((0, .92, 1.2), (1.1, .1, .5), bk, bevel=.04), box((0, -.12, .8), (.5, .36, .1), bk, bevel=.04)]
    for sd in (-1, 1): P += [cyl((sd*.55, -.98, 1.3), .022, .76, bk, (-.18, 0, 0), n=10), cyl((sd*.63, .16, 1.24), .022, .9, bk, n=10), box((sd*.655, .16, .62), (.02, .1, .4), gr), box((sd*.4, -1.31, .82), (.1, .05, .07), glow("ah%d" % sd, (1, .85, .6), 18), bevel=.015), box((sd*.52, 1.27, .62), (.12, .03, .07), glow("at%d" % sd, (1, .03, .015), 14), bevel=.01), cyl((sd*.56, .78, .23), .23, .13, ty, (0, math.pi/2, 0), bevel=.03), cyl((sd*.63, .78, .23), .12, .02, ch, (0, math.pi/2, 0)), box((sd*.64, .7, 1.36), (.02, .85, .05), gr)]
    P += [cyl((0, -1.2, .23), .23, .12, ty, (0, math.pi/2, 0), bevel=.03), box((0, -1.02, 1.32), (1.0, .02, .56), GL(), (-.18, 0, 0)), cyl((0, -.75, .98), .016, .62, bk, (0, math.pi/2, 0), n=10), box((0, -.92, 1.02), (1.04, .05, .06), gr)]
    for p in P: p.parent = root
    l = lamp("SPOT", (0, -1.36, .84), 700, (1, .85, .6), .06, (0, -9, .2), angle=55, blend=.6); l.parent = root; l = lamp("POINT", (0, 0, 1.55), 9, (1, .6, .3), .1); l.parent = root; pan = screen((0, 1.235, 1.22), 1.02, .74, (math.pi/2, 0, math.pi), root, False); return root, pan
DRIVE = dict(hip=(0, .93, .02), lean=.12, L=(-.24, 1.02, .52), R=(.24, 1.02, .52), lf=(-.14, .4, .55), rf=(.14, .4, .55), ep=(0, -.7, -.2), kp=(0, 1, .3))

def p04_auto():
    """Player four: an auto-rickshaw on two wheels through the neon alley, supporters hanging off the back."""
    s = reset(); sets.alley(); N = 92; R_, pan = rickshaw((0, 0, 0)); a = Actor(number=4); a.o.parent = R_; a.o.location = (0, -.12, -.02); g = gem(.7); g.parent = R_; g.location = (0, -.98, 1.1); fan = [Actor(colors=KIT[i]) for i in (1, 0)]; [setattr(q.o, "parent", R_) for q in fan]; fan[0].o.location = (.5, .55, .05); fan[1].o.location = (-.42, .62, .0); fl = Flag(1.3, .85, 1.9, parent=R_); rim(R_, (0, 0, 1), 1.0)
    wat = mat("drop", (.7, .8, .9), rough=(.02, .06), bump=0, dirt=False); r = random.Random(5); born = []; ystart, yend = -.6, 13
    pos = lambda f: V3(.75*math.sin(f/N*5.2), lerp(ystart, yend, (f/N)**1.3), 0)
    for f in range(4, N): born += [(f, pos(f)+V3(sd*.6, -.8, .06), (sd*r.uniform(.5, 3.4), r.uniform(-1.6, 1), r.uniform(.8, 3)), r.uniform(.006, .017)) for sd in (-1, 1) for _ in range(7)]
    sp = Spray(wat, born, life=20); c = cam((0, 0, 1), (0, 5, 1), 30, 6, 3.5)
    def tick(f):
        k = f/N; p = pos(f); h = .75*math.cos(k*5.2)*5.2/16; tl = .3*math.sin(sm_(.2, .75, k)*math.pi); R_.rotation_mode = "QUATERNION"; R_.location = p+V3(-.45*math.sin(tl)*0, 0, abs(math.sin(tl))*.5); R_.rotation_quaternion = (Matrix.Rotation(math.pi-h*1.2, 3, "Z") @ Matrix.Rotation(-tl, 3, "Y")).to_quaternion(); a.pose(**{**DRIVE, "side": tl*.5, "L": (-.24, 1.02+.1*h, .58), "R": (.24, 1.02-.1*h, .58)})
        w = math.sin(f*.5); fan[0].pose(hip=(.12, .95, 0), side=-.32-tl*.5, L=(-.2, 1.35, .1), R=(.62, 1.85+.1*w, .1), head=(.4, -.1), lf=(-.12, .34, .05), rf=(.16, .34, -.05)); fan[1].pose(hip=(-.05, .74, 0), side=.24, L=(-.6, 1.62+.12*w, .2), R=(.1, 1.2, .3), lf=(-.12, .32, .4), rf=(.1, .32, .4), kp=(0, 1, .3))
        fl.root.location = (.98, .5, .75+.06*w); fl.root.rotation_euler = (0, .5+.12*w, math.pi/2); fl.tick(f); sp.tick(f); look(c, V3(lerp(-.75, .5, k), lerp(-4.0, 6.6, sm_(.1, 1, k)), lerp(.7, 1.0, k)), p+V3(.1, -.6, lerp(1.1, 1.15, k))); key(R_, f, "location", "rotation_quaternion"); key(c, f, "location", "rotation_euler")
    blur(s, .4); run("p04", s, N, tick, screens=[pan], who=lambda: R_.matrix_world @ V3(0, 0, 1.5))

def p05_catch():
    """Player five, the wicketkeeper: the stone is falling between two roofs. Nobody else would have got a hand to it."""
    s = reset(); sets.roof(); N = 84; a = Actor(number=5); a.o.rotation_mode = "XYZ"; g = gem(1.25); rim(a.o, (0, 0, 1), 1.4); sc = [screen((-.2, 12.2, 4.4), 5.2, 3.4)]; [box((x, 12.35, 1.8), (.14, .14, 3.6), D.materials["steel"]) for x in (-2, 1.6)]; r = random.Random(4); drop = mat("drop", (.7, .8, .9), rough=(.02, .06), bump=0, dirt=False)
    rain = Spray(drop, [(f0, (r.uniform(-6, 6), r.uniform(1.5, 10), 7), (-.8, 0, -7), .006) for f0 in range(-20, N) for _ in range(26)], g=3, life=26); H = 46; hit = Spray(glow("spk", STONE, 30), [(H, (0.15, 5, 2.0), (r.gauss(0, 1.8), r.gauss(0, 1.8), r.gauss(.6, 1.8)), .012) for _ in range(150)], g=3, life=34); c = cam((0, 0, 1), (0, 5, 1), 32, 5, 3)
    def tick(f):
        k = (f-H)/24*.55; x = 1.55-(-k)*0+lerp(0, -4.6, (f-8)/70); x = 3.1-(f-6)/40*2.6; z = 1.0+1.15*(1-((f-H-4)/44)**2); roll = -1.15*sm_(8, 40, f)+.25*sm_(54, 84, f); a.o.location = (x+.95*math.cos(roll)*0, 5, z-.95); a.o.rotation_euler = (0, 0, -math.pi/2+.5); reach = sm_(12, H-2, f)
        a.pose(hip=(0, .95, 0), pitch=1.25*sm_(4, 36, f), lean=-.1, head=(.15, -.75*reach), L=None if reach < .02 else tuple(np.array([-.18, .95+.9*reach, .5]) if f < 0 else np.array([-.2, 1.0+.12*reach, .35+.62*reach])), R=(.12, 1.0+.2*reach, .35+.68*reach), lf=(-.12, .95-.5, -.75*sm_(4, 30, f)-.1), rf=(.14, .95-.3, -.6*sm_(4, 30, f)), ep=(0, -.6, 0), kp=(0, -.2, 1))
        hp = (a.hand(1)+a.hand(-1))/2; g.location = hp+V3(0, 0, .04) if f >= H else V3(hp.x-.0, hp.y, hp.z)+V3(-.55*(H-f)/24, 0, 5.2*((H-f)/24)**2*.8+1.5*(H-f)/24); g.rotation_euler = (f*.13, f*.09, 0); rain.tick(f); hit.tick(f); q = f/N; look(c, V3(lerp(-1.5, -.2, q), lerp(-.2, .9, q), lerp(.7, 1.0, q)), a.o.matrix_world.translation*0+V3(lerp(.9, -.5, q), 5, lerp(1.8, 2.0, q))); key(a.o, f); key(g, f); key(c, f, "location", "rotation_euler")
    blur(s, .25); run("p05", s, N, tick, screens=sc, who=lambda: a.o.matrix_world @ V3(0, 0, 1.6))

def p06_crane():
    """Player six: riding a swinging container across the docks."""
    s = reset(); scans("Object", cont=("corrugated_iron_02", 2.6, .35), contb=("corrugated_iron_02", 2.6, .35), contr=("corrugated_iron_02", 2.6, .35), deck=("concrete_floor_worn_001", 4), steel=("green_metal_rust", 1.5, .7)); hdri("qwantani_night_puresky", 40, .22); N = 90; r = random.Random(3); st = mat("steel", (.5, .32, .05), (.3, .18, .03), 3, (.35, .6), .5, .2); M = [mat("cont", (.3, .02, .015), (.2, .015, .01), 2, (.4, .7), .3, .5), mat("contb", (.03, .1, .16), (.02, .06, .1), 2, (.4, .7), .3, .5), mat("contr", (.4, .24, .05), (.3, .17, .04), 2, (.4, .7), .3, .5)]; ground(140, mat("deck", (.1, .1, .1), (.05, .05, .05), 3, (.08, .5), bump=.3, puddles=True), .02)
    def cont(p, m, ry=0, live=False):
        P = [box((0, 0, 1.3), (6.1, 2.44, 2.6), m)]+[box((sx*3.03, sy*1.2, 1.3), (.14, .14, 2.66), m) for sx in (-1, 1) for sy in (-1, 1)]+[box((0, sy*1.2, z), (6.1, .12, .14), m) for sy in (-1, 1) for z in (.05, 2.55)]+[box((-2.7+i*.27, sy*1.235, 1.3), (.12, .05, 2.35), m) for i in range(21) for sy in (-1, 1)]; o = link(D.objects.new("c", None)); o.location = p; o.rotation_euler = (0, 0, ry); [setattr(q, "parent", o) for q in P]; return o
    base = [cont((0, -500, 0), m) for m in M]
    def copy(p, k, ry=0): o = link(D.objects.new("c", None)); o.location = p; o.rotation_euler = (0, 0, ry); [setattr(q, "parent", o) or setattr(q, "location", b.location) for b in base[k].children for q in [link(b.copy())]]
    for i in range(-5, 6):
        for y in (17, 21, 30): [copy((i*6.6+r.uniform(-.1, .1), y, z*2.62), r.randrange(3)) for z in range(r.randint(1, 4))]
    for sd in (-1, 1): [copy((sd*(11+3*j), 3+i*6.4, z*2.62), r.randrange(3), math.pi/2) for j in range(2) for i in range(2) for z in range(r.randint(1, 3))]
    for x in (-22, 8, 30): [box((x+dx, 38, 11), (.6, .6, 22), st) for dx in (-3, 3)]; box((x, 30, 22), (1.2, 40, 1.4), st)
    C = cont((0, 0, 0), M[0]); P0 = V3(0, 9, 17); [box((-2.7+i*.27, -1.3, 1.3), (.12, .05, .01), M[0]) for i in range(1)]; sc = [screen((0, -1.29, 1.3), 4.6, 2.3, (math.pi/2, 0, 0), C, False)]; cb = []
    for sx in (-1, 1):
        for sy in (-1, 1): a_, b_ = V3(sx*2.9, sy*1.1, 2.6), V3(0, 0, 5.4); q = cyl((a_+b_)/2, .025, (b_-a_).length, st, n=8); q.rotation_euler = (b_-a_).to_track_quat("Z", "Y").to_euler(); q.parent = C
    q = cyl((0, 0, 15.4), .045, 20, st, n=10); q.parent = C; q = box((0, 0, 5.45), (.5, .4, .55), st, bevel=.08); q.parent = C; a = Actor(number=6); a.o.parent = C; a.o.location = (-.9, -.35, 2.6); g = gem(.9); g.parent = a.o; rim(a.o, (0, 0, 1), 1.6)
    for x, y, cl in ((-14, 26, (1, .62, .25)), (13, 25, (.55, .75, 1)), (0, 34, (1, .62, .25))): lamp("SPOT", (x, y, 15), 15000, cl, .5, (x*.2, 8, 1), angle=70, blend=.6); box((x, y+.3, 15.2), (1.6, .3, .8), glow("fl%d" % x, cl, 60)); cyl((x, y+.4, 7.5), .1, 15, st, n=8)
    lamp("SPOT", (-6, -4, 10), 5200, (.75, .85, 1), .6, (0, 9, 6), angle=60); fog((0, 14, 6), (90, 60, 14), .0026, .5); ar = Army([(r.uniform(-6, 6), 4.0+r.uniform(-1, 1.5), 0, math.pi) for _ in range(16)]); c = cam((0, 0, 1), (0, 5, 1), 27, 10, 5)
    def tick(f):
        k = f/N; w = .46*math.cos(k*3.3+.25); top = V3(lerp(-1.5, 1.5, k), 9, 29); C.rotation_euler = (0, w*.55, .5*math.sin(k*2.4)-.25); C.location = top+Matrix.Rotation(w*.55, 3, "Y") @ V3(0, 0, -25.2+1.6*math.sin(k*3)*-1); a.pose(hip=(0, .9, 0), side=w*.5, L=(-.3-.1*w, 1.2, .2), R=(.62, 1.75, .3), lf=(-.24, .06, .1), rf=(.24, .06, -.1), head=(.2, 0), lean=.08); g.location = a.B(np.array(a.sock[-1])+[0, -.06, .03]).tolist(); ar.tick(f); look(c, V3(lerp(-3.4, 2.6, k), .2, lerp(2.4, 6.4, k)), C.location+V3(0, 0, lerp(2.2, 3.2, k))); key(C, f, "location", "rotation_euler"); key(c, f, "location", "rotation_euler")
    a.o.rotation_euler = (0, 0, .3); blur(s, .35); run("p06", s, N, tick, screens=sc, who=lambda: a.o.matrix_world @ V3(0, 0, 1.4))

def p07_boat():
    """Player seven: a speedboat jumping its own wake, the whole dark city behind him."""
    s = reset(); sets.city(); blackout(); N = 88; r = random.Random(7); B_ = link(D.objects.new("boat", None)); hull = mat("hull", RED, (.2, .008, .006), 1, (.08, .16), .3, 0, coat=1, dirt=False); wt = mat("wht", (.6, .58, .55), rough=(.2, .35), bump=0, coat=.5, dirt=False); blk = _memo("trim", lambda: mat("trim", (.012, .012, .014), rough=(.35, .6), bump=.05, dirt=False)); P = []
    st = [(-3.3, .04, .75, 1.0), (-2.7, .42, .3, .98), (-1.8, .8, .02, .92), (-.4, 1.0, -.12, .84), (1.2, 1.02, -.14, .8), (2.4, .95, -.12, .8)]; n = 7; v = []
    for y, w, kz, dz in st: v += [(-w, y, dz), (-w*.97, y, dz-.18), (-w*.8, y, kz+.24), (0, y, kz), (w*.8, y, kz+.24), (w*.97, y, dz-.18), (w, y, dz)]
    o = mesh("hull", v, [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(5) for j in range(n-1)]+[tuple(range(5*n, 6*n)), tuple(range(n))], hull, smooth=True); q = o.modifiers.new("s", "SUBSURF"); q.levels = q.render_levels = 2; P.append(o); d = mesh("deck", [(-.02, -3.2, 1.0), (.02, -3.2, 1.0), (.42, -2.6, .99), (.8, -1.7, .93), (.95, -.5, .87), (-.95, -.5, .87), (-.8, -1.7, .93), (-.42, -2.6, .99)], [tuple(range(8))], wt); P += [d, box((0, .95, .42), (1.7, 2.9, .06), wt), box((0, -.42, .78), (1.5, .16, .5), blk, bevel=.05), box((0, -.62, 1.12), (1.36, .04, .42), GL(), (-.5, 0, 0)), box((0, 2.0, .62), (1.6, .5, .36), blk, bevel=.08), box((0, 2.62, .8), (.4, .4, .75), blk, bevel=.1), cyl((0, -.28, .98), .17, .03, blk, (.9, 0, 0))]
    for sd in (-1, 1): P.append(box((sd*1.0, -.2, .78), (.05, 3.4, .05), glow("strip%d" % sd, (1, .4, .06), 9), (0, 0, sd*.03)))
    for p in P: p.parent = B_
    a = Actor(number=7); a.o.parent = B_; a.o.location = (0, .3, .42); g = gem(.8); g.parent = B_; g.location = (.38, -.35, 1.08); fl = Flag(1.7, 1.1, 2.6, parent=B_); fl.root.location = (.7, 2.2, .7); rim(B_, (0, 0, 1), 3); fan = Actor(colors=KIT[1]); fan.o.parent = B_; fan.o.location = (-.5, 1.3, .42); sc = [screen((9, 60, 20), 16, 20)]
    foam = mat("foam", (.75, .8, .85), rough=(.4, .7), bump=0, dirt=False); pos = lambda f: V3(lerp(13, -11, f/N), 9+1.3*math.sin(f/N*4), .1+.55*max(0, math.sin(f/N*math.pi*2.4-.7))); born = []
    for f in range(1, N): p = pos(f); wet = 1 if p.z < .3 else .15; born += [(f, p+V3(2.2+r.uniform(-1.4, .6), sd*.8, .05-p.z), (r.uniform(.5, 5), sd*r.uniform(1, 4.2), r.uniform(1.4, 4.6)), r.uniform(.012, .04)) for sd in (-1, 1) for _ in range(int(16*wet))]
    sp = Spray(foam, born, life=26); wk = mesh_live("wake", foam); W_ = [(r.uniform(1, N), r.choice((-1, 1)), r.random(), r.uniform(.05, .22)) for _ in range(1500)]; c = cam((0, 0, 1), (0, 5, 1), 34, 9, 5)
    def tick(f):
        k = f/N; p = pos(f); vz = (pos(f+1).z-pos(f-1).z); B_.location = p; B_.rotation_mode = "QUATERNION"; B_.rotation_quaternion = (Matrix.Rotation(-math.pi/2+.12*math.cos(k*4), 3, "Z") @ Matrix.Rotation(-.1-vz*1.6, 3, "X") @ Matrix.Rotation(.12*math.sin(k*4), 3, "Y")).to_quaternion(); cr = .1*max(0, -vz*8); a.pose(hip=(0, .86-cr, -.05), L=(-.14, 1.0, .42), R=(.14, 1.0, .42), lean=.22, lf=(-.22, .06, .05), rf=(.22, .06, -.12), head=(-.3, -.05)); fan.pose(hip=(0, .84-cr, 0), L=(-.3, 1.0, .1), R=(.42, 1.9+.08*math.sin(f*.5), .1), lf=(-.2, .06, .1), rf=(.2, .06, -.1), side=-.1); fl.tick(f); sp.tick(f); vv, ff = [], []
        for b, sd, u, z in W_:
            if b < f: age = (f-b)/24; q = pos(b); y = q.y+sd*(.35+age*1.5)*u**.3+(u-.5)*.3; i = len(vv); vv += [(q.x+2.4+(-z), y-z*.4, .012), (q.x+2.4+z, y-z*.3, .012), (q.x+2.4+z*.7, y+z*.4, .012), (q.x+2.4-z*.8, y+z*.35, .012)]; ff.append((i, i+1, i+2, i+3))
        fill(wk, vv or [(0, 0, -9)]*3, ff or [(0, 1, 2)]); look(c, V3(lerp(1.5, -3.5, k), .6, lerp(.45, .9, k)), p+V3(-.8, 0, 1.3)); key(B_, f, "location", "rotation_quaternion"); key(c, f, "location", "rotation_euler")
    blur(s, .35); run("p07", s, N, tick, screens=sc, who=lambda: B_.matrix_world @ V3(0, .3, 1.9))

def p08_drones():
    """Player eight: he lifts his hands and sixty drones get up off the roof."""
    s = reset(); sets.roof(); N = 92; a = Actor((-.55, 6.0, 0), .35, number=8); rim(a.o, (0, 0, 1), 1.3); g = gem(.9); r = random.Random(8); blk = mat("dr", (.02, .02, .024), rough=(.3, .5), bump=0, dirt=False); ar = Army([(r.uniform(-3.6, 3.8), r.uniform(8.6, 11.2), 0, 0) for _ in range(18)])
    P = [box((0, 0, 0), (.14, .2, .05), blk, bevel=.015)]+[box((0, 0, .01), (.44, .02, .015), blk, (0, 0, sd*.785)) for sd in (-1, 1)]+[cyl((sx*.155, sy*.155, .03), .085, .006, blk, n=20) for sx in (-1, 1) for sy in (-1, 1)]; body = join(P); body.data.materials.append(blk); body.location = (0, 0, -50); el = glow("drl", (.25, .8, 1), 40); er = glow("drr", (1, .3, .1), 30); DR = []
    for i in range(60):
        o = link(D.objects.new("dn", body.data)); q = box((0, -.11, -.02), (.05, .02, .02), el if i % 3 else er); q.parent = o; DR.append((o, V3(r.uniform(-4, 4), r.uniform(4.2, 10.5), .08), i, r.uniform(0, 1), r.uniform(0, 6)))
    sc = [screen((1.9, 13, 6.6), 6.2, 5.2)]; sc[0].hide_render = True; [setattr(q, "hide_render", True) for q in sc[0].children]; c = cam((0, 0, 1), (0, 5, 1), 25, 6, 3.6)
    def tick(f):
        k = f/N; u = sm_(.14, .42, k); a.pose(hip=(0, lerp(.52, .93, sm_(.05, .3, k)), 0), L=(-.3-.3*u, .7+1.25*u, .42-.15*u), R=(.3+.3*u, .7+1.25*u, .42-.15*u), lean=.3*(1-u)-.08*u, head=(0, -.35*u), lf=(-.15, .06, .25), rf=(.15, .06, -.25*(1-u)), kp=(0, .3, 1)); g.location = a.hand(1)+V3(0, 0, .1)
        for o, p0, i, d, b in DR:
            t = sm_(.2+.18*d, .72+.2*d, k); col, row = i % 10, i//10; tgt = V3(1.9+(col-4.5)*.72, 13+(row % 2)*.3, 4.0+row*1.0); m = p0.lerp(tgt, t)+V3(math.sin(b+k*7)*1.2*math.sin(t*math.pi), -2.2*math.sin(t*math.pi), 1.1*math.sin(t*math.pi)); o.location = m+V3(math.sin(f*.2+b), math.cos(f*.17+b), math.sin(f*.23+b))*.03; o.rotation_euler = (.35*math.sin(t*math.pi), .2*math.sin(b+k*6)*math.sin(t*math.pi), 0); key(o, f, "location", "rotation_euler")
        ar.tick(f, .8); look(c, V3(lerp(-1.6, -.2, k), lerp(1.0, -.4, k), lerp(.5, 1.0, k)), V3(lerp(-.4, .6, sm_(.2, .8, k)), 6.5, lerp(1.5, 3.3, sm_(.2, .8, k)))); key(c, f, "location", "rotation_euler")
    blur(s, .3); run("p08", s, N, tick, screens=sc, who=lambda: a.o.matrix_world @ V3(0, 0, 1.5))

def p09_train():
    """Player nine: walking the roof of the night train, into the wind."""
    s, T_, G = physics.trainyard(); N = 88; a = Actor(number=9); a.o.parent = T_; rim(a.o, (0, 0, 1), 1.5); g = gem(.9); g.parent = a.o; L = lamp("POINT", (0, 0, 0), 40, STONE, .1); fl = Flag(1.1, .8, 1.2, parent=a.o); fl.root.location = (0, .2, 1.1); sc = [screen((46, 7.5, 6.5), 8, 5, (math.pi/2, 0, math.radians(-62)), G), screen((-22, 7.5, 6.8), 8, 5, (math.pi/2, 0, math.radians(-62)), G)]; [setattr(cyl((x, 8, 2), .15, 5, D.materials["steel"]), "parent", G) for x in (46, -22)]
    show, _ = cloud("smoke", .15, (.6, .66, .75)); r = np.random.default_rng(3); Q = r.random((160, 4)); c = cam((0, 0, 1), (5, 0, 1), 27, 5, 4)
    move(G, (0, 0, 0), (100, 0, 0)); T_.animation_data_clear(); T_.location = (0, 0, 0)
    def tick(f):
        k = f/N; q = gait(f/24*1.25); q.update(lean=.34+.05*math.sin(f*.4), L=(-.42, 1.15+.08*math.sin(f*.5), .1), R=(.16, 1.2, .42), head=(0, -.25), twist=.12*math.sin(f/24*1.25*math.tau)); a.pose(**q); a.o.location = (14-k*5.2, .15*math.sin(k*7), 3.5); a.o.rotation_euler = (0, .06*math.sin(f*.33), -math.pi/2); g.location = a.B(np.array(a.sock[1])+[0, 0, .1]).tolist(); L.location = a.hand(1)+V3(-.2, 0, .1); fl.root.rotation_euler = (-.9, 0, math.pi/2); fl.tick(f*2.2); t = (Q[:, 0]+f/24*.8) % 1; show(np.stack([-14+t*46, (Q[:, 1]-.5)*3-.2, 3.7+Q[:, 2]*.5+t*.6], -1), .25+.5*t, f*.05)
        look(c, V3(lerp(5.4, 3.6, k), lerp(-2.4, 2.1, k), lerp(4.1, 5.0, k)), a.o.location+V3(-.2, 0, lerp(1.05, .95, k))); key(a.o, f, "location", "rotation_euler"); key(c, f, "location", "rotation_euler")
    blur(s, .4); run("p09", s, N, tick, screens=sc, who=lambda: a.o.matrix_world @ V3(0, 0, 1.5))

def p10_glide():
    """Player ten: off the broken bridge and into the air under a canopy."""
    s = reset(); scans("Object", soil=("forest_ground_04", 9), rock=("rock_wall_08", 7), bark=("bark_brown_02", 2)); hdri("kiara_1_dawn", 40, .16); lamp("SUN", (0, 0, 9), 2.6, (.62, .74, 1), .02, (6, 9, 0)); N = 92; r = random.Random(12); soil = mat("soil", (.07, .085, .05), (.035, .04, .03), .5, (.7, 1), bump=1); from mathutils import noise as nz
    n = 220; z_ = lambda x, y: 26*nz.fractal(Vector((x*.011, y*.011, 2)), 1, 2, 6)+.0026*x*x-10-14*math.exp(-(x/16)**2); v = [((i/n-.5)*520, (j/n)*520-60, z_((i/n-.5)*520, (j/n)*520-60)) for j in range(n+1) for i in range(n+1)]; mesh("land", v, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)], soil, smooth=True); box((0, 200, -26), (900, 700, .2), mat("water", (.004, .008, .012), rough=(.03, .09), bump=.4, scale=.3, dirt=False))
    seeds = [tree((0, -300, -80-i*20), 9+i, 40+i, mat("bark", (.05, .04, .03), scale=6, bump=.6) if i == 0 else D.materials["bark"], leafmat((.03, .06, .025)) if i == 0 else D.materials["leaf"], 5) for i in range(4)]
    for i in range(420): x, y = r.uniform(-90, 90), r.uniform(-10, 230); o = link(D.objects.new("t", r.choice(seeds).data)); k = r.uniform(.8, 1.5); o.location = (x, y, z_(x, y)-.3); o.scale = (k,)*3; o.rotation_euler = (0, 0, r.uniform(0, 6))
    fires_ = [(x, y) for x, y in [(r.uniform(-30, 30), 30+i*9) for i in range(20)]]; fm = glow("camp", (1, .5, .14), 60)
    for x, y in fires_: box((x, y, z_(x, y)+.8), (.35, .35, .5), fm); lamp("POINT", (x, y, z_(x, y)+2), 900, (1, .5, .16), .4)
    R_ = link(D.objects.new("r", None)); red = _memo("canr", lambda: mat("canr", (.022, .03, .14), (.018, .024, .11), 2, (.45, .6), bump=.1, dirt=False)); gd = _memo("cang", lambda: mat("cang", (.62, .055, .028), rough=(.45, .6), bump=.1, dirt=False)); cols, V_, F_, mi = 36, [], [], []
    for i in range(cols+1):
        u = i/cols*2-1; an = u*1.05; ch = 2.3*(1-.55*abs(u)**2.6)
        for j in range(9): w = j/8; pf = .28*ch/2.3*math.sin(math.pi*min(1, w*1.25)**.6)*(1 if i % 2 else .82); V_.append((math.sin(an)*4.6, -ch*.45+w*ch, 5.3-4.6+math.cos(an)*4.6+pf*math.cos(an)))
    for i in range(cols):
        for j in range(8): F_.append((i*9+j, (i+1)*9+j, (i+1)*9+j+1, i*9+j+1)); mi.append(int(i//2 % 6 in (2, 3)))
    cp = mesh("canopy", V_, F_, red, smooth=True); cp.data.materials.append(gd); cp.data.polygons.foreach_set("material_index", mi); cp.parent = R_; so = cp.modifiers.new("s", "SOLIDIFY"); so.thickness = .05; ln = _memo("rope", lambda: mat("rope", (.5, .48, .42), dirt=False))
    for i in range(2, cols, 4):
        for j in (1, 5): a_, b_ = Vector(V_[i*9+j]), V3(.28*(1 if i > cols/2 else -1), 0, 1.45); q = cyl((a_+b_)/2, .008, (b_-a_).length, ln, n=5); q.rotation_euler = (b_-a_).to_track_quat("Z", "Y").to_euler(); q.parent = R_
    a = Actor(number=10); a.o.parent = R_; a.o.location = (0, 0, .1); box((0, .1, .9), (.5, .5, .1), D.materials["rope"], bevel=.04).parent = R_; g = gem(1.0); g.parent = R_; g.location = (0, -.35, 1.15); rim(R_, (0, 0, 1), 2.4); L = lamp("AREA", (0, -3, 1), 420, (1, .6, .3), 2, (0, 0, 5)); L.parent = R_; sc = [screen((0, 7.5, -.6), 3.6, 2.1, (math.pi/2, 0, math.pi), R_, False)]; [setattr(q, "parent", R_) for q in (cyl((-.9, 3.7, .7), .01, 7.2, ln, (math.pi/2+.05, 0, .12), n=5), cyl((.9, 3.7, .7), .01, 7.2, ln, (math.pi/2+.05, 0, -.12), n=5))]; fog((0, 150, -12), (500, 420, 26), .004, .6, (.8, .88, 1)); c = cam((0, 0, 1), (0, 5, 1), 26, 9, 8)
    def tick(f):
        k = f/N; p = V3(5*math.sin(k*2.6), 4+k*46, 26-k*9); b = .34*math.cos(k*3.4+.3); R_.location = p; R_.rotation_mode = "QUATERNION"; R_.rotation_quaternion = (Matrix.Rotation(math.pi-.3*b, 3, "Z") @ Matrix.Rotation(b, 3, "Y") @ Matrix.Rotation(.06*math.sin(k*9), 3, "X")).to_quaternion(); a.pose(hip=(0, .95, 0), lean=-.18, L=(-.34, 1.95+.12*b, .06), R=(.34, 1.95-.12*b, .06), lf=(-.12, .62+.05*math.sin(f*.2), .72), rf=(.12, .56-.05*math.sin(f*.2), .74), kp=(0, 1, .3), head=(.1, .1)); look(c, p+V3(lerp(-7.6, 4.2, k), lerp(6.8, -14.5, sm_(0, .8, k)), lerp(.4, 2.0, k)), p+V3(0, lerp(.6, 0, k), lerp(3.0, 1.9, k))); key(R_, f, "location", "rotation_quaternion"); key(c, f, "location", "rotation_euler")
    blur(s, .3); run("p10", s, N, tick, screens=sc, who=lambda: R_.matrix_world @ V3(0, 0, 1.4))

def p11_coracle():
    """Player eleven: a round river boat between the boulders, lamps lit along both banks to guide him."""
    s = reset(); scans("Position", soil=("aerial_rocks_02", 4), weave=("weathered_brown_planks", 1.1)); hdri("qwantani_night_puresky", 200, .26); N = 92; r = random.Random(4); box((0, 40, -.5), (300, 300, 1), mat("water", (.004, .009, .011), rough=(.03, .08), bump=.45, scale=1.1, dirt=False)); soil = mat("soil", (.13, .11, .085), (.07, .06, .045), 1, (.6, .95), bump=1)
    for sd in (-1, 1): ground(60, soil, 1.4, 160, (sd*37.5, 26, .25), .12); [prop(k, (sd*r.uniform(6.8, 17), r.uniform(2, 48), -.4), r.uniform(0, 6), size=r.uniform(1.6, 7.5)) for k in ("boulder_01", "namaqualand_boulder_02", "namaqualand_boulder_04") for _ in range(8)]
    [prop(k, p, 1, size=z) for k, p, z in (("boulder_01", (-3.6, 12, -.5), 2.4), ("namaqualand_boulder_04", (4.3, 17, -.6), 3.2), ("namaqualand_boulder_02", (-4.6, 25, -.6), 3.6))]
    B_ = link(D.objects.new("cor", None)); wv = mat("weave", (.16, .1, .05), (.08, .05, .025), 9, (.6, .85), bump=.8); prof = [(0, .0), (.55, .01), (.88, .1), (1.02, .3), (1.08, .5), (1.0, .5), (.93, .3), (.8, .14), (.5, .07), (0, .06)]; m = 40; v = [(math.cos(t)*q, math.sin(t)*q, z) for q, z in prof for t in np.linspace(0, math.tau, m+1)[:-1]]; o = mesh("bowl", v, [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(len(prof)-1) for j in range(m)], wv, smooth=True); o.parent = B_
    bpy.ops.mesh.primitive_torus_add(major_radius=1.04, minor_radius=.045, major_segments=60, location=(0, 0, .5)); q = bpy.context.object; q.data.materials.append(wv); q.parent = B_; a = Actor(number=11); a.o.parent = B_; a.o.location = (0, 0, .1); g = gem(1.0); g.parent = B_; g.location = (.3, .45, .3); pd = cyl((0, 0, 0), .02, 1.9, wv, n=10); bl = box((0, 0, -1.0), (.18, .03, .42), wv, bevel=.02); bl.parent = pd; rim(B_, (0, 0, 1), 1.6); lan = glow("lan", (1, .55, .16), 34)
    ar = Army([(sd*(6.6+r.uniform(0, 1.6)+.02*y), y, .5, -sd*math.pi/2) for y in np.arange(5, 40, .8) for sd in (-1, 1)], ("phone", "cheer", "phone", "cheer")); sc = [screen((-7.4, 20, 4.6), 4.6, 4.2, (math.pi/2, 0, .5))]; [cyl((-7.4+dx, 20.2+dx*.5, 2), .06, 5, wv) for dx in (-2.2, 2.2)]
    for i in range(12): sd = -1 if i % 2 else 1; y = 5+i*3; prop("Lantern_01", (sd*6.1, y, .35), i, 1.6); box((sd*6.1, y, .62), (.1, .1, .16), lan); lamp("POINT", (sd*5.9, y, .9), 130, (1, .55, .18), .15)
    fog((0, 25, 1.4), (30, 60, 3.4), .022, .6, (.85, .92, 1)); sp = Spray(mat("drop", (.7, .8, .9), rough=(.02, .06), bump=0, dirt=False), [], life=22); c = cam((0, 0, 1), (0, 5, 1), 29, 7, 3.6); pos = lambda k: V3(1.7*math.sin(k*4.2), lerp(17, 6.2, k), .02)
    for f0 in range(4, N): 
        if f0 % 30 < 9: p = pos(f0/N); sd = 1 if (f0//30) % 2 else -1; sp.b += [(f0, p+V3(sd*1.35, -.2, .05), (r.uniform(-1, 1)+sd*.8, r.uniform(-1, 1), r.uniform(.8, 2.6)), r.uniform(.006, .016)) for _ in range(12)]
    def tick(f):
        k = f/N; p = pos(k); B_.location = p+V3(0, 0, .03*math.sin(f*.21)); B_.rotation_euler = (.05*math.sin(f*.16), .07*math.sin(f*.12), .5*math.sin(k*5)); q = (f % 60)/60; sd = 1 if q < .5 else -1; u = (q*2) % 1; st = math.sin(u*math.pi); X = sd*(.35+.35*st); top = np.array([X*.35, 1.62, .32]); low = np.array([X*1.0, .98-.12*st, .52-.5*u]); a.pose(hip=(0, .86-.06*st, 0), lean=.18+.18*st, twist=-sd*.3*st, L=top if sd > 0 else low, R=low if sd > 0 else top, lf=(-.2, .06, .12), rf=(.2, .06, -.14), head=(0, .05)); t_, l_ = Vector(a.B(top).tolist()), Vector(a.B(low).tolist()); pd.parent = a.o; dd = (t_-l_).normalized(); pd.location = t_-dd*.85; pd.rotation_euler = dd.to_track_quat("Z", "Y").to_euler()
        sp.tick(f); ar.tick(f, .9); look(c, V3(lerp(-1.4, 1.2, k), lerp(-1.2, .6, k), lerp(.5, .95, k)), p+V3(0, 0, 1.2)); key(B_, f, "location", "rotation_euler"); key(c, f, "location", "rotation_euler")
    blur(s, .25); run("p11", s, N, tick, screens=sc, who=lambda: B_.matrix_world @ V3(0, 0, 1.6))

def p12_climb():
    """Player twelve: straight up the fort wall. The 12th Man Army is holding the other end of the rope."""
    s = reset(); scans(stone=("medieval_blocks_03", 2.4), moss=("forest_ground_04", 2.4)); hdri("qwantani_night_puresky", 90, .16); N = 90; sm, ms = sets.stone(); sets.blocks(-8, 8, 0, 13.2, .6, 1.2, sm, seed=6); [box((-7.4+i*1.6, .6, 13.6), (.9, 1.2, .8), sm, bevel=.04) for i in range(10) if i not in (4, 5)]; ground(60, ms, .3, 120, (0, -20, 0)); box((0, 5, 13.0), (18, 8, .4), sm)
    a = Actor(number=12); g = gem(.8); g.parent = a.o; g.location = (.2, -.16, 1.0); rim(a.o, (0, 0, 1), 1.7); rp = _memo("rope", lambda: mat("rope", (.42, .33, .2), scale=30, rough=(.7, .9), bump=.8, dirt=False)); rope = cyl((0, -.42, 6.5), .022, 14, rp, n=8); r2 = cyl((0, 1.6, 13.95), .022, 4.4, rp, (math.pi/2-.08, 0, 0), n=8); pl = Army([(.2*(i % 2)-.1, .9+i*.62, 13.2, 0) for i in range(6)], ("pull",)); ar = Army([(x*1.1, .75, 13.2, 0) for x in range(-6, 7) if abs(x) > 1], ("phone", "cheer")); fl = [Flag(1.5, 1, 2.6, seed=i) for i in range(3)]; [setattr(q.root, "location", (x, .5, 13.6)) for q, x in zip(fl, (-4.8, 3.2, 6.2))]; sc = [screen((2.9, -.06, 8.6), 3.4, 4.6, frame=False)]
    for x in (-3.4, 4.9): torchf.append((x, -.45, 6.4, .6)); cyl((x, -.3, 6.2), .05, .7, rp, (.6, 0, 0)); lamp("POINT", (x, -.7, 6.9), 160, (1, .42, .11), .15)
    lamp("SPOT", (6, -14, 3), 1500, (.6, .75, 1), .4, (0, 0, 9), angle=42, blend=.8); lamp("AREA", (0, 3, 17), 500, (.9, .95, 1), 4, (0, .5, 13)); fr = fires(); r = random.Random(3); dust_ = Spray(mat("grit", (.3, .27, .22), dirt=False), [(f0, (r.uniform(-.35, .35), -.1, 4.6+f0/N*4), (r.gauss(0, .4), -r.uniform(.3, 1.2), 0), r.uniform(.008, .03)) for f0 in range(1, N) for _ in range(3)], life=40); c = cam((0, 0, 1), (0, 5, 1), 27, 7, 4)
    src = list(torchf); torchf.clear()
    def tick(f):
        k = f/N; ph = f/24*1.15; z = 3.6+4.4*(k+.012*math.sin(ph*math.tau*2)); a.o.location = (.05*math.sin(ph*math.tau), -.75, z); a.o.rotation_euler = (-.12, 0, math.pi+.1*math.sin(ph*math.tau)); q = ph % 1; hi = lambda u: 2.12-.62*((u) % 1); wl = .62; fy = lambda u: .52-.62*((u) % 1)+.3; a.pose(hip=(0, .95, -.12), lean=.05, L=(-.03, hi(ph), .3), R=(.03, hi(ph+.5), .3), lf=(-.2, fy(ph+.5), wl), rf=(.2, fy(ph), wl), kp=(0, 1, .35), ep=(0, -.8, -.4), head=(0, -.5)); pl.tick(f, 1); ar.tick(f, 1); [q_.tick(f) for q_ in fl]; dust_.tick(f); fr(f, src)
        look(c, V3(lerp(-2.4, 1.5, k), lerp(-3.6, -4.2, k), lerp(2.7, 6.0, k)), V3(lerp(0, .7, k), -.3, z+lerp(1.5, 1.7, k))); key(a.o, f, "location", "rotation_euler"); key(c, f, "location", "rotation_euler")
    blur(s, .25); run("p12", s, N, tick, screens=sc, who=lambda: a.o.matrix_world @ V3(0, 0, 1.5))
torchf = []

def jeep(paint):
    """Open four-wheel drive, nose down -Y: roll cage, spare wheel, light bar."""
    root = link(D.objects.new("jeep", None)); P = []; blk = _memo("trim", lambda: mat("trim", (.012, .012, .014), rough=(.35, .6), bump=.05, dirt=False)); ch = _memo("chrome", CH); ty = _memo("tyre", TY)
    P += [box((0, -1.25, .92), (1.36, 1.2, .42), paint, bevel=.07), box((0, .55, .82), (1.56, 2.3, .5), paint, bevel=.06), box((0, .55, 1.02), (1.36, 2.1, .2), blk), box((0, -.1, .6), (1.3, 3.6, .22), blk, bevel=.03), box((0, -1.9, .92), (1.2, .06, .34), blk, bevel=.02), box((0, -2.02, .66), (1.6, .16, .16), blk, bevel=.04), box((0, 1.78, .64), (1.6, .14, .16), blk, bevel=.04), box((0, .3, 1.12), (1.2, .5, .16), blk, bevel=.05), box((0, .56, 1.36), (1.2, .1, .5), blk, bevel=.05)]
    P += [box((-.55+i*.18, -1.95, .92), (.05, .03, .28), ch, bevel=.01) for i in range(7) if 0 < i < 6]
    for sd in (-1, 1):
        P += [box((sd*.86, y, .98), (.34, .98, .07), blk, bevel=.03) for y in (-1.3, 1.25)]; P += [cyl((sd*.68, -.62, 1.45), .03, .8, blk, (-.25, 0, 0), n=10), cyl((sd*.7, .85, 1.5), .035, 1.1, blk, n=10), cyl((sd*.69, .1, 1.98), .035, 1.6, blk, (math.pi/2+.13, 0, 0), n=10), cyl((sd*.52, -1.92, .94), .11, .05, glow("jh", (.9, .95, 1), 26) if sd < 0 else D.materials["jh"], (math.pi/2, 0, 0), n=20), box((sd*.66, 1.75, .9), (.12, .03, .16), glow("jt", (1, .03, .015), 14) if sd < 0 else D.materials["jt"])]
    P += [cyl((0, -.52, 1.84), .03, 1.38, blk, (0, math.pi/2, 0), n=10), cyl((0, .85, 2.04), .035, 1.4, blk, (0, math.pi/2, 0), n=10), cyl((0, 1.92, 1.05), .38, .24, ty, (math.pi/2, 0, 0), bevel=.05), cyl((0, -.3, 1.32), .19, .03, blk, (-.9, 0, 0))]+[cyl((-.42+.28*i, -.58, 1.95), .08, .06, D.materials["jh"], (math.pi/2, 0, 0), n=16) for i in range(4)]; W = []
    for sd in (-1, 1):
        for y in (-1.3, 1.25): e = link(D.objects.new("w", None)); e.location = (sd*.82, y, .42); e.parent = root; W.append(e); Q = [cyl((0, 0, 0), .42, .28, ty, (0, math.pi/2, 0), bevel=.05), cyl((sd*.13, 0, 0), .22, .05, ch, (0, math.pi/2, 0))]+[box((0, math.cos(a)*.42, math.sin(a)*.42), (.26, .05, .04), ty, (a, 0, 0)) for a in np.linspace(0, math.tau, 19)[:-1]]; [setattr(q, "parent", e) for q in Q]
    for p in P: p.parent = root
    for sd in (-1, 1): l = lamp("SPOT", (sd*.52, -2.0, .94), 620, (.88, .94, 1), .06, (sd*.7, -14, -.3), angle=44, blend=.6); l.parent = root
    return root, W
def p13_jeep():
    """Player thirteen: through the forest river, headlights first."""
    s = reset(); scans(bark=("bark_brown_02", 1.3), soil=("brown_mud_leaves_01", 2.4), rock=("mossy_rock", 1.4)); hdri("moonless_golf", 90, .22); N = 90; r = random.Random(13); soil = mat("soil", (.06, .05, .03), (.02, .025, .012), 2.2, (.7, 1), bump=1); from mathutils import noise as nz
    H = lambda x, y: .5*nz.fractal(Vector((x*.16, y*.16, 5)), 1, 2, 5)+.1-1.1*math.exp(-((y-6)/3.6)**4)+(0 if abs(x) < 2 else min(1.2, (abs(x)-2)*.12)); n = 200; mesh("g", [((i/n-.5)*70, (j/n)*70-12, H((i/n-.5)*70, (j/n)*70-12)*(1 if abs((i/n-.5)*70) > 2.4 else .55)) for j in range(n+1) for i in range(n+1)], [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)], soil, smooth=True); box((0, 6, -.62), (70, 11, 1), mat("water", (.006, .01, .01), rough=(.03, .08), bump=.6, scale=1.4, dirt=False))
    bark = mat("bark", (.11, .075, .05), (.035, .025, .018), 7, (.7, .95), bump=1); lf = leafmat(); seeds = [tree((0, -60, -60-i*20), 10+i, 30+i, bark, lf if i % 2 else None, 6) for i in range(5)]; tr = [(sd*(3.6+r.random()*2.6), 2+i*3.4) for i in range(13) for sd in (-1, 1)]+[(r.choice((-1, 1))*r.uniform(8, 26), r.uniform(4, 55)) for _ in range(60)]
    for x, y in tr: 
        q = r.randrange(5); k = r.uniform(.8, 1.3); m = Matrix.Translation((x, y, H(x, y)-.15)) @ Matrix.Rotation(r.uniform(0, 6), 4, "Z") @ Matrix.Scale(k, 4); o = link(D.objects.new("t", seeds[q].data)); o.matrix_world = m
        if q % 2: lv = [o_ for o_ in s.objects if o_.name.startswith("leaves")]; o = link(D.objects.new("l", lv[q//2].data)); o.matrix_world = m
    [prop("fern_02", (sd*r.uniform(2.5, 7), y, H(sd*3, y)), r.uniform(0, 6), r.uniform(.8, 1.4), pick=[i % 4]) for i, (sd, y) in enumerate([(r.choice((-1, 1)), r.uniform(-1, 26)) for _ in range(50)])]; [prop(k, (x, y, -.5), r.uniform(0, 6), size=z) for k, x, y, z in (("boulder_01", -3.4, 5.4, 1.5), ("namaqualand_boulder_04", 3.7, 7.6, 1.9), ("namaqualand_boulder_02", 3.1, 2.0, 1.1))]
    J, wh = jeep(mat("jp", (.16, .1, .035), (.12, .075, .03), 2, (.3, .5), .2, .15, coat=.4)); a = Actor(number=13); a.o.parent = J; a.o.location = (-.32, .28, .36); fans = [Actor(colors=KIT[i]) for i in (1, 3)]; [setattr(q.o, "parent", J) for q in fans]; fans[0].o.location = (.34, 1.15, 1.0); fans[1].o.location = (-.4, 1.25, 1.0); fl = Flag(1.5, 1.0, 1.7, parent=J); g = gem(.9); g.parent = J; g.location = (.3, -.5, 1.24); rim(J, (0, 0, 1), 1.6); sc = [screen((0, -1.28, 1.42), .01, .01, parent=J, frame=False)]
    sc = [screen((-4.6, 12.5, 3.2), 3.4, 3.8, (math.pi/2, 0, .35), None, False)]; lamp("SPOT", (-2, 7, 5), 380, (1, .8, .55), .2, (-4.6, 12.5, 3.2), angle=40); pos = lambda k: V3(.35*math.sin(k*6), lerp(17, 2.2, k**1.1), 0); zz = lambda y: -.42*math.exp(-((y-6)/3.4)**4)+.05*math.sin(y*2.1); born = []
    for f in range(1, N):
        p = pos(f/N)
        if 1.6 < p.y < 11.5: born += [(f, p+V3(sd*.8, -1.4+r.uniform(-.2, .3), -.1), (sd*r.uniform(.6, 5.5), -r.uniform(1.0, 6), r.uniform(1.4, 6)), r.uniform(.006, .026)) for sd in (-1, 1) for _ in range(60)]
    sp = Spray(mat("foam", (.7, .75, .8), rough=(.2, .5), bump=0, dirt=False), born, life=30); fog((0, 22, 3), (40, 60, 8), .009, .6, (.85, .92, 1)); lamp("SUN", (0, 0, 9), 3.6, (.55, .7, 1), .02, (-3, -8, 0)); q = lamp("AREA", (.6, -3.4, 2.6), 160, (1, .78, .52), 1.4, (0, .3, 1.2)); q.parent = J; [lamp("AREA", (sd*6, 9, 5.5), 420, c_, 2, (0, 8, .5)) for sd, c_ in ((-1, (.5, .68, 1)), (1, (1, .62, .3)))]; c = cam((0, 0, 1), (0, 5, 1), 34, 9, 3.6)
    def tick(f):
        k = f/N; p = pos(k); z = zz(p.y); pt = (zz(p.y-1.3)-zz(p.y+1.25))/2.5; J.location = p+V3(0, 0, z); J.rotation_euler = (-pt+.03*math.sin(f*.8), .05*math.sin(f*.55), .12*math.cos(k*6)); [setattr(w, "rotation_euler", (f*.55, 0, 0)) for w in wh]; b = .04*math.sin(f*.9); a.pose(hip=(0, .93+b*.5, .0), lean=.05, L=(-.17, 1.08, .52), R=(.17, 1.08, .52), lf=(-.12, .45, .72), rf=(.12, .45, .72), kp=(0, 1, .3)); fans[0].pose(hip=(0, .9+b, 0), L=(-.28, 1.05, .3), R=(.34, 1.95+b, .1), side=-.08, lf=(-.15, .06, .1), rf=(.15, .06, -.1)); fans[1].pose(hip=(0, .9-b, 0), L=(-.36, 1.8-b*2, .12), R=(.26, 1.05, .32), lf=(-.15, .06, .1), rf=(.15, .06, -.1)); fl.root.location = (.72, 1.2, 1.7); fl.root.rotation_euler = (.2, .1, math.pi/2); fl.tick(f); sp.tick(f)
        look(c, V3(lerp(1.9, 1.1, k), lerp(-3.6, -2.6, k), lerp(.35, .6, k)), p+V3(-.1, 0, lerp(1.5, 1.35, k))); key(J, f, "location", "rotation_euler"); key(c, f, "location", "rotation_euler")
    blur(s, .35); run("p13", s, N, tick, screens=sc, who=lambda: J.matrix_world @ V3(-.3, .3, 1.9))

def p14_beacon():
    """Player fourteen: lights the first beacon. The next hill answers, and the next."""
    s = reset(); scans(stone=("medieval_blocks_03", 2.4), moss=("forest_ground_04", 2.4)); hdri("moonless_golf", 60, .3); N = 92; r = random.Random(14); sm, ms = sets.stone(); box((0, 4, -.25), (5.5, 20, .5), sm, bevel=.04); sets.blocks(-10, 10, 0, .9, 0, .5, sm, seed=3).rotation_euler
    for o in list(s.objects)[-1:]: o.location = (2.6, 4, 0); o.rotation_euler = (0, 0, math.pi/2)
    [box((2.6, -5+i*1.7, 1.2), (.55, .95, .65), sm, bevel=.05) for i in range(12)]; from mathutils import noise as nz
    n = 160; z_ = lambda x, y: 30*nz.fractal(Vector((x*.008, y*.008, 7)), 1, 2, 6)-12+.02*max(0, y-40); mesh("hills", [((i/n)*420-60, (j/n)*460+14, z_((i/n)*420-60, (j/n)*460+14)) for j in range(n+1) for i in range(n+1)], [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)], ms, smooth=True)
    iron = mat("iron", (.05, .045, .04), (.09, .04, .02), 6, (.4, .7), .8); cyl((1.2, 6.6, .55), .1, 1.1, iron); cyl((1.2, 6.6, 1.25), .3, .5, iron, r2=.62, n=20); [cyl((1.2+math.cos(q)*.3, 6.6+math.sin(q)*.3, 1.52), .06, .8, mat("wood", (.14, .09, .05), dirt=False) if q == 0 else D.materials["wood"], (1.2, q, q), n=8) for q in np.linspace(0, 6, 9)]
    B = [(9+i*11+(i % 2)*9, 34+i*32) for i in range(7)]; B = [((y+3)*(.17+.075*i), y) for i, y in enumerate((38, 62, 84, 112, 140, 170, 205))]; bg = [(x, y, 2.6+y*(.05+.012*(i % 3))) for i, (x, y) in enumerate(B)]; bm = [glow("bc%d" % i, (1, .5, .14), 0) for i in range(7)]; bl = []
    for (x, y, z), m in zip(bg, bm): cyl((x, y, z-14), .8+y/120, 28, sm, n=12, r2=.6+y/160); k = 1+y/90; mesh("bcf", [(x+math.cos(q*math.tau/14)*(.42+.13*(q % 3))*k, y, z+.62*k+math.sin(q*math.tau/14)*(.55 if q > 7 else .8+.45*(q % 2)+.3*(q % 3))*k) for q in range(14)], [tuple(range(14))], m); bl.append(lamp("POINT", (x, y-1, z+1.5), 0, (1, .48, .14), 1))
    a = Actor((.35, 6.0, 0), .1, number=14); a.o.rotation_euler = (0, 0, math.pi-.9); rim(a.o, (0, 0, 1), 1.2); tc = cyl((0, 0, 0), .022, .7, D.materials["wood"], n=8); FL = lamp("POINT", (1.2, 6.3, 2.3), 0, (1, .45, .12), .3); TL = lamp("POINT", (0, 0, 0), 60, (1, .45, .12), .08); fr = fires(); ar = Army([(-1.9+r.uniform(-.4, .5), 7.5+i*.9, 0, math.pi/2+.8) for i in range(9)], ("cheer", "phone")); fl = Flag(1.7, 1.15, 2.9); fl.root.location = (2.4, 9.2, .7); sc = [screen((-2.6, 11.5, 2.7), 2.8, 3.6, (math.pi/2, 0, .3))]; [cyl((-2.6+dx, 11.6+dx*.3, 1.5), .04, 3.4, D.materials["wood"]) for dx in (-1.35, 1.35)]; H = 34; em = Spray(glow("spk", (1, .5, .12), 40), [(f0, (1.2+r.gauss(0, .2), 6.6+r.gauss(0, .2), 1.7), (r.gauss(0, .7), r.gauss(0, .7), r.uniform(1.5, 4)), r.uniform(.006, .014)) for f0 in range(H, N) for _ in range(9)], g=-.4, life=40, drag=.6); c = cam((0, 0, 1), (0, 5, 1), 27, 6, 3.2)
    def tick(f):
        k = f/N; u = sm_(8, H, f); v = sm_(H+8, H+26, f); a.pose(hip=(0, .92-.05*u*(1-v), 0), lean=.05+.3*u*(1-v)-.08*v, twist=-.5*(1-u)+.35*u*(1-v), L=(-.32, .95+.95*v, .2), R=(lerp(.42, .12, u)+.25*v, lerp(1.75, 1.5, u)+.55*v, lerp(-.1, .56, u)-.35*v), lf=(-.14, .06, .28), rf=(.16, .06, -.25), head=(0, -.25*v)); h = a.hand(1); dr = (a.o.matrix_world.to_3x3() @ V3(.1, lerp(-.15, -.9, u*(1-v)), lerp(1, .35, u*(1-v)))).normalized(); tc.location = h+dr*.15; tc.rotation_euler = dr.to_track_quat("Z", "Y").to_euler(); tip = h+dr*.5; TL.location = tip+V3(0, 0, .1); b = sm_(H, H+12, f); FL.data.energy = 900*b*(1+.12*math.sin(f*1.3)+.08*math.sin(f*2.7)); src = [(tip.x, tip.y, tip.z, .32)]+[(1.2+dx, 6.6+dy, 1.45, 1.25*b) for dx, dy in ((0, 0), (.25, .1), (-.22, .12), (.05, -.2))]; fr(f, src)
        for i, (m, l) in enumerate(zip(bm, bl)): e = sm_(H+12+i*6, H+17+i*6, f); next(n for n in m.node_tree.nodes if n.type == "EMISSION").inputs[1].default_value = e*(7+1.2*math.sin(f+i)); l.data.energy = e*9000; m["o"] = 0; [setattr(o_, "hide_render", e <= 0) for o_ in s.objects if o_.name.startswith("bcf") and o_.data.materials[0] == m]
        ar.tick(f, .3+v); fl.tick(f); em.tick(f); look(c, V3(lerp(-1.6, -.9, k), lerp(1.2, .2, k), lerp(1.0, 2.0, k)), V3(lerp(.9, 1.6, sm_(.4, 1, k)), 6.6, lerp(1.5, 2.2, sm_(.4, 1, k)))); key(c, f, "location", "rotation_euler")
    blur(s, .25); run("p14", s, N, tick, screens=sc, who=lambda: a.o.matrix_world @ V3(0, 0, 1.6))

def p15_gate():
    """Player fifteen: a gate nobody has moved in a thousand years. He does not push it alone."""
    s = reset(); scans(stone=("medieval_blocks_03", 2.4), moss=("forest_ground_04", 2.4), gate=("weathered_brown_planks", 1.4)); world((.012, .02, .042), .35); N = 92; r = random.Random(15); sm, ms = sets.stone(); ground(50, ms, .1, 160); sets.blocks(-9, 9, 0, 8.4, 8.4, 1.6, sm, lambda x, z: abs(x) < 2.75 and z < 5.0, seed=9); box((0, 8.3, 5.3), (6.4, 1.8, .8), sm, bevel=.05); [box((sd*3.2, 8.5, 2.6), (.95, 1.5, 5.3), sm, bevel=.05) for sd in (-1, 1)]; [rough_up(cyl((sd*3.6, 7.0, 3.1), .55, 6.2, sm, n=24), .09, .25, voxel=.05) for sd in (-1, 1)]; rubble((-5, 5, 3, 7), 46, sm, .06, .35)
    wd = mat("gate", (.13, .08, .045), (.05, .03, .02), 3, (.4, .7), bump=.6); iron = mat("iron", (.09, .08, .075), (.14, .06, .02), 6, (.35, .65), .8); D_ = []
    for sd in (-1, 1):
        e = link(D.objects.new("hinge", None)); e.location = (sd*2.75, 8.0, 0); D_.append(e); P = [box((-sd*1.36, 0, 2.5), (2.7, .3, 4.9), wd, bevel=.03)]+[box((-sd*1.36, -.18, z), (2.66, .06, .24), iron, bevel=.015) for z in (.6, 1.9, 3.2, 4.5)]+[cyl((-sd*(.35+i*.5), -.24, z), .075, .12, iron, (math.pi/2, 0, 0), r2=.02, n=14) for i in range(5) for z in (.6, 1.9, 3.2, 4.5)]
        bpy.ops.mesh.primitive_torus_add(major_radius=.26, minor_radius=.035, location=(-sd*2.35, -.26, 2.45), rotation=(math.pi/2, 0, 0)); q = bpy.context.object; q.data.materials.append(iron); P.append(q); [setattr(p, "parent", e) for p in P]
    a = Actor(number=15); fans = Army([], ("push",)); FN = [Actor(colors=KIT[i % 4]) for i in range(7)]; rim(a.o, (0, 0, 1), 1.0); g = gem(.9); g.parent = a.o; g.location = (.24, .22, 1.02); LB = lamp("AREA", (0, 13, 3), 700, (1, .72, .36), 3.4, (0, 7, 1.4)); lamp("SPOT", (0, 17, 7), 6500, (1, .75, .42), .5, (0, 4, .5), angle=46); fog((0, 9, 3.2), (13, 17, 7), .013, .55); [box((sd*4.9, 9.5, 5), (3.6, .4, 10), sm) for sd in (-1, 1)]; box((0, 9.5, 7.4), (9, .4, 4.6), sm); sc = [screen((sd*5.2, 7.45, 3.6), 2.2, 4.4) for sd in (-1, 1)]; lamp("AREA", (0, 1, 7), 130, (.55, .7, 1), 3, (0, 7, 1)); fr = fires(); src = [(sd*3.6, 6.3, 3.4, .5) for sd in (-1, 1)]; [lamp("POINT", (sd*3.6, 6.1, 3.9), 170, (1, .42, .11), .15) for sd in (-1, 1)]; [cyl((sd*3.6, 6.3, 3.2), .16, .3, iron, r2=.22) for sd in (-1, 1)]
    grit = Spray(mat("grit", (.4, .36, .3), dirt=False), [(f0, (r.uniform(-2.7, 2.7), 7.7+r.uniform(-.2, .2), 4.95), (r.gauss(0, .1), r.gauss(0, .1), 0), r.uniform(.006, .03)) for f0 in range(6, N) for _ in range(16)], g=6, life=30); show, _ = cloud("smoke", .35, (.7, .62, .5)); Q = np.random.default_rng(4).random((90, 4)); c = cam((0, 0, 1), (0, 5, 1), 25, 7, 3.4)
    def tick(f):
        k = f/N; an = 1.12*(max(0, k-.14)/.86)**1.7; [setattr(e, "rotation_euler", (0, 0, -sd*an*1.0)) for sd, e in zip((1, -1), D_)] if False else None; D_[0].rotation_euler = (0, 0, an); D_[1].rotation_euler = (0, 0, -an); g_ = .05*math.sin(f*.55)
        for i, q in enumerate([a]+FN):
            sd = -1 if i % 2 == 0 else 1; dd = 2.2 if i < 2 else 1.55 if i < 4 else .95 if i < 6 else .5; e = D_[0 if sd < 0 else 1]; e.keyframe_insert("rotation_euler", frame=f); pp = e.location+Matrix.Rotation(-sd*an*(1 if True else 1), 3, "Z") @ V3(-sd*dd, -.82, 0); q.o.location = (pp.x, pp.y, 0); q.o.rotation_euler = (0, 0, math.pi-sd*an); w = math.sin(f*.3+i*1.3); q.pose(hip=(0, .84+.03*w, -.3), L=(-.2, 1.36, .56), R=(.2, 1.36, .56), lean=.62+.05*w, lf=(-.14, .06+max(0, w)*.05, -.3+.12*w), rf=(.14, .06+max(0, -w)*.05, -.78-.12*w), head=(0, .15))
        grit.tick(f); fr(f, src); t = (Q[:, 0]+f/70) % 1; show(np.stack([(Q[:, 1]-.5)*5, 7.4-t*2.4, .15+Q[:, 2]*.5], -1), .15+.4*t, f*.02); look(c, V3(lerp(-1.4, .3, k), lerp(1.4, .2, k), lerp(.8, 1.5, k)), V3(lerp(-.7, 0, k), 7.4, lerp(1.4, 2.2, k))); key(c, f, "location", "rotation_euler")
    blur(s, .2); run("p15", s, N, tick, screens=sc, who=lambda: a.o.matrix_world @ V3(0, 0, 1.5))

def p16_captain():
    """The captain: the only one who walks. The whole 12th Man Army opens a road of light for him."""
    s = reset(); sets.fort(); N = 118; [D.objects.remove(o) for o in list(s.objects) if o.type == "MESH" and (o.location-V3(0, 8.25, 2.1)).length < 1.7 and o.name.startswith("box")]; r = random.Random(16); a = Actor(number=16); rim(a.o, (0, 0, 1), 1.5); g = gem(1.5); L = lamp("POINT", (0, 0, 0), 85, STONE, .12); ar = Army([(sd*(1.05+j*.72+r.uniform(-.1, .1)), -1.4+i*.72+r.uniform(-.15, .15), 0, -sd*math.pi/2+.0) for i in range(12) for j in range(4) for sd in (-1, 1)], ("phone", "phone", "phone", "cheer"), light=9); FL_ = [Flag(1.6, 1.1, 3.1, seed=i, col=RED) for i in range(6)]; [setattr(q.root, "location", (sd*(2.6+i*.5), 3.2+i*1.3, 0)) for i in range(3) for sd, q in ((-1, FL_[i]), (1, FL_[i+3]))]; sc = [screen((sd*6, 5.9, 5.6), 2.5, 4.4) for sd in (-1, 1)]; fr = fires(); fo = [o for o in s.objects if "flame" in o.keys()]; src = [(o.location.x, o.location.y, o.location.z, .55) for o in fo]; [setattr(o, "hide_render", True) for o in fo]; c = cam((0, 0, 1), (0, 5, 1), 30, 6, 2.6); lamp("AREA", (0, 14, 4), 1800, (1, .7, .36), 3, (0, 4, 1)); em = Spray(glow("spk", (1, .5, .12), 30), [(f0, (r.uniform(-5, 5), r.uniform(1, 7), r.uniform(0, 1)), (r.gauss(0, .3), r.gauss(0, .3), r.uniform(.5, 1.4)), .007) for f0 in range(-40, N) for _ in range(4)], g=-.1, life=80)
    def tick(f):
        k = f/N; q = gait(f/24*.92); q.update(R=(.1, 1.18, .36), L=(-.12, 1.14, .36), lean=.0, head=(0, .02)); a.pose(**q); a.o.location = (0, lerp(7.4, 3.3, k), 0); m = (a.hand(1)+a.hand(-1))/2; g.location = m+V3(0, -.05, .13); L.location = m+V3(0, -.25, .2); g.rotation_euler = (0, 0, f*.03); ar.tick(f, .45); [z.tick(f) for z in FL_]; fr(f, src); em.tick(f); look(c, V3(lerp(.55, -.15, k), lerp(-1.6, -.4, k), lerp(.75, 1.35, k)), a.o.location+V3(0, 0, lerp(1.35, 1.35, k))); key(a.o, f); key(c, f, "location", "rotation_euler")
    blur(s, .2); run("p16", s, N, tick, screens=sc, who=lambda: a.o.matrix_world @ V3(0, 0, 1.6))

def a_lights():
    """The city goes dark. One phone comes on. Then ten thousand."""
    s = reset(); scans("Object", conc=("concrete_wall_006", 3), deck=("asphalt_02", 3)); hdri("qwantani_night_puresky", 20, .1); N = 120; r = random.Random(21); co = mat("conc", (.12, .115, .11), scale=1, bump=.4); ground(90, mat("deck", (.05, .05, .055), (.02, .02, .022), 5, (.06, .5), bump=.4, puddles=True), .01, at=(0, 30, 0)); wm = mat("wdark", (.01, .012, .016), rough=(.05, .15), bump=0, coat=1, dirt=False); sp_ = []; lit = {}
    for sd in (-1, 1):
        for i in range(8):
            h = r.choice((6.4, 9.6, 12.8, 9.6)); x = sd*(9+r.uniform(0, .6)); y = 4+i*8; box((x+sd*4, y, h/2), (8, 7.7, h), co)
            for z in np.arange(3.2, h+.1, 3.2):
                box((x-sd*.6, y, z), (1.3, 6.6, .14), co); [box((x-sd*1.2, y-3.2+j*.4, z+.5), (.03, .03, .9), wm) for j in range(17)] if i < 5 else None; box((x-sd*1.2, y, z+.96), (.05, 6.6, .05), wm); box((x-.02*sd, y, z+1.4), (.1, 5.6, 1.9), wm) if z < h-.5 else None; sp_ += [(x-sd*.75, y-2.9+j*.95+r.uniform(-.2, .2), z+.07, -sd*math.pi/2) for j in range(7) if r.random() < .75]
    sp_ += [(r.uniform(-7, 7), y, 0, r.uniform(-.4, .4)) for y in np.arange(7, 46, .55) for _ in range(5)]; ar = Army([(0, 5.2, 0, 0)]+sp_, ("phone", "phone", "phone", "phone"), light=5); al = [lamp("AREA", (0, 8+i*7, 5), 0, (.8, .9, 1), 9, (0, 8+i*7, 0)) for i in range(6)]; ar.I[0][0].location = (.1, 5.0, 0); c = cam((0, 0, 1), (0, 5, 1), 25, 5, 4); fog((0, 28, 6), (30, 62, 13), .012, .4); lamp("AREA", (-3, 3, 4), 26, (.5, .68, 1), 1.5, (0, 5, 1.4))
    def on(o, ph, f): d = math.hypot(o.location.x, o.location.y-5); return f > 14+(d*1.25+ph*13 if d > .5 else 0)
    def tick(f):
        k = f/N; ar.tick(f, .35+.5*k, lambda o, ph: on(o, ph, f)); look(c, V3(lerp(.7, -.4, k), lerp(1.6, -3.5, sm_(.12, 1, k)), lerp(1.55, 6.6, sm_(.15, 1, k))), V3(0, lerp(5, 16, sm_(.1, 1, k)), lerp(1.7, 2.4, k))); [setattr(l.data, "energy", 430*sm_(16+(3+i*7)*1.3, 30+(3+i*7)*1.3, f)) for i, l in enumerate(al)]; key(c, f, "location", "rotation_euler")
    run("a_lights", s, N, tick)

def a_block():
    """Forty autos, one road. The hunters' cars are not going anywhere."""
    s, W = expressway(speed=0); N = 86; r = random.Random(23); [D.objects.remove(o) for o in list(s.objects) if o.name.startswith("gan")]; base = [rickshaw((0, -900-20*i, 0), 0, b)[0] for i, b in enumerate(((.62, .33, .015), (.03, .22, .07)))]
    for i, b in enumerate(base):   # one mesh per auto, so a whole roadblock stays light
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ob_ = []
        for q in list(b.children):
            if q.type != "MESH": D.objects.remove(q); continue
            m = D.meshes.new_from_object(q.evaluated_get(dg)); m.transform(b.matrix_world.inverted() @ q.matrix_world); ob_.append(link(D.objects.new("j", m))); [D.objects.remove(z) for z in [q]]
        with bpy.context.temp_override(active_object=ob_[0], selected_editable_objects=ob_, object=ob_[0]): bpy.ops.object.join()
        ob_[0].parent = b
    def copy(k, p, a): e = link(D.objects.new("ac", None)); e.location = p; e.rotation_euler = (0, 0, a); [(lambda o: (setattr(o, "parent", e), setattr(o, "hide_render", q.type == "LIGHT")))(link(q.copy())) for q in base[k].children]; return e
    live = [(copy(i % 2, (0, 0, 0), 0), y, sd, 16+i*4) for i, (y, sd) in enumerate(((-4.4, 1), (4.4, -1), (-2.7, 1), (2.7, -1), (-1.0, 1), (.9, -1)))]; [copy(r.randrange(2), (21+j*3.4+r.uniform(-.3, .3), -4.8+i*1.62, 0), math.pi/2+math.pi+r.uniform(-.15, .15)) for j in range(4) for i in range(7)]; ar = Army([(19.6+j*3.4+r.uniform(-.6, .6), r.uniform(-5, 5), 0, -math.pi/2) for j in range(4) for _ in range(11)]+[(20.6+j*3.4, -4.8+i*1.62, 1.84, -math.pi/2) for j in range(3) for i in range(1, 7, 2)], ("cheer", "phone", "cheer", "phone")); fl = [Flag(1.7, 1.15, 3.2, seed=i) for i in range(5)]; [setattr(q.root, "location", (20.5+i, -4+i*2, 0)) or setattr(q.root, "rotation_euler", (0, 0, -math.pi/2)) for i, q in enumerate(fl)]
    blk = mat("blk", (.015, .02, .028), rough=(.14, .24), metal=.6, bump=0, coat=1, dirt=False); cs = [car((0, 0, 0), blk, math.pi) for _ in range(2)]; lamp("AREA", (13, 3, 7), 2200, (1, .75, .45), 5, (20, 0, 1)); lamp("AREA", (27, 0, 9), 2600, (1, .6, .3), 7, (18, 0, 0)); lamp("AREA", (5, -5, 5), 1100, (.5, .7, 1), 3, (12, 0, 0)); c = cam((0, 0, 1), (5, 0, 1), 27, 9, 4)
    for o in cs:
        for sd in (-1, 1): l = lamp("SPOT", (0, 0, 0), 1500, (.85, .93, 1), .08, None, angle=50, blend=.6); l.parent = o; l.location = (-2.35, sd*.6, .74); l.rotation_euler = (math.pi/2-.08, 0, math.pi/2)
    show, _ = cloud("smoke", .4, (.75, .72, .7)); Q = np.random.default_rng(2).random((260, 4)); X = lambda f, d: lerp(-24, 12.6, 1-(1-min(1, max(0, f-d)/50))**2.4)
    def tick(f):
        k = f/N
        for e, y, sd, t0 in live: u = 1-(1-sm_(t0-18, t0+8, f))**1.5; e.location = (17.4+(1-u)*1.5, lerp(y+sd*-13, y, u), 0); e.rotation_euler = (0, .07*math.sin(f*.8)*(1-u), (0 if sd < 0 else math.pi)+.5*(1-u)); key(e, f, "location", "rotation_euler")
        for i, (o, y0, y1, a1) in enumerate(((cs[0], -1.8, -2.2, .5), (cs[1], 1.6, 2.4, -.62))): x = X(f, i*7)-i*2.2; u = sm_(24, 54, f-i*7); o.location = (x, lerp(y0, y1, u), 0); o.rotation_euler = (0, .05*u*(1-sm_(54, 66, f-i*7)), math.pi+a1*u); key(o, f, "location", "rotation_euler")
        born = 20+Q[:, 0]*36; t = (f-born)/24; ok = (t > 0) & (t < 2); show(np.array([[X(b, 0)-1.6+q[1]*2, -2+q[2]*4, .15+q[3]*tt*.9] for b, q, tt in zip(born[ok], Q[ok], t[ok])]).reshape(-1, 3), .15+t[ok]*.42, f*.02); ar.tick(f, 1.2*sm_(.4, .8, k)+.3); [q.tick(f) for q in fl]; look(c, V3(lerp(4.5, 6.5, k), lerp(-3.8, -2.9, k), lerp(.6, 1.9, k)), V3(lerp(9, 17, sm_(0, .7, k)), 0, lerp(.8, 1.4, k))); key(c, f, "location", "rotation_euler")
    blur(s, .35); run("a_block", s, N, tick)

def a_cup():
    """Last year: gold rain, one cup, everybody's hands."""
    s = reset(); scans("Object", deck=("asphalt_02", 3)); hdri("moonless_golf", 20, .05); N = 120; r = random.Random(41); ground(80, mat("deck", (.05, .05, .055), (.02, .02, .022), 5, (.05, .4), bump=.4, puddles=True), .01, at=(0, 10, 0)); gold = mat("cup", (1, .62, .2), (.95, .5, .13), 3, (.08, .2), 1, .02, dirt=False)
    pr = [(.0, 0), (.17, 0), (.18, .03), (.11, .06), (.05, .1), (.035, .2), (.05, .25), (.12, .32), (.17, .44), (.185, .6), (.2, .68), (.185, .68), (.165, .6), (.14, .46), (.0, .36)]; n = 48; cv = [(x*math.cos(k*math.tau/n), x*math.sin(k*math.tau/n), z) for x, z in pr for k in range(n)]; cup = mesh("cup", cv, [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(len(pr)-1) for k in range(n)], gold, smooth=True)
    for sd in (-1, 1): bpy.ops.mesh.primitive_torus_add(major_radius=.12, minor_radius=.014, major_segments=40, location=(sd*.24, 0, .5), rotation=(math.pi/2, 0, 0)); h = bpy.context.object; h.scale = (.8, 1.2, 1); h.data.materials.append(gold); h.parent = cup
    P = [(Actor((x, y, .75), a, number=k), x) for k, (x, y, a) in enumerate(((0, 5, 0), (-.75, 5.1, .2), (.78, 5.15, -.25), (-1.5, 5.5, .3), (1.55, 5.5, -.3), (-2.3, 5.9, .4), (2.3, 5.9, -.4), (-.4, 6.0, 0), (.45, 6.0, 0)), 1)]; box((0, 5.6, .36), (7, 2.6, .75), mat("stage", (.02, .024, .06), rough=(.15, .35), dirt=False), bevel=.03)
    ar = Army([(r.uniform(-7, 7), r.uniform(-1.6, 3.4), 0, math.pi) for _ in range(46)]+[(-19+i*.62+r.uniform(-.15, .15), 11+j*1.15, 1.2+j*.72, 0) for j in range(12) for i in range(62) if r.random() < .8], ("cheer", "phone", "cheer", "clap")); fl = [Flag(1.7, 1.1, 2.7, seed=i) for i in range(5)]
    for i, q in enumerate(fl): q.root.location = ((-3.4, 3.2, -5.2, 5.4, 1.6)[i], (3.4, 3.0, 8.5, 8.2, 9.5)[i], .6)
    cols = [glow("cf%d" % i, c, 1.1) for i, c in enumerate(((1, .62, .2), (.05, .08, .4), (.9, .1, .04)))]; CF = []
    for m in cols:
        for k in range(230): o = box((0, 0, 0), (.035, .055, .001), m) if k < 1 else link(D.objects.new("cf", CF[-1][0].data)); CF.append((o, r.uniform(-6, 6), r.uniform(-1, 11), r.uniform(0, 7), r.uniform(.7, 1.3), r.uniform(0, 6)))
    for i in range(7): x = -9+i*3; lamp("SPOT", (x, 15, 12.5), 5200, ((1, .72, .36), (.55, .68, 1))[i % 2], .15, (x*.25, 4, 1.5), angle=22, blend=.4); box((x, 26, 12.6), (1.6, .2, .9), glow("fl%d" % i, ((1, .8, .5), (.75, .85, 1))[i % 2], 26))
    lamp("AREA", (-3, -2, 6), 620, (1, .8, .56), 3, (0, 5, 2)); lamp("AREA", (4, 0, 5), 260, (.5, .65, 1), 2, (0, 5, 2)); [box((0, 11.1+j*1.15, .6+j*.36), (44, 1.15, 1.2+j*.72), D.materials["stage"]) for j in range(12)]; lamp("AREA", (0, 4, 13), 1100, (1, .84, .66), 12, (0, 17, 5)); fog((0, 12, 6), (44, 30, 14), .0012, .5); c = cam((0, 0, 1), (0, 5, 2.6), 40, 5, 3)
    def tick(f):
        k = f/N; b = abs(math.sin(f/24*math.tau*.8)); ar.tick(f, 1.1); [q.tick(f) for q in fl]
        for i, (a, x) in enumerate(P):
            q = f/24*math.tau*.8+i*1.3; w = abs(math.sin(q))
            if i == 0: a.pose(hip=(0, .93+.03*b, 0), L=(-.17, 1.98+.06*b, .12), R=(.17, 1.98+.06*b, .12), lean=-.08, head=(0, -.35)); cup.location = a.o.location+Vector((0, -.12, 1.96+.06*b)); cup.rotation_euler = (.12*math.sin(q*.5), 0, f*.01)
            elif i % 2: a.pose(hip=(0, .93+.04*w, 0), L=(-.3, 1.5, .2) if x > 0 else (-.45, 2.0+.1*w, .1), R=(.3, 1.5, .2) if x < 0 else (.45, 2.0+.1*w, .1), lean=-.04, head=(.3*(1 if x < 0 else -1), -.2))
            else: a.pose(hip=(0, .93+.04*w, 0), L=(-.42, 1.95+.12*w, .1), R=(.42, 1.95+.12*w, .1), lean=-.05, head=(0, -.25))
        for o, x, y, z0, v, p in CF: t = f/24; z = (z0-t*v*.9) % 7; o.location = (x+.25*math.sin(t*2+p), y+.2*math.cos(t*1.7+p), z); o.rotation_euler = (t*5*v+p, t*3+p, p)
        look(c, V3(lerp(-1.9, 1.3, k), lerp(-1.4, -.3, k), lerp(1.9, 2.3, k)), V3(0, 5, lerp(2.55, 2.85, k)))
    run("a_cup", s, N, tick, who=lambda: P[0][0].o.matrix_world @ V3(0, 0, 1.6))
def a_roar():
    """Dawn. Everyone who carried it, and everyone who carried them."""
    s = reset(); sets.fort(); hdri("kiara_1_dawn", 190, .55); N = 120; r = random.Random(29); box((0, 6.7, .74), (9.6, 1.9, 1.5), D.materials["stone"], bevel=.05); [D.objects.remove(o) for o in list(s.objects) if o.name.startswith(("tree", "leaves"))]; [D.objects.remove(o) for o in list(s.objects) if "fog" in o.keys() or o.type == "MESH" and (o.location-V3(0, 8.25, 2.1)).length < 1.7 and o.name.startswith("box")]; fog((0, 8, 4), (30, 26, 9), .006, .5, (1, .85, .7)); A_ = [Actor((-3.9+i*.52, 6.2+(i % 2)*.35, 1.5), 0, number=i+1) for i in range(16)]; ar = Army([(r.uniform(-7, 7), r.uniform(1.2, 5.0), 0, math.pi) for _ in range(120)]+[(x*.8, 8, 6.2, 0) for x in range(-9, 10)], ("cheer", "cheer", "clap", "phone"), light=2); fl = [Flag(1.9, 1.3, 3.6, seed=i, col=RED if i % 3 else (.7, .36, .04)) for i in range(16)]; [setattr(q.root, "location", (r.choice((-1, 1))*r.uniform(3.6, 8), r.uniform(2.5, 7.2), 0)) if i < 11 else setattr(q.root, "location", (-7+(i-11)*3.4, 8, 6.4)) for i, q in enumerate(fl)]; fo = [o for o in s.objects if "flame" in o.keys()]; [setattr(o, "hide_render", True) for o in fo]; lamp("SUN", (0, 0, 9), 3.2, (1, .66, .36), .03, (7, 6, 5.5)); sc = [screen((sd*6, 5.9, 5.6), 2.5, 4.4) for sd in (-1, 1)]; cf = [Spray(_memo("cf%d" % i, lambda: mat("cf%d" % i, cc, rough=(.4, .6), bump=0, dirt=False)), [(f0, (r.uniform(-8, 8), r.uniform(1, 8), 9), (r.gauss(0, .5), r.gauss(0, .5), -.6), .022) for f0 in range(-60, N) for _ in range(5)], g=.25, life=110, drag=.3) for i, cc in enumerate((RED, (.85, .5, .08)))]; g = gem(1.6); lamp("AREA", (-2, -3, 5), 700, (1, .8, .58), 3, (0, 6.4, 2.4)); c = cam((0, 0, 1), (0, 5, 1), 26, 8, 5)
    def tick(f):
        k = f/N
        for i, a in enumerate(A_): b = abs(math.sin(f*.27+i*.9)); (a.pose(hip=(0, .94+.02*b, 0), L=(-.52, 1.5, .02), R=(.52, 1.5, .02), head=(0, -.1), side=.05*math.sin(f*.2)) if i not in (7, 8) else a.pose(hip=(0, .94, 0), L=(-.1, 2.05+.05*b, .14), R=(.1, 2.05+.05*b, .14), head=(0, -.3)))
        g.location = (A_[7].o.location+A_[8].o.location)/2+V3(0, -.15, 2.28); ar.tick(f, 1.4); [q.tick(f) for q in fl]; [q.tick(f) for q in cf]; look(c, V3(lerp(-3.4, 2.2, k), lerp(-2.4, -4.6, k), lerp(2.3, 4.4, k)), V3(0, 6.6, lerp(2.5, 3.1, k))); key(c, f, "location", "rotation_euler")
    blur(s, .2); run("a_roar", s, N, tick, screens=sc)
if __name__ == "__main__":
    ALL = {k: f for k, f in globals().items() if k[:3] in [f"p{i:02d}" for i in range(1, 17)] or k[:2] == "a_"}; pick = [q for q in sys.argv[1:] if q[0] != "-"]
    for k, f in ALL.items():
        if not pick or any(k.startswith(q) for q in pick): f()
