"""YouTube thumbnails (1280x720 JPG, < 2 MB): three variants for A/B testing.  python3 make_thumbs.py OUTDIR
Real frames/photos from the film, graded like the film, title in bold Malayalam on the left, channel logo."""
import sys, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, cv2
import render as R
import brand
from calli import Line

W, H = 1280, 720
WORK = "/tmp/claude-0/s/988578884311/scratchpad/work"
BOLD = "/usr/share/fonts/opentype/malayalam/Manjari-Bold.otf"
TITLE = ["മണ്ണിലേക്ക്", "മടങ്ങും", "മുമ്പേ"]

def place(img, scale, src_xy, dst_xy):
    """affine: source point src_xy lands on dst_xy, uniformly scaled"""
    M = np.float32([[scale, 0, dst_xy[0] - scale * src_xy[0]], [0, scale, dst_xy[1] - scale * src_xy[1]]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def grade(img, gain=1.0, cool=0.0):
    return R.grade(img, gain, cool, 1.0) * 255.0

def draw_title(canvas, x, y_top, size, step):
    for k, txt in enumerate(TITLE):
        ln = Line(txt, BOLD, size, nib=0.02)
        a, _ = ln.alpha_at(1.5)                                       # fully written
        h, w = a.shape
        cx, cy = x + w / 2, y_top + k * step + h / 2
        x0, y0 = int(cx - w / 2), int(cy - h / 2)
        # shadow
        sh = cv2.GaussianBlur(a, (0, 0), 9) * 0.85
        X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
        sl = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0)); reg = canvas[Y0:Y1, X0:X1]
        reg[:] = reg * (1 - sh[sl][..., None] * 0.9)
        # gold gradient ink
        t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
        col = np.array([255, 233, 168], np.float32) * (1 - t) + np.array([236, 164, 70], np.float32) * t
        reg[:] = reg * (1 - a[sl][..., None]) + col[sl[0]] * a[sl][..., None]

def finish(canvas, out, logo=(1188, 84, 118), tag=(190, H - 54)):
    brand.paste_rgba(canvas, brand.logo(logo[2]), logo[0], logo[1], 0.95)
    if tag: brand.paste_rgba(canvas, brand.tagline("MIRAYA  STUDIO", 26, 12), tag[0], tag[1], 0.9)
    cv2.imwrite(out, np.clip(canvas, 0, 255).astype(np.uint8)[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
    print("wrote", out, os.path.getsize(out) // 1024, "KB")

def left_dark(canvas, strength=0.88, span=0.66):
    x = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]
    canvas *= 1 - strength * np.clip(1 - x / span, 0, 1) ** 1.35
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    canvas *= 1 - 0.35 * np.clip((y - 0.72) / 0.28, 0, 1)

def vignette(canvas):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    canvas *= (1 - 0.32 * np.clip(r - 0.5, 0, 1) ** 1.6)[..., None]

def grain(canvas, amp=3.0):
    g = cv2.GaussianBlur(np.random.default_rng(5).standard_normal((H, W)).astype(np.float32), (0, 0), 0.7)
    canvas += g[..., None] * amp

def make(out):
    os.makedirs(out, exist_ok=True)
    # A - the eye that will close
    fr = f"{out}/_eye.png"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "1.3", "-i", f"{WORK}/clips/900001.mp4", "-frames:v", "1", fr], check=True)
    im = cv2.imread(fr)[:, :, ::-1]; os.remove(fr)
    c = place(im, 1.30, (im.shape[1] * 0.50, im.shape[0] * 0.50), (W * 0.70, H * 0.50)).astype(np.float32)
    c = grade(np.clip(c, 0, 255).astype(np.uint8), 0.95, 0.15)
    left_dark(c); vignette(c); draw_title(c, 64, 62, 150, 188); grain(c); finish(c, f"{out}/Thumbnail_A_eye.jpg")
    # B - the framed photograph: yesterday's smile, today's picture
    im = cv2.imread(f"{WORK}/photos/framed_pic.jpg")[:, :, ::-1]
    c = place(im, 0.395, (im.shape[1] * 0.50, im.shape[0] * 0.50), (W * 0.80, H * 0.50)).astype(np.float32)
    c = grade(np.clip(c, 0, 255).astype(np.uint8), 1.0, 0.0)
    left_dark(c, 0.55, 0.55); vignette(c); draw_title(c, 64, 52, 138, 176); grain(c); finish(c, f"{out}/Thumbnail_B_photograph.jpg", logo=(96, 640, 100), tag=(330, 654))
    # C - only the soil remains: al-Baqi' at dusk
    im = cv2.imread(f"{WORK}/photos/baqi_mound.jpg")[:, :, ::-1]
    s = 1.30 * W / im.shape[1]
    c = place(im, s, (im.shape[1] * 0.50, im.shape[0] * 0.70), (W * 0.66, H * 0.62)).astype(np.float32)
    c = grade(np.clip(c, 0, 255).astype(np.uint8), 1.0, 0.0)
    left_dark(c, 0.80, 0.70); vignette(c); draw_title(c, 64, 62, 150, 188); grain(c); finish(c, f"{out}/Thumbnail_C_soil.jpg")

if __name__ == "__main__":
    make(sys.argv[1])
