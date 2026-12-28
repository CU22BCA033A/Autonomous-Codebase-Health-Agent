#!/usr/bin/env python3
"""film.yaml -> finished movie.   --draft fast 540p | --final 1080p | --stills one frame per shot"""
import argparse, json, math, re, shutil, subprocess, sys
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

def numbers(x):
    """YAML reads -.6 as text; treat it as the number it is."""
    if isinstance(x, dict): return {k: numbers(v) for k, v in x.items()}
    if isinstance(x, list): return [numbers(v) for v in x]
    return float(x) if isinstance(x, str) and re.fullmatch(r"-?\.\d+", x) else x

def words(n):
    a = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
    return a[n] if n < 20 else "twenty thirty forty".split()[n // 10 - 2] + ("-" + a[n % 10] if n % 10 else "")

def write_script(cfg, beats):
    """The shooting script and shot list, always in step with the edit."""
    tc = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"; t = 0; n = 0
    A, B = [f"# {cfg['title']}: shooting script\n\nGenerated from `film.yaml`. Running time {tc(sum(b[1] for b in beats))}.\n"], ["# Shot list\n\nGenerated from `film.yaml`, timed to the current edit.\n\n| # | In | Length | Scene | Camera and light |\n|---|---|---|---|---|"]
    for q, d, caps, _ in beats:
        n += 1
        if q.get("act"): A.append(f"\n## {q['act']}\n")
        A.append(f"**{n}. {q['slug']}** ({tc(t)}, {d}s)\n\n{q['action']}\n")
        A += [f"> **{c[3].upper()}{' (on the phone)' if cfg['voices'][c[3]].get('fx') and c[3] != 'radio' else ''}:** {c[2]}\n" for c in caps]
        B.append(f"| {n} | {tc(t)} | {d}s | {q['slug']} | {q['shot']} |"); t += d
    (ROOT / "docs/03_SCREENPLAY.md").write_text("\n".join(A)); (ROOT / "docs/04_SHOT_LIST.md").write_text("\n".join(B) + "\n")

def main():
    ap = argparse.ArgumentParser(); g = ap.add_mutually_exclusive_group()
    g.add_argument("--draft", action="store_true"); g.add_argument("--final", action="store_true"); g.add_argument("--stills", action="store_true"); g.add_argument("--audio", action="store_true")
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--config", default="film.yaml"); a = ap.parse_args()
    cfg = numbers(yaml.safe_load((ROOT / a.config).read_text())); B = ROOT / "build"; B.mkdir(exist_ok=True); (ROOT / "out").mkdir(exist_ok=True)
    for k in ("logo", "jersey"):
        if cfg["team"].get(k) and not (ROOT / cfg["team"][k]).exists(): raise SystemExit(f"Team {k} not found: {cfg['team'][k]}")
    people = [("p", p) for p in cfg["players"]] + [("o", p) for p in cfg.get("owners", [])]
    for i, (k, p) in enumerate(people):
        p["img"] = casting.prepare(p, i, f"{k}{i:02d}")
        for w in p["img"]["warn"]: print(f"  ! {p['name']}: {w}")
    if cfg["team"].get("jersey_front") and (ROOT / cfg["team"]["jersey_front"]).exists(): casting.shirt(ROOT / cfg["team"]["jersey_front"])
    V = cfg["voices"]; heroes = [p for p in cfg["players"] if p.get("tier") == "hero"]; squad = [p for p in cfg["players"] if p.get("tier") != "hero"]
    # crew / relay scenes expand to one scene per member, using that member's own line or verb
    script = []
    for q in cfg["scenes"]:
        if q["type"] == "montage":   # one beat each, a different look for every face
            for i, p in enumerate(cfg["players"]): lk = q["looks"][i % len(q["looks"])]; script.append(dict({k: v for k, v in q.items() if k not in ("looks", "lines", "act") or (i == 0 and k != "looks")}, **lk, type="shot", person=p, credit=False, min=q.get("each", 1), slug=f"{q['slug']}: {p['name']}"))
            continue
        if q["type"] in ("shot", "seq") and "who" in q: q = dict(q, person=cfg["owners"][int(q["who"][1:]) - 1] if q["who"][0] == "o" else cfg["players"][int(q["who"][1:]) - 1])
        if q["type"] not in ("crew", "relay"): script.append(q); continue
        crew = [(i, p) for i, p in enumerate(cfg["players"]) if p.get("crew") == q["crew"]]
        if not crew: raise SystemExit(f"{q['slug']}: no players in crew {q['crew']}")
        for n, (i, p) in enumerate(crew):
            r = {k: v for k, v in q.items() if k != "act" or n == 0}
            if q["type"] == "crew": r.update(type="hero", person=p, idx=i, lines=[p["line"]], lead=.35, min=6, tail=1.6, slug=f"{q['slug']}: THE {p['codename']}")
            else: r.update(type="squad", person=p, idx=i, min=1, word=p["verb"], slug=f"{q['slug']}: THE {p['codename']}")
            script.append(r)
    for i, p in enumerate(cfg["players"] + cfg.get("owners", [])):
        c = cfg.get("crews", {}).get(p.get("crew"))
        if c: p.update(color=c["color"], world=c["world"], role=p.get("role") or p["skill"])
    sound.prepare_kn([dict(who=l[0], say=l[1]) if isinstance(l, list) else dict(who=cfg.get("narrator", "meera"), say=l) if isinstance(l, str) else l for q in script for l in q.get("lines", []) if l], V)   # Kannada voices, all in one go
    beats = []   # one per script scene, before timing is fixed
    for q in script:
        at, caps, takes = q.get("lead", .4 if q["type"] in ("shot", "seq") else .8), [], []
        for ln in q.get("lines", []):
            if not ln: continue
            ln = dict(who=cfg.get("narrator", "meera"), say=ln) if isinstance(ln, str) else dict(who=ln[0], say=ln[1]) if isinstance(ln, list) else ln
            if ln["who"] not in V: raise SystemExit(f"No voice defined for '{ln['who']}'")
            ln["say"] = ln["say"].format(players=words(len(cfg["players"])), Players=words(len(cfg["players"])).capitalize(), Shirts=words(len(cfg["players"]) + 1).capitalize())
            x = sound.speak(ln, V[ln["who"]]); d = len(x) / sound.SR
            caps.append([round(at, 3), round(at + d, 3), ln["say"], ln["who"]]); takes.append(x); at += d + q.get("gap", .55)
        ty = q["type"]; need = at + .3 if caps else 0
        if ty == "hero" and "person" not in q and q["who"] >= len(heroes): raise SystemExit(f"{q['slug']} needs hero #{q['who'] + 1}; film.yaml has {len(heroes)}")
        if ty == "owner" and q["who"] >= len(cfg["owners"]): raise SystemExit(f"{q['slug']} needs owner #{q['who'] + 1}")
        if ty == "hero": need += q.get("tail", 2.5)
        if ty == "owner": need += 3
        if ty == "squad_run": dur = max(q["each"] * len(squad), math.ceil(need))
        else: dur = max(q.get("min", 8), math.ceil(need))
        if ty == "seq":   # rendered motion always fills its shot: slowed a little when the line needs longer, never frozen
            n = (q["to"] - q["from"]) / FPS; q["speed"] = round(max(0.05, q.get("speed", 1) if n / q.get("speed", 1) >= dur else n / dur), 4)
            if q["speed"] < .97 and (B / "seq" / q["name"] / "x2").exists(): q["smooth"] = 2
        beats.append([q, dur, caps, takes])
    # land on the target: quiet shots breathe first, one second at a time so cuts stay on the beat
    want = cfg.get("target_seconds"); have = sum(b[1] for b in beats)
    if want and have > want: print(f"  ! Script runs {have}s, over the {want}s target. Trim lines or lower the squad run's 'each'.")
    room = [b for k in range(4) for b in beats if b[0]["type"] in ("hero", "owner", "stadium", "lockers", "ticket", "tunnel", "map", "road", "empty", "board", "skyline", "train", "dossier", "vault", "phone") or (b[0]["type"] == "shot" and b[1] > 4 and k < 2)]
    for b in room[:max(0, (want or 0) - have)]: b[1] += 1
    scenes, vo, t = [], [], 0.0
    for q, dur, caps, takes in beats:
        vo += [(x, t + c[0]) for x, c in zip(takes, caps)]
        base = {k: q[k] for k in ("act", "slug", "action", "shot", "move", "text", "place", "sub", "mode", "from", "chase", "last", "punch", "word", "fireworks", "set", "cam", "light", "x", "y", "face", "enter", "exit", "at", "credit", "stone", "rain", "leaves", "sparks", "embers", "run", "scan", "facescan", "strikes", "shake", "hit", "bright", "fog", "flip", "ray", "rayk", "hot", "fadein", "fadeout", "focus", "name", "to", "speed", "reverse", "zoom", "gain", "whip", "day", "real", "tag", "faces", "slot", "nomask", "lum", "label", "sublabel", "label_at", "smooth", "flash", "crowd") if k in q}
        if q["type"] == "squad_run":   # whole-second cuts, spread evenly
            marks = [round(i * dur / len(squad)) for i in range(len(squad) + 1)]
            for i, p in enumerate(squad): scenes.append(dict(base, type="squad", start=t + marks[i], dur=float(marks[i+1] - marks[i]), person=p, idx=i, caps=caps if i == 0 else []))
        else:
            s = dict(base, type=q["type"], start=t, dur=float(dur), caps=caps)
            if q["type"] in ("hero", "owner"): s.update(person=q.get("person") or (heroes if q["type"] == "hero" else cfg["owners"])[q["who"]], idx=q.get("idx", q.get("who")), cut=dur - (3. if "person" in q else 4.))
            if q["type"] in ("shot", "seq") and q.get("person"): s.update(person=q["person"])
            if q["type"] == "squad": s.update(person=q["person"], idx=q["idx"])
            scenes.append(s)
        t += dur
    if a.config == "film.yaml": write_script(cfg, beats)
    for s in scenes:
        if s.get("person", {}).get("clip") and (s.get("cut") or s["type"] == "shot" and s.get("credit") is not False): footage(s["person"], s["person"]["img"]["key"], s.get("cut") or s["dur"])
    plan = dict(fps=FPS, duration=t, team=cfg["team"], locate=cfg.get("locate_label", "LAST SEEN"), narrator=cfg.get("narrator", "meera"), players=cfg["players"], owners=cfg.get("owners", []), scenes=scenes,
                caps=[[s["start"] + c[0], s["start"] + c[1], *c[2:]] for s in scenes if s["type"] != "chosen" for c in s["caps"]])
    (B / "plan.json").write_text(json.dumps(plan)); print(f"Film length {t:.0f}s, {len(scenes)} scenes")
    if a.stills: return subprocess.run(["node", "engine/render.mjs", "stills", "960"], cwd=ROOT, check=True)
    sound.score(plan, vo, B / "mix.wav")
    if a.audio: return print("Soundtrack:", B / "mix.wav")
    mode = "final" if a.final else "draft"; w = "1920" if a.final else "960"
    subprocess.run(["node", "engine/render.mjs", mode, w, str(a.workers)], cwd=ROOT, check=True)
    out = ROOT / f"out/squad_film_{mode}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(B / f"{mode}.mp4"), "-i", str(B / "mix.wav"), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.7:level=false,aresample=48000",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    print("Done:", out)
if __name__ == "__main__": main()
