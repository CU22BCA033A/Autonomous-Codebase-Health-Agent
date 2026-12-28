"""A small fluid solver (semi-Lagrangian advection, FFT pressure projection, buoyancy, vorticity confinement) that carries
fire and dust particles, and the node setup that turns those particles into a ray-traced volume."""
from kit import *
from scipy.ndimage import map_coordinates
class Fluid:
    def __init__(s, lo, hi, cell=.5):
        s.lo, s.c = np.array(lo, "f4"), cell; s.n = tuple(int((b-a)/cell) for a, b in zip(lo, hi)); s.u = np.zeros((3, *s.n), "f4"); s.t = np.zeros(s.n, "f4"); s.ix = np.indices(s.n).astype("f4")
        k = np.meshgrid(*[np.fft.fftfreq(q)*2*np.pi for q in s.n], indexing="ij"); s.k = np.stack(k); s.k2 = (s.k**2).sum(0); s.k2[0, 0, 0] = 1; s.p = {q: np.zeros((0, 3), "f4") for q in "fd"}; s.a = {q: np.zeros(0, "f4") for q in "fd"}; s.r = np.random.default_rng(2)
    def at(s, f, p): return map_coordinates(f, ((p-s.lo)/s.c-.5).T, order=1, mode="nearest")
    def push(s, c, rad, vel, heat=0., out=0.):
        w = s.lo[:, None, None, None]+(s.ix+.5)*s.c; d = w-np.array(c)[:, None, None, None]; q = np.sqrt((d**2).sum(0)); g = np.exp(-(q/rad)**2); s.u += g*(np.array(vel)[:, None, None, None]+out*d/np.maximum(q, .3)); s.t += g*heat
    def emit(s, kind, c, rad, n): d = s.r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); s.p[kind] = np.concatenate([s.p[kind], (np.array(c)+d*rad*s.r.random((n, 1))**.4).astype("f4")]); s.a[kind] = np.concatenate([s.a[kind], np.zeros(n, "f4")])
    def step(s, dt=1/24, cool=.965, lift=5.5, curl=.35):
        b = s.ix-s.u*dt/s.c; s.u = np.stack([map_coordinates(q, b, order=1, mode="nearest") for q in s.u]); s.t = map_coordinates(s.t, b, order=1, mode="nearest")*cool; s.u[2] += s.t*lift*dt
        g = lambda f, a: np.gradient(f, axis=a); w = np.stack([g(s.u[2], 1)-g(s.u[1], 2), g(s.u[0], 2)-g(s.u[2], 0), g(s.u[1], 0)-g(s.u[0], 1)]); m = np.sqrt((w**2).sum(0)); e = np.stack([g(m, a) for a in range(3)]); e /= np.sqrt((e**2).sum(0))+1e-4; s.u += np.cross(e, w, axis=0).astype("f4")*curl
        s.u[2, :, :, 0] = np.maximum(0, s.u[2, :, :, 0]); U = np.fft.fftn(s.u, axes=(1, 2, 3)); U -= s.k*((s.k*U).sum(0)/s.k2); s.u = np.fft.ifftn(U, axes=(1, 2, 3)).real.astype("f4")*.988
        for q in "fd": v = np.stack([s.at(c, s.p[q]) for c in s.u], 1) if len(s.p[q]) else s.p[q]; s.p[q] = s.p[q]+v*dt+s.r.normal(size=v.shape).astype("f4")*.018; s.p[q][:, 2] = np.maximum(.05, s.p[q][:, 2]); s.a[q] += 1
        old = (s.a["f"] > 15+s.r.random(len(s.a["f"]))*13); s.p["d"] = np.concatenate([s.p["d"], s.p["f"][old]]); s.a["d"] = np.concatenate([s.a["d"], s.a["f"][old]]); s.p["f"], s.a["f"] = s.p["f"][~old], s.a["f"][~old]
        return {q: (s.p[q].copy(), s.a[q].copy()) for q in "fd"}
def cloud(name, density, col, emit=None, voxel=.16, scale=1.1):
    """particles -> volume, broken up by moving procedural noise"""
    m = D.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new; pv = N("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (*col, 1); pv.inputs["Anisotropy"].default_value = .2; co = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.name = "drift"; nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 5; nz.inputs["Distortion"].default_value = .8
    at = N("ShaderNodeAttribute"); at.attribute_name = "density"; r = N("ShaderNodeMapRange"); r.inputs[1].default_value = .38; r.inputs[2].default_value = .62; r.inputs[3].default_value = .04; r.inputs[4].default_value = 1; mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; m2 = N("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = density; o = N("ShaderNodeOutputMaterial")
    L(co.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], nz.inputs["Vector"]); L(nz.outputs[0], r.inputs[0]); L(at.outputs["Fac"], mu.inputs[0]); L(r.outputs[0], mu.inputs[1]); L(mu.outputs[0], m2.inputs[0]); L(m2.outputs[0], pv.inputs["Density"]); L(pv.outputs[0], o.inputs["Volume"])
    if emit:
        rp = N("ShaderNodeValToRGB"); e = rp.color_ramp.elements; e[0].position = .4; e[0].color = (1, .06, .004, 1); e[1].position = .68; e[1].color = (1, .40, .05, 1); L(nz.outputs[0], rp.inputs[0]); L(rp.outputs[0], pv.inputs["Emission Color"]); m3 = N("ShaderNodeMath"); m3.operation = "MULTIPLY"; m3.inputs[1].default_value = emit; m3.name = "heat"; L(mu.outputs[0], m3.inputs[0]); L(m3.outputs[0], pv.inputs["Emission Strength"])
    g = D.node_groups.new(name, "GeometryNodeTree"); g.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry"); i, oo, a, b, c, d = (g.nodes.new(k) for k in ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeMeshToPoints", "GeometryNodePointsToVolume", "GeometryNodeSetMaterial", "GeometryNodeInputNamedAttribute"))
    d.data_type = "FLOAT"; d.inputs["Name"].default_value = "rad"; c.inputs["Material"].default_value = m
    try: b.resolution_mode = "VOXEL_SIZE"
    except Exception: b.inputs["Resolution Mode"].default_value = "Size"
    b.inputs["Voxel Size"].default_value = voxel; b.inputs["Density"].default_value = 1; g.links.new(i.outputs[0], a.inputs[0]); g.links.new(a.outputs[0], b.inputs[0]); g.links.new(next(q for q in d.outputs if q.enabled), b.inputs["Radius"]); g.links.new(b.outputs[0], c.inputs[0]); g.links.new(c.outputs[0], oo.inputs[0]); o = link(D.objects.new(name, D.meshes.new(name))); md = o.modifiers.new("v", "NODES"); md.node_group = g
    def show(p, rad, drift=0.):
        q = D.meshes.new(name); p = p if len(p) else np.array([[0, 0, -50.]]); rad = rad if len(rad) else np.array([.2]); q.from_pydata(p.tolist(), [], []); q.attributes.new("rad", "FLOAT", "POINT").data.foreach_set("value", rad.astype("f4")); old = o.data; o.data = q; D.meshes.remove(old); mp.inputs["Location"].default_value = (0, 0, -drift)
    return show, m
