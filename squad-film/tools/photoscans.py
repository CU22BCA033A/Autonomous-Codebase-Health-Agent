"""Real, photo-scanned materials, props and skies (CC0, polyhaven.com) for the ray-traced locations. -> build/scans/"""
import json, sys, urllib.request; from concurrent.futures import ThreadPoolExecutor; from pathlib import Path
OUT = Path(__file__).resolve().parent.parent/"build/scans"; BASE = "https://dl.polyhaven.org/file/ph-assets/"
TEX = sys.argv[1:] or json.loads((Path(__file__).parent/"photoscans.json").read_text())["textures"]
def get(url, p):
    if p.exists() and p.stat().st_size: return True
    p.parent.mkdir(parents=True, exist_ok=True)
    try: d = urllib.request.urlopen(urllib.request.Request(BASE+url, headers={"User-Agent": "film-build"}), timeout=60).read()
    except Exception as e: return str(e)
    p.write_bytes(d); return True
def texture(n): return n, {m: get(f"Textures/jpg/2k/{n}/{n}_{m}_2k.jpg", OUT/"tex"/f"{n}_{m}.jpg") for m in ("diff", "rough", "nor_gl", "disp")}
def model(n):
    d = OUT/"models"/n; g = d/f"{n}.gltf"; r = get(f"Models/gltf/1k/{n}/{n}_1k.gltf", g)
    if r is not True: return n, r
    j = json.loads(g.read_text()); bad = [u for u in [q["uri"] for q in j.get("buffers", [])+j.get("images", [])] if get(f"Models/gltf/1k/{n}/{u}" if u.endswith(".bin") else f"Models/jpg/1k/{n}/{Path(u).name}", d/u) is not True]; return n, bad or True
def sky(n): return n, get(f"HDRIs/hdr/2k/{n}_2k.hdr", OUT/"sky"/f"{n}.hdr")
if __name__ == "__main__":
    c = json.loads((Path(__file__).parent/"photoscans.json").read_text())
    with ThreadPoolExecutor(8) as ex:
        for k, f in (("textures", texture), ("models", model), ("skies", sky)):
            for n, r in ex.map(f, c[k]): 
                ok = r is True or isinstance(r, dict) and r["diff"] is True
                if not ok: print("missing", k, n, str(r)[:150])
