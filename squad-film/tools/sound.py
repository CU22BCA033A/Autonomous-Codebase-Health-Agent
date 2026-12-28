"""Sound department: narration, plus an original score and effects made from scratch (royalty-free)."""
import hashlib
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
ROOT = Path(__file__).resolve().parent.parent
SR = 48000
_k = None

def speak(line, narr):
    """line is text, or {file: recording.wav, text: caption}. Returns mono 48k."""
    if isinstance(line, dict):
        x, sr = sf.read(ROOT / line["file"], always_2d=True); x = x.mean(1)
        return resample_poly(x, SR, sr)
    d = ROOT / "build/voice"; d.mkdir(parents=True, exist_ok=True)
    f = d / (hashlib.md5(f"{line}{narr}".encode()).hexdigest() + ".wav")
    if not f.exists():
        global _k
        from kokoro_onnx import Kokoro
        _k = _k or Kokoro(str(ROOT / "models/kokoro-v1.0.onnx"), str(ROOT / "models/voices-v1.0.bin"))
        x, sr = _k.create(line, voice=narr["voice"], speed=narr["speed"], lang="en-us")
        sf.write(f, resample_poly(x, SR, sr), SR)
    return sf.read(f)[0]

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
    roots = [73.4, 73.4, 58.3, 65.4]   # D D Bb C
    for n, s in enumerate(plan["scenes"]):
        t0, d, ty = s["start"], s["dur"], s["type"]
        if ty == "cold":
            add(filt(noise(d+1), [700, 7000], "band")*env(d+1, 1, 1), t0, .09); add(filt(noise(d+1), 160)*env(d+1, 1, 1), t0, .5)
            add(filt(noise(3), 110)*np.exp(-T(3)*1.2), t0+1.5, 3)
            add(pad([36.7, 73.4], d+1), t0, .8)
        if ty in ("board", "turn"):
            add(pad([36.7, 73.4, 110, 116.5 if ty == "turn" else 110], d+.6), t0, 1.1)
            for k in np.arange(0, d, .5): add(tick(), t0+k, .16 if k % 1 else .28, .5 if k % 1 else -.5)
            for k in np.arange(0, d, 1.): add(heart(), t0+k, .32)
            if ty == "turn": add(riser(min(d, 4)), t0+d-min(d, 4), .5)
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
        if ty == "stadium":
            for q, ch in enumerate(([73.4, 146.8, 174.6, 220], [58.3, 116.5, 146.8, 233], [87.3, 130.8, 174.6, 261.6], [65.4, 130.8, 164.8, 261.6]) * 4):
                if q*2 < d: add(pad(ch, 2.5, .15, .5, 2600), t0+q*2, 1.7); add(boom(2), t0+q*2, .5)
            for k in np.arange(0, d, .5): add(kick(), t0+k, .5)
            for k in (0, .5, 1, 1.5): add(filt(noise(.3), 1800, "high")*np.exp(-T(.3)*30), t0+k, .3)
            add(filt(noise(d+4), [350, 2600], "band")*env(d+4, 1.5, 4)*(1+.25*np.sin(T(d+4)*3)), t0, .17)
        if ty == "title": add(boom(4), t0, 1); add(braam(36.7, 4), t0, .7); add(pad([36.7, 73.4, 110, 146.8, 185], d+1, .1, 2.5, 1800), t0, 1.3)
        if ty == "stinger": add(buzz(), t0+.6, .5); add(buzz(), t0+2, .5); add(boom(), t0+3.2, .8)
    ir = noise(2.4)*np.exp(-T(2.4)*2.6); ir = filt(ir, 3800); ir /= np.sqrt((ir**2).sum())
    wet = fftconvolve((L+R)/2, ir)[:N]; L += wet*.28; R += np.roll(wet, 700)*.28
    for x, at in vo:
        i = int(at*SR); y = filt(x, 75, "high"); y = y/max(1e-6, np.abs(y).max())*.75; y = y[:N-i]; V[i:i+len(y)] += y
    e = filt(np.abs(V), 3); e /= max(1e-6, e.max()); duck = 1-.62*np.clip(e*3, 0, 1)
    room = fftconvolve(V, ir)[:N]*.05
    m = max(np.abs(L).max(), np.abs(R).max(), 1e-6)
    mix = np.stack([np.tanh(L/m*2.3)*.62*duck, np.tanh(R/m*2.3)*.62*duck], 1) + (V+room)[:, None]*.95
    mix = mix[:int(total*SR)]; f = int(.5*SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
    sf.write(out, np.tanh(mix*1.05)*.93, SR)
