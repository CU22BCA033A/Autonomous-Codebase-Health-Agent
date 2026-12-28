"""The stunt cast: one rig, posed by its hands and feet (inverse kinematics), wearing the bodies made by people.py.
Players are hooded, masked or helmeted, in the team jersey with their own number. Never one of the real people's faces."""
from kit import *; from kit import _memo; import people
FIG = {}
def _fig(key):
    if key not in FIG:
        d = np.load(ROOT_/f"build/people/{key}.npz"); FIG[key] = dict(V=d["V"].astype(float), F=d["F"], uv=d["uv"], mi=d["mi"], G=d["G"], mats=[str(x) for x in d["mats"]], J=dict(zip([str(x) for x in d["Jn"]], d["J"])))
    return FIG[key]
def cloth(key, part, number=None):
    """photographed cloth and skin: colour, normal and gloss maps, with a fine weave on top"""
    P = ROOT_/"build/people"; m = D.materials.new(f"{key}_{part}"); m.use_nodes = True; t = m.node_tree; N = t.nodes.new; L = t.links.new; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    def tex(p, cs="Non-Color"): i = N("ShaderNodeTexImage"); i.image = D.images.load(str(p), check_existing=True); i.image.colorspace_settings.name = cs; return i
    if part == "opacity": i = tex(P/f"{key}_opacity_color.png", "sRGB"); L(i.outputs[0], b.inputs["Base Color"]); L(i.outputs[1], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = .55; return m
    c = tex(people.numbered(number) if part == "body" and number is not None and key == "hood" else P/f"{key}_{part}_color.jpg", "sRGB"); L(c.outputs[0], b.inputs["Base Color"])
    q = N("ShaderNodeMapRange"); q.inputs["To Min"].default_value = .82; q.inputs["To Max"].default_value = .38; L(tex(P/f"{key}_{part}_specular.jpg").outputs[0], q.inputs[0]); L(q.outputs[0], b.inputs["Roughness"])
    n = N("ShaderNodeNormalMap"); n.inputs["Strength"].default_value = .25 if key == "hood" and part == "head" else 1.25; L(tex(P/f"{key}_{part}_normal.jpg").outputs[0], n.inputs["Color"])
    u = N("ShaderNodeTexCoord"); w = N("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = 420; w.inputs["Detail"].default_value = 2; L(u.outputs["UV"], w.inputs["Vector"]); bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .16; bp.inputs["Distance"].default_value = .003; L(w.outputs[0], bp.inputs["Height"]); L(n.outputs[0], bp.inputs["Normal"]); L(bp.outputs[0], b.inputs["Normal"]); b.inputs["Sheen Weight"].default_value = .12 if part == "body" else 0
    if part == "head" and key != "hood": b.inputs["Subsurface Weight"].default_value = .06; b.inputs["Subsurface Radius"].default_value = (.01, .004, .002)
    return m
from pathlib import Path; ROOT_ = Path(__file__).resolve().parent.parent
n_ = lambda v: v/max(1e-9, np.linalg.norm(v))
def rot(ax, a): ax = n_(np.array(ax, float)); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def turn(a, b):   # smallest rotation from direction a to b
    a, b = n_(a), n_(b); c = a@b; x = np.cross(a, b); s = np.linalg.norm(x)
    return np.eye(3) if s < 1e-6 and c > 0 else rot([1, 0, 0], math.pi) if s < 1e-6 else rot(x, math.atan2(s, c))
def ik(a, t, l1, l2, pole):
    d = t-a; r = min(np.linalg.norm(d), (l1+l2)*.999); d = n_(d); t = a+d*r; k = (l1*l1-l2*l2+r*r)/(2*r); h = math.sqrt(max(0, l1*l1-k*k)); p = np.array(pole, float); p = n_(p-d*(p@d)); return a+d*k+p*h, t
class Actor:
    """Figure space: x right-hand side, y up, z forward. Blender space: x, -z, y (the figure looks down -Y before rot). colors: a supporter's body from people.py."""
    def __init__(s, at=(0, 0, 0), rot=0, colors=None, head="hood", number=None, scale=1., seed=0):
        s.key = colors or "hood"; f = _fig(s.key); s.f = f; V = s.V = f["V"].copy(); s.T0 = {}
        if head == "helmet": w = np.clip((f["G"][:, people.BONES.index("head")]-.3)/.4, 0, 1)*np.clip((V[:, 1]-1.47)/.05, 0, 1); c = np.array([0, 1.52, .0]); V += w[:, None]*((c+(V-c)*[.55, .2, .55])-V)
        me = D.meshes.new("actor"); me.from_pydata(s.B(V).tolist(), [], f["F"].tolist()); s.me = me; s.o = link(D.objects.new("actor", me)); s.o.location = at; s.o.rotation_euler = (0, 0, rot); s.o.scale = (scale,)*3
        l = me.uv_layers.new(name="UV"); l.data.foreach_set("uv", f["uv"].reshape(-1, 2).ravel()); me.polygons.foreach_set("material_index", f["mi"].astype("i4")); me.polygons.foreach_set("use_smooth", [True]*len(me.polygons))
        for m in f["mats"]: part = "head" if "head" in m else "opacity" if "opac" in m else "body"; n = number if part == "body" else None; me.materials.append(_memo(f"{s.key}_{part}_{n}", lambda: cloth(s.key, part, n)))
        s.extra = []
        if head == "helmet": s.helmet(None)
    @staticmethod
    def B(v): return np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)
    def helmet(s, c):
        m = _memo("helm", lambda: mat("helm", (.012, .018, .085), rough=(.08, .16), bump=0, coat=1, dirt=False)); g = _memo("visor", GL)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=.155); h = bpy.context.object; h.scale = (.92, 1.12, 1.02); h.data.materials.append(m); [setattr(p, "use_smooth", True) for p in h.data.polygons]
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=.158); v = bpy.context.object; v.scale = (.9, 1.12, 1.0); v.data.materials.append(g); bm = bmesh.new(); bm.from_mesh(v.data); bmesh.ops.delete(bm, geom=[q for q in bm.verts if q.co.y > -.055 or not -.035 < q.co.z < .075], context="VERTS"); bm.to_mesh(v.data); [setattr(p, "use_smooth", True) for p in v.data.polygons]
        ch = box((0, -.12, -.085), (.17, .13, .085), m, bevel=.04); st = box((0, .0, .158), (.035, .2, .012), _memo("gold", lambda: mat("gold", (.8, .45, .1), rough=(.2, .35), metal=.7, bump=0, dirt=False)), bevel=.004)
        D.objects.remove(st)
        for o in (h, v, ch): o.parent = s.o; s.extra.append((o, "head", Matrix.Translation((0, -.025, 1.665)) @ Matrix.Scale(.9, 4) @ (o.matrix_basis.copy())))
    def pose(s, hip=(0, .95, 0), lean=0, twist=0, side=0, yaw=0, pitch=0, head=(0, 0), L=None, R=None, lf=None, rf=None, ep=(0, -1, -.6), kp=(0, .2, 1), hands="local"):
        """hip position; torso lean forward, twist, side bend; hand targets L/R and foot targets lf/rf in figure space. None = relaxed."""
        f = s.f; J = f["J"]; hp = np.array(hip, float); P = rot([0, 1, 0], yaw)@rot([1, 0, 0], pitch); S = P@rot([0, 1, 0], twist)@rot([0, 0, 1], side)@rot([1, 0, 0], lean); h0 = np.array([0, .95, 0]); hd = S@rot([0, 1, 0], head[0])@rot([1, 0, 0], head[1]); T = {}
        T["hip"] = (P, hp, h0); T["spine"] = (S, hp, h0); nk = J["neck"]; T["head"] = (hd, hp+S@(nk-h0), nk); s.sock = {}; D_ = lambda p, q: np.linalg.norm(p-q)
        for sd, tg in ((-1, L), (1, R)):
            a0, e0, h_0 = J[f"arm{sd}"], J[f"elb{sd}"], J[f"grip{sd}"]; a = hp+S@(a0-h0); t = a+S@np.array([sd*.1, -.55, .1]) if tg is None else np.array(tg, float); up = float(np.clip(((t-a)@S[:, 1]-.1)/.35, 0, 1)); a = a+S@np.array([-sd*.03, .055, 0])*up; pl = P@np.array([sd*.6+ep[0], ep[1], ep[2]]); e, t = ik(a, t, D_(a0, e0), D_(e0, h_0), pl)   # raised arms lift the shoulder with them
            Ra = turn(S@(e0-a0), e-a)@S; T[f"arm{sd}"] = (Ra, a, a0); T[f"elb{sd}"] = T[f"hand{sd}"] = (turn(Ra@(h_0-e0), t-e)@Ra, e, e0); s.sock[sd] = t
        for sd, tg in ((-1, lf), (1, rf)):
            a0, e0, h_0 = J[f"leg{sd}"], J[f"kne{sd}"], J[f"foot{sd}"]; a = hp+P@(a0-h0); t = a+P@np.array([sd*.03, -.79, 0]) if tg is None else np.array(tg, float)+[0, .042, 0]; k, t = ik(a, t, D_(a0, e0), D_(e0, h_0), P@np.array([sd*.25+kp[0], kp[1], kp[2]]))
            Ra = turn(P@(e0-a0), k-a)@P; Rk = turn(Ra@(h_0-e0), t-k)@Ra; T[f"leg{sd}"] = (Ra, a, a0); T[f"kne{sd}"] = (Rk, k, e0); w = float(np.clip((t[1]-.12)/.25, 0, 1))*.75; Y = rot([0, 1, 0], yaw); U, _, Vt = np.linalg.svd(Y*(1-w)+Rk*w); T[f"foot{sd}"] = (U@Vt, t, h_0)   # soles stay flat on the ground
        V = s.V; out = np.zeros_like(V)
        for j, b in enumerate(people.BONES):
            w = f["G"][:, j]; i = np.nonzero(w > 1e-4)[0]; R_, p, q = T[b]; out[i] += w[i, None]*((V[i]-q)@R_.T+p)
        s.me.vertices.foreach_set("co", s.B(out).ravel().astype("f4")); s.me.update()
        C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]])   # figure -> blender axes
        for o, b, M in s.extra: R_, p, q = T[b]; R4 = Matrix((C@R_@C.T).tolist()).to_4x4(); o.matrix_basis = Matrix.Translation((C@p).tolist()) @ R4 @ Matrix.Translation((-(C@q)).tolist()) @ M
        return s
    def hand(s, sd):
        """hand position in the scene"""
        bpy.context.view_layer.update(); return s.o.matrix_world @ Vector(s.B(np.array(s.sock[sd])).tolist())
def gait(p, kind="walk"):
    """hands, feet and hip for one step cycle, p in turns"""
    a = p*math.tau; st, lift, hz, sw = dict(walk=(.32, .1, .93, .22), run=(.5, .3, .9, .38))[kind]; foot = lambda q: (math.cos(q)*st, .06+max(0, -math.sin(q))*lift); l, r = foot(a), foot(a+math.pi)
    return dict(hip=(0, hz+.02*math.cos(2*a), 0), lf=(-.1, l[1], l[0]), rf=(.1, r[1], r[0]), L=(-.27, 1.0+.05*math.sin(a), math.cos(a+math.pi)*sw+.08), R=(.27, 1.0-.05*math.sin(a), math.cos(a)*sw+.08), lean=.05 if kind == "walk" else .22, twist=.1*math.cos(a), side=.03*math.sin(a))
