"""Mirayastudio Reels (9:16, 1080x1920) - same footage, grade, pen-written calligraphy and song audio as the long film,
re-framed for a phone. Each reel is cut from its own part of the song and uses its own footage (nothing is shared between reels).

  python3 render_reel.py stills  <reel> <outdir> <t_reel> ...        # check frames
  python3 render_reel.py range   <reel> <f0> <f1> <out.mp4> [preview]  # render frames f0..f1 of the reel
  python3 render_reel.py info    <reel>                              # frame count / timing

Layout (safe for phone UI):  logo strip | picture window 1080x1090 | black caption bar (pen-written lyric, 1 or 2 lines) | free bottom.
No sound is generated here; the audio is cut from the original song in make_reels.sh.
"""
import sys, os, json, math, time, copy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, cv2
import render as R
import storyboard as SB
import brand
from calli import Line
from PIL import ImageFont

# ---------------------------------------------------------------- vertical frame (patched into render.py's globals)
R.W, R.H = 1080, 1920
R.PIC_Y0, R.PIC_H = 205, 1085
R.BOT_Y0 = R.PIC_Y0 + R.PIC_H
R.CAP_CY = 1445
R._vig = None
W, H, FPS = R.W, R.H, R.FPS
PIC_Y0, PIC_H, CAP_CY = R.PIC_Y0, R.PIC_H, R.CAP_CY
CAP_MAXW = 930                  # caption ink width limit (phone side margins)
TAIL = 1.9                      # logo end card after the song cut
sm = R.sm

# ---------------------------------------------------------------- the three reels
# a, b: song-time window (seconds) cut at phrase boundaries; fo: audio/picture fade-out; shots: indices into storyboard.S (long film)
# lines: first/last lyric line shown.  swap: shots whose footage is replaced so no clip appears in two reels.
REELS = {
    1: dict(slug="Reel1_ഇന്നലെ ചിരിച്ച മുഖം", a=69.44, b=111.97, fo=0.34, shots=range(10, 18), lines=(7, 14)),
    2: dict(slug="Reel2_ഓ മനുഷ്യാ", a=112.08, b=162.97, fo=0.30, shots=range(18, 29), lines=(15, 25),
            swap={27: dict(clip=34223, ino=1.5, motion="still")}),
    3: dict(slug="Reel3_യാ റബ്ബ്", a=251.74, b=297.32, fo=1.00, shots=range(50, 64), lines=(48, 61)),
}
# two-line captions are balanced by width; these break at the phrase instead ("ഒരു ദിവസം" / "ഈ കണ്ണുകൾ അടയും")
SPLIT_AT = {18: 2, 25: 2, 40: 2}
# vertical re-framing of a 16:9 / photo frame: per-clip overrides of crop centre (fx, fy), pan target, zoom
CROP = {}
try:
    CROP = json.load(open(os.path.join(HERE, "reel_crops.json")))
except Exception:
    pass

ORIG = [dict(s) for s in SB.S]

def load_reel(n):
    spec = REELS[n]
    S = []
    for k, i in enumerate(spec["shots"]):
        s = dict(ORIG[i])
        if i in spec.get("swap", {}): s.update(spec["swap"][i])
        c = CROP.get(f"{n}:{i}") or CROP.get(str(s["clip"]))
        if c: s.update(c)
        S.append(s)
    S[0]["t"] = spec["a"]
    SB.S[:] = S
    SB.END_VIDEO = spec["b"] + TAIL
    spec["r_end"] = spec["b"] - spec["a"]                    # seconds of song in the reel
    spec["total"] = spec["r_end"] + TAIL
    spec["frames"] = int(round(spec["total"] * FPS))
    return spec

# ---------------------------------------------------------------- captions: pen-written, 1 or 2 lines, inside the phone width
class ReelCaps:
    def __init__(self): self.cache = {}
    def parts(self, c):
        key = c["i"]
        if key in self.cache: return self.cache[key]
        kind = c["kind"]; rtl = kind == "ar"
        font = R.AR_FONT if rtl else R.ML_FONT
        base = 122 if rtl else 100
        kw = dict(direction="rtl", language="ar") if rtl else {}
        f = ImageFont.truetype(font, base)
        words = c["text"].split(); wl = c["wl"]; chars = c["chars"]
        assert len(words) == len(wl) and sum(wl) == len(chars), (c["text"], wl, len(chars))
        wd = f.getlength(c["text"], **kw) * 1.04
        groups = [(0, len(words))]
        if key in SPLIT_AT:
            groups = [(0, SPLIT_AT[key]), (SPLIT_AT[key], len(words))]
        elif wd > CAP_MAXW / 0.92 and len(words) > 1:                 # would shrink the pen script by >8% -> two lines
            best = None
            for k in range(1, len(words)):
                m = max(f.getlength(" ".join(words[:k]), **kw), f.getlength(" ".join(words[k:]), **kw))
                if best is None or m < best[0]: best = (m, k)
            groups = [(0, best[1]), (best[1], len(words))]
        out = []
        for gi, (w0, w1) in enumerate(groups):
            c0 = sum(wl[:w0]); c1 = sum(wl[:w1])
            sub = dict(c); sub.update(text=" ".join(words[w0:w1]), wl=wl[w0:w1], chars=chars[c0:c1], i=key * 10 + gi)
            size = R.autosize(sub["text"], font, base, CAP_MAXW, rtl=rtl)
            ln = Line(sub["text"], font, size, rtl=True, nib_angle=30, nib=0.018) if rtl else Line(sub["text"], font, size)
            ln.kt, ln.kp = R.build_knots(ln, sub)
            out.append(ln)
        self.cache[key] = out
        return out
    def drop(self, key): self.cache.pop(key, None)

# ---------------------------------------------------------------- compositor
class ReelComp(R.Compositor):
    def __init__(self, spec, t0):
        R.Compositor.__init__(self, t0)                          # finalize() fills shot end times / clip speeds
        self.spec = spec; self.caps = ReelCaps()
        self.logo_bug = brand.logo(78)
        self.logo_end = brand.logo(430)
        self.end_tag = brand.tagline("FULL SONG  ·  MIRAYASTUDIO  CHANNEL", 24, 8)
        self.line_gap = 118
    def frame(self, fnum):
        sp = self.spec; r = fnum / FPS; t = sp["a"] + r
        r_end = sp["r_end"]
        ef = 1.0 - sm((r - (r_end - sp["fo"])) / sp["fo"])           # picture + lyric fade with the audio
        pic = self.picture(t)
        pic = R.post(pic, self.rng, fnum)
        canvas = np.zeros((H, W, 3), np.float32)
        canvas[PIC_Y0:PIC_Y0 + PIC_H] = pic * 255.0 * ef
        l0, l1 = sp["lines"]
        for c in R.CAPS:
            if not (l0 <= c["i"] <= l1): continue
            if c["t0"] - 0.1 <= t <= c["f1"] + 0.1:
                lns = self.caps.parts(c)
                fade = (1.0 - sm((t - c["f0"]) / max(0.1, c["f1"] - c["f0"]))) * ef
                if fade <= 0.002: continue
                for gi, ln in enumerate(lns):
                    p = float(np.interp(t, ln.kt, ln.kp, left=-1.0, right=1.0))
                    if p < 0: continue
                    cy = CAP_CY if len(lns) == 1 else CAP_CY + (gi - 0.5) * self.line_gap
                    R.draw_line(canvas, ln, p, fade, W / 2, cy, tint=0.8 if c["echo"] else 1.0)
            elif t > c["f1"] + 0.1 and c["i"] in self.caps.cache: self.caps.drop(c["i"])
        # logo bug, top strip
        brand.paste_rgba(canvas, self.logo_bug, W / 2, 128, 0.85 * ef * sm(r / 0.6 + 0.4))
        # end card: logo + where to hear the full song
        a = sm((r - (r_end - 0.15)) / 0.7) * (1 - sm((r - (sp["total"] - 0.4)) / 0.4))
        if a > 0:
            brand.paste_rgba(canvas, self.logo_end, W / 2, 800, a)
            brand.paste_rgba(canvas, self.end_tag, W / 2, 800 + self.logo_end.shape[0] / 2 + 70, a * 0.8)
        return np.clip(canvas, 0, 255).astype(np.uint8)

def render_range(n, f0, f1, out, preview=False):
    spec = load_reel(n)
    comp = ReelComp(spec, spec["a"] + f0 / FPS); enc = R.encoder(out, preview); t_start = time.time()
    for f in range(f0, f1):
        enc.stdin.write(comp.frame(f).tobytes())
        if (f - f0) % 120 == 0: print(f"[{out}] {f-f0}/{f1-f0} {time.time()-t_start:.0f}s", flush=True)
    enc.stdin.close(); enc.wait()

def render_stills(n, outdir, times):
    from PIL import Image
    os.makedirs(outdir, exist_ok=True)
    spec = load_reel(n)
    for r in times:
        comp = ReelComp(spec, spec["a"] + r)
        fr = comp.frame(int(round(r * FPS)))
        Image.fromarray(fr).save(f"{outdir}/r{n}_{r:06.2f}.png")
        for s in comp.shots.values(): s.close()
        print("still", n, r, flush=True)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        render_stills(int(sys.argv[2]), sys.argv[3], [float(x) for x in sys.argv[4:]])
    elif mode == "range":
        render_range(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], preview=(len(sys.argv) > 6 and sys.argv[6] == "preview"))
    elif mode == "info":
        sp = load_reel(int(sys.argv[2])); print(json.dumps({k: v for k, v in sp.items() if k not in ("shots", "swap")}, ensure_ascii=False))
