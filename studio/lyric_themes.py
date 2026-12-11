"""Three different animated backgrounds for the lyric Reels - one theme per reel, each acting out its own lyrics.

  Reel 1  FILM    old projector film: yesterday runs in warm colour, "today" freezes and drains to grey, the voice waveform goes flat,
                  rain runs down the glass while it weeps silently, the film slows as the doors wait.
  Reel 2  COSMOS  night sky: a breath halo that leaves, eyelids closing, the world falling away below, soil dust, a life as a shooting
                  star, one golden star (the deeds) that rises.
  Reel 3  JALI    light through a carved lattice window: the du'a opens the light, the grave's darkness swallows it, a heartbeat, people
                  as orbs that become tears and fall into water, a golden tear from sujood, the light closes around you.

Every cue is keyed to song time (seconds) and to the lyric lines in timing.json.  All effects are procedural.
"""
import os, math
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 24
TEXT_CY = 905
ENV = np.load(os.path.join(HERE, "assets/song_env25.npy")).astype(np.float32)
LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)

def env_at(t):
    x = t * 25.0; i = int(x); f = x - i
    i = max(0, min(len(ENV) - 2, i)); return float(ENV[i] * (1 - f) + ENV[i + 1] * f)
def sm(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def ramp(t, a, b): return sm((t - a) / max(1e-6, b - a))
def lerp(a, b, u): return a + (b - a) * u
def C(*v): return np.array(v, np.float32)

def dot(layer, x, y, r, v):
    """sub-pixel anti-aliased disc on a uint8 layer"""
    if v <= 0: return
    cv2.circle(layer, (int(x * 16), int(y * 16)), max(1, int(r * 16)), int(min(255, v)), -1, cv2.LINE_AA, 4)
def seg(layer, x0, y0, x1, y1, v, th=1):
    if v <= 0: return
    cv2.line(layer, (int(x0 * 16), int(y0 * 16)), (int(x1 * 16), int(y1 * 16)), int(min(255, v)), th, cv2.LINE_AA, 4)
def ell(layer, x, y, rx, ry, v, th=1):
    if v <= 0 or rx < 1: return
    cv2.ellipse(layer, (int(x * 16), int(y * 16)), (max(1, int(rx * 16)), max(1, int(ry * 16))), 0, 0, 360, int(min(255, v)), th, cv2.LINE_AA, 4)
def add_sharp(img, layer, color, gain=1.0, blur=0.8):
    l = cv2.GaussianBlur(layer, (0, 0), blur) if blur > 0 else layer
    img += (l.astype(np.float32) * (gain / 255.0))[..., None] * color
def add_soft(img, layer_q, color, sigma=4.0, gain=1.0):
    l = cv2.GaussianBlur(layer_q, (0, 0), sigma)
    l = cv2.resize(l, (W, H), interpolation=cv2.INTER_LINEAR)
    img += (l.astype(np.float32) * (gain / 255.0))[..., None] * color
def desat(img, s, cool=(-0.10, -0.02, 0.12)):
    L = (img * LUMA).sum(-1, keepdims=True)
    return L * (1 + (1 - s) * np.array(cool, np.float32)) + (img - L) * s
def fields():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); return xx, yy
def qfields():
    qy, qx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32); return qx * 4, qy * 4
def integrate(fn, nframes, lp=0.0):
    """cumulative px travelled per frame for a speed profile fn(frame)->px/s (optionally low-passed)"""
    pos = np.zeros(nframes + 2, np.float32); v = fn(0); p = 0.0
    for f in range(nframes + 2):
        tgt = fn(f)
        v = v + (tgt - v) * (1 - lp) if lp > 0 else tgt
        pos[f] = p; p += v / FPS
    return pos

# =====================================================================================================  REEL 1 - FILM
class Film:
    grain = 5.0
    def __init__(self, a, nframes):
        self.a = a; self.seed = 9100
        xx, yy = fields()
        d2 = ((xx - W / 2) / (W * 0.80)) ** 2 + ((yy - TEXT_CY) / (H * 0.55)) ** 2
        self.lampmap = np.exp(-d2 * 1.25).astype(np.float32)
        self.vig = (1 - 0.60 * np.clip(np.sqrt(d2), 0, 1.5) ** 2.0)[..., None].astype(np.float32)
        self.shade = (1 - 0.28 * np.exp(-(((xx - W / 2) / 520) ** 2 + ((yy - TEXT_CY) / 330) ** 2)))[..., None].astype(np.float32)
        self.qx, self.qy = qfields()
        # sprocket strip (tall, scrolled)
        self.PITCH = 104; SW = 84
        Hs = H + 2 * self.PITCH
        hole = np.zeros((Hs, SW), np.uint8)
        for k in range(Hs // self.PITCH + 1):
            y = k * self.PITCH + 28
            cv2.rectangle(hole, (24, y), (60, y + 50), 255, -1, cv2.LINE_AA)
        hole = cv2.GaussianBlur(hole, (0, 0), 1.3).astype(np.float32) / 255.0
        self.hole = hole
        self.pos = integrate(lambda f: self.v_film(a + f / FPS), nframes, lp=0.78)
        self.jolt = 28.0
        rr = np.random.default_rng(55)
        self.rain_s = [(rr.uniform(-100, W), rr.uniform(1300, 2300), rr.uniform(0, H + 400), rr.uniform(60, 170), rr.uniform(28, 70)) for _ in range(150)]
        self.rain_d = [(rr.uniform(60, W - 60), rr.uniform(30, 90), rr.uniform(0, H), rr.uniform(0, 6.28), rr.uniform(4, 9)) for _ in range(30)]
    @staticmethod
    def v_film(t):
        run = 250.0
        if 74.38 <= t < 80.40 or 85.14 <= t < 91.0: return 0.0
        if t >= 91.0: return run * (1 - 0.86 * ramp(t, 91.0, 111.9))
        return run
    @staticmethod
    def sat(t):          # colour: yesterday warm, "today" drained, memories fade
        s = 1.0
        s = lerp(s, 0.0, ramp(t, 74.40, 74.95)); s = lerp(s, 1.0, ramp(t, 80.40, 81.2)); s = lerp(s, 0.0, ramp(t, 85.16, 85.7))
        s = lerp(s, 0.60, ramp(t, 91.0, 92.0)); s = lerp(s, 0.32, ramp(t, 96.4, 98.0)); s = lerp(s, 0.10, ramp(t, 101.8, 107.0))
        return s
    def debris(self, f):
        bright = np.zeros((H, W), np.uint8); dark = np.zeros((H, W), np.uint8)
        for k, wt in ((0, 1.0), (1, 0.5), (2, 0.25)):
            rng = np.random.default_rng(self.seed * 7919 + max(0, f - k))
            for _ in range(rng.poisson(0.55)):                     # vertical scratches
                x = rng.uniform(100, W - 100); y0 = rng.uniform(0, H * 0.55); L = rng.uniform(300, 1500)
                seg(bright, x, y0, x + rng.normal(0, 3), y0 + L, rng.uniform(70, 180) * wt)
            for _ in range(rng.poisson(7)):                        # dust specks
                x = rng.uniform(0, W); y = rng.uniform(0, H); r = rng.uniform(1.2, 5.5)
                dot(dark if rng.random() < 0.65 else bright, x, y, r, rng.uniform(90, 230) * wt)
            if rng.random() < 0.18:                                 # hair
                x = rng.uniform(150, W - 150); y = rng.uniform(100, H - 300)
                pts = np.array([[x + 16 * math.sin(i * 0.8 + rng.random()), y + i * 9] for i in range(14)]) * 16
                cv2.polylines(dark, [pts.astype(np.int32)], False, int(150 * wt), 1, cv2.LINE_AA, 4)
        return bright, dark
    def render(self, fnum):
        r = fnum / FPS; t = self.a + r; e = env_at(t)
        rng = np.random.default_rng(self.seed + fnum * 13)
        run = self.v_film(t) > 1
        flick = float(np.clip(1 + (0.08 if run else 0.025) * rng.standard_normal(), 0.80, 1.15))
        lamp = (0.64 - 0.22 * ramp(t, 101.8, 111.9) + 0.10 * e) * flick
        img = np.zeros((H, W, 3), np.float32) + C(14, 9, 6)
        img += (self.lampmap * lamp)[..., None] * C(255, 200, 132) * 0.56
        # light leaks creeping along the edges
        leak = np.exp(-(((self.qx - (70 + 60 * math.sin(r * 0.37))) / 360) ** 2 + ((self.qy - (420 + 260 * math.sin(r * 0.21))) / 520) ** 2)) * (0.5 + 0.5 * math.sin(r * 0.9 + 1)) * 0.30
        leak2 = np.exp(-(((self.qx - (1010 - 70 * math.sin(r * 0.29))) / 330) ** 2 + ((self.qy - (1480 + 200 * math.sin(r * 0.19 + 2))) / 480) ** 2)) * (0.5 + 0.5 * math.sin(r * 0.7 + 3)) * 0.26
        img += cv2.resize(leak.astype(np.float32), (W, H))[..., None] * C(255, 92, 34) * (0.45 + 0.4 * e)
        img += cv2.resize(leak2.astype(np.float32), (W, H))[..., None] * C(255, 160, 70) * (0.45 + 0.4 * e)
        img = desat(img, self.sat(t))
        img *= self.vig * self.shade
        # voice waveform: alive on "ശബ്ദം", flat on "നിശബ്ദമായി"
        vis = ramp(t, 80.30, 80.9) * (1 - ramp(t, 90.3, 91.1))
        if vis > 0.01:
            alive = ramp(t, 80.30, 80.9) * (1 - ramp(t, 85.2, 86.6))
            xs = np.linspace(90, 990, 300); taper = np.sin(np.pi * (xs - 90) / 900) ** 0.8
            A = 135 * alive * (0.35 + 0.9 * min(1.0, e))
            s = 0.55 * np.sin(xs * 0.045 + 9 * t) + 0.3 * np.sin(xs * 0.11 - 13 * t + 1) + 0.15 * np.sin(xs * 0.27 + 21 * t)
            ys = 1215 + A * s * taper
            lay = np.zeros((H, W), np.uint8)
            cv2.polylines(lay, [(np.stack([xs, ys], 1) * 16).astype(np.int32)], False, int(255 * vis), 3, cv2.LINE_AA, 4)
            add_sharp(img, lay, C(255, 214, 160) if alive > 0.3 else C(200, 205, 215), 0.75, 1.0)
            q = cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA); add_soft(img, q, C(255, 190, 120), 5, 0.9 * alive + 0.25)
        # rain on the glass while it "weeps silently"
        rain = ramp(t, 96.3, 97.6) * (1 - ramp(t, 110.6, 111.9))
        if rain > 0.01:
            streak = np.zeros((H, W), np.uint8); drops = np.zeros((H, W), np.uint8); hi = np.zeros((H, W), np.uint8)
            for (x0, v, y0, L, al) in self.rain_s:
                y = (y0 + v * t) % (H + 400) - 200; x = x0 + 0.16 * y
                seg(streak, x, y, x + 0.16 * L, y + L, al * rain)
            add_sharp(img, streak, C(200, 215, 235), 0.7, 0.7)
            for (x0, v, y0, ph, rad) in self.rain_d:
                y = (y0 + v * t + 70 * math.sin(0.7 * t + ph)) % (H + 300) - 150
                for j in range(8): seg(drops, x0, y - j * 14, x0, y - (j + 1) * 14, 80 * (1 - j / 8) * rain, 2)
                dot(drops, x0, y, rad, 200 * rain); dot(hi, x0 - rad * 0.3, y - rad * 0.3, rad * 0.35, 255 * rain)
            add_sharp(img, drops, C(205, 220, 240), 0.55, 1.0); add_sharp(img, hi, C(255, 255, 255), 0.8, 0.6)
        # sprocket strips scroll with the film
        pos = float(self.pos[min(fnum, len(self.pos) - 1)]) + (self.jolt if t >= 74.38 else 0.0)
        for side in (0, 1):
            off = int((pos + (side * 52)) % self.PITCH)
            hole = self.hole[off:off + H]
            x0 = 0 if side == 0 else W - 84
            reg = img[:, x0:x0 + 84]
            hl = hole[..., None]
            reg[:] = reg * (1 - 0.90 * (1 - hl)) + (C(236, 206, 156) * (0.55 * lamp * 1.4 + 0.1))[None, None, :] * hl * 0.9
            if side == 0: img[:, 84:86] *= 0.7
            else: img[:, W - 86:W - 84] *= 0.7
        # scratches, dust, hairs
        b, d = self.debris(fnum)
        img *= (1 - d.astype(np.float32) / 255.0 * 0.85)[..., None]
        add_sharp(img, b, C(255, 235, 200), 0.9, 0.5)
        # flashes at the cuts: "ഇന്ന്", "ഇന്നലെ", "ഇന്ന്"
        fl = 0.0
        for t0, amp in ((74.40, 0.75), (80.42, 0.35), (85.16, 0.55)):
            fl = max(fl, amp * math.exp(-max(0.0, t - t0) / 0.10) * (1.0 if t >= t0 else 0.0))
        if fl > 0.01: img = img * (1 - fl) + 255 * fl
        return img

# =====================================================================================================  REEL 2 - COSMOS
class Cosmos:
    grain = 2.2
    def __init__(self, a, nframes):
        self.a = a; rng = np.random.default_rng(2024)
        xx, yy = fields(); self.qx, self.qy = qfields()
        d2 = ((xx - W / 2) / (W * 0.85)) ** 2 + ((yy - TEXT_CY) / (H * 0.62)) ** 2
        self.vig = (1 - 0.50 * np.clip(np.sqrt(d2), 0, 1.5) ** 2.1)[..., None].astype(np.float32)
        self.shade = (1 - 0.22 * np.exp(-(((xx - W / 2) / 520) ** 2 + ((yy - TEXT_CY) / 330) ** 2)))[..., None].astype(np.float32)
        # nebula noise textures (quarter res, larger than the view so it can drift)
        def fbm(h, w, seed):
            r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
            for o in range(6):
                n = r.random((max(2, h >> (5 - o) if o < 5 else h), max(2, w >> (5 - o) if o < 5 else w))).astype(np.float32)
                out += cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC) * amp; tot += amp; amp *= 0.55
            out /= tot; out = (out - out.min()) / (out.max() - out.min()); return out
        self.neb1 = fbm(560, 340, 3); self.neb2 = fbm(560, 340, 8)
        self.cloud = fbm(256, 512, 21)
        # stars
        N = 460
        self.sx = rng.random(N) * W; self.sy = rng.random(N) * (H + 240); self.sd = 0.2 + 0.8 * rng.random(N) ** 1.4
        self.sph = rng.random(N) * 6.28; self.sw = 0.6 + 2.2 * rng.random(N); self.scls = rng.choice(3, N, p=[0.66, 0.12, 0.22])
        self.cam = integrate(lambda f: self.v_cam(a + f / FPS), nframes)
        # moon
        m = np.zeros((300, 300), np.float32)
        cv2.circle(m, (150, 150), 72, 1.0, -1, cv2.LINE_AA); cv2.circle(m, (184, 138), 66, 0.0, -1, cv2.LINE_AA)
        self.moon = m; self.moon_glow = cv2.GaussianBlur(m, (0, 0), 22)
        # breath mist, sparks, meteor
        K = 70; self.bk_ts = 118.4 + 2.4 * np.arange(K) / K; self.bk_th = rng.random(K) * 6.28; self.bk_r0 = 150 + 150 * rng.random(K)
        self.bk_v = 55 + 90 * rng.random(K); self.bk_s = 5 + 9 * rng.random(K)
        S = 46; self.sp_ts = 143.4 + 3.3 * rng.random(S); self.sp_vx = rng.normal(0, 55, S); self.sp_vy = rng.normal(-40, 40, S)
        self.sp_r = 1.2 + 2.2 * rng.random(S)
        self.dust = [(rng.random() * W, rng.random() * (H + 200), 24 + 40 * rng.random(), 1 + 4 * rng.random(), rng.random() * 6.28) for _ in range(90)]
    @staticmethod
    def v_cam(t):
        return 14 + 1560 * ramp(t, 128.6, 130.7) * (1 - ramp(t, 130.9, 133.8)) + 14 * ramp(t, 133.8, 140)
    @staticmethod
    def eyelid(t):
        c1 = ramp(t, 125.9, 128.1) * (1 - ramp(t, 128.45, 129.4))
        c2 = ramp(t, 159.2, 162.7) ** 1.1
        return max(c1, c2)
    @staticmethod
    def meteor(u):
        return 120 + 420 * u * u, 230 + 1240 * u
    def render(self, fnum):
        r = fnum / FPS; t = self.a + r; e = env_at(t)
        gold = ramp(t, 147.5, 157.0)
        # nebula
        M = cv2.getRotationMatrix2D((170, 280), 1.2 * math.sin(r * 0.04), 1.55 + 0.02 * math.sin(r * 0.05))
        M[0, 2] += 8 * math.sin(r * 0.06) - 20 + 2.0 * r; M[1, 2] += 6 * math.cos(r * 0.05) - 150 - 2.6 * r
        n1 = cv2.warpAffine(self.neb1, M, (W // 4, H // 4), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)
        n2 = cv2.warpAffine(self.neb2, M, (W // 4, H // 4), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)
        a1 = np.clip((n1 - 0.38) * 2.2, 0, 1) ** 1.5; a2 = np.clip((n2 - 0.45) * 2.4, 0, 1) ** 1.6
        q = C(3, 5, 13) + a1[..., None] * C(30, 46, 120) * (0.8 + 0.4 * e) + a2[..., None] * C(60, 28, 105) * 0.8 + a1[..., None] * a2[..., None] * C(40, 130, 150) * 0.7
        q += (a1[..., None] * C(150, 90, 20) * 0.55) * gold                      # the nebula warms as the deeds rise
        glow = np.exp(-(((self.qx - 540) / 700) ** 2 + ((self.qy - 820) / 900) ** 2))[..., None]
        q += glow * C(10, 22, 52) * (0.6 + 0.3 * e)
        img = cv2.resize(q.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
        dim = 1 - 0.55 * ramp(t, 133.4, 134.6) + 0.30 * ramp(t, 139.0, 140.5) - 0.25 * gold   # world-lights dim on "മണ്ണ്", return as a life starts
        # stars
        v = self.v_cam(t); cam = float(self.cam[min(fnum, len(self.cam) - 1)])
        lays = [np.zeros((H, W), np.uint8) for _ in range(3)]
        for k in range(len(self.sx)):
            d = self.sd[k]; y = (self.sy[k] + cam * d) % (H + 240) - 120; x = self.sx[k]
            tw = 0.65 + 0.35 * math.sin(self.sw[k] * r + self.sph[k])
            lum = (110 + 145 * d) * tw * dim
            L = min(210.0, v * d * 0.085)
            if L > 3: seg(lays[self.scls[k]], x, y - L, x, y, lum * (0.7 if d > 0.5 else 0.45), 1)
            else: dot(lays[self.scls[k]], x, y, 0.5 + 1.5 * d, lum)
        add_sharp(img, lays[0], C(235, 240, 255), 1.0, 0.7); add_sharp(img, lays[1], C(255, 226, 170), 1.0, 0.7); add_sharp(img, lays[2], C(170, 200, 255), 1.0, 0.7)
        # crescent moon
        a_m = 0.9 * (1 - 0.6 * ramp(t, 147.5, 157))
        x0, y0 = 700, 280
        img[y0:y0 + 300, x0:x0 + 300] += (self.moon_glow[..., None] * C(120, 150, 215) * 0.32 + self.moon[..., None] * C(255, 240, 205) * 0.9) * a_m
        # breath halo: inhale/exhale on "ശ്വാസം", then it leaves on "നിനക്കുള്ളതല്ല"
        hb = ramp(t, 114.3, 115.0) * (1 - ramp(t, 121.8, 123.0))
        if hb > 0.01:
            Rr = 240 + 60 * math.sin(2 * math.pi * (t - 114.4) / 3.8 - 1.5)
            rd = np.sqrt((self.qx - 540) ** 2 + (self.qy - TEXT_CY) ** 2)
            halo = (np.exp(-((rd - Rr) / 80) ** 2) * 0.9 + np.exp(-(rd / (Rr * 0.9)) ** 2) * 0.35) * hb * (0.75 + 0.35 * e)
            img += cv2.resize(halo.astype(np.float32), (W, H))[..., None] * C(150, 195, 245) * 0.55
        mist = np.zeros((H // 4, W // 4), np.uint8)
        for k in range(len(self.bk_ts)):
            age = t - self.bk_ts[k]
            if 0 <= age < 3.4:
                al = math.sin(math.pi * age / 3.4) ** 1.5
                rad = self.bk_r0[k] + self.bk_v[k] * age
                x = 540 + rad * math.cos(self.bk_th[k]); y = TEXT_CY + rad * math.sin(self.bk_th[k]) - 35 * age
                dot(mist, x / 4, y / 4, self.bk_s[k] / 4 * (1 + 0.6 * age), 150 * al)
        add_soft(img, mist, C(170, 205, 250), 3.5, 1.0)
        # the world below, receding while "ഈ ലോകം പിന്നിലാകും"
        pa = ramp(t, 128.3, 128.9) * (1 - ramp(t, 133.2, 134.2))
        if pa > 0.01:
            u = ramp(t, 128.4, 133.6) ** 0.8
            Rp = lerp(520, 36, u); cy = lerp(1650, 1330, u); cx = 540
            x0, x1 = int(max(0, cx - Rp * 1.12)), int(min(W, cx + Rp * 1.12)); y0, y1 = int(max(0, cy - Rp * 1.12)), int(min(H, cy + Rp * 1.12))
            if x1 > x0 + 1 and y1 > y0 + 1:
                gx, gy = np.meshgrid(np.arange(x0, x1, 2, dtype=np.float32), np.arange(y0, y1, 2, dtype=np.float32))
                dx = (gx - cx) / Rp; dy = (gy - cy) / Rp; rr = dx * dx + dy * dy; ins = rr < 1
                nz = np.sqrt(np.clip(1 - rr, 0, 1)); dif = np.clip(-0.45 * dx - 0.62 * dy + 0.64 * nz, 0, 1)
                ch, cw = self.cloud.shape
                cl = self.cloud[((dy * 0.5 + 0.5) * (ch - 1)).astype(int).clip(0, ch - 1), (((dx * 0.5 + 0.5) + 0.02 * t) * (cw - 1)).astype(int) % cw]
                cloud = np.clip((cl - 0.52) * 3.2, 0, 1)
                col = C(8, 30, 82) + (C(48, 120, 190) - C(8, 30, 82)) * dif[..., None]
                col = col * (1 - cloud[..., None] * 0.6) + C(225, 235, 245) * (cloud * dif)[..., None] * 0.8
                lights = np.clip((cl - 0.70) * 5, 0, 1) * np.clip(0.35 - dif, 0, 1) * 3.0
                col += lights[..., None] * C(255, 190, 90) * 0.9
                rim = ((1 - nz) ** 3.0)[..., None] * C(90, 170, 255) * (0.35 + 0.9 * dif[..., None])
                col = col + rim
                halo = np.exp(-((np.sqrt(rr) - 1.0) / 0.10) ** 2) * 0.35
                blk = np.where(ins[..., None], col, 0) + halo[..., None] * C(70, 140, 255) * (~ins)[..., None]
                blk = cv2.resize(blk.astype(np.float32), (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
                img[y0:y1, x0:x1] += blk * pa
        # soil dust settling on "മണ്ണ് മാത്രം ബാക്കിയാകും"
        da = ramp(t, 133.4, 134.5) * (1 - ramp(t, 138.6, 139.6)) + 0.25 * ramp(t, 139.6, 141.0)
        if da > 0.01:
            lay = np.zeros((H, W), np.uint8)
            for (x0, y0, sp, rad, ph) in self.dust:
                y = (y0 + sp * (t - 133.0)) % (H + 200) - 100; x = x0 + 28 * math.sin(0.5 * t + ph)
                dot(lay, x, y, rad, 150 * da)
            add_sharp(img, lay, C(214, 150, 84), 0.9, 1.0)
            floor = np.exp(-((np.arange(H, dtype=np.float32) - 1860) / 240.0) ** 2)[:, None, None] * C(120, 70, 28) * 0.55 * da
            img += floor
        # a life: the shooting star ("കരഞ്ഞു വന്ന ജീവിതം") that falls apart in sparks ("കരയിച്ചു മടങ്ങുമ്പോൾ")
        u = (t - 139.3) / 7.2
        if 0 <= u <= 1.05:
            hl = np.zeros((H, W), np.uint8); sl = np.zeros((H // 4, W // 4), np.uint8)
            life = ramp(t, 139.3, 140.0) * (1 - ramp(t, 144.0, 146.6))
            for j in range(40):
                uj = u - j * 0.0075
                if uj < 0: break
                x, y = self.meteor(uj); w = (1 - j / 40) ** 1.5
                dot(hl, x, y, 1.0 + 4.5 * w, 255 * w * life); dot(sl, x / 4, y / 4, 2 + 6 * w, 200 * w * life)
            add_sharp(img, hl, C(255, 236, 200), 1.0, 0.9); add_soft(img, sl, C(255, 200, 120), 3.0, 1.3)
            xh, yh = self.meteor(max(0.0, min(1.0, u)))
            lay = np.zeros((H, W), np.uint8)
            for k in range(len(self.sp_ts)):
                age = t - self.sp_ts[k]
                if 0 <= age < 1.7:
                    sx0, sy0 = self.meteor(min(1.0, max(0, (self.sp_ts[k] - 139.3) / 7.2)))
                    x = sx0 + self.sp_vx[k] * age; y = sy0 + self.sp_vy[k] * age + 0.5 * 300 * age * age
                    dot(lay, x, y, self.sp_r[k], 230 * (1 - age / 1.7))
            add_sharp(img, lay, C(255, 214, 140), 1.0, 0.8)
        # the deeds: one golden star climbs ("അമലുകൾ മാത്രം")
        if gold > 0.001:
            sy = lerp(1560, 470, gold ** 0.8); I = gold ** 0.9
            q = np.zeros((H // 4, W // 4), np.uint8); dot(q, 540 / 4, sy / 4, 16 + 10 * I, 230 * I); add_soft(img, q, C(255, 205, 120), 9, 1.2)
            q = np.zeros((H // 4, W // 4), np.uint8); dot(q, 540 / 4, sy / 4, 44, 120 * I); add_soft(img, q, C(255, 170, 80), 22, 1.0)
            fl = np.zeros((H, W), np.uint8)
            Ln = 70 + 330 * I
            seg(fl, 540 - Ln, sy, 540 + Ln, sy, 200 * I, 2); seg(fl, 540, sy - Ln, 540, sy + Ln, 200 * I, 2)
            seg(fl, 540 - Ln * 0.5, sy - Ln * 0.5, 540 + Ln * 0.5, sy + Ln * 0.5, 110 * I, 1); seg(fl, 540 - Ln * 0.5, sy + Ln * 0.5, 540 + Ln * 0.5, sy - Ln * 0.5, 110 * I, 1)
            dot(fl, 540, sy, 4 + 3 * I, 255 * I)
            add_sharp(img, fl, C(255, 226, 160), 1.0, 1.0)
        img *= self.vig * self.shade
        # eyelids close on "അടയും" - the world goes dark; text stays
        c = self.eyelid(t)
        if c > 0.004:
            ycen = 960.0
            xs = (np.arange(W, dtype=np.float32) - 540) / (W * 0.78)
            hh = ((1 - c) ** 1.25) * 1350 * np.clip(1 - xs * xs, 0.02, 1) ** 0.7
            yy = np.abs(np.arange(H, dtype=np.float32) - ycen)[:, None]
            dark = np.clip((yy - hh[None, :]) / 70.0 + 0.5, 0, 1)
            dark = dark * dark * (3 - 2 * dark)
            img *= (1 - dark)[..., None]
        return img

# =====================================================================================================  REEL 3 - JALI (lattice light)
class Jali:
    grain = 2.6
    def __init__(self, a, nframes):
        self.a = a; rng = np.random.default_rng(777)
        xx, yy = fields(); self.qx, self.qy = qfields()
        d2 = ((xx - W / 2) / (W * 0.85)) ** 2 + ((yy - TEXT_CY) / (H * 0.60)) ** 2
        self.vig = (1 - 0.55 * np.clip(np.sqrt(d2), 0, 1.5) ** 2.1)[..., None].astype(np.float32)
        self.shade = (1 - 0.40 * np.exp(-(((xx - W / 2) / 540) ** 2 + ((yy - TEXT_CY) / 300) ** 2)))[..., None].astype(np.float32)
        self.wl = np.clip(1.20 - (xx / W * 0.55 + yy / H * 0.85), 0, 1) ** 1.25
        # light patches of an eight-pointed-star lattice
        L, S = 236, 2; Hp, Wp = 2900, 2100
        img = np.zeros((Hp * S, Wp * S), np.uint8)
        Ro, Ri = 0.5 * L * 0.96, 0.5 * L * 0.50
        for j in range(-1, Hp // L + 2):
            for i in range(-1, Wp // L + 2):
                cx, cy = (i + 0.5) * L, (j + 0.5) * L
                pts = [(cx + (Ro if k % 2 == 0 else Ri) * math.cos(math.radians(22.5 * k - 90)), cy + (Ro if k % 2 == 0 else Ri) * math.sin(math.radians(22.5 * k - 90))) for k in range(16)]
                cv2.fillPoly(img, [np.round(np.array(pts) * S).astype(np.int32)], 255, cv2.LINE_AA)
                gx, gy = i * L, j * L; d = 0.15 * L
                cv2.fillPoly(img, [np.round(np.array([(gx, gy - d), (gx + d, gy), (gx, gy + d), (gx - d, gy)]) * S).astype(np.int32)], 255, cv2.LINE_AA)
        self.pat = cv2.GaussianBlur(cv2.resize(img, (Wp, Hp), interpolation=cv2.INTER_AREA), (0, 0), 2.0).astype(np.float32) / 255.0
        # dust
        N = 120
        self.px = rng.random(N) * W; self.py = rng.random(N) * (H + 160); self.pv = 8 + 30 * rng.random(N) ** 1.5
        self.pr = 1.0 + 4.5 * rng.random(N) ** 2.4; self.pph = rng.random(N) * 6.28; self.pw = 0.25 + 0.7 * rng.random(N); self.pamp = 8 + 36 * rng.random(N)
        # heartbeat
        tb = [271.30]
        while tb[-1] < 284: tb.append(tb[-1] + lerp(0.95, 1.70, ramp(tb[-1], 271.2, 281.5)))
        self.tb = np.array(tb)
        # people as orbs, standing around then falling as tears
        K = 9; self.orb_th = 2 * math.pi * np.arange(K) / K + 0.3; self.orb_R = 372; self.orb_w = 0.16
        self.orb_tf = 279.0 + 0.22 * rng.permutation(K)
        self.orb_hit = []
        for k in range(K):
            th = self.orb_th[k] + self.orb_w * (self.orb_tf[k] - 275.8); x = 540 + self.orb_R * math.cos(th); y = TEXT_CY + self.orb_R * 0.92 * math.sin(th)
            g = 900.0; dist = max(30.0, 1335 - y); tf = math.sqrt(2 * dist / g)
            self.orb_hit.append((x, y, self.orb_tf[k], tf))
        # walking pairs
        self.pairs = [(-60.0, 1190.0, 281.9), (140.0, 1250.0, 282.3), (360.0, 1185.0, 282.8)]
        # water ripples: (x, t0, strength, colour index)
        self.rip = [(h[0], h[2] + h[3], 0.8, 0) for h in self.orb_hit]
        self.rip += [(540, 290.05, 1.3, 1), (540, 290.62, 1.0, 1), (540, 291.25, 0.8, 1), (540, 292.9, 0.8, 1), (540, 294.1, 0.8, 1), (540, 295.3, 0.8, 1), (540, 296.4, 0.8, 1)]
        self.splash = [(rng.normal(0, 70), -(200 + 260 * rng.random()), 2 + 3 * rng.random()) for _ in range(16)]
    @staticmethod
    def light(t):
        pts = [(251.60, 0.0), (252.30, 1.0), (266.0, 1.0), (271.3, 0.04), (275.8, 0.04), (281.5, 0.11), (287.1, 0.18), (290.0, 0.32), (292.6, 0.55), (297.3, 1.0)]
        I = float(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))
        if 253.6 <= t < 256.3:                                # "ضعفاء" - the light is weak, a candle
            w = ramp(t, 253.6, 254.2) * (1 - ramp(t, 255.9, 256.5))
            n = 0.5 + 0.28 * math.sin(t * 17.0) + 0.17 * math.sin(t * 29.0 + 1) + 0.12 * math.sin(t * 43.0)
            I = lerp(I, 0.42 * n + 0.18, w)
        if 256.3 <= t < 259.7:                                # "فارحم قلوبنا" - mercy: a slow heartbeat of light
            I *= 0.82 + 0.18 * math.sin(2 * math.pi * (t - 256.3) / 1.2)
        return I
    def hb(self, t):
        d = t - self.tb
        return float((np.exp(-(d / 0.07) ** 2) + 0.55 * np.exp(-((d - 0.24) / 0.09) ** 2)).sum())
    def render(self, fnum):
        r = fnum / FPS; t = self.a + r; e = env_at(t); I = self.light(t)
        # ambient
        glow = np.exp(-(((self.qx - 380) / 760) ** 2 + ((self.qy - 380) / 1000) ** 2))[..., None]
        q = C(4, 11, 10) + glow * (C(16, 70, 56) * (0.45 + 0.55 * I) + C(60, 40, 10) * I * 0.6) * (0.85 + 0.25 * e)
        # light shafts from the upper left
        th = np.arctan2(self.qx + 260.0, self.qy + 640.0)
        beams = ((0.5 + 0.5 * np.sin(th * 21 + 0.5 + 0.20 * r)) * (0.5 + 0.5 * np.sin(th * 8 - 0.14 * r + 2))) ** 2.6
        beams = beams * np.clip(1.15 - (self.qx / W * 0.55 + self.qy / H * 0.85), 0, 1) ** 1.2 * I
        q = q + beams[..., None] * C(255, 226, 170) * 0.22
        img = cv2.resize(q.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
        # star-lattice light patches, sliding as the sun moves; the grave's darkness swallows them
        shake = 0.0
        if 273.3 <= t < 276.4: shake = 5.0 * math.sin(t * 61.0) * ramp(t, 273.3, 273.7) * (1 - ramp(t, 275.9, 276.4))
        Mx = np.float32([[1.0, 0.16 + 0.03 * math.sin(r * 0.11), -300 + 5.5 * r + shake], [0.05, 1.0, -180 + 3.2 * r]])
        pat = cv2.warpAffine(self.pat, Mx, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
        reveal = ramp(t, 251.9, 253.2) if t < 253.3 else 1.0       # opens from the top on "يا رب"
        rev_mask = np.clip((reveal * 2300 - np.arange(H, dtype=np.float32)) / 260.0, 0, 1)[:, None]
        img += (pat * self.wl * rev_mask * I * 0.30)[..., None] * C(255, 208, 135)
        # heartbeat in the dark ("അവസാന ശ്വാസം … നെഞ്ചിൽ വിറക്കുമ്പോൾ")
        hbw = ramp(t, 271.0, 271.6) * (1 - ramp(t, 280.2, 281.6))
        if hbw > 0.01:
            h = self.hb(t); jit = 0.0
            if 273.3 <= t < 276.2: jit = 5.0 * math.sin(t * 53.0)
            rd = np.sqrt((self.qx - 540 - jit) ** 2 + (self.qy - TEXT_CY) ** 2)
            g = np.exp(-(rd / (330 + 90 * h)) ** 2) * (0.10 + 0.55 * h) * hbw
            img += cv2.resize(g.astype(np.float32), (W, H))[..., None] * C(255, 104, 62) * 0.62
            ew = ramp(t, 271.2, 271.8) * (1 - ramp(t, 275.4, 276.3))
            if ew > 0.01:                                           # the monitor line, trembling
                xs = np.linspace(70, 1010, 320); tau = t - (1010 - xs) / 300.0
                d = tau[:, None] - self.tb[None, :]
                val = (0.12 * np.exp(-((d + 0.18) / 0.04) ** 2) - 0.15 * np.exp(-((d + 0.03) / 0.012) ** 2) + 1.0 * np.exp(-(d / 0.014) ** 2) - 0.25 * np.exp(-((d - 0.035) / 0.012) ** 2) + 0.28 * np.exp(-((d - 0.22) / 0.06) ** 2)).sum(1)
                ys = 1235 - 150 * val + 3.0 * np.sin(xs * 0.4 + t * 40) * (1 if 273.3 <= t < 276.2 else 0.2)
                lay = np.zeros((H, W), np.uint8); fade = np.clip((xs - 70) / 160, 0, 1)
                for k in range(len(xs) - 1): seg(lay, xs[k], ys[k], xs[k + 1], ys[k + 1], 235 * ew * fade[k], 3)
                add_sharp(img, lay, C(255, 140, 100), 0.9, 1.0)
                qq = cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA); add_soft(img, qq, C(255, 90, 60), 5, 0.9)
        # orbs: people standing around, then tears
        sharp = np.zeros((H, W), np.uint8); soft = np.zeros((H // 4, W // 4), np.uint8)
        gsharp = np.zeros((H, W), np.uint8); gsoft = np.zeros((H // 4, W // 4), np.uint8)
        if 275.8 <= t < 283.0:
            vis = ramp(t, 275.8, 277.0)
            for k, (hx, hy, tf0, tfall) in enumerate(self.orb_hit):
                if t < tf0:
                    th = self.orb_th[k] + self.orb_w * (t - 275.8); x = 540 + self.orb_R * math.cos(th); y = TEXT_CY + self.orb_R * 0.92 * math.sin(th)
                    pulse = 0.75 + 0.25 * math.sin(2 * math.pi * 0.5 * (t - tf0) + k)
                    dot(sharp, x, y, 7, 255 * vis * pulse); dot(soft, x / 4, y / 4, 8, 210 * vis * pulse)
                elif t < tf0 + tfall:
                    s = t - tf0; y = hy + 0.5 * 900 * s * s; stretch = min(46.0, 8 + 150 * s)
                    for j in range(6): seg(sharp, hx, y - stretch * j / 6, hx, y - stretch * (j + 1) / 6, 190 * (1 - j / 6), 3)
                    dot(sharp, hx, y, 6, 255); dot(soft, hx / 4, y / 4, 7, 200)
        # hands held: pairs walk together, the thread breaks before the grave ("ഖബറുവരെ വരില്ല")
        if 281.8 <= t < 288.0:
            for p, (x0, y0, ts) in enumerate(self.pairs):
                age = t - ts
                if age < 0: continue
                vis = ramp(t, ts, ts + 0.9) * (1 - ramp(t, 286.0, 287.3))
                xa = x0 + 70 * age; xb = xa - 56
                tsn = 284.85 + 0.12 * p
                thread = 1 - ramp(t, tsn - 0.1, tsn + 0.35)
                if t > tsn: xb = xa - 56 - 62 * (t - tsn) * (1 - 0.55 * ramp(t, tsn, tsn + 2.0));
                bb = vis * (1 - 0.8 * ramp(t, tsn, tsn + 2.2))
                yb = y0 + 12 * math.sin(t * 1.3 + p)
                if thread > 0.01 and vis > 0.01:
                    seg(sharp, xa, yb, xb, yb, 160 * thread * vis * (0.7 + 0.3 * math.sin(t * 38.0 * (1 if t > tsn - 0.4 else 0))), 2)
                dot(sharp, xa, yb, 7, 255 * vis); dot(soft, xa / 4, yb / 4, 8, 200 * vis)
                dot(sharp, xb, yb, 7, 255 * bb); dot(soft, xb / 4, yb / 4, 8, 200 * bb)
        # the golden tear of sujood
        if 287.5 <= t < 290.06:
            s = t - 287.85; g = 2 * (1335 - 330) / 2.2 ** 2
            if s >= 0:
                y = 330 + 0.5 * g * s * s; ln = min(70.0, 10 + 90 * s)
                for j in range(8): seg(gsharp, 540, y - ln * j / 8, 540, y - ln * (j + 1) / 8, 220 * (1 - j / 8), 3)
                dot(gsharp, 540, y, 9, 255); dot(gsoft, 540 / 4, y / 4, 10, 255)
            else: pass
        add_sharp(img, sharp, C(235, 245, 255), 1.0, 0.9); add_soft(img, soft, C(150, 200, 235), 4, 1.3)
        add_sharp(img, gsharp, C(255, 214, 140), 1.0, 0.9); add_soft(img, gsoft, C(255, 190, 90), 4, 1.5)
        # water: ripples on the pool that the tears fall into
        wat = ramp(t, 278.4, 279.6)
        rl = np.zeros((H, W), np.uint8); gl = np.zeros((H, W), np.uint8)
        for (x, t0, st, ci) in self.rip:
            tau = t - t0
            if 0 <= tau < 3.6:
                al = (1 - tau / 3.6) ** 1.6 * st; rho = 14 + 205 * tau * (1 - 0.18 * tau / 3.6)
                lay = gl if ci else rl
                ell(lay, x, 1335, rho, rho * 0.27, 215 * al, 2); ell(lay, x, 1335, rho * 0.70, rho * 0.27 * 0.70, 120 * al, 1)
        if wat > 0:
            sheen = np.exp(-((np.arange(H, dtype=np.float32) - 1400) / 130.0) ** 2)[:, None, None] * C(24, 76, 70) * 0.30 * wat * (0.6 + 0.4 * I + 0.2 * e)
            img += sheen
        if 289.9 <= t < 292.0:
            for (dx, vy, rad) in self.splash:
                s = t - 290.05
                if s > 0: dot(gl, 540 + dx * s * 1.4, 1335 + vy * s + 0.5 * 900 * s * s, rad * (1 - s / 1.9), 230 * max(0, 1 - s / 1.7))
        add_sharp(img, rl, C(210, 235, 245), 0.9, 0.9); add_sharp(img, gl, C(255, 208, 130), 1.0, 0.9)
        # the light closes around you ("നിന്നെ ചേർത്ത് നിൽക്കും")
        emb = ramp(t, 292.4, 293.4)
        if emb > 0.01:
            Rr = lerp(640, 330, ramp(t, 292.6, 296.8)) + 14 * math.sin(2 * math.pi * (t - 292.6) / 2.4)
            rd = np.sqrt((self.qx - 540) ** 2 + ((self.qy - TEXT_CY) * 0.82) ** 2)
            ring = np.exp(-((rd - Rr) / 62) ** 2) * 0.55 * emb * (0.75 + 0.35 * e)
            img += cv2.resize(ring.astype(np.float32), (W, H))[..., None] * C(255, 200, 120) * 0.55
        # dust, bright inside the shafts
        lay = np.zeros((H, W), np.uint8); lq = np.zeros((H // 4, W // 4), np.uint8)
        bq = np.clip(beams, 0, 1.5)
        for k in range(len(self.px)):
            y = (self.py[k] - self.pv[k] * r) % (H + 160) - 80; x = self.px[k] + self.pamp[k] * math.sin(self.pw[k] * r + self.pph[k])
            gain = 0.25 + 2.2 * float(bq[min(H // 4 - 1, max(0, int(y / 4))), min(W // 4 - 1, max(0, int(x / 4)))]) * (0.4 + 0.6 * I) + 0.3 * e
            a = min(1.0, gain) * (0.55 + 0.45 * math.sin(1.3 * r + self.pph[k] * 3))
            if self.pr[k] > 3.6: dot(lq, x / 4, y / 4, self.pr[k] * 1.5 / 4, 110 * a)
            else: dot(lay, x, y, self.pr[k], 255 * a)
        add_sharp(img, lay, C(255, 218, 160), 1.5, 0.9); add_soft(img, lq, C(255, 205, 140), 3, 1.0)
        # burst rings on "يا رب" and "يا الله"
        for t0 in (251.95, 259.70):
            tau = t - t0
            if 0 <= tau < 1.9:
                rho = 60 + 760 * (1 - math.exp(-1.7 * tau)); al = (1 - tau / 1.9) ** 1.6
                rd = np.sqrt((self.qx - 540) ** 2 + (self.qy - TEXT_CY) ** 2)
                img += cv2.resize((np.exp(-((rd - rho) / 40) ** 2) * 0.55 * al).astype(np.float32), (W, H))[..., None] * C(255, 214, 150) * 0.6
        return img * self.vig * self.shade

THEMES = {1: Film, 2: Cosmos, 3: Jali}
