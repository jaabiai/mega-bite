"""Clean the supplied channel intro: (1) correct the tagline typo "RELECTION" -> "REFLECTION",
(2) remove the generator's corner mark. Works on the SDR 1080p/24 PNG frames dumped by assemble.sh.
usage: fix_intro.py FRAMES_IN_DIR FRAMES_OUT_DIR"""
import sys, os, glob
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CINZEL = os.path.join(HERE, "../assets/fonts/Cinzel[wght].ttf")
OLD, NEW = "A RELECTION FOR THE HEART", "A REFLECTION FOR THE HEART"
BX0, BX1, BY0, BY1 = 470, 1570, 1002, 1066          # search band for the tagline
VX0, VX1, VY0, VY1 = 1858, 1916, 1034, 1074         # corner mark search box

def load(p): return np.asarray(Image.open(p).convert("RGB"))

def tag_diff(im):
    """darkness of text relative to local background, gold excluded"""
    band = im[BY0:BY1, BX0:BX1].astype(np.float32)
    lum = band.mean(2)
    closed = cv2.morphologyEx(lum, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (19, 19)))
    d = closed - lum
    gold = (band[..., 0] - band[..., 2]) > 45
    d[gold] = 0
    return d, closed

def main(src, dst):
    os.makedirs(dst, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "f_*.png"))); N = len(files)
    # ---------- pass 1: per-frame stats, static corner-mark mask
    stats = []; vcount = np.zeros((VY1 - VY0, VX1 - VX0), np.float32)
    for i, f in enumerate(files):
        im = load(f)
        d, _ = tag_diff(im)
        p = float(np.percentile(d, 99.5))
        m = (d > max(8.0, 0.3 * p)).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        ys, xs = np.where(m > 0)
        bb = None
        if p > 60 and len(xs) > 2000:
            bb = (float(np.percentile(xs, 0.5)) + BX0, float(np.percentile(xs, 99.5)) + BX0,
                  float(np.percentile(ys, 0.5)) + BY0, float(np.percentile(ys, 99.5)) + BY0)
        stats.append(dict(p=p, bb=bb))
        vb = im[VY0:VY1, VX0:VX1].astype(np.float32)
        vcount += (vb.min(2) > 190)
    full = float(np.median([s["p"] for s in stats[-30:]])); floor = 28.0
    for s in stats: s["alpha"] = float(np.clip((s["p"] - floor) / (full - floor), 0, 1))
    # corner-mark mask: bright-white pixels present in most frames, grown to cover outline/antialiasing
    vm = (vcount >= 0.5 * N).astype(np.uint8)
    vm = cv2.dilate(vm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    print("corner mask px", int(vm.sum()), flush=True)
    # geometry model (smooth, extrapolated back to where the line starts to fade in)
    ok = [i for i, s in enumerate(stats) if s["bb"] and s["alpha"] > 0.45]
    t = np.array(ok, float); geo = {}
    for k, name in enumerate(["x0", "x1", "y0", "y1"]):
        v = np.array([stats[i]["bb"][k] for i in ok], float)
        geo[name] = np.poly1d(np.polyfit(t, v, 1))
    # ---------- font fitting (size from cap height, tracking from width) on the reference frame
    ref = ok[-1]; x0, x1, y0, y1 = [float(geo[n](ref)) for n in ["x0", "x1", "y0", "y1"]]
    def render(text, size, tr):
        f = ImageFont.truetype(CINZEL, size * 4); f.set_variation_by_axes([700])
        adv = [f.getlength(c) + tr * 4 for c in text]
        W = int(sum(adv) + 40); Hh = int(size * 4 * 1.6)
        im = Image.new("L", (W, Hh), 0); d = ImageDraw.Draw(im); x = 20
        for c, a in zip(text, adv):
            d.text((x, 10), c, font=f, fill=255); x += a
        arr = np.asarray(im); ys, xs = np.where(arr > 40)
        arr = arr[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        return arr
    # size so that the OLD string's height matches
    s0 = 40; a0 = render(OLD, s0, 6); size = s0 * (y1 - y0 + 1) / (a0.shape[0] / 4)
    def solve_tr(text, W):
        lo, hi = -10.0, 30.0
        for _ in range(30):
            mid = (lo + hi) / 2
            w = render(text, size, mid).shape[1] / 4
            lo, hi = (mid, hi) if w < W else (lo, mid)
        return (lo + hi) / 2
    tr_old = solve_tr(OLD, x1 - x0 + 1)
    print("size", round(size, 1), "tracking old", round(tr_old, 2), flush=True)
    tr_new = solve_tr(NEW, x1 - x0 + 1)          # same overall width as the old line -> same layout
    print('tracking new', round(tr_new, 2), flush=True)
    text_col = np.array([0, 74, 51], np.float32)
    # ---------- pass 2
    for i, f in enumerate(files):
        im = load(f).copy()
        # (a) corner mark
        reg = np.ascontiguousarray(im[VY0:VY1, VX0:VX1])
        im[VY0:VY1, VX0:VX1] = cv2.inpaint(reg, vm, 4, cv2.INPAINT_TELEA)
        # (b) tagline
        a = stats[i]["alpha"]
        if a > 0.03:
            gx0, gx1, gy0, gy1 = [float(geo[n](i)) for n in ["x0", "x1", "y0", "y1"]]
            d, _ = tag_diff(im)
            thr = max(4.0, 0.14 * stats[i]['p']) if a > 0.9 else max(2.5, 0.05 * stats[i]['p'])
            m = (d > thr).astype(np.uint8)
            # keep only what lies inside the (padded) geometry model
            gm = np.zeros_like(m); pad = 8 if a > 0.9 else 16
            gm[max(0, int(gy0 - 6 - BY0)):max(0, int(gy1 + 6 - BY0)), max(0, int(gx0 - pad - BX0)):max(0, int(gx1 + pad - BX0))] = 1
            m = m * gm
            m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, ((11, 11) if a > 0.9 else (17, 17))))
            band = np.ascontiguousarray(im[BY0:BY1, BX0:BX1])
            fill = cv2.inpaint(band, m, 5, cv2.INPAINT_TELEA)
            im[BY0:BY1, BX0:BX1] = fill
            # new text
            Wt = gx1 - gx0 + 1; Ht = gy1 - gy0 + 1
            k = Wt / (x1 - x0 + 1)
            arr = render(NEW, size * k, tr_new * k)
            h, w = arr.shape; cov = cv2.resize(arr, (max(1, int(round(w / 4))), max(1, int(round(h / 4)))), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
            cx, cy = (gx0 + gx1) / 2, (gy0 + gy1) / 2
            px, py = int(round(cx - cov.shape[1] / 2)), int(round(cy - cov.shape[0] / 2))
            A = a * cov[..., None]
            reg = im[py:py + cov.shape[0], px:px + cov.shape[1]].astype(np.float32)
            im[py:py + cov.shape[0], px:px + cov.shape[1]] = np.clip(reg * (1 - A) + text_col * A, 0, 255).astype(np.uint8)
        Image.fromarray(im).save(os.path.join(dst, os.path.basename(f)))
    print("done", flush=True)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
