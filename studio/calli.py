"""Calligraphy write-on engine.

Takes a line of text and a pen-script font, thickens the hairline strokes with a
slanted broad-nib model (thick/thin contrast depends on stroke direction), traces the
stroke skeleton and builds a per-pixel "time written" map. Rendering a frame is then a
threshold of that map, so the ink follows the pen path stroke by stroke.
"""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from skimage.morphology import skeletonize
from skimage.graph import MCP_Geometric
from scipy import ndimage as ndi

SS = 2  # supersampling used for the mask / skeleton work

def render_mask(text, font_path, size, rtl=False, lang=None, pad=40, features=None):
    f = ImageFont.truetype(font_path, size * SS, layout_engine=ImageFont.Layout.RAQM)
    kw = {}
    if rtl: kw.update(direction="rtl", language="ar")
    if lang and not rtl: kw.update(language=lang)
    if features: kw["features"] = features
    l, t, r, b = f.getbbox(text, **kw)
    W, H = (r - l) + 2 * pad * SS, (b - t) + 2 * pad * SS
    im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).text((pad * SS - l, pad * SS - t), text, font=f, fill=255, **kw)
    return np.array(im)

def nib_thicken(mask, size, angle_deg=35, nib=0.07, iso=0.002, soften=0.003):
    """Broad-nib dilation: a slanted line structuring element + a little isotropic spread."""
    L = max(3, int(size * SS * nib))
    k = np.zeros((L * 2 + 1, L * 2 + 1), np.uint8)
    a = np.deg2rad(angle_deg)
    c = L
    p0 = (int(round(c - np.cos(a) * L / 2)), int(round(c + np.sin(a) * L / 2)))
    p1 = (int(round(c + np.cos(a) * L / 2)), int(round(c - np.sin(a) * L / 2)))
    cv2.line(k, p0, p1, 1, 1)
    m = cv2.dilate(mask, k)
    r = max(1, int(size * SS * iso))
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    # round the corners so the ink reads as brush/pen, not stamped
    s = max(1, int(size * SS * soften))
    m = cv2.GaussianBlur(m, (0, 0), s)
    return (m > 120).astype(np.uint8) * 255

def time_map(mask, rtl=False):
    """Per-pixel normalised writing time 0..1 following the skeleton, glyph cluster by cluster."""
    binm = mask > 0
    skel = skeletonize(binm)
    lab, n = ndi.label(binm, structure=np.ones((3, 3)))
    T = np.full(mask.shape, np.inf, np.float32)
    comps = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(skel & (lab == i))
        if len(xs) < 3:
            continue
        comps.append((i, xs.min(), xs.max(), len(xs)))
    # writing order: left-to-right (or right-to-left), by component centre
    comps.sort(key=lambda c: -(c[1] + c[2]) if rtl else (c[1] + c[2]))
    total = sum(c[3] for c in comps) + 1e-6
    cursor = 0.0
    sk_t = np.full(mask.shape, np.inf, np.float32)
    for i, x0, x1, ln in comps:
        sel = skel & (lab == i)
        ys, xs = np.nonzero(sel)
        # start: the extreme endpoint (leftmost for LTR, rightmost for RTL), preferring higher points
        nb = ndi.convolve(sel.astype(np.uint8), np.ones((3, 3), np.uint8), mode="constant") - 1
        ends = np.argwhere(sel & (nb == 1))
        pts = ends if len(ends) else np.argwhere(sel)
        key = (-pts[:, 1] if rtl else pts[:, 1]) * 1.0 + pts[:, 0] * 0.15
        sy, sx = pts[np.argmin(key)]
        cost = np.where(sel, 1.0, np.inf)
        d, _ = MCP_Geometric(cost, fully_connected=True).find_costs([(int(sy), int(sx))])
        d = np.where(sel, d, np.inf)
        dm = d[np.isfinite(d)].max() if np.isfinite(d).any() else 1.0
        # time share proportional to stroke length; pen-lift pause between clusters
        share = ln / total
        sk_t[sel] = cursor + (d[sel] / max(dm, 1)) * share
        cursor += share
    # propagate skeleton time to every ink pixel via nearest skeleton pixel
    valid = np.isfinite(sk_t)
    idx = ndi.distance_transform_edt(~valid, return_distances=False, return_indices=True)
    T = sk_t[idx[0], idx[1]]
    T[~binm] = np.inf
    T = T / max(cursor, 1e-6)
    return T.astype(np.float32), skel

class Line:
    """Precomputed calligraphy line, ready to be drawn at any progress."""
    def __init__(self, text, font_path, size, rtl=False, lang=None, nib_angle=35, nib=0.05, thicken=True):
        m = render_mask(text, font_path, size, rtl=rtl, lang=lang)
        if thicken:
            m = nib_thicken(m, size, angle_deg=nib_angle, nib=nib)
        # crop tight
        ys, xs = np.nonzero(m)
        pad = 24 * SS
        y0, y1 = max(0, ys.min() - pad), min(m.shape[0], ys.max() + pad)
        x0, x1 = max(0, xs.min() - pad), min(m.shape[1], xs.max() + pad)
        self.mask = m[y0:y1, x0:x1]
        self.T, self.skel = time_map(self.mask, rtl=rtl)
        self.h, self.w = self.mask.shape[0] // SS, self.mask.shape[1] // SS
        import zlib; rng = np.random.default_rng(zlib.crc32(text.encode()))
        # fibre texture for ink density variation
        tex = cv2.GaussianBlur(rng.random(self.mask.shape).astype(np.float32), (0, 0), 1.6)
        tex = (tex - tex.mean()) / (tex.std() + 1e-6)
        self.tex = tex
        base = cv2.GaussianBlur(self.mask.astype(np.float32) / 255, (0, 0), 0.8 * SS)
        # ink on paper: edges wander slightly with the paper fibre
        rough = np.clip((base + 0.055 * tex * (base * (1 - base) * 4) - 0.5) / 0.30 + 0.5, 0, 1)
        self.soft_edge = rough.astype(np.float32)
        self.density = (0.985 + 0.015 * tex).astype(np.float32)

    def alpha_at(self, p, tip=0.035, wet=0.10):
        """p in 0..1 writing progress. Returns (alpha, tipglow) at output resolution."""
        T = self.T
        a = np.clip((p - T) / tip, 0, 1) * (T < 9)  # soft front
        a = a * self.soft_edge
        glow = np.exp(-(((p - T) / wet) ** 2)) * (T < 9) * (T <= p + 0.02) * self.soft_edge
        a = cv2.resize(a, (self.w, self.h), interpolation=cv2.INTER_AREA)
        glow = cv2.resize(glow, (self.w, self.h), interpolation=cv2.INTER_AREA)
        return a, glow

    def density_small(self):
        if not hasattr(self, "_dens"):
            self._dens = cv2.resize(self.density, (self.w, self.h), interpolation=cv2.INTER_AREA)
        return self._dens

    def word_spans(self, nwords, rtl=False):
        """Writing-progress range (p0,p1) of each word (reading order), found from the ink gaps of the rendered line."""
        ink = (self.mask > 0).any(axis=0)
        xs = np.nonzero(ink)[0]; x0, x1 = int(xs.min()), int(xs.max())
        gaps, run = [], None
        for x in range(x0, x1 + 1):
            if not ink[x]:
                if run is None: run = x
            elif run is not None:
                gaps.append((x - run, run, x - 1)); run = None
        big = sorted(gaps, key=lambda g: -g[0])[:max(0, nwords - 1)]
        big.sort(key=lambda g: g[1])
        edges = [x0 - 1] + [(g[1] + g[2]) // 2 for g in big] + [x1 + 1]
        spans = [(edges[k] + 1, edges[k + 1]) for k in range(len(edges) - 1)]
        if rtl: spans = spans[::-1]
        pr = []
        for a, b in spans:
            v = self.T[:, a:b + 1]; v = v[v < 9]
            pr.append((float(np.percentile(v, 2)), float(np.percentile(v, 98))) if v.size else (0.0, 1.0))
        out = []
        for k, (p0, p1) in enumerate(pr):
            lo = 0.0 if k == 0 else 0.5 * (pr[k - 1][1] + p0)
            hi = 1.0 if k == len(pr) - 1 else 0.5 * (p1 + pr[k + 1][0])
            out.append((min(lo, hi), max(lo, hi)))
        return out

