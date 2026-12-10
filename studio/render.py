"""Mirayastudio lyric-video compositor.

Footage (real stock clips) -> slow camera move -> unified film grade -> dissolves ->
2.39:1 picture window + calligraphy caption bar -> branding. No sound is generated:
the only audio in the final file is the original song.
"""
import sys, os, math, json, subprocess, time, zlib
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
cv2.setNumThreads(1)
import storyboard as SB
import brand
from calli import Line
from PIL import ImageFont

W, H, FPS = 1920, 1080, 24
PIC_Y0, PIC_H = 78, 804                  # 2.39:1 window
BOT_Y0 = PIC_Y0 + PIC_H                  # caption bar starts here (198 px tall)
CAP_CY = BOT_Y0 + 100
CLIPDIR = "/tmp/claude-0/s/988578884311/scratchpad/work/clips"
CACHE = "/tmp/claude-0/s/988578884311/scratchpad/work/cache"; os.makedirs(CACHE, exist_ok=True)
PHOTODIR = "/tmp/claude-0/s/988578884311/scratchpad/work/photos"
MAXSIDE = 2900
ML_FONT = os.path.join(HERE, "assets/fonts/Manjari-Thin.ttf")
AR_FONT = os.path.join(HERE, "assets/fonts/ArefRuqaa-Regular.ttf")
IVORY = np.array([244, 234, 212], np.float32); GOLD = np.array([255, 190, 108], np.float32)
LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)
sm = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1.0, max(0.0, x)))

# ----------------------------------------------------------------- clip info / stats
_photo_cache = {}
def load_photo(key):
    """Still photograph -> RGB uint8 working copy (long side <= MAXSIDE)."""
    if key not in _photo_cache:
        im = cv2.imread(os.path.join(PHOTODIR, key + ".jpg"), cv2.IMREAD_COLOR)[:, :, ::-1]
        h, w = im.shape[:2]; k = MAXSIDE / max(h, w)
        if k < 1: im = cv2.resize(im, (int(w * k), int(h * k)), interpolation=cv2.INTER_AREA)
        _photo_cache.clear(); _photo_cache[key] = np.ascontiguousarray(im)
    return _photo_cache[key]

def clip_info(c):
    if isinstance(c, str):                      # photograph
        im = load_photo(c); sm_ = cv2.resize(im, (64, 36), interpolation=cv2.INTER_AREA)
        return [im.shape[1], im.shape[0], 24.0, float((sm_.astype(np.float32) @ LUMA).mean() / 255.0)]
    p = os.path.join(CACHE, "clipinfo.json")
    d = json.load(open(p)) if os.path.exists(p) else {}
    if str(c) not in d:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", f"{CLIPDIR}/{c}.mp4"], capture_output=True, text=True).stdout.strip().split(",")
        n, dn = r[2].split("/")
        # luma stats from a few sample frames
        lum = []
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{CLIPDIR}/{c}.mp4"], capture_output=True, text=True).stdout)
        for k in range(6):
            b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{dur*(k+.5)/6:.2f}", "-i", f"{CLIPDIR}/{c}.mp4", "-frames:v", "1", "-vf", "scale=64:36", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
            if len(b) == 64 * 36: lum.append(np.frombuffer(b, np.uint8).mean() / 255.0)
        d[str(c)] = [int(r[0]), int(r[1]), float(n) / float(dn), float(np.median(lum)) if lum else 0.3]
        json.dump(d, open(p, "w"))
    return d[str(c)]

class Reader:
    def __init__(self, clip, src_t0):
        self.w, self.h, self.fps, _ = clip_info(clip)
        self.base = max(0, int(math.floor(src_t0 * self.fps)))
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{self.base/self.fps:.5f}", "-i", f"{CLIPDIR}/{clip}.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=1 << 26)
        self.n = self.w * self.h * 3; self.idx = self.base - 1; self.buf = {}; self.eof = False
    def frame(self, i):
        i = max(i, self.base)
        while self.idx < i and not self.eof:
            b = self.p.stdout.read(self.n)
            if len(b) < self.n: self.eof = True; break
            self.idx += 1; self.buf[self.idx] = np.frombuffer(b, np.uint8).reshape(self.h, self.w, 3)
            if len(self.buf) > 4: self.buf.pop(min(self.buf))
        if i in self.buf: return self.buf[i]
        return self.buf[max(self.buf)] if self.buf else None
    def close(self):
        try: self.p.kill(); self.p.stdout.close()
        except Exception: pass

# ----------------------------------------------------------------- grade
def grade(img_u8, gain, cool=0.0, dim=1.0):
    x = img_u8.astype(np.float32) * (1.0 / 255.0)
    x *= gain * dim
    np.clip(x, 0, 1, out=x)
    s = x * x * (3 - 2 * x)
    x = x * 0.55 + s * 0.45                                  # filmic contrast
    L = (x * LUMA).sum(-1, keepdims=True)
    x = L + (x - L) * (0.80 - 0.26 * cool)                   # restrained colour
    sh = np.clip(1 - L * 2.3, 0, 1) ** 1.6
    hi = np.clip(L * 1.7 - 0.40, 0, 1) ** 1.2
    teal = np.array([-0.014, 0.008, 0.030], np.float32)
    warm = np.array([0.050, 0.022, -0.024], np.float32) * (1 - cool) + np.array([-0.012, 0.004, 0.034], np.float32) * cool
    x += sh * teal + hi * warm
    x = x * 0.965 + 0.010
    return x

_vig = None
def vignette():
    global _vig
    if _vig is None:
        yy, xx = np.mgrid[0:PIC_H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - PIC_H / 2) / (PIC_H / 2)) ** 2) / 1.35
        _vig = (1 - 0.50 * np.clip(r, 0, 1.3) ** 2.4)[..., None].astype(np.float32)
    return _vig

def post(pic, rng, fnum):
    """pic float32 0..1 (PIC_H, W, 3) -> sharpen, halation, vignette, grain."""
    bl = cv2.GaussianBlur(pic, (0, 0), 1.1)
    pic = cv2.addWeighted(pic, 1.38, bl, -0.38, 0)
    small = cv2.resize(pic, (W // 4, PIC_H // 4), interpolation=cv2.INTER_AREA)
    hl = np.clip(small - 0.62, 0, None) * 2.4
    hl = cv2.GaussianBlur(hl, (0, 0), 7)
    hl = cv2.resize(hl, (W, PIC_H), interpolation=cv2.INTER_CUBIC)
    pic = pic + hl * np.array([0.55, 0.30, 0.16], np.float32) * 0.5
    pic = pic * vignette()
    L = pic.mean(-1, keepdims=True)
    g = rng.standard_normal((PIC_H, W)).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 0.75)[..., None] * 1.9
    pic = pic + g * (0.011 + 0.010 * (1 - np.abs(L - 0.4)))
    return np.clip(pic, 0, 1)

# ----------------------------------------------------------------- shot runtime
class ShotRT:
    def __init__(self, i):
        s = SB.S[i]; self.i = i; self.s = s
        self.w, self.h, self.fps, self.luma = clip_info(s["clip"])
        self.gain = float(np.clip(0.30 / max(self.luma, 1e-3), 0.55, 1.0)) * (10 ** (s.get("exp", 0.0)))
        d_in = s["trans"][1] / 2 if i > 0 else 0
        nxt = SB.S[i + 1] if i + 1 < len(SB.S) else None
        self.vis0 = s["t"] - (s["trans"][1] / 2 if i > 0 else 0)
        self.vis1 = s["t_end"] + (nxt["trans"][1] / 2 if nxt else 0)
        self.reader = None
        self.photo = isinstance(s["clip"], str)
        self.gimg = None
    def src_time(self, t):
        return self.s["ino"] + max(0.0, t - self.s["t"]) * self.s["speed"]
    def raw(self, t):
        if self.photo: return load_photo(self.s["clip"])
        st = self.src_time(t)
        if self.reader is None: self.reader = Reader(self.s["clip"], st)
        f = st * self.fps; i0 = int(math.floor(f + (0.5 if self.s["speed"] >= 0.97 else 0.0))); a = f - i0 if self.s["speed"] < 0.97 else 0.0
        A = self.reader.frame(i0)
        if A is None: return None
        if a > 0.04 and self.s["speed"] < 0.97:             # blend only when slowed; at 1x show the nearest frame (no ghosting)
            B = self.reader.frame(i0 + 1)
            if B is not None and B is not A: return cv2.addWeighted(A, 1 - a, B, a, 0)
        return A
    def close(self):
        if self.reader: self.reader.close(); self.reader = None
    def window(self, t):
        u = (t - self.vis0) / max(1e-3, self.vis1 - self.vis0); u = min(1, max(0, u))
        u = 0.5 * u + 0.5 * (0.5 - 0.5 * math.cos(math.pi * u))
        m = self.s["motion"]; fx = self.s.get("fx", 0.5); fy = self.s.get("fy", 0.5)
        s0 = max(W / self.w, PIC_H / self.h); Wc, Hc = W / s0, PIC_H / s0
        fx1 = self.s.get("fx1", fx); fy1 = self.s.get("fy1", fy)       # optional pan target
        cx, cy = (fx + (fx1 - fx) * u) * self.w, (fy + (fy1 - fy) * u) * self.h
        zz = self.s.get("zoom", 0.085 if not self.photo else 0.11)
        if m == "push": z = 1.0 + zz * u
        elif m == "pull": z = 1.0 + zz - zz * u
        elif m == "still": z = 1.0 + 0.028 * u
        elif m in ("left", "right"):
            z = 1.14
        else: z = 1.05
        ww, hh = Wc / z, Hc / z
        if m == "left": cx = (self.w - ww / 2) * (1 - u) + (ww / 2) * u if fx == 0.5 else cx
        if m == "right": cx = (ww / 2) * (1 - u) + (self.w - ww / 2) * u if fx == 0.5 else cx
        if m == "rise": cy = (self.h - hh / 2) * (1 - u) * 0.85 + (hh / 2 + (self.h - hh) * 0.15) * u + 0.0
        if m == "fall": cy = (hh / 2) * (1 - u) + (self.h - hh / 2) * u
        cx = min(max(cx, ww / 2), self.w - ww / 2); cy = min(max(cy, hh / 2), self.h - hh / 2)
        sc = W / ww
        return np.array([[sc, 0, W / 2 - sc * cx], [0, sc, PIC_H / 2 - sc * cy]], np.float32)
    def pic(self, t):
        if self.photo:
            if self.gimg is None:
                self.gimg = grade(load_photo(self.s["clip"]), self.gain, self.s.get("cool", 0.0), self.s.get("dim", 1.0))
            g = self.gimg
        else:
            fr = self.raw(t)
            if fr is None: return None
            g = grade(fr, self.gain, self.s.get("cool", 0.0), self.s.get("dim", 1.0))
        return cv2.warpAffine(g, self.window(t), (W, PIC_H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

# ----------------------------------------------------------------- captions
T = json.load(open(os.path.join(HERE, "timing.json")))
LEAD = 0.10            # ink reaches a letter slightly before its sung peak
def autosize(text, font, base, maxw, rtl=False):
    f = ImageFont.truetype(font, base)
    kw = dict(direction="rtl", language="ar") if rtl else {}
    wd = f.getlength(text, **kw)
    return int(base * min(1.0, maxw / (wd * 1.04)))

def caption_schedule():
    out = []
    n = len(T)
    for i, l in enumerate(T):
        chars = l["chars"]; s, e = chars[0], l["e"]
        t0 = s - LEAD - 0.18                                    # pen touches paper
        nxt = (T[i + 1]["chars"][0] - LEAD - 0.18) if i + 1 < n else 1e9
        f0 = e + 0.8; f1 = f0 + 0.9
        if nxt < f1:
            f1 = nxt + 0.12; f0 = f1 - 0.50
        out.append(dict(i=i, text=l["text"], kind=l["kind"], t0=t0, f0=f0, f1=f1, echo=l.get("echo", False), chars=chars, wl=l["wl"]))
    return out
CAPS = caption_schedule()

def build_knots(ln, c):
    """(times, progress) pairs: ink position follows the sung characters (time of each romanised letter)."""
    words = c["text"].split(); wl = c["wl"]; chars = c["chars"]
    spans = ln.word_spans(len(words), rtl=(c["kind"] == "ar"))
    kt, kp = [chars[0] - LEAD - 0.18], [0.0]
    k = 0
    for w, n in enumerate(wl):
        p0, p1 = spans[w]
        for j in range(n):
            kt.append(chars[k] - LEAD); kp.append(p0 + (p1 - p0) * j / n); k += 1
        last = chars[k - 1]
        nxt = chars[k] if k < len(chars) else None
        end = last + (min(0.30, 0.5 * (nxt - last)) if nxt is not None else 0.45)
        if nxt is None: end = max(end, chars[0] - LEAD + 1.4)       # never write a line faster than 1.4 s
        kt.append(end); kp.append(p1)
    kt = np.array(kt); kp = np.array(kp)
    for i in range(1, len(kt)): kt[i] = max(kt[i], kt[i - 1] + 0.01)
    kp = np.maximum.accumulate(kp)
    return kt, kp

class CaptionCache:
    def __init__(self): self.lines = {}
    def get(self, c):
        if c["i"] not in self.lines:
            if c["kind"] == "ar":
                size = autosize(c["text"], AR_FONT, 132, 1500, rtl=True)
                ln = Line(c["text"], AR_FONT, size, rtl=True, nib_angle=30, nib=0.018)
            else:
                size = autosize(c["text"], ML_FONT, 116, 1560)
                ln = Line(c["text"], ML_FONT, size)
            # keep inside the 198px bar
            if ln.h > 176:
                k = 176.0 / ln.h; size = int(size * k)
                ln = Line(c["text"], AR_FONT if c["kind"] == "ar" else ML_FONT, size, rtl=(c["kind"] == "ar"), **(dict(nib_angle=30, nib=0.018) if c["kind"] == "ar" else {}))
            ln.kt, ln.kp = build_knots(ln, c)
            self.lines[c["i"]] = ln
        return self.lines[c["i"]]
    def drop(self, i): self.lines.pop(i, None)

def draw_line(canvas, ln, p, fade, cx, cy, tint=1.0):
    a, glow = ln.alpha_at(p)
    dens = ln.density_small()
    h, w = a.shape
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(canvas.shape[1], x0 + w), min(canvas.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    sl = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0))
    a_ = a[sl] * fade; g_ = glow[sl]; d_ = dens[sl]
    reg = canvas[Y0:Y1, X0:X1]
    halo = cv2.GaussianBlur(a_, (0, 0), 9) * 0.20
    reg[:] = reg * (1 - halo[..., None]) + np.array([200, 150, 80], np.float32) * halo[..., None]
    col = IVORY[None, None, :] * (1 - 0.55 * g_[..., None]) + GOLD[None, None, :] * (0.55 * g_[..., None])
    col = col * d_[..., None] * tint
    reg[:] = reg * (1 - a_[..., None]) + col * a_[..., None]

# ----------------------------------------------------------------- overlays: logo, credits, title, end card
CREDITS = [  # (English label, Malayalam name) - shown in the black caption bar before the first lyric
    ("LYRICS",   "ജാബിർ വരിക്കോടൻ"),
    ("SUNG BY",  "മിറായ"),
    ("EDITING",  "ജാബിർ വരിക്കോടൻ"),
]
CARD_T0, CARD_DT = 14.4, 2.5

class Branding:
    def __init__(self):
        self.logo_bug = brand.logo(56)
        self.logo_end = brand.logo(540)
        self.pres_en = brand.tagline("MIRAYA  STUDIO  PRESENTS", 27, 11)
        self.labels = [brand.tagline(lbl, 25, 11) for lbl, _ in CREDITS]
        self.attrib = brand.tagline("VISUALS  \u00b7  MIXKIT  \u00b7  WIKIMEDIA COMMONS CONTRIBUTORS", 17, 5)
        self.title_lines = None
    def _lazy(self):
        if self.title_lines is None:
            self.title_lines = [Line("മണ്ണിലേക്ക്", ML_FONT, 175, nib=0.05), Line("മടങ്ങും മുമ്പേ", ML_FONT, 175, nib=0.05)]
            self.pres_ml = Line("മിറായ സ്റ്റുഡിയോ അവതരിപ്പിക്കുന്നു", ML_FONT, 84, nib=0.05)
            self.names = [Line(n, ML_FONT, 66, nib=0.05) for _, n in CREDITS]
        return self.title_lines
    def draw(self, frame, t, pic_dim):
        tl = self._lazy() if t < 22.5 else None
        cy = PIC_Y0 + PIC_H / 2
        # "Miraya Studio presents" over the opening rain shot
        if 1.4 < t < 8.2:
            fade = sm((t - 1.4) / 0.01) * (1 - sm((t - 6.6) / 1.4))
            p = (t - 1.6) / 3.6
            if p > 0: draw_line(frame, self.pres_ml, min(p, 1.4), fade, W / 2, cy - 14)
            if t > 4.6:
                a = sm((t - 4.6) / 1.2) * (1 - sm((t - 6.6) / 1.4)) * 0.9
                brand.paste_rgba(frame, self.pres_en, W / 2, cy + 78, a)
        # title card
        if 9.6 < t < 21.8:
            fade = sm((t - 9.6) / 0.01) * (1 - sm((t - 20.2) / 1.5))
            p1 = (t - 9.8) / 2.4; p2 = (t - 11.8) / 2.8
            if p1 > 0: draw_line(frame, tl[0], min(p1, 1.4), fade, W / 2, cy - 108)
            if p2 > 0: draw_line(frame, tl[1], min(p2, 1.4), fade, W / 2, cy + 78)
        # opening credits, one card at a time in the black bar (clear of the picture)
        for k in range(len(CREDITS)):
            t0 = CARD_T0 + k * CARD_DT
            if t0 <= t < t0 + CARD_DT:
                u = t - t0
                a = sm(u / 0.45) * (1 - sm((u - (CARD_DT - 0.45)) / 0.45))
                brand.paste_rgba(frame, self.labels[k], W / 2, CAP_CY - 40, a * 0.95)
                p = (u - 0.25) / 1.15
                if p > 0: draw_line(frame, self.names[k], min(p, 1.4), a, W / 2, CAP_CY + 22)
        # watermark bug (top bar, right)
        if 22.0 < t < 361.0:
            a = 0.72 * sm((t - 22.0) / 2.0) * (1 - sm((t - 359.5) / 1.5))
            brand.paste_rgba(frame, self.logo_bug, W - 64, PIC_Y0 / 2, a)
        # end card
        if t > 361.4:
            a = sm((t - 362.0) / 1.6) * (1 - sm((t - 368.4) / 1.0))
            brand.paste_rgba(frame, self.logo_end, W / 2, H / 2 - 36, a, 1.0)
            a2 = sm((t - 364.0) / 1.4) * (1 - sm((t - 368.4) / 1.0)) * 0.6
            brand.paste_rgba(frame, self.attrib, W / 2, H - 70, a2)

# ----------------------------------------------------------------- compositor
class Compositor:
    def __init__(self, t0):
        SB.finalize()
        self.shots = {}; self.caps = CaptionCache(); self.brand = Branding()
        self.rng = np.random.default_rng(1234 + int(t0 * 10))
    def shot(self, i):
        if i not in self.shots: self.shots[i] = ShotRT(i)
        return self.shots[i]
    def prune(self, keep):
        for i in list(self.shots):
            if i not in keep: self.shots.pop(i).close()
    def visible(self, t):
        v = [i for i, s in enumerate(SB.S) if self.shot(i).vis0 <= t <= self.shot(i).vis1]
        return v
    def picture(self, t):
        S = SB.S
        # find the main shot: last shot whose cut time has passed
        k = max([i for i, s in enumerate(S) if s["t"] - (s["trans"][1] / 2 if i > 0 else 0) <= t] or [0])
        cur = S[k]; d = cur["trans"][1]
        keep = {k}
        pic = None
        if k > 0 and t < cur["t"] + d / 2:
            p = (t - (cur["t"] - d / 2)) / d
            prev = k - 1; keep.add(prev)
            if cur["trans"][0] == "k":      # dip to black
                if p < 0.5: pic = self.shot(prev).pic(t); w = 1 - sm(p / 0.5); pic = None if pic is None else pic * w
                else: pic = self.shot(k).pic(t); w = sm((p - 0.5) / 0.5); pic = None if pic is None else pic * w
            else:
                A = self.shot(prev).pic(t); B = self.shot(k).pic(t); a = sm(p)
                pic = B if A is None else (A if B is None else A * (1 - a) + B * a)
        else:
            pic = self.shot(k).pic(t)
            if k == 0 and cur["trans"][0] == "k" and t < d:
                pic = pic * sm(t / d)
        self.prune(keep)
        if pic is None: pic = np.zeros((PIC_H, W, 3), np.float32)
        return pic
    def frame(self, t, fnum):
        pic = self.picture(t)
        # title: darken the plate under the calligraphy
        if 9.4 < t < 21.8:
            dm = 1 - 0.50 * sm((t - 9.4) / 1.2) * (1 - sm((t - 20.4) / 1.4))
            pic = pic * dm
        # end card: close the picture to black
        if t > 359.0: pic = pic * (1 - sm((t - 359.0) / 2.6))
        pic = post(pic, self.rng, fnum)
        canvas = np.zeros((H, W, 3), np.float32)
        canvas[PIC_Y0:PIC_Y0 + PIC_H] = pic * 255.0
        # captions
        for c in CAPS:
            if c["t0"] - 0.1 <= t <= c["f1"] + 0.1:
                ln = self.caps.get(c)
                p = float(np.interp(t, ln.kt, ln.kp, left=-1.0, right=1.0))
                if p < 0: continue
                fade = 1.0 - sm((t - c["f0"]) / max(0.1, c["f1"] - c["f0"]))
                if fade <= 0.002: continue
                draw_line(canvas, ln, p, fade, W / 2, CAP_CY, tint=0.8 if c["echo"] else 1.0)
            elif t > c["f1"] + 0.1 and c["i"] in self.caps.lines: self.caps.drop(c["i"])
        self.brand.draw(canvas, t, 1.0)
        # global fade in/out
        if t > SB.END_VIDEO - 0.8: canvas *= 1 - sm((t - (SB.END_VIDEO - 0.8)) / 0.8)
        return np.clip(canvas, 0, 255).astype(np.uint8)

def encoder(path, preview=False):
    crf = "26" if preview else "18"
    return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast" if preview else "medium", "-crf", crf, "-threads", "2", "-pix_fmt", "yuv420p", "-profile:v", "high", "-g", "48", "-bf", "2",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", path], stdin=subprocess.PIPE)

def render_range(f0, f1, out, preview=False):
    comp = Compositor(f0 / FPS); enc = encoder(out, preview); t_start = time.time()
    for f in range(f0, f1):
        t = f / FPS
        enc.stdin.write(comp.frame(t, f).tobytes())
        if (f - f0) % 120 == 0:
            print(f"[{out}] {f-f0}/{f1-f0} {(time.time()-t_start):.0f}s", flush=True)
    enc.stdin.close(); enc.wait()

def render_stills(times, outdir):
    from PIL import Image
    os.makedirs(outdir, exist_ok=True)
    for t in times:
        comp = Compositor(t)
        fr = comp.frame(t, int(t * FPS))
        Image.fromarray(fr).save(f"{outdir}/t{t:07.2f}.png")
        for s in comp.shots.values(): s.close()
        print("still", t, flush=True)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        render_stills([float(x) for x in sys.argv[3:]], sys.argv[2])
    elif mode == "range":
        render_range(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], preview=(len(sys.argv) > 5 and sys.argv[5] == "preview"))
