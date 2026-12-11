"""Blog images (all our own artwork, no third-party photos -> no attribution needed).
python3 make_blog_assets.py OUTDIR
  hero_mannilekku_madangum_mumpe.jpg   1200x630  (featured / social-share image)
  quote_1_innale_chirichamukham.jpg    720x1280  (from Reel 1 cover)
  quote_2_o_manushya.jpg               720x1280  (from Reel 2 cover)
  quote_3_ya_rabb.jpg                  720x1280  (from Reel 3 cover)
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, cv2
from PIL import Image, ImageDraw
import brand
from calli import Line

W, H = 1200, 630
BOLD = "/usr/share/fonts/opentype/malayalam/Manjari-Bold.otf"
REG = "/usr/share/fonts/opentype/malayalam/Manjari-Regular.otf"
OUTROOT = os.path.abspath(os.path.join(HERE, "..", "output"))

def gold_line(canvas, txt, cx, cy, size, font=BOLD):
    ln = Line(txt, font, size, nib=0.02)
    a, _ = ln.alpha_at(1.5)
    h, w = a.shape
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    sl = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0)); reg = canvas[Y0:Y1, X0:X1]
    sh = cv2.GaussianBlur(a, (0, 0), 10) * 0.9
    reg[:] = reg * (1 - sh[sl][..., None] * 0.85)
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    col = np.array([255, 233, 168], np.float32) * (1 - t) + np.array([236, 164, 70], np.float32) * t
    reg[:] = reg * (1 - a[sl][..., None]) + col[sl[0]] * a[sl][..., None]
    return w, h

def sky():
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    top = np.array([8, 14, 30], np.float32); mid = np.array([22, 40, 66], np.float32); hor = np.array([120, 74, 44], np.float32)
    c = np.where(y < 0.62, top + (mid - top) * (np.clip(y, 0, 0.62) / 0.62) ** 1.2, mid + (hor - mid) * (np.clip(y - 0.62, 0, 0.38) / 0.38) ** 1.6)
    c = np.broadcast_to(c, (H, W, 3)).copy()
    rng = np.random.default_rng(11)
    st = np.zeros((H, W), np.float32)
    for _ in range(170):
        x, yy = rng.integers(0, W), int(rng.random() ** 1.5 * H * 0.62)
        st[yy, x] = rng.uniform(0.35, 1.0)
    st = cv2.GaussianBlur(st, (0, 0), 1.1) * 7.0
    c += np.clip(st, 0, 1)[..., None] * np.array([235, 235, 255], np.float32) * 0.9
    return c

def crescent(canvas, cx, cy, r):
    S = 4
    im = Image.new("L", (W * S, H * S), 0); d = ImageDraw.Draw(im)
    d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=255)
    d.ellipse([(cx - r * 0.74 + r * 0.42) * S, (cy - r * 0.86) * S, (cx + r * 1.26 + r * 0.42 - r * 0.0) * S, (cy + r * 0.86 + r * 0.30) * S], fill=0)
    m = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255.0
    glow = cv2.GaussianBlur(m, (0, 0), 26) * 0.55
    canvas += glow[..., None] * np.array([255, 226, 160], np.float32) * 0.5
    canvas[:] = canvas * (1 - m[..., None]) + np.array([255, 236, 190], np.float32) * m[..., None]

def soil(canvas):
    """low earth mound along the bottom edge"""
    xs = np.arange(W, dtype=np.float32)
    top = H * 0.86 - 26 * np.exp(-((xs - W * 0.78) / 230) ** 2) - 12 * np.exp(-((xs - W * 0.18) / 300) ** 2)
    yy = np.arange(H, dtype=np.float32)[:, None]
    m = np.clip((yy - top[None, :]) / 2.0 + 0.5, 0, 1)
    rng = np.random.default_rng(3)
    tex = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 1.3) * 6
    base = np.array([20, 14, 10], np.float32) + tex[..., None]
    canvas[:] = canvas * (1 - m[..., None]) + base * m[..., None]

def hero(out):
    c = sky(); crescent(c, 1010, 150, 62); soil(c)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W * 0.42) / (W * 0.62)) ** 2 + ((yy - H * 0.46) / (H * 0.78)) ** 2)
    c *= (1 - 0.45 * np.clip(r - 0.35, 0, 1) ** 1.5)[..., None]
    gold_line(c, "മണ്ണിലേക്ക് മടങ്ങും", W * 0.38, 236, 94)
    gold_line(c, "മുമ്പേ", W * 0.38, 382, 132)
    brand.paste_rgba(c, brand.tagline("MALAYALAM  ISLAMIC  SONG  ·  LYRICS", 22, 8), W * 0.38, 488, 0.85)
    brand.paste_rgba(c, brand.logo(92), 106, 540, 0.95)
    brand.paste_rgba(c, brand.tagline("MIRAYA  STUDIO", 22, 10), 330, 556, 0.9)
    g = cv2.GaussianBlur(np.random.default_rng(5).standard_normal((H, W)).astype(np.float32), (0, 0), 0.7)
    c += g[..., None] * 2.5
    cv2.imwrite(out, np.clip(c, 0, 255).astype(np.uint8)[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("wrote", out, os.path.getsize(out) // 1024, "KB")

def cards(outdir):
    for n, name in ((1, "quote_1_innale_chirichamukham"), (2, "quote_2_o_manushya"), (3, "quote_3_ya_rabb")):
        im = Image.open(os.path.join(OUTROOT, "reels", f"Reel{n}_cover.jpg")).convert("RGB").resize((720, 1280), Image.LANCZOS)
        p = os.path.join(outdir, name + ".jpg"); im.save(p, quality=86, optimize=True)
        print("wrote", p, os.path.getsize(p) // 1024, "KB")

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    hero(os.path.join(out, "hero_mannilekku_madangum_mumpe.jpg")); cards(out)
