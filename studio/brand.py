"""Channel branding: logo (uses assets/logo/logo.png when present, otherwise a typographic wordmark placeholder)."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
CINZEL = os.path.join(HERE, "assets/fonts/Cinzel[wght].ttf")
LOGO_PNG = os.path.join(HERE, "assets/logo/logo.png")
IVORY = (242, 232, 210); GOLD = (214, 170, 98)

def _tracked(draw, xy, text, font, fill, tracking):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += font.getlength(ch) + tracking
    return x

def wordmark(height=150):
    """Placeholder wordmark: MIRAYA / thin rule / STUDIO. Returns float32 RGBA (0..1)."""
    f1 = ImageFont.truetype(CINZEL, int(height * 0.50)); f1.set_variation_by_axes([500])
    f2 = ImageFont.truetype(CINZEL, int(height * 0.19)); f2.set_variation_by_axes([400])
    t1, t2 = "MIRAYA", "STUDIO"
    tr1, tr2 = height * 0.10, height * 0.42
    w1 = sum(f1.getlength(c) + tr1 for c in t1) - tr1
    w2 = sum(f2.getlength(c) + tr2 for c in t2) - tr2
    W = int(max(w1, w2) + height * 0.4); H = int(height * 1.15)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    _tracked(d, ((W - w1) / 2, 0), t1, f1, IVORY + (255,), tr1)
    ry = int(height * 0.70)
    d.line([(W * 0.18, ry), (W * 0.82, ry)], fill=GOLD + (200,), width=max(1, height // 90))
    _tracked(d, ((W - w2) / 2, ry + height * 0.07), t2, f2, GOLD + (255,), tr2)
    return np.asarray(im, np.float32) / 255.0

def logo(height=150):
    if os.path.exists(LOGO_PNG):
        im = Image.open(LOGO_PNG).convert("RGBA")
        s = height / im.height
        im = im.resize((max(1, int(im.width * s)), height), Image.LANCZOS)
        return np.asarray(im, np.float32) / 255.0
    return wordmark(height)

def tagline(text, size=26, tracking=9, color=GOLD):
    f = ImageFont.truetype(CINZEL, size); f.set_variation_by_axes([400])
    w = int(sum(f.getlength(c) + tracking for c in text)); H = int(size * 1.6)
    im = Image.new("RGBA", (w + 8, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    _tracked(d, (4, size * 0.15), text, f, color + (255,), tracking)
    return np.asarray(im, np.float32) / 255.0

def paste_rgba(dst, src, cx, cy, opacity=1.0, scale=1.0):
    """Alpha-composite float RGBA `src` (0..1) onto float RGB `dst` (0..1 or 0..255 handled by caller) centred at (cx, cy)."""
    if scale != 1.0:
        src = cv2.resize(src, (max(1, int(src.shape[1] * scale)), max(1, int(src.shape[0] * scale))), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC)
    h, w = src.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    s = src[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    a = (s[..., 3:4] * opacity)
    reg = dst[Y0:Y1, X0:X1]
    reg[:] = reg * (1 - a) + s[..., :3] * 255.0 * a
