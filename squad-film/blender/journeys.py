"""Longer ray-traced shots with a moving camera.  -> build/seq/{bridge,forest,fort}/####.jpg
bridge: Voronoi fracture + Bullet rigid bodies + simulated fire and dust.  forest: a light carried through fractal trees.
fort: a drone scan: point cloud, then the mesh through those points, then the finished stone.   --test renders a few small frames."""
import sys, time; from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from kit import *; import sets; from render_sets import setup; from physics import cam, frames, hotmat, blur, ROOT, test
from PIL import Image
def aim(o, at): o.rotation_euler = (Vector(at)-o.location).to_track_quat("-Z", "Y").to_euler()
def path(c, keys, f0=1):
    """camera path: [(frame, loc, at)], smooth"""
    last = None
    for f, loc, at in keys:
        c.location = loc; q = (Vector(at)-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        if last: q.make_compatible(last)
        c.rotation_euler = q; last = q.copy(); c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
def shatter(o, n, hot, seed=1, gap=.004):
    """Voronoi fracture of any convex block."""
    r = random.Random(seed); src = o.data.copy(); src.transform(o.matrix_basis); co = np.array([v.co for v in src.vertices]); lo, hi = co.min(0), co.max(0); pts = [Vector([r.uniform(a, b) for a, b in zip(lo, hi)]) for _ in range(n)]; out = []
    for i, p in enumerate(pts):
        bm = bmesh.new(); bm.from_mesh(src)
        for j, q in enumerate(pts):
            if i == j: continue
            g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(p+q)/2-(q-p).normalized()*gap, plane_no=(q-p), clear_outer=True); e = [x for x in g["geom_cut"] if isinstance(x, bmesh.types.BMEdge)]
            if e:
                for x in bmesh.ops.holes_fill(bm, edges=e)["faces"]: x.material_index = 1
        if len(bm.verts) < 4: bm.free(); continue
        m = D.meshes.new("pc"); bm.to_mesh(m); bm.free(); m.materials.append(src.materials[0]); m.materials.append(hot); q = link(D.objects.new("pc", m)); c = sum((v.co for v in m.vertices), Vector())/len(m.vertices); m.transform(Matrix.Translation(-c)); q.location = c; out.append(q)
    D.objects.remove(o); return out

def bridge():
    s = reset(); scans("Object", stone=("medieval_blocks_03", 2.4), steel=("rusty_metal_02", 1.5, .6), hot=("rock_boulder_dry", 1.4)); hdri("night", 200, .22); r = random.Random(6); sm, ms = sets.stone(); hot, amp = hotmat(2.2); st = mat("steel", (.2, .2, .22), (.16, .07, .03), 3, (.35, .7), .7, .3); N = 72
    water = mat("water", (.004, .008, .012), rough=(.03, .09), bump=.55, scale=.9, dirt=False); fl = box((0, 0, -.5), (400, 400, 1), water)
    for sd in (-1, 1): g = ground(70, ms, 7, 120, (sd*58, 10, -1.5), .06)
    H = 8.2; act, still = [], []
    for i in range(-5, 6):                       # piers and arches
        x = i*8; near = abs(i) <= 1
        blk = [box((x, 0, 1.3*k+.65), (2.0-.05*k, 3.4, 1.27), sm) for k in range(5)]+[box((x, 0, 7.05), (3.0, 3.6, 1.1), sm)]
        for k, b in enumerate(blk): (act.extend(shatter(b, 7 if i == 0 else 4, hot, i*31+k)) if near else still.append(b))
        d = [box((x+4+q*2-1, 0, H-.25), (1.98, 3.8, .7), sm) for q in (-1, 0, 1, 2)]
        for k, b in enumerate(d): (act.extend(shatter(b, 5, hot, i*17+k+99)) if -2 <= i <= 1 else still.append(b))
        for sd in (-1, 1):
            for q in range(4): b = box((x+1+q*2, sd*1.75, H+.45), (.1, .1, .8), st); (act if -2 <= i <= 1 else still).append(b)
            b = box((x+4, sd*1.75, H+.85), (7.9, .09, .09), st); (act if -2 <= i <= 1 else still).append(b)
    for i in range(-5, 6):
        if abs(i) > 1: cyl((i*8, -1.75, H+2), .06, 3, st, n=8); box((i*8, -1.75, H+3.5), (.3, .3, .3), glow("lp%d" % i, (1, .6, .25), 30)); lamp("POINT", (i*8, -2.1, H+3.4), 260, (1, .6, .25), .2)
    s.frame_start = 1; s.frame_end = N+4; bpy.context.view_layer.objects.active = fl; bpy.ops.rigidbody.world_add(); w = s.rigidbody_world; w.collection = D.collections.new("rb"); w.point_cache.frame_end = N+4; w.substeps_per_frame = 12; w.time_scale = .85
    for o in act:
        w.collection.objects.link(o); k = o.rigid_body; k.type = "ACTIVE"; k.collision_shape = "CONVEX_HULL"; k.use_margin = True; k.collision_margin = .004; k.mass = 5; k.friction = .6; k.restitution = .05
        p = o.location.copy(); d = p-Vector((0, 0, 4.6)); far = d.length; rel = int(10+far*1.5+r.uniform(0, 3)); k.kinematic = True; k.keyframe_insert("kinematic", frame=1); k.keyframe_insert("kinematic", frame=rel); k.kinematic = False; k.keyframe_insert("kinematic", frame=rel+1)
        push = .34*math.exp(-far/4.5); v = d.normalized()*push*r.uniform(.5, 1.3)+Vector((0, -push*.45*r.random(), push*r.uniform(.1, .9))); o.keyframe_insert("location", frame=rel-3); o.keyframe_insert("rotation_euler", frame=rel-3); o.location = p+v*3; o.rotation_euler = [a+r.uniform(-1, 1)*push*.8 for a in o.rotation_euler]; o.keyframe_insert("location", frame=rel); o.keyframe_insert("rotation_euler", frame=rel)
    bed = box((0, 0, -7), (120, 60, 1)); bed.hide_render = True; w.collection.objects.link(bed); bed.rigid_body.type = "PASSIVE"; bed.rigid_body.collision_shape = "BOX"   # the river bed: rubble sinks out of sight
    amp.default_value = 0; amp.keyframe_insert("default_value", frame=8); amp.default_value = 11; amp.keyframe_insert("default_value", frame=11); amp.default_value = 1.4; amp.keyframe_insert("default_value", frame=48)
    L = lamp("POINT", (0, -2.6, 5), 0, (1, .46, .14), 1.2).data
    for f, e in ((8, 0), (10, 26000), (16, 15000), (34, 6500), (N, 2600)): L.energy = e; L.keyframe_insert("energy", frame=f)
    # fire and dust, simulated
    from dust import Fluid, cloud
    t0 = time.time(); F = Fluid((-17, -8, 0), (17, 8, 21)); sim = {}
    for f in range(1, N+1):
        if 9 <= f <= 13: F.push((0, 0, 4.8), 1.7, (0, -1.2, 1.5), 2.6, 5.5); F.emit("f", (0, 0, 4.8), 1.5, 520); F.emit("d", (0, 0, 4.8), 1.9, 160)
        for x, z, f0 in ((-7, 7, 15), (7, 7, 15), (-3.6, 7.6, 12), (3.6, 7.6, 12)):
            if f0 <= f < f0+7: F.push((x, 0, z), 1.1, (0, -.5, -.6), .15, 1.6); F.emit("d", (x, 0, z), 1.0, 90)
        for x, f0 in ((0, 24), (-4, 30), (4.4, 31), (-7.6, 36), (7.6, 37)):
            if f0 <= f < f0+15: F.push((x, 0, .7), 1.3, (0, -.6, 1.0), .35, 2.0); F.emit("d", (x, -.2, .6), 1.4, 85)
        sim[f] = F.step()
    dust, _ = cloud("dust", 1.0, (.5, .43, .37)); fire, fm = cloud("fire", .9, (.12, .1, .09), 7, .13, 1.5)
    rec = {o: [] for o in act}
    for f in range(1, N+3): s.frame_set(f); [q.append(o.matrix_world.copy()) for o, q in rec.items()]
    bpy.ops.rigidbody.world_remove()          # keep the result as plain keyframes so nothing can reset it
    for o, q in rec.items():
        o.animation_data_clear(); o.rotation_mode = "QUATERNION"; last = None
        for f, m in enumerate(q, 1):
            l, a, _ = m.decompose()
            if last and a.dot(last) < 0: a.negate()
            last = a.copy(); o.location, o.rotation_quaternion = l, a; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
    print(f"simulated {len(act)} pieces, {sum(len(q[0]) for q in sim[N].values())} dust and fire particles in {time.time()-t0:.0f}s", flush=True)
    lamp("SUN", (0, 0, 9), 1.1, (.5, .68, 1), .01, (6, 9, 0)); lamp("AREA", (-30, 60, 40), 60000, (.5, .7, 1), 16, (0, 0, 4))
    setup(s, *((640, 272, 10) if test else (1024, 436, 10))); s.cycles.max_bounces = 3; s.cycles.volume_max_steps = 128; blur(s); c = cam((-7, -25, 2.2), (0, 0, 5.4), 32, 25, 8); path(c, [(1, (-7, -25, 2.2), (0, 0, 5.4)), (N, (-4.6, -21.5, 1.5), (0, 0, 5.0))])
    for f in (6, 13, 22, 36, 64) if test else range(1, N+1):
        (p, a), (q, e) = sim[f]["d"], sim[f]["f"]; dust(p, np.minimum(.34+a*.009, .8), f*.02); fire(q, np.minimum(.3+e*.02, .62)*np.clip((28-e)/12, .3, 1), f*.05); frames("bridge" + ("_t" if test else ""), (f,), s)

def forest():
    """One small light between the trees."""
    s = reset(); sets.forest(); N = 121
    for o in list(s.objects):
        if "flame" in o.keys() or (o.type == "LIGHT" and o.data.type == "POINT"): D.objects.remove(o)
    lf = D.materials["leaf"]; bk = D.materials["bark"]; [tree(p, h, sd, bk, lf, 7, ln) for p, h, sd, ln in (((-1.9, 2.6, -.1), 6.5, 61, .1), ((2.4, 3.3, -.1), 7.5, 63, -.1))]
    b = cyl((0, 0, 0), .05, .1, glow("gem", (1, .36, .06), 11), n=8, r2=.03); L = lamp("POINT", (0, 0, 0), 330, (1, .43, .11), .12); L.parent = b; L.location = (0, 0, .12)
    for i in range(0, 121, 5): k = i/120; b.location = (-4.4+8.2*k+.5*math.sin(k*9), 6.4+3.2*math.sin(k*3.4), 1.12+.1*abs(math.sin(i*.42))); b.keyframe_insert("location", frame=i+1)
    c = cam((-3.4, -1.2, .5), (-3.6, 6, 1.3), 27, 7.5, 3.2); path(c, [(1, (-3.3, -1.0, .45), (-3.4, 6.5, 1.5)), (60, (-1.2, -.2, .8), (.2, 8.0, 1.9)), (N, (1.0, .5, 1.5), (3.1, 8.5, 2.9))])
    setup(s, *((640, 272, 10) if test else (1024, 436, 10))); s.cycles.max_bounces = 3; s.cycles.transparent_max_bounces = 8; frames("forest" + ("_t" if test else ""), (1, 60, 110) if test else range(1, N+1, 2), s)

def fort():
    s = reset(); sets.fort(); N = 145; c = cam((9, -6, 9), (0, 7, 2), 24, 14, 11); path(c, [(1, (10.5, -7.5, 9.5), (0, 7.5, 2.2)), (72, (3.5, -9.5, 5.2), (0, 7.5, 2.4)), (N, (-1.2, -4.6, 1.9), (0, 7.8, 2.3))]); W_, H_ = (640, 272) if test else (1024, 436); d = ROOT/"build/seq"/("fort" + ("_t" if test else "")); d.mkdir(parents=True, exist_ok=True)
    for o in s.objects:
        if "flame" in o.keys(): o.hide_render = True; box(tuple(o.location+Vector((0, 0, .1))), (.3, .3, .16), glow("fld%.1f" % o.location.x, (1, .8, .55), 22), bevel=.02)   # floodlights, no open fire
    dg = bpy.context.evaluated_depsgraph_get(); r = np.random.default_rng(3); P, Nn, E0, E1, En = [], [], [], [], []
    for o in list(s.objects):   # the scan: real surface points and real edges of the real model
        if o.type not in ("MESH", "CURVE") or "fog" in o.keys(): continue
        m = o.evaluated_get(dg).to_mesh(); n = len(m.vertices)
        if not n: continue
        co = np.empty(n*3, "f4"); m.vertices.foreach_get("co", co); no = np.empty(n*3, "f4"); m.vertices.foreach_get("normal", no); mw = np.array(o.matrix_world); v = co.reshape(-1, 3)@mw[:3, :3].T+mw[:3, 3]; no = no.reshape(-1, 3)@mw[:3, :3].T
        ne = len(m.edges); e = np.empty(ne*2, "i4"); m.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); ok = np.abs(v[:, 0]) < 16
        kp = r.random(n) < min(1, 90000/n); kp &= ok; P.append(v[kp]); Nn.append(no[kp]); ke = r.random(ne) < min(1, 200000/max(1, ne)); ke &= ok[e[:, 0]]; E0.append(v[e[ke, 0]]); E1.append(v[e[ke, 1]]); En.append(no[e[ke, 0]])
    P, Nn, E0, E1, En = map(np.concatenate, (P, Nn, E0, E1, En)); keep = r.permutation(len(P))[:700000]; P, Nn = P[keep], Nn[keep]; q0 = r.random(len(P)); print("scan", len(P), "points", len(E0), "edges", flush=True)
    sun = np.array([.5, -.6, .62]); shade = np.clip((Nn/np.maximum(1e-6, np.linalg.norm(Nn, axis=1, keepdims=True)))@sun, 0, 1)*.85+.15
    es = np.clip((En/np.maximum(1e-6, np.linalg.norm(En, axis=1, keepdims=True)))@sun, 0, 1)*.85+.12
    def proj(X, M, f): Y = X@M[:3, :3].T+M[:3, 3]; z = -Y[:, 2]; k = f/np.maximum(z, .01); return W_/2+Y[:, 0]*k, H_/2-Y[:, 1]*k, z
    def layer(f, scan):
        """scan 0..1 points appear, 1..2 mesh appears; returns picture and depth"""
        s.frame_set(f); M = np.array(c.matrix_world.inverted()); fl = c.data.lens/36*W_; x, y, z = proj(P, M, fl); img = np.zeros((H_*W_, 3), "f4"); ok = (z > .3) & (x >= 0) & (x < W_) & (y >= 0) & (y < H_); X, Y, Z = x[ok].astype(int), y[ok].astype(int), z[ok]; h, w = H_//4, W_//4; zb = np.full(h*w, 1e9, "f4"); np.minimum.at(zb, np.minimum(Y//4, h-1)*w+np.minimum(X//4, w-1), Z.astype("f4"))
        front = Z < zb[np.minimum(Y//4, h-1)*w+np.minimum(X//4, w-1)]*1.06+.12; dist = np.linalg.norm(P[ok][:, :2]-np.array([0, 7]), axis=1); on = np.clip(scan*20-dist-q0[ok]*2, 0, 1); hot_ = np.exp(-np.abs(scan*20-dist-1)*1.2)*(scan < 1.1); a = shade[ok]*on*front*np.clip(17/Z, .3, 1.3)
        col = a[:, None]*np.array([.12, .5, .68])*(1-np.clip(scan-1, 0, 1)*.5)[..., None] if np.ndim(scan) else a[:, None]*np.array([.12, .5, .68])*(1-min(1, max(0, scan-1))*.55); np.add.at(img, Y*W_+X, col+(hot_*on*front)[:, None]*np.array([.7, 1, 1])*.8)
        if scan > 1:
            for k in np.linspace(0, 1, 6):
                x, y, z = proj(E0+(E1-E0)*k, M, fl); ok = (z > .3) & (x >= 0) & (x < W_) & (y >= 0) & (y < H_); X, Y, Z = x[ok].astype(int), y[ok].astype(int), z[ok]; fr = Z < zb[np.minimum(Y//4, h-1)*w+np.minimum(X//4, w-1)]*1.04+.08; Q = E0[ok]; dd = np.linalg.norm(Q[:, :2]-np.array([0, 7]), axis=1); on = np.clip((scan-1)*20-dd, 0, 1)*fr; np.maximum.at(img, Y*W_+X, (on*es[ok])[:, None]*np.array([.13, .7, .82])*np.clip(11/Z, .25, 1)[:, None])
        q_ = zb.reshape(h, w).copy(); from scipy.ndimage import grey_closing, minimum_filter; far = q_ > 1e8; q_ = np.where(far, minimum_filter(q_, 7), q_); q_[q_ > 1e8] = 60; zb = q_; return 1-np.exp(-img.reshape(H_, W_, 3)*1.5), np.array(Image.fromarray(zb.reshape(h, w)).resize((W_, H_), Image.BILINEAR))
    setup(s, W_, H_, 10); s.cycles.max_bounces = 3; F0 = 74; rgb = {}; fs = (110, 145) if test else range(F0, N+1, 2); frames("fort_r" + ("_t" if test else ""), fs, s)
    src = ROOT/"build/seq"/("fort_r" + ("_t" if test else "")); 
    if not test:
        import subprocess; tmp = src/"i"; tmp.mkdir(exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "12", "-pattern_type", "glob", "-i", str(src/"0*.jpg"), "-vf", "minterpolate=fps=24:mi_mode=mci", "-q:v", "2", str(tmp/"%04d.jpg")], check=True)
    for f in ((14, 40, 62, 84, 110, 145) if test else range(1, N+1)):
        im, z = layer(f, .06+min(1, f/44)*.94+min(1, max(0, (f-46)/26))*1.0)
        if f > F0:
            p = src/f"{f:04d}.jpg" if test else src/"i"/f"{min(len(list((src/'i').glob('*.jpg'))), f-F0+1):04d}.jpg"
            if p.exists(): st_ = np.asarray(Image.open(p)).astype("f4")/255; wf = 3+(min(1, (f-F0)/46)**1.6)*48; a = np.maximum(np.clip((wf-z)/.5, 0, 1), np.clip((f-F0-34)/14, 0, 1))[..., None]; edge = np.exp(-np.abs(wf-z)*1.6)[..., None]*(f < F0+46); im = im*(1-a)+st_*a+edge*np.array([.2, .75, .9])*.7
        Image.fromarray((np.clip(im, 0, 1)*255).astype("u1")).save(d/f"{f:04d}.jpg", quality=94); 
    print("fort done", flush=True)
if __name__ == "__main__":
    ALL = dict(bridge=bridge, forest=forest, fort=fort); [f() for n, f in ALL.items() if n in sys.argv or not set(ALL) & set(sys.argv)]
