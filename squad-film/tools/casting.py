"""Casting: cut each person out of their photo WITHOUT changing a pixel of them.
Only the alpha channel is new. verify_untouched() proves it on every photo."""
import hashlib, json, os
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build/cast"
_session = None

def matte(im):
    global _session
    os.environ["U2NET_HOME"] = str(ROOT / "models")
    from rembg import new_session, remove
    _session = _session or new_session("u2net_human_seg")
    return remove(im, session=_session, only_mask=True).convert("L")

def find_face(im):
    g = cv2.cvtColor(np.array(im.convert("RGB")), cv2.COLOR_RGB2GRAY)
    c = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    m = max(40, min(g.shape) // 12)
    f = c.detectMultiScale(g, 1.08, 6, minSize=(m, m))
    return [int(v) for v in max(f, key=lambda r: r[2] * r[3])] if len(f) else None

def verify_untouched(src, cut):
    a, b = np.array(src.convert("RGB")), np.array(cut)
    if not np.array_equal(a, b[..., :3]):
        raise SystemExit("Face lock failed: cutout pixels differ from the source photo")

def placeholder(i, w=1000, h=1300):
    """A mannequin, so nobody mistakes a stand-in for a real player."""
    s = Image.new("L", (w, h), 0); d = ImageDraw.Draw(s)
    d.ellipse((360, 90, 640, 460), fill=255)
    d.rounded_rectangle((430, 400, 570, 640), 40, fill=255)
    d.rounded_rectangle((150, 560, 850, 1500), 190, fill=255)
    s = s.filter(ImageFilter.GaussianBlur(3))
    y, x = np.mgrid[0:h, 0:w]
    shade = 95 + 75 * np.clip(1 - np.hypot((x - 400) / 520, (y - 380) / 900), 0, 1)
    tint = np.array([[1, .98, .95], [.95, .98, 1], [1, .95, .93]][i % 3])
    im = Image.fromarray((shade[..., None] * tint).clip(0, 255).astype("uint8"))
    im.putalpha(s)
    return im, [360, 130, 280, 320]

_depth = None
def face_gain(cut, f):
    """How much light this photo needs so every face lands at the same exposure."""
    a = np.asarray(cut.convert("RGB").crop((f[0] + f[2] // 4, f[1] + f[3] // 5, f[0] + f[2] * 3 // 4, f[1] + f[3] * 4 // 5))).astype("f4") / 255
    return round(float(np.clip(.27 / max(.02, ((a ** 2.2) @ [.3, .59, .11]).mean()), .4, 2.2)), 3)
def scan(im, alpha, face):
    """Depth-scan a photo into a surface map (R,G = normal x,y; B = height) so lights can wrap around it. The photo is not touched."""
    global _depth
    import onnxruntime as ort
    _depth = _depth or ort.InferenceSession(str(ROOT / "models/midas.onnx"), providers=["CPUExecutionProvider"])
    a = np.asarray(im.convert("RGB")).astype("f4") / 255; i = _depth.get_inputs()[0]; n = 384
    x = ((cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA) - [.485, .456, .406]) / [.229, .224, .225]).astype("f4").transpose(2, 0, 1)[None]
    d = np.squeeze(_depth.run(None, {i.name: x})[0]); w = 1000; h = round(im.height * w / im.width); k = w / im.width; fw = face[2] * k
    d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC); m = cv2.resize(np.asarray(alpha).astype("f4") / 255, (w, h))
    s = fw * .045; g = lambda q, s: cv2.GaussianBlur(q, (0, 0), s); d = g(d * m, s) / np.maximum(g(m, s), .02)   # smooth inside the person only
    fx, fy, fh = [int(v * k) for v in (face[0], face[1], face[3])]; f = d[max(0, fy):fy + fh, max(0, fx):fx + int(fw)]; lo, hi = np.percentile(f, [4, 96])
    z = (d - lo) / max(hi - lo, 1e-6) * fw * .42
    z = z.astype("f4")   # a face is about 0.42 as deep as it is wide
    yy, xx = np.mgrid[0:h, 0:w]; cx, cy = (face[0] + face[2] / 2) * k, (face[1] + face[3] * .47) * k
    rr = ((xx - cx) / (fw * .56)) ** 2 + ((yy - cy) / (fw * .74)) ** 2; dome = np.sqrt(np.clip(1 - rr, 0, 1)); b = np.clip((1 - rr) * 2.5, 0, 1); b = b * b * (3 - 2 * b)
    z = (z + g((dome * fw * .4 * b).astype("f4"), s)).astype("f4")   # round the head: scans flatten it
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8; nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    out = np.stack([-gx * nz * .5 + .5, gy * nz * .5 + .5, np.clip(.45 + z / (fw * 1.6), 0, 1)], -1)
    return Image.fromarray((out.clip(0, 1) * 255 + .5).astype("u1")).resize(im.size, Image.BILINEAR)

def shirt(p):
    """The supplied jersey photograph, lifted off its background."""
    out = OUT / "shirt.png"
    if out.exists() and out.stat().st_mtime > p.stat().st_mtime: return
    im = cv2.imread(str(p)); h, w = im.shape[:2]; m = np.full((h, w), cv2.GC_BGD, "u1"); S = lambda q: (np.array(q) * [w / 1344, h / 756]).astype(int)
    cv2.fillPoly(m, [S([(598, 50), (750, 50), (905, 125), (1034, 245), (945, 360), (893, 325), (902, 708), (442, 708), (450, 325), (402, 360), (310, 245), (440, 120)])], cv2.GC_PR_FGD); cv2.fillPoly(m, [S([(615, 72), (735, 72), (860, 125), (1010, 240), (940, 335), (870, 270), (880, 690), (464, 690), (474, 270), (404, 335), (335, 240), (480, 125)])], cv2.GC_FGD)
    cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK); a = cv2.GaussianBlur(((m == 1) | (m == 3)).astype("u1") * 255, (3, 3), 0); y, x = np.where(a > 128); OUT.mkdir(parents=True, exist_ok=True); cv2.imwrite(str(out), np.dstack([im, a])[y.min():y.max() + 1, x.min():x.max() + 1])
def prepare(person, i, key):
    OUT.mkdir(parents=True, exist_ok=True)
    ph = person.get("photo")
    if ph:
        p = ROOT / ph
        if not p.exists(): raise SystemExit(f"Photo not found for {person['name']}: {ph}")
        tag = hashlib.md5(p.read_bytes()).hexdigest()[:10] + "-scan3"
    else: tag = f"stand-in-v4-{i}"
    meta_p = OUT / f"{key}.json"
    if meta_p.exists() and (m := json.loads(meta_p.read_text()))["tag"] == tag: return m
    warn = []
    if ph:
        src = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
        if min(src.size) < 900: warn.append(f"low resolution {src.size}, will look soft in close-up")
        cut = src.copy(); cut.putalpha(matte(src)); verify_untouched(src, cut)
        face = find_face(src)
        box = cut.getchannel("A").point(lambda v: 255 if v > 30 else 0).getbbox() or (0, 0, *src.size)
        if not face:
            warn.append("no frontal face found, framing is a guess")
            bw = box[2] - box[0]; face = [box[0] + bw // 3, box[1] + bw // 12, bw // 3, bw // 3]
    else:
        sd = ROOT / f"build/standin/{i % 5}"
        if sd.with_suffix(".json").exists(): cut, face, nrm = Image.open(f"{sd}_rgb.png").convert("RGBA"), json.loads(sd.with_suffix(".json").read_text()), Image.open(f"{sd}_nrm.png").convert("RGB")
        else: (cut, face), nrm = placeholder(i), Image.new("RGB", (1000, 1300), (128, 128, 128))
        src = Image.new("RGB", cut.size, (52, 56, 62)); src.paste(cut, mask=cut.getchannel("A"))
        box = cut.getbbox()
    if ph: nrm = scan(src, cut.getchannel("A"), face)
    cut = cut.crop(box); nrm = nrm.crop(box); face = [face[0] - box[0], face[1] - box[1], face[2], face[3]]
    k = min(1, 2048 / max(cut.size))
    if k < 1: cut = cut.resize([round(v * k) for v in cut.size], Image.LANCZOS); face = [round(v * k) for v in face]
    cut.save(OUT / f"{key}_cut.png"); nrm.resize(cut.size, Image.BILINEAR).save(OUT / f"{key}_nrm.png"); src.thumbnail((1400, 1400)); src.save(OUT / f"{key}_photo.jpg", quality=95)
    m = dict(tag=tag, key=key, w=cut.width, h=cut.height, face=face, pw=src.width, ph=src.height, warn=warn, standin=not ph, gain=face_gain(cut, face))
    meta_p.write_text(json.dumps(m)); return m
