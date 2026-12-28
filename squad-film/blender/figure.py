"""The running figure: one hooded body, voxel-remeshed from simple forms, with a skeleton and smooth skin weights.
-> build/figure.json. Always faceless, never one of the real people."""
import sys, json; from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from kit import *
ROOT = Path(__file__).resolve().parent.parent; s = reset(); A, L = .75, .2; parts = []
def ball(p, r, sc=(1, 1, 1)): bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=r, location=p); o = bpy.context.object; o.scale = sc; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); parts.append(o)
def loft(rings, n=46):   # smooth stack: rings are (y, z, rx, rz)
    R_ = np.array(rings); ys = np.linspace(R_[0, 0], R_[-1, 0], n); [ball((0, y, np.interp(y, R_[:, 0], R_[:, 1])), 1, (np.interp(y, R_[:, 0], R_[:, 2]), .035, np.interp(y, R_[:, 0], R_[:, 3]))) for y in ys]
def limb(a, b, r1, r2, n=16, flat=1.): a, b = Vector(a), Vector(b); [ball(a.lerp(b, i/(n-1)), r1+(r2-r1)*i/(n-1), (1, 1, flat)) for i in range(n)]
# same joints as rig() in engine/shots.js: y up, z forward
hip, spine, head = Vector((0, .95, 0)), Vector((0, .97, 0)), Vector((0, 1.57, 0)); B = dict(hip=(hip, hip+Vector((0, .06, 0))), spine=(spine+Vector((0, .1, 0)), spine+Vector((0, .5, 0))), head=(head+Vector((0, .02, 0)), head+Vector((0, .26, 0))))
loft([(.76, 0, .188, .15), (.84, 0, .196, .16), (.96, 0, .186, .15), (1.08, 0, .186, .146), (1.22, 0, .196, .15), (1.36, 0, .2, .145), (1.43, 0, .178, .122), (1.5, -.005, .115, .09)])
limb((0, 1.46, -.005), (0, 1.6, .01), .075, .062, 5); ball((0, 1.7, .012), .108, (.92, 1.18, 1.02))
loft([(1.5, -.03, .15, .125), (1.58, -.03, .138, .125), (1.70, -.022, .134, .137), (1.78, -.02, .118, .13), (1.84, -.045, .08, .095)], 30)   # hood
ball((0, 1.5, -.07), 1, (.15, .05, .1)); q = box((0, 1.24, -.16), (.25, .36, .14)); parts.append(q)          # collar, small pack
for sd in (-1, 1):
    a = Vector((sd*.21, 1.47, 0)); d = Vector((sd*math.sin(A), -math.cos(A), 0)); e = a+d*.29; h = e+d*.27; limb(a-d*.03, e, .076, .068); limb(e, h, .068, .05); ball(h+d*.045, .05, (.8, 1.1, 1.1)); ball(a, .072)
    l = Vector((sd*.09, .92, 0)); d2 = Vector((sd*math.sin(L), -math.cos(L), 0)); k = l+d2*.44; f = k+d2*.42; limb(l, k, .115, .092); limb(k, f, .092, .074); limb(f+d2*.03+Vector((0, 0, -.03)), f+d2*.045+Vector((0, 0, .17)), .056, .044, 7); ball(k+Vector((0, 0, .008)), .092)
    B[f"arm{sd}"] = (a, e); B[f"elb{sd}"] = (e, h+d*.08); B[f"leg{sd}"] = (l, k); B[f"kne{sd}"] = (k, f+d2*.04)
o = join(parts); q = o.modifiers.new("vox", "REMESH"); q.mode = "VOXEL"; q.voxel_size = .014; q = o.modifiers.new("sm", "SMOOTH"); q.factor = .5; q.iterations = 14
t = D.textures.new("folds", "CLOUDS"); t.noise_scale = .13; t.noise_depth = 2; q = o.modifiers.new("folds", "DISPLACE"); q.texture = t; q.strength = .03; q.mid_level = .5; q = o.modifiers.new("dec", "DECIMATE"); q.ratio = .28; q = o.modifiers.new("tri", "TRIANGULATE")
m = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V = np.array([v.co for v in m.vertices]); N = np.array([v.normal for v in m.vertices]); F = np.array([p.vertices[:] for p in m.polygons])
names = list(B); W = np.zeros((len(V), len(names)))
for j, n in enumerate(names):
    a, b = (np.array(x) for x in B[n]); ab = b-a; k = np.clip((V-a)@ab/(ab@ab), 0, 1); d = np.linalg.norm(V-(a+k[:, None]*ab), axis=1); sg = .055 if n[:3] in ("arm", "elb", "leg", "kne") else .1; W[:, j] = np.exp(-(np.maximum(0, d-(0 if n[:3] in ("arm", "elb", "leg", "kne") else .07))/sg)**2)+1e-9
    if n.endswith("1"): W[:, j] *= np.where(V[:, 0]*(-1 if n.endswith("-1") else 1) < -.005, 1e-3, 1)
W[:, names.index("spine")] *= np.where(V[:, 1] < .95, .2, 1); ix = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, ix, 1); w /= w.sum(1, keepdims=True)
json.dump(dict(bones=names, arm=A, leg=L, pos=V.round(4).ravel().tolist(), nrm=N.round(3).ravel().tolist(), idx=F.ravel().tolist(), si=ix.ravel().tolist(), sw=w.round(3).ravel().tolist()), open(ROOT/"build/figure.json", "w"), separators=(",", ":")); print("figure", len(V), "vertices", len(F), "faces")
