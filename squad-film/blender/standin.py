"""The hooded figure in the real jersey, standing in for a person whose photograph has not arrived yet.
-> build/standin/<n>_{rgb.png,nrm.png,json}"""
import sys, json; from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from kit import *; from render_sets import setup; import OpenEXR; from PIL import Image
OUT = Path(__file__).resolve().parent.parent/"build/standin"; OUT.mkdir(parents=True, exist_ok=True)
from actor import Actor
POSES = [(0, dict(L=(-.05, 1.2, .24), R=(.05, 1.25, .27))), (.3, dict(L=(-.36, .84, .05), R=(.36, .84, .05))), (-.3, dict(L=(-.36, .84, .05), R=(.36, .84, .05), head=(.15, 0))), (.18, dict(L=(-.05, 1.2, .24), R=(.05, 1.25, .27), head=(.1, .1))), (-.12, dict(L=(-.34, .86, .1), R=(.34, .86, .1), head=(0, .12)))]
for i, (turn, pose) in enumerate(POSES):
    if sys.argv[1:] and str(i) not in sys.argv[1:]: continue
    s = reset(); world((1, 1, 1), .5); a = Actor((0, 0, 0), turn); a.pose(**pose)
    lamp("AREA", (-1.2, -2, 2.6), 60, size=2, aim=(0, 0, 1.4)); lamp("AREA", (1.5, -2, 1.8), 34, size=2, aim=(0, 0, 1.4))
    setup(s, 1000, 1300, 48); s.render.film_transparent = True; bpy.context.view_layer.use_pass_normal = True
    k = D.cameras.new("c"); k.type = "ORTHO"; k.ortho_scale = 1.17; k = link(D.objects.new("c", k)); k.location = (0, -4, 1.28); k.rotation_euler = (math.pi/2, 0, 0); s.camera = k; f = OUT/"_.exr"; s.render.filepath = str(f); bpy.ops.render.render(write_still=True)
    with OpenEXR.File(str(f)) as x: ch = {n: np.asarray(c.pixels).astype("f4") for q in x.parts for n, c in q.channels.items()}
    a = next(v for n, v in ch.items() if "Combined" in n); n = np.stack([next(v for n, v in ch.items() if n.endswith("Normal."+k)) for k in "XYZ"], -1); z = next(v for n, v in ch.items() if "Depth" in n); f.unlink()
    al = np.clip(a[..., 3:4], 0, 1); rgb = np.clip(a[..., :3]/np.maximum(al, .02), 0, 1)**(1/2.2); yy, xx = np.mgrid[:1300, :1000]; q = np.exp(-(((xx-500-turn*62)/62)**4+((yy-232)/112)**4)); rgb = rgb*(1-.86*q[..., None])   # nothing but shadow inside the hood
    Image.fromarray((np.concatenate([rgb, al], -1)*255+.5).astype("u1")).save(OUT/f"{i}_rgb.png")
    h = np.where(al[..., 0] > .5, np.clip((4.16-z)/.304, 0, 1), 0); Image.fromarray((np.stack([n[..., 0]*.5+.5, n[..., 2]*.5+.5, h], -1).clip(0, 1)*255+.5).astype("u1")).save(OUT/f"{i}_nrm.png")
    P = lambda x, zz: (500+x*1300/1.17*1.0, 650-(zz-1.28)*1300/1.17); x0, y0 = P(-.11, 1.80); x1, y1 = P(.11, 1.53); json.dump([round(x0), round(y0), round(x1-x0), round(y1-y0)], open(OUT/f"{i}.json", "w")); print("standin", i, flush=True)
