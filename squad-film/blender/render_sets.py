"""python render_sets.py [--test] [set ...]  ->  build/plates/<set>_<cam>_{A,B}.jpg, depth.png and .json"""
import sys, os, json, time; from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from kit import *; import sets, OpenEXR
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT/"build/plates"; OUT.mkdir(parents=True, exist_ok=True)
from PIL import Image
test = "--test" in sys.argv
if test: OUT = ROOT/"build/plates_t"; OUT.mkdir(exist_ok=True)
DAY = "--day" in sys.argv   # only the morning-after plates
names = [a for a in sys.argv[1:] if not a.startswith("--")] or list(sets.SETS)
def setup(s, w, h, spp):
    s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = spp; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 12; c.volume_bounces = 0; c.sample_clamp_indirect = 4; c.sample_clamp_direct = 30; c.caustics_reflective = c.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.image_settings.media_type = "MULTI_LAYER_IMAGE" if hasattr(s.render.image_settings, "media_type") else None; s.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"; s.render.image_settings.color_depth = "16"; bpy.context.view_layer.use_pass_z = True; s.render.use_persistent_data = True
def read(p):
    with OpenEXR.File(str(p)) as f: ch = {k: v for q in f.parts for k, v in q.channels.items()}
    rgb = next(v.pixels for k, v in ch.items() if "Combined" in k); z = next(v.pixels for k, v in ch.items() if "Depth" in k); return np.asarray(rgb)[..., :3].astype("f4"), np.asarray(z).astype("f4")
if __name__ == "__main__":
    for n in names:
        if not test and (OUT/f"{n}_1.json").exists() and "--force" not in sys.argv and not DAY: continue
        s = reset(); _c.clear() if "_c" in globals() else None; cams = sets.SETS[n](); w, h, spp = (640, 272, 24) if test else (1440, 612, 30); setup(s, w, h, spp)
        for i, (loc, at, lens, focus) in enumerate(cams):
            if test and i and "--both" not in sys.argv: continue
            c = D.cameras.new("c"); c.lens = lens; c.clip_end = 500; c.dof.use_dof = True; c.dof.focus_distance = focus+.8; c.dof.aperture_fstop = 1.8; o = link(D.objects.new("c", c)); o.location = loc; o.rotation_euler = (Vector(at)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); s.camera = o
            bg = next(q for q in s.world.node_tree.nodes if q.type == "BACKGROUND"); base = bg.inputs[1].default_value; info = dict(lens=lens, focus=focus, loc=loc, at=at, scale={}, fires=[[*ob.location, ob["flame"]] for ob in s.objects if "flame" in ob.keys()])
            night = [q for q in s.world.node_tree.links if q.to_socket == bg.inputs[0]]
            for g in ("C" if DAY else "ABC" if n not in ("garage", "server", "city") else "AB"):   # C = the morning after
                if g == "C": hdri("sunrise", {"office": 40, "carriage": 120, "hall": 250, "roof": 60, "forest": 70, "fort": 235, "alley": 60}.get(n, 60), 1.0)
                for ob in s.objects:
                    if "g" in ob.keys(): ob.hide_render = ob["g"] != g
                    if "fog" in ob.keys(): ob.hide_render = g == "C"
                    if "flame" in ob.keys(): ob.hide_render = True
                sun = lamp("SUN", (0, 0, 9), {"fort": 2.2, "roof": 6}.get(n, 5), (1, .6, .28), .012, {"roof": (9, 4, 5.2), "office": (-6, -9, 4.5), "carriage": (-9, 3, 3)}.get(n, (6, 8, 5)), "C") if g == "C" else None   # low morning sun with the HDRI sky
                bg.inputs[1].default_value = {"A": base, "B": 0, "C": bg.inputs[1].default_value}[g]; f = OUT/f"_{n}{i}{g}.exr"; s.render.filepath = str(f); t = time.time(); bpy.ops.render.render(write_still=True)
                rgb, z = read(f); os.remove(f); k = float(np.percentile(rgb.max(-1), 99.2)); k = max(k, 1e-3); info["scale"][g] = k
                Image.fromarray((np.sqrt(np.clip(rgb/(k*4), 0, 1))*255+.5).astype("u1")).save(OUT/f"{n}_{i}_{g}.jpg", quality=96, subsampling=0); print(f"{n} {i} {g} {time.time()-t:.0f}s peak {k:.2f}", flush=True)
                if g == "A": d = np.clip(1-1.2/np.maximum(z, 1.2), 0, 1); q = (d*65535).astype("u4"); Image.fromarray(np.stack([q >> 8, q & 255, 0*q], -1).astype("u1")).save(OUT/f"{n}_{i}_z.png")
            [D.objects.remove(o) for o in list(s.objects) if o.get("g") == "C"]; [s.world.node_tree.links.remove(q) for q in list(bg.inputs[0].links)]; bg.inputs[1].default_value = base; json.dump(info, open(OUT/f"{n}_{i}.json", "w")) if not DAY else None
