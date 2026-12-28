#!/usr/bin/env python3
"""film.yaml -> finished movie.   --draft fast 540p | --final 1080p | --stills one frame per shot"""
import argparse, json, math, shutil, subprocess, sys
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parent; sys.path.insert(0, str(ROOT))
from tools import casting, sound
FPS = 24

def footage(p, key, secs):
    """Conform a player's real clip to 24 fps scope frames for the close-up beat."""
    src = ROOT / p["clip"]
    if not src.exists(): raise SystemExit(f"Clip not found for {p['name']}: {p['clip']}")
    d = ROOT / "build/clips" / key; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    subprocess.run(["ffmpeg", "-v", "error", "-ss", str(p.get("clip_start", 0)), "-t", str(secs), "-i", str(src), "-vf",
                    f"fps={FPS},scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080", "-q:v", "2", str(d / "%04d.jpg")], check=True)
    p["clipFrames"] = len(list(d.glob("*.jpg")))
    if not p["clipFrames"]: raise SystemExit(f"No frames read from {src}; check clip_start")

def main():
    ap = argparse.ArgumentParser(); g = ap.add_mutually_exclusive_group()
    g.add_argument("--draft", action="store_true"); g.add_argument("--final", action="store_true"); g.add_argument("--stills", action="store_true")
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--config", default="film.yaml"); a = ap.parse_args()
    cfg = yaml.safe_load((ROOT / a.config).read_text()); S = cfg["script"]; B = ROOT / "build"; B.mkdir(exist_ok=True); (ROOT / "out").mkdir(exist_ok=True)
    people = [("p", p) for p in cfg["players"]] + [("o", p) for p in cfg.get("owners", [])]
    for i, (k, p) in enumerate(people):
        p["img"] = casting.prepare(p, i, f"{k}{i:02d}")
        for w in p["img"]["warn"]: print(f"  ! {p['name']}: {w}")
    scenes, vo, t = [], [], 0.0
    def scene(ty, base, lines=(), lead=.6, **kw):
        nonlocal t
        at = lead; caps = []
        for ln in lines:
            if not ln: continue
            x = sound.speak(ln, cfg["narrator"]); vo.append((x, t + at)); d = len(x) / sound.SR
            caps.append([at, at + d, ln if isinstance(ln, str) else ln.get("text", "")]); at += d + .45
        dur = float(max(base, math.ceil(at + .3) if caps else base))   # whole seconds: cuts land on the 120 bpm beat
        scenes.append(dict(type=ty, start=t, dur=dur, caps=caps, **kw)); t += dur; return scenes[-1]
    heroes = [p for p in cfg["players"] if p.get("tier") == "hero"]; squad = [p for p in cfg["players"] if p.get("tier") != "hero"]
    scene("cold", 6, S["cold"], lead=2.4)
    scene("board", 6, S["board1"], move=0)
    def hero(p, i):
        s = scene("hero", 6, [p.get("line")], lead=.4, person=p, idx=i); s["cut"] = s["dur"] - 3.
    half = math.ceil(len(heroes) / 2)
    for i, p in enumerate(heroes[:half]): hero(p, i)
    scene("board", 6, S["board2"], move=1)
    for i, p in enumerate(heroes[half:]): hero(p, half + i)
    for i, p in enumerate(squad): scene("squad", 2, person=p, idx=i)
    scene("turn", 7, S["turn"])
    for i, p in enumerate(cfg.get("owners", [])):
        s = scene("owner", 6, [p.get("line")], lead=.4, person=p, idx=i); s["cut"] = s["dur"] - 4.
    scene("chosen", 5, S["chosen"], lead=.5); scene("stadium", 10); scene("title", 6, S["title"]); scene("stinger", 6, S["stinger"], lead=3.4)
    for s in scenes:
        if s.get("cut") and s["person"].get("clip"): footage(s["person"], s["person"]["img"]["key"], s["cut"])
    plan = dict(fps=FPS, duration=t, team=cfg["team"], players=cfg["players"], owners=cfg.get("owners", []), scenes=scenes)
    (B / "plan.json").write_text(json.dumps(plan)); print(f"Film length {t:.0f}s, {len(scenes)} scenes")
    if a.stills: return subprocess.run(["node", "engine/render.mjs", "stills", "960"], cwd=ROOT, check=True)
    sound.score(plan, vo, B / "mix.wav")
    mode = "final" if a.final else "draft"; w = "1920" if a.final else "960"
    subprocess.run(["node", "engine/render.mjs", mode, w, str(a.workers)], cwd=ROOT, check=True)
    out = ROOT / f"out/squad_film_{mode}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(B / f"{mode}.mp4"), "-i", str(B / "mix.wav"), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    print("Done:", out)
if __name__ == "__main__": main()
