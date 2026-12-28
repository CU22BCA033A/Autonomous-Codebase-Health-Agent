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

def prepare(person, i, key):
    OUT.mkdir(parents=True, exist_ok=True)
    ph = person.get("photo")
    if ph:
        p = ROOT / ph
        if not p.exists(): raise SystemExit(f"Photo not found for {person['name']}: {ph}")
        tag = hashlib.md5(p.read_bytes()).hexdigest()[:10]
    else: tag = "stand-in-v1"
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
        cut, face = placeholder(i); src = Image.new("RGB", cut.size, (52, 56, 62)); src.paste(cut, mask=cut.getchannel("A"))
        box = cut.getbbox()
    cut = cut.crop(box); face = [face[0] - box[0], face[1] - box[1], face[2], face[3]]
    k = min(1, 2048 / max(cut.size))
    if k < 1: cut = cut.resize([round(v * k) for v in cut.size], Image.LANCZOS); face = [round(v * k) for v in face]
    cut.save(OUT / f"{key}_cut.png"); src.thumbnail((1400, 1400)); src.save(OUT / f"{key}_photo.jpg", quality=95)
    m = dict(tag=tag, key=key, w=cut.width, h=cut.height, face=face, pw=src.width, ph=src.height, warn=warn, standin=not ph)
    meta_p.write_text(json.dumps(m)); return m
