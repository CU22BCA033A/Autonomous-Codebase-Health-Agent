"""Sound department: narration, plus an original score and effects made from scratch (royalty-free)."""
import hashlib
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
ROOT = Path(__file__).resolve().parent.parent
SR = 48000
_k = None

def speak(ln, v):
    """ln: {who, say, file?}; v: that character's voice settings. Returns mono 48k, trimmed of silence."""
    if ln.get("file"):
        x, sr = sf.read(ROOT / ln["file"], always_2d=True); x = resample_poly(x.mean(1), SR, sr)
    else:
        d = ROOT / "build/voice"; d.mkdir(parents=True, exist_ok=True)
        f = d / (hashlib.md5(f"{ln['say']}{sorted(v.items())}".encode()).hexdigest() + ".wav")
        if not f.exists():
            global _k
            from kokoro_onnx import Kokoro
            _k = _k or Kokoro(str(ROOT / "models/kokoro-v1.0.onnx"), str(ROOT / "models/voices-v1.0.bin"))
            x, sr = _k.create(ln["say"], voice=v["voice"], speed=v["speed"], lang=v.get("lang", "en-us"))
            sf.write(f, resample_poly(x, SR, sr), SR)
        x = sf.read(f)[0]
    on = np.flatnonzero(np.abs(x) > .012 * np.abs(x).max()); x = x[on[0]:on[-1] + SR // 10] if len(on) else x
    if v.get("fx") == "phone": x = np.tanh(filt(x, [380, 3100], "band", 3) * 5) * .4
    return x

def filt(x, f, kind="low", n=2): return sosfilt(butter(n, f, kind, fs=SR, output="sos"), x)

def score(plan, vo, out):
    total = plan["duration"]; N = int(total * SR) + SR
    rng = np.random.default_rng(7); L = np.zeros(N); R = np.zeros(N); V = np.zeros(N)
    def add(x, at, g=1., pan=0.):
        i = int(at * SR)
        if i < 0 or i >= N: return
        x = x[:N - i]; L[i:i+len(x)] += x*g*(1-max(0, pan)); R[i:i+len(x)] += x*g*(1+min(0, pan))
    T = lambda d: np.arange(int(d * SR)) / SR
    noise = lambda d: rng.standard_normal(int(d * SR))
    def env(d, a, r): t = T(d); return np.clip(t/a, 0, 1) * np.clip((d-t)/r, 0, 1)
    def boom(d=2.6): t = T(d); return np.sin(2*np.pi*(34*t + 26*(1-np.exp(-t*9))/9*4))*np.exp(-t*1.9) + filt(noise(d), 240)*np.exp(-t*16)*1.4
    def braam(f=36.7, d=2.8):
        t = T(d); x = sum(np.sin(2*np.pi*f*h*t*(1+.0015*h) + np.sin(2*np.pi*.7*t)*.3)/h**.85 for h in range(1, 15))
        return np.tanh(x*1.3)*np.clip(t/.04, 0, 1)*np.exp(-t*1.15)*.5
    def riser(d): t = T(d); return filt(noise(d), [500, 5000], "band")*(t/d)**3*.7 + np.sin(2*np.pi*(90*t+190*t**2/d))*(t/d)**2*.12
    def tick(): t = T(.05); return np.sin(2*np.pi*2300*t)*np.exp(-t*160)*.5
    def kick(): t = T(.35); return np.sin(2*np.pi*(46*t+5*(1-np.exp(-t*40))))*np.exp(-t*10)
    def heart(): t = T(.5); b = np.sin(2*np.pi*48*t)*np.exp(-t*16); x = b.copy(); s = int(.2*SR); x[s:] += b[:-s]*.7; return x
    def pluck(f): t = T(.3); return filt(np.sign(np.sin(2*np.pi*f*t))*np.exp(-t*13), 900)*.35
    def pad(fs, d, a=1.2, r=1.2, bright=700):
        t = T(d); x = sum(np.sin(2*np.pi*f*c*t+p)/(h**1.2) for f in fs for c, p in ((.997, 0), (1.003, 2)) for h, f in ((h, f*h) for h in range(1, 7)))
        return filt(x, bright)*env(d, a, r)*.09
    def buzz(): t = T(.9); return np.sign(np.sin(2*np.pi*155*t))*filt(np.ones_like(t), 30)*.1*(np.sin(2*np.pi*22*t) > -.4)*env(.9, .02, .05)
    def piano(f, d=3.2): t = T(d); return sum(np.sin(2*np.pi*f*h*t*(1+.0004*h*h))*np.exp(-t*(1.1+h*.7))/h**1.4 for h in range(1, 7))*np.clip(t/.006, 0, 1)*.3
    def step_(): t = T(.22); return filt(noise(.22), 420)*np.exp(-t*34)*2.2 + np.sin(2*np.pi*70*t)*np.exp(-t*30)*.6
    def theme(t0, d, g):   # father's theme: the melody the finale answers in full
        for k, f in enumerate([293.7, 349.2, 440, 392, 349.2, 293.7, 261.6, 293.7] * 6):
            if k + 1 > d: break
            add(piano(f), t0+k, g, .25*(-1)**k)
            if k % 2 == 0: add(piano([146.8, 116.5, 174.6, 130.8][k//2 % 4], 4), t0+k, g*.8)
    roots = [73.4, 73.4, 58.3, 65.4]   # D D Bb C
    def snare(): t = T(.22); return filt(noise(.22), [900, 6500], "band")*np.exp(-t*22)*.9 + np.sin(2*np.pi*185*t)*np.exp(-t*30)*.5
    def hat(): t = T(.05); return filt(noise(.05), 6500, "high")*np.exp(-t*90)*.5
    def drums(t0, d, g=.5):   # the action engine: 120 bpm, driving sixteenths
        for k in np.arange(0, d-.01, .25):
            q = round(k*4) % 8
            if q in (0, 3, 4): add(kick(), t0+k, g)
            if q in (2, 6): add(snare(), t0+k, g*.55, .1)
            add(hat(), t0+k, g*.3, .35*(-1)**q)
    def pulse(t0, d, r, g=.34):
        for i, k in enumerate(np.arange(0, d-.01, .125 if g > .3 else .25)): add(pluck(r*[1, 1, 2, 1, 1.5, 1, 1.189, 2][i % 8])*(.6+.4*(i % 4 == 0)), t0+k, g, .4*(-1)**i)
    whoosh = lambda d=.7: filt(noise(d), [400, 3500], "band")*np.sin(np.pi*T(d)/d)**3
    dawns = 0
    for n, s in enumerate(plan["scenes"]):
        t0, d, ty = s["start"], s["dur"], s["type"]
        if ty == "cold":
            add(filt(noise(d+1), [700, 7000], "band")*env(d+1, 1, 1), t0, .09); add(filt(noise(d+1), 160)*env(d+1, 1, 1), t0, .5)
            add(filt(noise(3), 110)*np.exp(-T(3)*1.2), t0+1.5, 3)
            add(pad([36.7, 73.4], d+1), t0, .8)
        if ty == "empty": add(filt(noise(d+1), [200, 900], "band")*env(d+1, 2, 2), t0, .12); add(pad([73.4, 110, 146.8], d+1, 3, 2, 500), t0, .8); theme(t0+4, d-4, .22)
        if ty in ("shot", "seq"):
            st, p, q = s.get("set") or s.get("name"), s.get("person"), s.get("at", .9)
            run = st in ("roof", "alley", "garage", "server", "carriage", "chase", "chase2", "train"); dawn = p and s.get("credit") is False
            if dawn:   # the morning after: open major chords, one per four beats
                dawns += 1
                if dawns % 4 == 1: ch = ([73.4, 110, 146.8, 185], [98, 123.5, 146.8, 196], [82.4, 123.5, 164.8, 196], [98, 130.8, 164.8, 220])[(dawns // 4) % 4]; add(pad(ch, 4.6, .08, .6, 2600), t0, 1.8); add(boom(2), t0, .5)
                add(kick(), t0, .6); add(kick(), t0+.5, .5); add(snare(), t0+.5, .22); add(whoosh(.4), t0-.2, .3)
            else:
                r = roots[(n // 2) % 4]
                if run: drums(t0, d, .5 if not p else .42); pulse(t0, d, r, .35); add(pad([r/2, r, r*1.5], d+.3, .1, .3, 900), t0, .9)
                elif st in ("forest", "fort"): pulse(t0, d, r, .2); add(pad([r/2, r, r*1.189], d+.5, .4, .5, 650), t0, 1.1); [add(heart(), t0+k, .4) for k in np.arange(0, d, 1.)]
                elif st in ("office", "relic"): add(pad([36.7, 73.4, 110], d+.5, .4, .5, 500), t0, 1.); [add(tick(), t0+k, .22, .4*(-1)**int(k*2)) for k in np.arange(0, d, .5)]
                elif st == "hall": add(pad([36.7, 73.4, 110, 146.8], d+.6, .4, .6, 800), t0, 1.2); [add(heart(), t0+k, .45) for k in np.arange(0, d, 1.)]
                if p:   # the stone lands in the next hands: a held breath, then the hit
                    add(riser(min(q, 1.2)), t0+q-min(q, 1.2), .3); add(boom(2.2), t0+q, .6); add(braam(r/2, 2.2), t0+q, .28); add(np.sin(2*np.pi*1174.7*T(1.6))*np.exp(-T(1.6)*3.2)*.5+np.sin(2*np.pi*1764*T(1.6))*np.exp(-T(1.6)*4)*.25, t0+q, .13)
                for f in s.get("run") or []:
                    for k in np.arange(.1, d, .27): add(step_(), t0+k, .75, .3*(-1)**int(k/.27))
                for z in s.get("sparks") or []: add(filt(noise(.7), 3000, "high")*np.exp(-T(.7)*6), t0+z.get("t", 0), .5, .4)
            if s.get("rain"): add(filt(noise(d+.3), [900, 7500], "band")*env(d+.3, .15, .15), t0, .11); add(filt(noise(d+.3), 300)*env(d+.3, .15, .15), t0, .35)
            for z in (s.get("strikes") or ([.9, 2.9] if s.get("light") == "lightning" else [])): add(filt(noise(3), 170)*np.exp(-T(3)*1.5), t0+z+.12, 2.4); add(filt(noise(.5), 1500, "high")*np.exp(-T(.5)*14), t0+z+.08, .5)
            if st in ("fort", "hall") and not dawn:
                c = np.zeros(int((d+.2)*SR)); ix = rng.integers(0, len(c)-600, int(d*26)); c[ix] = rng.uniform(.3, 1, len(ix)); add(filt(np.convolve(c, np.exp(-np.arange(500)/60.), "same")*noise(d+.2), [500, 6000], "band"), t0, .5); add(filt(noise(d+.2), 220)*env(d+.2, .2, .2), t0, .25)
            if st == "forest" and not dawn: add(filt(noise(d+.4), [220, 900], "band")*env(d+.4, .4, .4)*(1+.4*np.sin(T(d+.4)*1.7)), t0, .2)
            if st == "server" and not dawn: tt = T(d); add(np.sign(np.sin(2*np.pi*np.where((tt*1.655) % 1 < .5, 620, 466)*tt))*.05*env(d, .05, .1), t0, .55 if s.get("light") == "red" else .15)
            if st in ("carriage", "train") and not dawn:
                add(filt(noise(d+.3), [70, 420], "band")*env(d+.3, .2, .2), t0, .5); [(add(step_(), t0+k, .5, -.3), add(step_(), t0+k+.13, .4, .3)) for k in np.arange(0, d, .75)]
            if st == "train": add(sum(np.sin(2*np.pi*f*T(1.8)) for f in (311, 370, 466, 554))*env(1.8, .1, .7)*.06, t0+.3, 1)
            if st in ("chase", "chase2"): tt = T(d); add(np.tanh(np.sin(2*np.pi*np.cumsum(70+45*((tt*.5) % 1))/SR)*3)*.13*env(d, .1, .3), t0, 1); add(whoosh(1.), t0+1, .6, -.7); add(whoosh(1.), t0+2.4, .6, .7)
            if s.get("enter") == "whip" or s.get("exit") == "whip": add(whoosh(.6), t0+d-.35, .7)
            if s.get("scan") or s.get("facescan"): [add(np.sin(2*np.pi*rng.choice([1175, 1760, 2349])*T(.05))*np.exp(-T(.05)*70), t0+k, .09, rng.uniform(-.8, .8)) for k in np.arange(.2, min(d, 4), .0625)]
            if st == "bridge":
                h_ = s.get("hit", .4); add(boom(4), t0+h_, 1.9); add(filt(noise(4), [60, 1800], "band")*np.exp(-T(4)*1.1), t0+h_, 1.2); add(braam(36.7, 3), t0+h_, .5)
                for k in range(34): add(filt(noise(.4), rng.uniform(150, 800))*np.exp(-T(.4)*14), t0+h_+.5+rng.random()*2.4, rng.uniform(.4, 1), rng.uniform(-.8, .8))
                for k in range(9): add(filt(noise(1.1), [300, 2600], "band")*env(1.1, .05, .9), t0+1.5+k*.22, .35, rng.uniform(-.7, .7))   # stone hitting water
            if st == "seal":
                h_ = s.get("hit", .6); shards = [(rng.uniform(0, 2.4)**1.0, rng.uniform(.2, .8)) for _ in range(46)]
                rock = lambda: filt(noise(.35), rng.uniform(300, 1400))*np.exp(-T(.35)*22)
                if s.get("reverse"):
                    x = np.zeros(int((h_+.2)*SR))
                    for a_, g_ in shards: y = rock()[::-1]; i = int(min(a_*1.75, h_-.4)*SR); x[i:i+len(y)] += y*g_
                    add(x, t0, 1.1); add(riser(h_), t0, .8); add(boom(4), t0+h_, 1.7); add(pad([73.4, 110, 146.8, 185, 220], d-h_+2, .05, 1.8, 2400), t0+h_, 1.8)
                else: add(riser(h_), t0, .5); add(boom(4), t0+h_, 1.8); add(braam(36.7, 4), t0+h_, .9); add(filt(noise(2), [80, 2500], "band")*np.exp(-T(2)*3), t0+h_, 1.2); [add(rock(), t0+h_+.25+a_, g_*.9, rng.uniform(-.7, .7)) for a_, g_ in shards]
        if s.get("fireworks"):
            for i in range(26): tt = 4.2+i*.42; add(filt(noise(1.2), 260)*np.exp(-T(1.2)*5), t0+tt+.25, 1.5, rng.uniform(-.7, .7)); add(filt(noise(.9), 3500, "high")*np.exp(-T(.9)*4)*(rng.random(int(.9*SR)) > .985), t0+tt+.7, 1.2, rng.uniform(-.8, .8))
        if ty == "skyline" and s["mode"] == "off":
            add(pad([36.7, 73.4, 77.8], d+.5, 1, .8, 500), t0, 1.2)
            for k in np.arange(4, d-.5, 1): add(boom(1.6), t0+k, .5, .3*(-1)**int(k)); add(buzz()[:SR//3], t0+k, .12)
        if ty == "clock":
            for k in np.arange(0, d, .5): add(tick(), t0+k, .5); add(kick(), t0+k, .35)
            add(pad([36.7, 38.9], d+.3, .1, .3, 700), t0, 1); add(riser(d), t0, .35)
        if ty == "dossier":
            add(pad([36.7, 73.4, 110], d+.4), t0, 1)
            for k in range(16): add(filt(noise(.12), 1500)*np.exp(-T(.12)*45), t0+.4+k*.22, .9, .5*(-1)**k)
            pulse(t0, d, 73.4, .22)
        if ty in ("code", "train") or (ty == "road" and s.get("chase")): pulse(t0, d, 73.4, .36); add(pad([36.7, 73.4, 110], d+.4, .2, .4, 900), t0, 1)
        if ty == "code":
            for k in np.arange(0, d, .125): add(np.sin(2*np.pi*rng.choice([880, 1175, 1760, 2349])*T(.05))*np.exp(-T(.05)*70), t0+k, .07, rng.uniform(-.8, .8))
        if ty == "road" and s.get("chase"):
            drums(t0, d, .55)
            tt = T(d); add(np.tanh(np.sin(2*np.pi*np.cumsum(62+30*((tt*.55) % 1))/SR)*3)*.12*env(d, .2, .3), t0, 1)
            for k in np.arange(.5, d, 1.5): add(whoosh(), t0+k, .35, .8*(-1)**int(k))
        if ty == "train":
            drums(t0, d, .6); add(filt(noise(d+.5), [120, 900], "band")*env(d+.5, .4, .4), t0, .3)
            for k in np.arange(0, d, .5): add(step_(), t0+k, .5, -.3); add(step_(), t0+k+.12, .4, .3)
            add(sum(np.sin(2*np.pi*f*T(1.8)) for f in (311, 370, 466, 554))*env(1.8, .1, .7)*.06, t0+.6, 1)
        if ty == "blast":
            b = min(1.5, d*.33); add(riser(b), t0, .5); add(boom(4), t0+b, 1.8); add(filt(noise(4), [60, 1800], "band")*np.exp(-T(4)*1.3), t0+b, 1.1); add(braam(36.7, 3), t0+b, .5)
        if ty == "sky":
            add(filt(noise(d+.4), [250, 2200], "band")*env(d+.4, .3, .4), t0, .2); add(pad([73.4, 110, 146.8, 174.6], d+.4, .4, .4, 1300), t0, 1.2); drums(t0, d, .4)
            add(filt(noise(3), 140)*np.exp(-T(3)*1.4), t0+min(1.4, d*.4), 2.6)
        if ty == "vault":
            add(pad([36.7, 55, 73.4], d+.4, .5, .4, 500), t0, 1.1)
            for k in range(6): add(boom(.7), t0+.3+k*.25, .3); add(np.sin(2*np.pi*620*T(.3))*np.exp(-T(.3)*22), t0+.3+k*.25, .12)
            add(riser(2), t0+1, .4); add(boom(3), t0+3, .9)
        if ty == "phone":
            add(pad([36.7, 55], d+.5), t0, 1)
            for k in (.6, 2.0, 3.4): add(buzz(), t0+k, .5 if k < 3 or not s["caps"] else .2)
        if ty == "road" and not s.get("chase"):
            add(filt(noise(d+1), 190)*env(d+1, .6, .8), t0, .8); add(filt(noise(d+1), [900, 5000], "band")*env(d+1, .6, .8), t0, .07); add(pad([36.7, 73.4, 87.3], d+.5), t0, 1)
            for k in np.arange(0, d, .5): add(pluck(73.4*[1, 1.5, 1.189, 1.5][int(k*2) % 4]), t0+k, .22)
        if ty == "map":
            add(pad([36.7, 73.4, 87.3], d+.5), t0, 1.1)
            for k in np.arange(0, d, .5): add(tick(), t0+k, .2, .4*(-1)**int(k*2))
            for k in range(int(d)): add(np.sin(2*np.pi*880*T(.25))*np.exp(-T(.25)*18), t0+k, .06)
        if ty == "ticket": theme(t0, d, .4); add(pad([73.4, 110], d+1, 2, 1.5, 350), t0, .6)
        if ty == "tunnel":
            add(pad([36.7, 73.4, 110], d+.5, 1, .5, 500), t0, 1); add(filt(noise(d+1), [300, 1400], "band")*np.linspace(0, 1, int((d+1)*SR))**2, t0, .12)
            for k in np.arange(.3, d, .7): add(step_(), t0+k, .5, .2*(-1)**int(k/.7))
            for k in np.arange(0, d, 1.): add(heart(), t0+k, .3)
        if ty == "lockers": theme(t0, d, .36); add(pad([73.4, 110, 146.8, 174.6], d+1, 2, 1, 800), t0, .9)
        if ty in ("board", "turn"):
            add(pad([36.7, 73.4, 110, 116.5 if ty == "turn" else 110], d+.6), t0, 1.1)
            for k in np.arange(0, d, .5): add(tick(), t0+k, .16 if k % 1 else .28, .5 if k % 1 else -.5)
            for k in np.arange(0, d, 1.): add(heart(), t0+k, .32)
            if ty == "turn": add(riser(min(d, 4)), t0+d-min(d, 4), .5)
        if ty == "hero" and s["person"].get("crew"): drums(t0+s["cut"], d-s["cut"], .5)
        if ty == "squad" and s.get("word"): drums(t0, d, .6); add(whoosh(.4), t0-.2, .5)
        if ty in ("hero", "squad", "owner"):
            r = roots[n % 4]; add(pad([r/2, r, r*1.189, r*1.5], d+.4, .1, .4, 1100), t0, 1.)
            step = 0
            for k in np.arange(0, d-.01, .25):
                add(pluck(r*[2, 3, 2.378, 4, 3, 2.378][step % 6]), t0+k, .32, .6*(-1)**step); step += 1
            for k in np.arange(0, d-.01, 1 if ty == "hero" else .5): add(kick(), t0+k, .55)
            c = s["cut"] if ty != "squad" else 0
            if c: add(riser(min(c, 1.6)), t0+c-min(c, 1.6), .45)
            add(boom(), t0+c, .75 if ty != "squad" else .4)
            if ty != "squad": add(braam(r/2), t0+c, .5)
        if ty == "chosen": add(pad([36.7, 55], d, .3, .2, 300), t0, 1.1); add(riser(min(2.5, d)), t0+d-min(2.5, d), .8)
        if ty == "stadium" or (ty == "skyline" and s["mode"] == "on"):
            for q, ch in enumerate(([73.4, 146.8, 174.6, 220], [58.3, 116.5, 146.8, 233], [87.3, 130.8, 174.6, 261.6], [65.4, 130.8, 164.8, 261.6]) * 4):
                if q*2 < d: add(pad(ch, 2.5, .15, .5, 2600), t0+q*2, 1.7); add(boom(2), t0+q*2, .5)
            for k in np.arange(0, d, .5): add(kick(), t0+k, .5)
            for k in (0, .5, 1, 1.5): add(filt(noise(.3), 1800, "high")*np.exp(-T(.3)*30), t0+k, .3)
            add(filt(noise(d+4), [350, 2600], "band")*env(d+4, 1.5, 4)*(1+.25*np.sin(T(d+4)*3)), t0, .17)
        if ty == "title": add(boom(4), t0, 1); add(braam(36.7, 4), t0, .7); add(pad([36.7, 73.4, 110, 146.8, 185], d+1, .1, 2.5, 1800), t0, 1.3)
        if ty == "stinger": add(buzz(), t0+.6, .5); add(buzz(), t0+2, .5); add(boom(), t0+3.2, .8)
    ir = noise(2.4)*np.exp(-T(2.4)*2.6); ir = filt(ir, 3800); ir /= np.sqrt((ir**2).sum())
    wet = fftconvolve((L+R)/2, ir)[:N]; L += wet*.3; R += np.roll(wet, 700)*.3
    for x, at in vo:
        i = int(at*SR); y = filt(x, 75, "high"); y = y/max(1e-6, np.abs(y).max())*.75; y = y[:N-i]; V[i:i+len(y)] += y
    e = filt(np.abs(V), 3); e /= max(1e-6, e.max()); duck = 1-.62*np.clip(e*3, 0, 1)
    room = fftconvolve(V, ir)[:N]*.05
    m = max(np.abs(L).max(), np.abs(R).max(), 1e-6)
    mix = np.stack([np.tanh(L/m*2.3)*.62*duck, np.tanh(R/m*2.3)*.62*duck], 1) + (V+room)[:, None]*.95
    mix = mix[:int(total*SR)]; f = int(.5*SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
    sf.write(out, np.tanh(mix*1.05)*.93, SR)
