"""Sculpted mannequins for unfilled roles, with a surface map so they can be relit like the real photos.
-> build/standin/<n>_{rgb.png,nrm.png,json}"""
import sys, json; from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from kit import *; from render_sets import setup; import OpenEXR; from PIL import Image
OUT = Path(__file__).resolve().parent.parent/"build/standin"; OUT.mkdir(parents=True, exist_ok=True)
E = [  # metaball body: centre, radii
 ((0, 0, 1.70), (.098, .118, .135)), ((0, -.035, 1.625), (.075, .09, .075)), ((0, -.115, 1.665), (.017, .03, .038)), ((0, -.088, 1.725), (.062, .03, .016)), ((0, -.098, 1.605), (.034, .025, .012)), ((0, -.085, 1.572), (.033, .035, .024)),
 ((-.098, .01, 1.675), (.013, .025, .036)), ((.098, .01, 1.675), (.013, .025, .036)), ((0, .015, 1.52), (.068, .07, .11))]
B = [((0, .03, 1.38), (.19, .115, .13)), ((0, .02, 1.2), (.19, .125, .2)), ((0, .02, .95), (.165, .115, .22)), ((-.18, .03, 1.4), (.1, .09, .085)), ((.18, .03, 1.4), (.1, .09, .085)),
 ((-.225, .03, 1.24), (.068, .075, .22)), ((.225, .03, 1.24), (.068, .075, .22)), ((-.24, .02, .93), (.058, .065, .22)), ((.24, .02, .93), (.058, .065, .22)), ((0, .02, 1.08), (.2, .12, .3)), ((-.1, .03, 1.475), (.1, .07, .05)), ((.1, .03, 1.475), (.1, .07, .05))]
def body(parts, m, vox, smooth):
    bm = bmesh.new()
    for c, r in parts: bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*r, 1)))
    me = D.meshes.new("b"); bm.to_mesh(me); me.materials.append(m); o = link(D.objects.new("b", me)); q = o.modifiers.new("v", "REMESH"); q.mode = "VOXEL"; q.voxel_size = vox; q.use_smooth_shade = True
    q = o.modifiers.new("s", "SMOOTH"); q.factor = .5; q.iterations = smooth; return o
for i, (turn, tone) in enumerate([(0, .5), (.5, .42), (-.5, .55), (.22, .36), (-.25, .47)]):
    s = reset(); world((1, 1, 1), .55); skin = mat("clay", (tone, tone*.97, tone*.93), (tone*.93,)*3, 9, (.35, .5), bump=.02); cl = mat("cloth", (.06, .062, .07), (.04, .042, .05), 5, (.6, .8), bump=.12)
    root = link(D.objects.new("r", None)); root.rotation_euler = (0, 0, turn); parts = [body(E, skin, .006, 9)]
    j = body(B, cl, .009, 30); t = D.textures.new("f", "CLOUDS"); t.noise_scale = .16; d = j.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = .02; parts.append(j)
    bpy.ops.mesh.primitive_torus_add(major_radius=.085, minor_radius=.024, location=(0, .015, 1.475), rotation=(.12, 0, 0)); c = bpy.context.object; c.scale = (1.05, 1.1, 1.5); c.data.materials.append(cl); [setattr(p, "use_smooth", True) for p in c.data.polygons]; parts.append(c)
    parts.append(box((0, -.108, 1.2), (.012, .02, .5), mat("zip", (.4, .4, .4), metal=1, rough=(.2, .4)), (.03, 0, 0)))
    for p in parts: p.parent = root
    lamp("AREA", (-1.2, -2, 2.6), 26, size=2, aim=(0, 0, 1.4)); lamp("AREA", (1.5, -2, 1.8), 14, size=2, aim=(0, 0, 1.4))
    setup(s, 1000, 1300, 48); s.render.film_transparent = True; bpy.context.view_layer.use_pass_normal = True
    k = D.cameras.new("c"); k.type = "ORTHO"; k.ortho_scale = 1.17; k = link(D.objects.new("c", k)); k.location = (0, -4, 1.3); k.rotation_euler = (math.pi/2, 0, 0); s.camera = k; f = OUT/"_.exr"; s.render.filepath = str(f); bpy.ops.render.render(write_still=True)
    with OpenEXR.File(str(f)) as x: ch = {n: np.asarray(c.pixels).astype("f4") for q in x.parts for n, c in q.channels.items()}
    a = next(v for n, v in ch.items() if "Combined" in n); n = np.stack([next(v for n, v in ch.items() if n.endswith("Normal."+k)) for k in "XYZ"], -1); z = next(v for n, v in ch.items() if "Depth" in n); f.unlink()
    al = np.clip(a[..., 3:4], 0, 1); rgb = np.clip(a[..., :3]/np.maximum(al, .02), 0, 1)**(1/2.2)
    Image.fromarray((np.concatenate([rgb, al], -1)*255+.5).astype("u1")).save(OUT/f"{i}_rgb.png")
    h = np.where(al[..., 0] > .5, np.clip((4.16-z)/.304, 0, 1), 0); Image.fromarray((np.stack([n[..., 0]*.5+.5, n[..., 2]*.5+.5, h], -1).clip(0, 1)*255+.5).astype("u1")).save(OUT/f"{i}_nrm.png")
    P = lambda x, zz: (500+x*1300/1.17*1.0, 650-(zz-1.3)*1300/1.17); x0, y0 = P(-.095, 1.80); x1, y1 = P(.095, 1.56); json.dump([round(x0), round(y0), round(x1-x0), round(y1-y0)], open(OUT/f"{i}.json", "w")); print("standin", i, flush=True)
