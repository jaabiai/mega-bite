"""Mirayastudio LYRIC Reels (9:16, 1080x1920).

No footage: the pen-written calligraphy is the picture. Behind it a slow, abstract Islamic atmosphere - a deep colour glow that
breathes with the song, a faint eight-pointed-star lattice, soft light shafts and drifting gold dust (soil / time).
Same three song windows as render_reel.py (REELS), same pen timing as the long film, song audio only.

  python3 render_lyric.py info   <reel>
  python3 render_lyric.py stills <reel> <outdir> <t_reel> ...
  python3 render_lyric.py range  <reel> <f0> <f1> <out.mp4>
"""
import sys, os, json, math, time, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, cv2
import render_reel as RR            # patches render.py to 1080x1920 and holds the three reel windows
import render as R
import brand
from lyric_themes import THEMES, env_at
from calli import Line
from PIL import ImageFont

W, H, FPS = 1080, 1920, 24
TAIL = RR.TAIL
sm = R.sm
TEXT_CY = 905                        # centre of the lyric block (safe zone of phone UIs)
TEXT_MAXW = 960
LINE_STEP = 150

SPLIT_AT = {18: [2], 25: [2], 40: [2]}      # phrase-aware line breaks (word indices)
SONG_TITLE = "മണ്ണിലേക്ക് മടങ്ങും മുമ്പേ"

def spec_of(n):
    s = dict(RR.REELS[n]); s["r_end"] = s["b"] - s["a"]; s["total"] = s["r_end"] + TAIL
    s["frames"] = int(round(s["total"] * FPS)); return s

# ---------------------------------------------------------------- lyric lines: 1-3 pen-written lines, big, centred
class LyricCaps:
    def __init__(self): self.cache = {}
    def parts(self, c):
        key = c["i"]
        if key in self.cache: return self.cache[key]
        rtl = c["kind"] == "ar"
        font = R.AR_FONT if rtl else R.ML_FONT
        base = 158 if rtl else 122
        kw = dict(direction="rtl", language="ar") if rtl else {}
        f = ImageFont.truetype(font, base)
        words = c["text"].split(); wl = c["wl"]; chars = c["chars"]
        assert len(words) == len(wl) and sum(wl) == len(chars), (c["text"], wl, len(chars))
        width = lambda a, b: f.getlength(" ".join(words[a:b]), **kw) * 1.04
        def cost(br):
            e = [0] + list(br) + [len(words)]
            ws = [width(e[k], e[k + 1]) for k in range(len(e) - 1)]
            return max(ws), sum(w * w for w in ws)
        if key in SPLIT_AT: breaks = SPLIT_AT[key]
        else:
            breaks = []
            for n in (1, 2, 3):
                if n - 1 > len(words) - 1: break
                best = min(itertools.combinations(range(1, len(words)), n - 1), key=cost)
                breaks = list(best)
                if cost(best)[0] <= TEXT_MAXW / 0.90: break
        edges = [0] + list(breaks) + [len(words)]
        subs = []
        for k in range(len(edges) - 1):
            w0, w1 = edges[k], edges[k + 1]; c0 = sum(wl[:w0]); c1 = sum(wl[:w1])
            sub = dict(c); sub.update(text=" ".join(words[w0:w1]), wl=wl[w0:w1], chars=chars[c0:c1], i=key * 10 + k); subs.append(sub)
        worst = max(f.getlength(s["text"], **kw) * 1.04 for s in subs)
        size = int(base * min(1.0, TEXT_MAXW / worst))                 # one size for the whole line block
        out = []
        for s in subs:
            ln = Line(s["text"], font, size, rtl=True, nib_angle=30, nib=0.022) if rtl else Line(s["text"], font, size, nib=0.07)
            ln.kt, ln.kp = R.build_knots(ln, s); out.append(ln)
        self.cache[key] = out
        return out
    def drop(self, key): self.cache.pop(key, None)

# ---------------------------------------------------------------- compositor
class LyricComp:
    def __init__(self, n):
        self.n = n; self.spec = spec_of(n); self.bg = THEMES[n](self.spec["a"], self.spec["frames"]); self.caps = LyricCaps()
        self.logo_bug = brand.logo(88); self.logo_end = brand.logo(430)
        self.end_tag = brand.tagline("FULL SONG  ·  MIRAYASTUDIO  CHANNEL", 24, 8)
        self.title = Line(SONG_TITLE, R.ML_FONT, 40, nib=0.07)
        self.rng = np.random.default_rng(1000 + n)
    def frame(self, fnum):
        sp = self.spec; r = fnum / FPS; t = sp["a"] + r; r_end = sp["r_end"]
        ef = 1.0 - sm((r - (r_end - sp["fo"])) / sp["fo"])
        canvas = self.bg.render(fnum)
        base = canvas[470:1400].copy()
        l0, l1 = sp["lines"]
        for c in R.CAPS:
            if not (l0 <= c["i"] <= l1): continue
            if c["t0"] - 0.1 <= t <= c["f1"] + 0.1:
                lns = self.caps.parts(c)
                fade = (1.0 - sm((t - c["f0"]) / max(0.1, c["f1"] - c["f0"]))) * ef
                if fade <= 0.002: continue
                life = min(1.0, max(0.0, (t - c["t0"]) / 7.0))
                dy = -26 * life - 34 * (1 - fade / max(ef, 1e-3)) if ef > 0.01 else 0
                top = TEXT_CY - (len(lns) - 1) * LINE_STEP / 2
                for gi, ln in enumerate(lns):
                    p = float(np.interp(t, ln.kt, ln.kp, left=-1.0, right=1.0))
                    if p < 0: continue
                    R.draw_line(canvas, ln, p, fade, W / 2, top + gi * LINE_STEP + dy, tint=0.85 if c["echo"] else 1.0)
            elif t > c["f1"] + 0.1 and c["i"] in self.caps.cache: self.caps.drop(c["i"])
        # ink bloom: the written strokes light the dust around them
        ink = np.clip(canvas[470:1400] - base, 0, None)
        sm_ = cv2.resize(ink, (W // 6, 930 // 6), interpolation=cv2.INTER_AREA)
        bloom = cv2.resize(cv2.GaussianBlur(sm_, (0, 0), 5), (W, 930), interpolation=cv2.INTER_CUBIC)
        canvas[470:1400] += bloom * np.array([0.60, 0.42, 0.22], np.float32) * 1.15
        canvas *= ef
        # grain (also hides banding in the dark gradients)
        g = cv2.resize(self.rng.standard_normal((H // 2, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
        canvas += g[..., None] * self.bg.grain
        # channel mark + song title (top strip) and end card
        brand.paste_rgba(canvas, self.logo_bug, W / 2, 140, 0.9 * ef * sm(r / 0.6 + 0.4))
        R.draw_line(canvas, self.title, 1.5, 0.62 * ef, W / 2, 232)
        a = sm((r - (r_end - 0.15)) / 0.7) * (1 - sm((r - (sp["total"] - 0.4)) / 0.4))
        if a > 0:
            brand.paste_rgba(canvas, self.logo_end, W / 2, 800, a)
            brand.paste_rgba(canvas, self.end_tag, W / 2, 800 + self.logo_end.shape[0] / 2 + 70, a * 0.8)
        return np.clip(canvas, 0, 255).astype(np.uint8)

def render_range(n, f0, f1, out):
    comp = LyricComp(n); enc = R.encoder(out); t_start = time.time()
    for f in range(f0, f1):
        enc.stdin.write(comp.frame(f).tobytes())
        if (f - f0) % 120 == 0: print(f"[{out}] {f-f0}/{f1-f0} {time.time()-t_start:.0f}s", flush=True)
    enc.stdin.close(); enc.wait()

def render_stills(n, outdir, times):
    from PIL import Image
    os.makedirs(outdir, exist_ok=True)
    comp = LyricComp(n)
    for r in times:
        Image.fromarray(comp.frame(int(round(r * FPS)))).save(f"{outdir}/L{n}_{r:06.2f}.png"); print("still", n, r, flush=True)

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(json.dumps({k: v for k, v in spec_of(int(sys.argv[2])).items() if k not in ("shots", "swap")}, ensure_ascii=False))
    elif m == "stills": render_stills(int(sys.argv[2]), sys.argv[3], [float(x) for x in sys.argv[4:]])
    elif m == "range": render_range(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
