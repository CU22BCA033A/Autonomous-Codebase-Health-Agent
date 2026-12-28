"""Real clothing for the stunt cast and the 12th Man Army. Source: Microsoft Rocketbox avatars (MIT licence), photographed cloth.
The players wear the team's own jersey, taken from cast/brand/jersey_front.png and printed over the folds of the cloth; hooded, masked, gloved: never anyone's face.
  .venv-blender/bin/python blender/people.py          -> build/people/<name>.npz + textures"""
import sys, math, glob; from pathlib import Path; import numpy as np
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT/"build/people"; SRC = Path("/home/user/microsoft/microsoft-rocketbox/Assets/Avatars/Adults")
SRC = SRC if SRC.exists() else ROOT/"models/rocketbox/Assets/Avatars/Adults"
from PIL import Image, ImageDraw, ImageFont, ImageFilter
NAVY, SAND, CORAL = (28, 36, 82), (229, 194, 135), (212, 72, 50)
CAST = dict(hood="Male_Adult_18", tee="Male_Adult_16", m1="Male_Adult_01", m2="Male_Adult_02", m3="Male_Adult_03", m6="Male_Adult_06", m9="Male_Adult_09", m11="Male_Adult_11", m14="Male_Adult_14", f1="Female_Adult_01", f5="Female_Adult_05", f8="Female_Adult_08", f13="Female_Adult_13")
BONES = ["hip", "spine", "head", "arm-1", "elb-1", "hand-1", "arm1", "elb1", "hand1", "leg-1", "kne-1", "foot-1", "leg1", "kne1", "foot1"]

def convert(key, folder):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.fbx_import(filepath=str(SRC/folder/"Export"/f"{folder}.fbx")); o = next(q for q in bpy.data.objects if q.type == "MESH"); a = next(q for q in bpy.data.objects if q.type == "ARMATURE"); bpy.context.view_layer.update(); me = o.data; n = len(me.vertices)
    H = {b.name.replace("Bip01 ", ""): np.array(a.matrix_world @ b.head_local) for b in a.data.bones}; M = np.array(o.matrix_world); co = np.empty(n*3, "f4"); me.vertices.foreach_get("co", co); V = co.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]
    names = [g.name.replace("Bip01 ", "") for g in o.vertex_groups]; W = np.zeros((n, len(names)))
    for v in me.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    for sd, s in (("L", 1), ("R", -1)):   # relaxed, slightly curled fingers instead of a flat palm
        for fi in "1234":
            for jt, ang in ((fi, .5), (fi+"1", .75), (fi+"2", .5)):
                nm = f"{sd} Finger{jt}"; tip = [c for c in names if c.startswith(f"{sd} Finger{fi}") and len(c) >= len(nm)]
                if nm not in H: continue
                p = H[nm]; ax = H[f"{sd} Finger1"]-H[f"{sd} Finger4"]; ax /= np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); palm = H[f"{sd} Finger0"]-H[f"{sd} Hand"]; sg = 1
                for sg in (1, -1):   # curl towards the palm side
                    R = np.eye(3)+math.sin(sg*ang)*K+(1-math.cos(ang))*K@K; q = H.get(f"{sd} Finger{fi}2", p)-p
                    if (R@(H[f"{sd} Finger{fi}1"]-H[f"{sd} Finger{fi}"]))[0]*s < (H[f"{sd} Finger{fi}1"]-H[f"{sd} Finger{fi}"])[0]*s: break
                w = W[:, [names.index(c) for c in tip]].sum(1)[:, None]; V = V+w*((V-p)@R.T+p-V)
                for c in tip:
                    if c in H: H[c] = R@(H[c]-p)+p
    G = np.zeros((n, len(BONES))); B = BONES.index
    for j, nm in enumerate(names):
        s = "1" if nm.startswith("L ") else "-1"; w = W[:, j]
        if nm == "Pelvis": G[:, B("hip")] += w
        elif nm == "Spine": G[:, B("hip")] += .6*w; G[:, B("spine")] += .4*w
        elif "Clavicle" in nm or nm.startswith("Spine"): G[:, B("spine")] += w
        elif nm == "Neck": G[:, B("spine")] += .5*w; G[:, B("head")] += .5*w
        elif "UpperArm" in nm: G[:, B("arm"+s)] += w
        elif "Forearm" in nm: G[:, B("elb"+s)] += w
        elif "Hand" in nm or "Finger" in nm: G[:, B("hand"+s)] += w
        elif "Thigh" in nm: G[:, B("leg"+s)] += w
        elif "Calf" in nm: G[:, B("kne"+s)] += w
        elif "Foot" in nm or "Toe" in nm: G[:, B("foot"+s)] += w
        else: G[:, B("head")] += w
    G /= np.maximum(G.sum(1, keepdims=True), 1e-6); k = 1.80/1.81; f = lambda p: np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)*k   # Blender (faces -Y) -> figure space (y up, z forward)
    J = {}
    for sd, s in (("L", 1), ("R", -1)): J.update({f"arm{s}": f(H[f"{sd} UpperArm"]), f"elb{s}": f(H[f"{sd} Forearm"]), f"hand{s}": f(H[f"{sd} Hand"]), f"grip{s}": f((H[f"{sd} Finger2"]+H[f"{sd} Finger31"])/2), f"leg{s}": f(H[f"{sd} Thigh"]), f"kne{s}": f(H[f"{sd} Calf"]), f"foot{s}": f(H[f"{sd} Foot"])})
    J["neck"] = f(H["Neck"]); J["hip"] = f(H["Pelvis"]); m = me; m.calc_loop_triangles(); tri = np.array([t.vertices[:] for t in m.loop_triangles]); tl = np.array([t.loops[:] for t in m.loop_triangles]); uv = np.array([d.uv[:] for d in m.uv_layers[0].data], "f4")[tl]; mi = np.array([m.polygons[t.polygon_index].material_index for t in m.loop_triangles]); mats = [q.name.split(".")[0] for q in m.materials]
    if key == "hood":   # one smooth cloth mask: all features melted away
        F_ = f(V); hm = np.zeros(n, bool); hm[tri[mi == [i for i, q in enumerate(mats) if "head" in q][0]].ravel()] = 1; wm = np.clip((F_[:, 2]-.02)/.05, 0, 1)*hm; key_ = np.round(F_, 4); _, inv = np.unique(key_, axis=0, return_inverse=True); inv = inv.ravel(); E = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]); E = inv[np.concatenate([E, E[:, ::-1]])]; nn = inv.max()+1; X = np.zeros((nn, 3)); X[inv] = V; w1 = np.zeros(nn); w1[inv] = wm; cnt = np.bincount(E[:, 0], minlength=nn)[:, None]
        for _ in range(60): Y = np.zeros_like(X); np.add.at(Y, E[:, 0], X[E[:, 1]]); X = X+(Y/np.maximum(cnt, 1)-X)*w1[:, None]*.6
        V = X[inv]
    np.savez(OUT/f"{key}.npz", V=f(V), F=tri, uv=uv, mi=mi, G=G, mats=mats, J=np.array([J[q] for q in sorted(J)]), Jn=sorted(J)); return f(V), tri, uv, mi, G, mats

def raster(V, tri, uv, sel, N=1024):
    """rest-pose position, normal and bone of every texel"""
    P = np.zeros((N, N, 3), "f4"); Q = np.zeros((N, N, 3), "f4"); ok = np.zeros((N, N), bool); vn = np.zeros_like(V); fn = np.cross(V[tri[:, 1]]-V[tri[:, 0]], V[tri[:, 2]]-V[tri[:, 0]]); [np.add.at(vn, tri[:, k], fn) for k in range(3)]; vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9); ID = np.full((N, N), -1)
    for i in np.where(sel)[0]:
        t = uv[i]*[N, -N]+[0, N]; x0, y0 = np.floor(t.min(0)).astype(int)-1; x1, y1 = np.ceil(t.max(0)).astype(int)+1; x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, N-1), min(y1, N-1)
        if x1 <= x0 or y1 <= y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1+1)+.5, np.arange(y0, y1+1)+.5); a, b, c = t; d = (b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d) < 1e-9: continue
        l0 = ((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d; l1 = ((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d; L = np.stack([l0, l1, 1-l0-l1], -1); m = (L > -.04).all(-1); ys, xs = np.where(m); P[ys+y0, xs+x0] = L[m]@V[tri[i]]; Q[ys+y0, xs+x0] = L[m]@vn[tri[i]]; ok[ys+y0, xs+x0] = 1; ID[ys+y0, xs+x0] = i
    return P, Q, ok, ID
def sample(im, x, y):
    from scipy.ndimage import map_coordinates; return np.stack([map_coordinates(im[..., k], [y.ravel(), x.ravel()], order=1, mode="nearest").reshape(x.shape) for k in range(3)], -1)
def grow(img, ok, n=6):
    """bleed colours past the seams"""
    from scipy.ndimage import distance_transform_edt; i = distance_transform_edt(~ok, return_distances=False, return_indices=True); return img[i[0], i[1]]
def shirts():
    """the photographed jersey, front; and a plain back in the same bands"""
    J = Image.open(ROOT/"cast/brand/jersey_front.png").convert("RGB"); A = np.asarray(J).astype("f4"); B = A.copy(); navy = A[270:300, 620:700].mean((0, 1)); sand = A[395:412, 470:510].mean((0, 1)); r = np.random.default_rng(1)
    B[56:314, 455:888] = navy; B[318:418, 455:888] = sand; return A, B, navy, sand

def jersey(key, V, tri, uv, mi, G, mats, short, z0, z1, hood):
    from scipy.ndimage import gaussian_filter, zoom
    folder = SRC/CAST[key]/"Textures"; b = [i for i, m in enumerate(mats) if "body" in m][0]; C = np.asarray(Image.open(next(folder.glob("*body_color.tga"))).convert("RGB").resize((2048, 2048))).astype("f4"); P, Q, ok, ID = raster(V, tri, uv, mi == b); bone = G[tri[np.maximum(ID, 0), 0]].argmax(-1); P = grow(P, ok); Q = grow(Q, ok); bone = grow(bone, ok); up = lambda a: zoom(a, (2, 2, 1), order=1) if a.ndim == 3 else np.kron(a, np.ones((2, 2), a.dtype)); P, Q, bone = up(P), up(Q), up(bone)
    Lm = C@[.3, .59, .11]; near = gaussian_filter(Lm, 26); shade = np.clip(Lm/np.maximum(near, 6), .55, 1.45)**1.15; big = np.clip(near/np.maximum(gaussian_filter(Lm, 160), 8), .7, 1.25)**.5; shade = shade*big; shade = np.where((not hood) & (np.abs(P[..., 0]) < .14) & (P[..., 1] > 1.0) & (P[..., 1] < 1.44) & (Q[..., 2] > 0), 1., shade)[..., None]
    A, Bk, navy, sand = shirts(); nm = [BONES[i] for i in range(len(BONES))]; torso = np.isin(bone, [nm.index(q) for q in ("hip", "spine", "head")]); arm = np.isin(bone, [nm.index(q) for q in ("arm-1", "arm1", "elb-1", "elb1")]); x, y, z = P[..., 0], P[..., 1], P[..., 2]
    skin = (C[..., 0] > C[..., 2]*1.28) & (C[..., 0] > 70); legs = np.isin(bone, [nm.index(q) for q in ("leg-1", "leg1", "kne-1", "kne1")])
    cloth = (y > z0) & (torso | arm | legs) & (np.abs(x) < .62); cloth &= ~(legs & (y < z0+.02)); cloth = cloth & ~skin if short else cloth
    v = np.clip((z1-y)/(z1-z0), 0, 1); iy = 72+v*(702-72); cz = .0; th = np.arctan2(x/.185, (z+.005)/.125); front = Q[..., 2] > 0; fr = np.clip(np.where(front, th, np.arctan2(x/.185, -(z+.005)/.125))/(math.pi/2), -1, 1); fr = .3*fr+.7*np.sin(fr*math.pi/2); ix = 671+fr*(214+0*iy); F = sample(A, ix, iy); R = sample(Bk, 1344-ix, iy); T = np.where(front[..., None], F, R)
    s = np.sign(x); sh = np.array([.205, 1.425]); ax = np.array([.735, -.678]); al = ((np.abs(x)-sh[0])*ax[0]+(y-sh[1])*ax[1]); ac = (np.abs(x)-sh[0])*ax[1]*-1+(y-sh[1])*ax[0]; k = np.clip(al/.21, 0, 1.0); c = np.clip(ac/.085, -1, 1)   # sleeve: along the arm, across it
    mx, my = 470+k*(362-470), 205+k*(300-205); wd = 88+k*(62-88); px, py = mx-c*wd*.63, my-c*wd*.77; S = sample(A, np.clip(np.where(s < 0, px, 1344-px), 322, 1022), py); sl = arm & (al < .21); T = np.where(arm[..., None], np.where(sl[..., None], S, navy*.72), T); hd = bone == nm.index("head"); T = np.where((hd | (torso & (y > z1-.035)))[..., None] if hood else np.zeros(x.shape+(1,), bool), navy, T)
    new = np.where(cloth[..., None], T*shade, C)
    if short: r, g, b_ = C[..., 0], C[..., 1], C[..., 2]; k = (np.clip((r-b_*1.18)/26, 0, 1)*np.clip((r-95)/50, 0, 1)*~cloth)[..., None]; new = new*(1-k)+C*np.array([.64, .57, .50])*k
    if hood: hands = np.isin(bone, [nm.index("hand-1"), nm.index("hand1")]); new = np.where(hands[..., None], np.array([26, 28, 40])*(.6+.4*shade), new); low = C@[.3, .59, .11]; pants = ~cloth & ~hands & (y > .14); new = np.where(pants[..., None], np.stack([low*.62, low*.68, low*1.05], -1)*1.25, new)
    im = Image.fromarray(np.clip(new, 0, 255).astype("u1")); im.save(OUT/f"{key}_body_color.jpg", quality=94); np.savez_compressed(OUT/f"{key}_back.npz", m=((~front) & torso & cloth), x=x.astype("f4"), y=y.astype("f4"), sh=shade[..., 0].astype("f4")); return im
def numbered(n):
    """the player's own number on the back of his shirt"""
    p = OUT/f"hood_{n}.jpg"
    if not p.exists():
        im = np.asarray(Image.open(OUT/"hood_body_color.jpg")).astype("f4"); d = np.load(OUT/"hood_back.npz"); t = Image.new("L", (1000, 1000)); g = ImageDraw.Draw(t); g.text((500, 500), str(n), font=ImageFont.truetype(str(ROOT/"assets/fonts/Anton-Regular.ttf"), 820), fill=255, anchor="mm"); t = np.asarray(t).astype("f4")/255
        from scipy.ndimage import map_coordinates; w = .235; u = (.5-d["x"]/w)*1000; v = (.5-(d["y"]-1.325)/w)*1000; a = map_coordinates(t, [v.ravel(), (1000-u).ravel() if False else u.ravel()], order=1, cval=0).reshape(u.shape)*d["m"]; a = a[..., None]; Image.fromarray(np.clip(im*(1-a)+a*np.array(SAND)*d["sh"][..., None], 0, 255).astype("u1")).save(p, quality=94)
    return p
def textures(key, mats, d=None):
    folder = SRC/CAST[key]/"Textures"
    for part in ("body", "head", "opacity"):
        for kind in ("color", "normal", "specular"):
            f = next(iter(folder.glob(f"*{part}_{kind}.tga")), None); out = OUT/f"{key}_{part}_{kind}.{'png' if part == 'opacity' else 'jpg'}"
            if f is None or out.exists(): continue
            im = Image.open(f)
            if part == "opacity": im.convert("RGBA").resize((1024, 1024)).save(out); continue
            im = im.convert("RGB").resize((2048, 2048) if key in ("hood", "tee") else (1024, 1024), Image.LANCZOS)
            if kind == "color":   # Bengaluru crowd: warmer, deeper skin and dark hair
                a = np.asarray(im).astype("f4"); r, g, b = a[..., 0], a[..., 1], a[..., 2]; lum = a@[.3, .59, .11]; sk = np.clip((r-b*1.18)/26, 0, 1)*np.clip((r-95)/50, 0, 1)*(r > g); tone = a*np.array([.64, .57, .50]); a = a*(1-sk[..., None])+tone*sk[..., None]
                if key == "hood" and part == "head": a = np.stack([lum*.16+6, lum*.19+8, lum*.38+14], -1)   # hood and full mask, one cloth: no face at all
                if key == "tee" and part == "head": hb = [i for i, m in enumerate(mats) if "head" in m][0]; P, _, ok, _ = raster(*d[:3], d[3] == hb); P = np.kron(grow(P, ok), np.ones((2, 2, 1))); hr = np.clip(np.maximum((P[..., 1]-1.735)/.012, np.minimum((P[..., 1]-1.63)/.02, (.0-P[..., 2])/.02)), 0, 1)[..., None]; a = a*(1-hr)+(lum[..., None]*np.array([.17, .14, .12])+4)*hr
                im = Image.fromarray(np.clip(a, 0, 255).astype("u1"))
            im.save(out, quality=93)
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); only = sys.argv[1:]
    for k, f in CAST.items():
        if only and k not in only: continue
        d = convert(k, f); 
        if k == "hood": jersey(k, *d, False, .90, 1.50, True)
        if k == "tee": jersey(k, *d, True, .885, 1.49, False)
        textures(k, d[5], d); print(k, len(d[0]), flush=True)
