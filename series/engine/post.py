"""Sound mix, drawn 2D inserts, captions and encode."""
import os, sys, subprocess, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageChops, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ep1 as TL

SR, FPS = TL.SR, TL.FPS
beats, TOTAL = TL.build()
N = int((TOTAL + .5) * SR)
voice, fxa, amb = (np.zeros(N, np.float32) for _ in range(3))
rng = np.random.default_rng(3)


def tt(d):
    return np.arange(int(d * SR)) / SR


def lowpass(x, k):
    c = np.cumsum(np.concatenate([np.zeros(k), x]))
    return ((c[k:] - c[:-k]) / k).astype(np.float32)


def sfx(name, start=0, length=None, rate=1.0):
    x = TL.load(os.path.join(HERE, 'sfx', name + '.mp3'))[int(start * SR):]
    if length:
        x = x[:int(length * SR)]
    if rate != 1.0:
        x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x).astype(np.float32)
    x = x / (np.percentile(np.abs(x), 99.8) + 1e-6) * .35
    n = min(len(x) // 2, int(.04 * SR))
    x[:n] *= np.linspace(0, 1, n)
    m = min(len(x) // 2, int(.15 * SR))
    x[-m:] *= np.linspace(1, 0, m)
    return x


def add(bus, x, t, vol=1.0):
    i = int(t * SR)
    if 0 <= i < N:
        n = min(len(x), N - i)
        bus[i:i + n] += x[:n] * vol


def tone(freqs, d, decay, vol=.2):
    t = tt(d)
    return (sum(np.sin(2 * np.pi * f * t) for f in freqs) / len(freqs) * np.exp(-t / decay) * vol).astype(np.float32)


def noise(d, k, decay, vol=.6):
    t = tt(d)
    return (lowpass(rng.standard_normal(len(t)), k) * np.exp(-t / decay) * vol).astype(np.float32)


def seq(d, parts):
    out = np.zeros(int(d * SR), np.float32)
    for at, x in parts:
        i = int(at * SR)
        n = min(len(x), len(out) - i)
        if n > 0:
            out[i:i + n] += x[:n]
    return out


def howl():
    d = 2.2
    t = tt(d)
    f = np.interp(t, [0, .5, 1.5, d], [320, 620, 560, 300]) * (1 + .015 * np.sin(2 * np.pi * 6 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.minimum(1, t / .3) * np.minimum(1, (d - t) / .7)
    x = (np.sin(ph) + .35 * np.sin(2 * ph) + .15 * np.sin(3 * ph)) * env * .14
    return (x + np.roll(x, int(.23 * SR)) * .35).astype(np.float32)


def crow():
    parts = []
    for at, d, f0, f1 in ((0, .18, 650, 850), (.22, .15, 800, 900), (.42, .16, 850, 1000), (.62, .7, 1150, 700)):
        t = tt(d)
        ph = 2 * np.pi * np.cumsum(np.linspace(f0, f1, len(t)) * (1 + .05 * np.sin(2 * np.pi * 30 * t))) / SR
        parts.append((at, (np.sign(np.sin(ph)) * .4 + np.sin(2 * ph) * .3) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .05) * .18))
    return lowpass(seq(1.4, parts), 6)


def growl():
    t = tt(1.3)
    env = np.minimum(1, t / .2) * np.minimum(1, (1.3 - t) / .3)
    return (lowpass(rng.standard_normal(len(t)), 60) * (1 + np.sin(2 * np.pi * 34 * t)) * env * .9).astype(np.float32)


def heartbeat():
    return seq(1.9, [(a, tone([55, 70], .25, .06, .6)) for a in (0, .22, .95, 1.17)])


SOUNDS = {
    'bark': lambda i: sfx('bark', [0, 1.95, 4.65, 7.55][i % 4], 1.7, 1.1),
    'whine': lambda i: (lambda t: (np.sin(2 * np.pi * np.cumsum(750 - 220 * t + 25 * np.sin(44 * t)) / SR) * np.minimum(1, t / .12) * np.minimum(1, (1 - t) / .3) * .12).astype(np.float32))(tt(1.0)),
    'thunder': lambda i: sfx('thunder', 0, 6), 'thunder2': lambda i: sfx('thunder2', 0, 6),
    'whoosh': lambda i: sfx('whoosh'), 'meow': lambda i: sfx('meow'), 'glass': lambda i: seq(1.0, [(0, noise(.3, 2, .08, .5))] + [(rng.uniform(0, .35), tone([rng.uniform(2500, 6000)], .25, .05, .12)) for _ in range(16)]),
    'howl': lambda i: howl(), 'crow': lambda i: crow(), 'growl': lambda i: growl(), 'heartbeat': lambda i: heartbeat(),
    'cluck': lambda i: seq(.8, [(a, tone([520, 700], .09, .03, .25)) for a in (0, .18, .5)]),
    'tick': lambda i: seq(2.8, [(a, noise(.03, 3, .006, .7)) for a in (0, .5, 1.0, 1.5, 2.0, 2.5)]),
    'boom': lambda i: seq(2.5, [(0, tone([48, 62], 2.5, .8, .55)), (0, noise(1.2, 120, .35, 1.2))]),
    'bell': lambda i: seq(1.0, [(a, tone([2100, 2750], .5, .12, .18)) for a in (0, .22)]),
    'sweep': lambda i: seq(3.0, [(a, noise(.35, 8, .2, .25)) for a in (0, .8, 1.6, 2.4)]),
    'keys': lambda i: seq(.6, [(a, tone([3200, 4300, 5100], .15, .04, .12)) for a in (0, .09, .2, .33)]),
    'splash': lambda i: seq(.9, [(0, noise(.8, 6, .18, .6))]),
    'sniff': lambda i: seq(1.0, [(a, noise(.12, 10, .05, .35)) for a in (0, .2, .55, .75)]),
    'zoom': lambda i: tone([900], .5, .3, .05),
    'beep': lambda i: seq(.6, [(a, tone([1300], .12, .2, .15)) for a in (0, .2)]),
    'slam': lambda i: seq(.6, [(0, noise(.25, 40, .05, 2.0)), (0, tone([90], .3, .06, .5))]),
    'knock': lambda i: seq(.35, [(0, noise(.08, 25, .02, 2.2)), (0, tone([170, 230], .15, .03, .4))]),
    'vibrate': lambda i: (lambda t: (np.sign(np.sin(2 * np.pi * 155 * t)) * .06 * np.minimum(1, t / .03) * np.minimum(1, (.9 - t) / .05)).astype(np.float32))(tt(.9)),
    'static': lambda i: seq(3.0, [(0, noise(3.0, 3, 30, .09))]),
}


def onsets(name, length, gap=.34):
    """cut single hits (one footstep, one knock) out of a longer recording"""
    x = TL.load(os.path.join(HERE, 'sfx', name + '.mp3'))
    env = lowpass(np.abs(x), int(.012 * SR))
    thr, hits, last = np.percentile(env, 99) * .35, [], -10 ** 9
    for i in np.flatnonzero(env > thr):
        if i - last > gap * SR:
            clip = x[max(0, i - int(.015 * SR)):i + int(length * SR)].copy()
            m = int(.05 * SR)
            clip[-m:] *= np.linspace(1, 0, m)
            hits.append(clip / (np.abs(clip).max() + 1e-6))
        if env[i] > thr:
            last = i if i - last > gap * SR else last
    return hits


STEPS = {k: onsets('step_' + k, .3) for k in ('gravel', 'grass', 'wood', 'concrete')}
SURFACE = {'shore_night': 'grass', 'shore_eve': 'grass', 'yard': 'gravel', 'drain': 'gravel', 'teashop': 'gravel', 'yard_night': 'gravel', 'village': 'grass', 'dam_night': 'concrete',
           'dam_eve': 'concrete', 'doorstep': 'concrete'}


def steps(dur, set_):
    """a soft, unhurried walk on the surface of this set"""
    hits = STEPS[SURFACE.get(set_, 'wood')]
    out = np.zeros(int(dur * SR), np.float32)
    for k, t in enumerate(np.arange(.12, dur - .3, .52)):
        x = lowpass(hits[(k * 3 + 1) % len(hits)], 4)
        i = int((t + rng.uniform(-.02, .02)) * SR)
        n = min(len(x), len(out) - i)
        out[i:i + n] += x[:n] * (.13 + .03 * (k % 2))
    return out


def rec(name, start=0.0, length=None, gain=1.0):
    return sfx(name, start, length) * gain


def knocks():
    hits = onsets('knock', .25, .2)
    return seq(.8, [(a, hits[i % len(hits)] * .45) for i, a in enumerate((0, .24, .48))])


SOUNDS.update({
    'splash': lambda i: rec('splash_b' if i % 2 else 'splash_s', 0, 2.2, 1.1), 'bell': lambda i: rec('bikebell', 0, 1.8, .8),
    'knock': lambda i: knocks(), 'glass': lambda i: rec('glass', 0, 1.6), 'keys': lambda i: rec('keys', 0, 1.0, .8),
    'vibrate': lambda i: rec('vibrate', 0, 1.0, .7), 'tick': lambda i: rec('ticking', 0, 2.8, .8), 'heartbeat': lambda i: rec('heart', 0, 2.0, 1.2),
    'crow': lambda i: rec('rooster', 0, 2.6, .8), 'howl': lambda i: rec('howl', 0, 3.0, .6), 'whine': lambda i: rec('whine', 0, 1.6, .55),
})


def pad(dur, notes, vol):
    t = tt(dur)
    x = sum(np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) for f in notes) / len(notes)
    env = np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / 1.5)
    return (x * env * vol * (1 + .15 * np.sin(2 * np.pi * .4 * t))).astype(np.float32)


bn = 0
runs = []
for b in beats:
    t0 = b['t0']
    if b['audio'] is not None:
        x = b['audio']
        if b['speaker'] in ('ഫോണിലെ ശബ്ദം',):
            x = (x - lowpass(x, 40)) * 1.3
        if b['speaker'] in ('നായ 1', 'നായ 2'):
            x = x + np.concatenate([np.zeros(int(.19 * SR), np.float32), x[:-int(.19 * SR)]]) * .45
        add(voice, x, t0 + b['pre'])
    for name, at, vol in b['sfx']:
        at_ = float(at[3:]) * b['dur'] if isinstance(at, str) else at
        bn += 1
        add(fxa, steps(min(2.8, max(.8, b['dur'] - at_)), b['set']) if name == 'steps' else SOUNDS[name](bn), t0 + at_, min(vol, .7) if name == 'steps' else vol)
        if name == 'bell' and b['set'].startswith('dam'):
            add(fxa, sfx('churchbell', 0, 5), t0 + at_, vol)
    key = 'silent' if b['card'] in ('clock', 'call', 'call_on', 'black') else 'tense' if 'tense' in b['fx'] else 'rain' if 'rain' in b['fx'] or 'rainsnd' in b['fx'] else 'night' if 'night' in b['fx'] else 'day'
    rain = 'rain' in b['fx'] or 'rainsnd' in b['fx']
    if runs and runs[-1][0] == (key, rain):
        runs[-1][2] += b['dur']
    else:
        runs.append([(key, rain), t0, b['dur']])

MOOD = {'day': ([261.6, 329.6, 392.0], .016), 'night': ([146.8, 174.6, 220.0], .02), 'rain': ([174.6, 207.7, 261.6], .018),
        'tense': ([73.4, 77.8, 110.0], .045), 'silent': ([55.0], .03)}
rainx, crick = sfx('rain', 5, 100), sfx('cricket', 5, 140)


def loop(x, d):
    n = int(d * SR)
    y = np.tile(x, n // len(x) + 1)[:n].copy()
    f = min(n // 2, int(.4 * SR))
    y[:f] *= np.linspace(0, 1, f)
    y[-f:] *= np.linspace(1, 0, f)
    return y


for (key, rain), t0, d in runs:
    notes, v = MOOD[key]
    add(amb, pad(d, notes, v), t0)
    if rain:
        add(amb, loop(rainx, d), t0, .33)
    elif key in ('night', 'tense', 'silent'):
        add(amb, loop(crick, d), t0, .1 if key != 'silent' else .04)

water, birds = sfx('water', 3, 50), sfx('birds', 20, 60)
for b in beats:
    if b['card']:
        continue
    if b['set'] in ('dam_night', 'dam_eve', 'drain', 'shore_night', 'shore_eve'):
        add(amb, loop(water, b['dur'] + .2), b['t0'], .15)
    elif b['set'] in ('yard', 'teashop', 'village', 'room_morning', 'kitchen') and 'rain' not in b['fx']:
        add(amb, loop(birds, b['dur'] + .2), b['t0'], .1)
env = lowpass(np.abs(voice), SR // 5)
duck = 1 - .55 * np.clip(env / .03, 0, 1)
mix = voice * 1.15 + (fxa + amb) * duck
mix = np.tanh(mix * 1.1) * .9
mix.astype(np.float32).tofile(os.path.join(HERE, f'mix{TL.EPISODE}.f32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', os.path.join(HERE, f'mix{TL.EPISODE}.f32'),
                '-af', 'loudnorm=I=-15:TP=-2', '-ar', str(SR), os.path.join(HERE, f'mix{TL.EPISODE}.wav')], check=True)
if sys.argv[1:] == ['audio']:
    sys.exit()

# ---------- pictures ----------
F = '/usr/share/fonts/truetype/malayalam/Uroob-Regular.ttf'
font = lambda s: ImageFont.truetype(F, s, layout_engine=ImageFont.Layout.RAQM)
W, H = 1280, 720
INK = '#1b1233'


def text(im, xy, s, f, fill='white', stroke=5, sfill=INK):
    ImageDraw.Draw(im).multiline_text(xy, s, font=f, fill=fill, anchor='mm', align='center', stroke_width=stroke, stroke_fill=sfill, spacing=14)


def comic(im, kind, s, t, x=None, y=None):
    """Comic-book lettering: place box, name tag, sound word, thought cloud."""
    if t < 0:
        return
    pop = min(1, .55 + t * 3)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    size = {'place': 46, 'name': 50, 'sfx': 76, 'think': 46}[kind]
    f = font(size)
    x0, y0, x1, y1 = d.multiline_textbbox((0, 0), s, font=f, align='center', spacing=8, anchor='mm')
    w, h = x1 - x0 + 56, y1 - y0 + 34
    x = x if x is not None else {'place': 40 + w / 2, 'name': 44 + w / 2}.get(kind, W / 2)
    y = y if y is not None else {'place': 36 + h / 2, 'name': H - 44 - h / 2}.get(kind, 150)
    box_ = [x - w / 2, y - h / 2, x + w / 2, y + h / 2]
    mid = (x, y - (y0 + y1) / 2)
    if kind in ('place', 'name'):
        d.rectangle([box_[0] + 8, box_[1] + 8, box_[2] + 8, box_[3] + 8], fill=(27, 18, 51, 150))
        d.rectangle(box_, fill='#fff3c4' if kind == 'place' else '#ffd23f', outline=INK, width=5)
        d.multiline_text(mid, s, font=f, fill=INK, anchor='mm', align='center', spacing=8)
    elif kind == 'think':
        for i in range(14):
            a = i * math.tau / 14
            cx, cy = x + w * .5 * math.cos(a), y + h * .55 * math.sin(a)
            d.ellipse([cx - 34, cy - 30, cx + 34, cy + 30], fill='white', outline=INK, width=5)
        d.ellipse([x - w * .53, y - h * .58, x + w * .53, y + h * .58], fill='white')
        for i, r in enumerate((18, 12, 7)):
            d.ellipse([x - w * .3 - i * 34 - r, y + h * .8 + i * 30 - r, x - w * .3 - i * 34 + r, y + h * .8 + i * 30 + r], fill='white', outline=INK, width=4)
        d.multiline_text(mid, s, font=f, fill=INK, anchor='mm', align='center', spacing=8)
    else:
        pts = []
        for i in range(36):
            a = i * math.tau / 36
            k = 1.0 if i % 2 else .72
            pts.append((x + w * .74 * k * math.cos(a), y + h * 1.05 * k * math.sin(a)))
        d.polygon(pts, fill='#ffe14d', outline=INK, width=6)
        d.multiline_text(mid, s, font=f, fill='#d8282f', anchor='mm', align='center', spacing=8, stroke_width=3, stroke_fill=INK)
    if pop < 1:
        big = layer.resize((int(W * pop), int(H * pop)))
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        layer.paste(big, (int(x * (1 - pop)), int(y * (1 - pop))))
    im.paste(layer, (0, 0), layer)


def watch_face(d, cx, cy, r, hour, minute, rim='#c9a23a'):
    d.ellipse([cx - r - 22, cy - r - 22, cx + r + 22, cy + r + 22], fill=rim, outline=INK, width=8)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill='#f7f3e3', outline=INK, width=6)
    for i in range(12):
        a = i * math.tau / 12
        d.line([cx + .82 * r * math.sin(a), cy - .82 * r * math.cos(a), cx + .93 * r * math.sin(a), cy - .93 * r * math.cos(a)], fill=INK, width=8)
    for a, ln, w in (((hour % 12 + minute / 60) * math.tau / 12, .5, 18), (minute * math.tau / 60, .76, 12)):
        d.line([cx, cy, cx + ln * r * math.sin(a), cy - ln * r * math.cos(a)], fill=INK, width=w)
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill='#d8282f')


def rain_lines(d, t, n=130, col=(170, 190, 225)):
    r = random.Random(9)
    for _ in range(n):
        x, y, ln = r.randrange(W), r.randrange(H), r.randrange(18, 40)
        y = (y + t * 900) % H
        d.line([x, y, x - 5, y + ln], fill=col, width=2)


def card(b, t):
    name = b['card']
    im = Image.new('RGB', (W, H), '#05040c')
    d = ImageDraw.Draw(im)
    u = t / b['dur']
    if name == 'watch':
        for y in range(H):
            d.line([0, y, W, y], fill=(10, 16, 34 + y // 30))
        d.rounded_rectangle([540, -40, 740, 760], 40, fill='#3a2430', outline=INK, width=8)
        watch_face(d, 640, 360, int(215 + 25 * u), 2, 17)
        rain_lines(d, t)
    elif name == 'title':
        k = min(1, t / .9)
        rain_lines(d, t, 90, (40, 46, 80))
        text(im, (640, 330), '2:17', font(int(230 + 20 * u)), (int(255 * k), int(227 * k), int(107 * k)), 10, '#3a0a12')
        if t > 1.1:
            text(im, (640, 520), TL.TITLES[TL.EPISODE][0], font(46), '#d8def5', 4)
    elif name == 'underwater':
        for y in range(H):
            k = y / H
            d.line([0, y, W, y], fill=(int(30 - 20 * k), int(110 - 80 * k), int(140 - 85 * k)))
        for i in range(6):
            x = 80 + i * 210 + 30 * math.sin(t * .3)
            d.polygon([(x, 0), (x + 70, 0), (x - 120, H), (x - 260, H)], fill=(40, 120, 150)) if i % 2 == 0 else None
        ox = int(-40 * u)
        for x, w, h in ((120, 190, 120), (390, 150, 100), (880, 200, 130), (1130, 160, 105)):
            x += ox
            d.rectangle([x, 620 - h, x + w, 620], fill='#1d4152', outline='#0b1c28', width=5)
            d.polygon([(x - 25, 620 - h), (x + w / 2, 560 - h), (x + w + 25, 620 - h)], fill='#163442', outline='#0b1c28')
            d.rectangle([x + 30, 650 - h, x + 70, 690 - h], fill='#0b1c28')
        x = 600 + ox
        d.rectangle([x, 330, x + 150, 620], fill='#24505f', outline='#0b1c28', width=6)
        d.polygon([(x - 25, 330), (x + 75, 240), (x + 175, 330)], fill='#1a3b4a', outline='#0b1c28')
        d.ellipse([x + 40, 360, x + 110, 430], fill='#8fb0b0', outline='#0b1c28', width=5)
        d.line([x + 75, 395, x + 95, 386], fill='#0b1c28', width=5)
        d.line([x + 75, 395, x + 103, 398], fill='#0b1c28', width=4)
        d.rectangle([0, 620, W, H], fill='#10262f')
        r = random.Random(4)
        for _ in range(45):
            x, y = r.randrange(W), (r.randrange(H) - t * r.uniform(30, 90)) % H
            s = r.randrange(2, 8)
            d.ellipse([x - s, y - s, x + s, y + s], outline='#9fd8e0', width=2)
        for i in range(5):
            fx, fy = (i * 310 + t * 60 * (1 + i % 3)) % (W + 200) - 100, 120 + i * 85 + 15 * math.sin(t * 2 + i)
            d.ellipse([fx, fy, fx + 46, fy + 20], fill='#0c222c')
            d.polygon([(fx + 4, fy + 10), (fx - 18, fy - 2), (fx - 18, fy + 22)], fill='#0c222c')
    elif name == 'tower_tip':
        for y in range(H):
            k = y / H
            d.line([0, y, W, y], fill=(int(245 - 80 * k), int(150 - 50 * k), int(105 + 20 * k)) if y < 330 else (int(70 - 40 * (k - .45)), int(110 - 60 * (k - .45)), 140))
        d.ellipse([930, 130, 1070, 270], fill='#ffd27a')
        rise = min(1, u * 1.4) * 95
        d.polygon([(590, 500), (640, 500 - rise - 60), (690, 500)], fill='#5a2f2a', outline=INK)
        d.rectangle([592, 500 - min(rise, 40), 688, 500], fill='#6f6255')
        d.rectangle([0, 500, W, H], fill=(52, 82, 112))
        for i in range(1, 6):
            r = (t * 70 + i * 60) % 330
            d.ellipse([640 - r, 502 - r * .12, 640 + r, 502 + r * .12], outline=(160, 190, 210), width=3)
    elif name == 'clock':
        d.rectangle([0, 0, W, H], fill='#1a1638')
        m = 16 if t < 2.6 else 17
        watch_face(d, 640, 360, int(230 + 30 * ease(u)), 2, m, '#6b4a3a')
        if t < 2.6:
            a = int(t * 2) * math.tau / 60 * 6
            d.line([640, 360, 640 + 190 * math.sin(a), 360 - 190 * math.cos(a)], fill='#d8282f', width=5)
    elif name in ('call', 'call_on'):
        d.rectangle([0, 0, W, H], fill='#0a0818')
        jit = int(7 * math.sin(t * 70)) if name == 'call' and (t % 1.6) < .9 else 0
        d.rounded_rectangle([440 + jit, 20, 840 + jit, 700], 56, fill='#141228', outline='#8a86a8', width=6)
        d.rounded_rectangle([460 + jit, 45, 820 + jit, 675], 40, fill='#1d2a4a' if name == 'call' else '#123a30')
        d.ellipse([580 + jit, 120, 700 + jit, 240], fill='#8a93b8')
        d.ellipse([615 + jit, 142, 665 + jit, 192], fill='#1d2a4a')
        d.pieslice([590 + jit, 195, 690 + jit, 285], 180, 360, fill='#1d2a4a')
        text(im, (640 + jit, 310), 'അച്ഛൻ', font(72), 'white', 2)
        if name == 'call':
            text(im, (640 + jit, 385), 'വിളിക്കുന്നു...', font(32), '#b8c0e0', 1)
            d.ellipse([500 + jit, 540, 590 + jit, 630], fill='#e0453f')
            d.ellipse([690 + jit, 540, 780 + jit, 630], fill='#35c060')
        else:
            text(im, (640 + jit, 385), f'00:{int(t) + 3:02d}', font(34), '#bfe8d0', 1)
            for i in range(19):
                h = 8 + 60 * abs(math.sin(t * 9 + i * 1.7)) * (b['pre'] < t < b['pre'] + b['adur'])
                d.rounded_rectangle([497 + i * 16 + jit, 480 - h, 505 + i * 16 + jit, 480 + h], 4, fill='#7fe0a0')
            d.ellipse([595 + jit, 560, 685 + jit, 650], fill='#e0453f')
    elif name == 'deleted':
        d.rectangle([0, 0, W, H], fill='#20202c')
        d.rounded_rectangle([240, 60, 1040, 660], 40, fill='#0e0e16', outline='#8a86a8', width=6)
        d.rectangle([590, 240, 690, 370], outline='white', width=10)
        d.line([570, 240, 710, 240], fill='white', width=10)
        d.line([615, 215, 665, 215], fill='white', width=10)
        if t > .5:
            text(im, (640, 470), 'വീഡിയോ ഡിലീറ്റ് ചെയ്തു', font(52), '#ff8a80', 2)
    elif name == 'tbc':
        rain_lines(d, t, 90, (40, 46, 80))
        text(im, (640, 250), 'തുടരും...', font(110), '#ffe36b', 8, '#3a0a12')
        if t > 1.6:
            text(im, (640, 480), TL.TITLES[TL.EPISODE][1], font(48), 'white', 4)
    return im


def ease(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


nframes = sum(b['n'] for b in beats)
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', os.path.join(HERE, f'mix{TL.EPISODE}.wav'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p', '-r', '24',
                       '-af', 'volume=-1dB', '-c:a', 'aac', '-b:a', '160k', '-t', str(nframes / FPS), '-movflags', '+faststart',
                       os.environ.get('OUT') or os.path.join(HERE, '217-episode1.mp4')], stdin=subprocess.PIPE)
yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
vig = Image.fromarray((255 * (1 - .3 * np.clip(r - .6, 0, 1))).astype(np.uint8)).convert('RGB')
for bi, b in enumerate(beats):
    fx = b['fx']
    for f in range(b['n']):
        t = f / FPS
        if b['card']:
            im = card(b, t)
        else:
            im = Image.open(os.path.join(os.environ.get('FRAMES') or os.path.join(HERE, 'frames'), f'b{bi:03d}_{f:04d}.jpg')).convert('RGB')
            if im.size != (W, H):
                im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.4, 60, 2))
            if 'night' in fx and 'lights' not in fx and b['set'] not in ('dam_night', 'room_night'):
                im = ImageChops.multiply(im, Image.new('RGB', im.size, (215, 225, 255)))
            elif 'night' in fx:
                im = ImageChops.multiply(im, Image.new('RGB', im.size, (235, 238, 255)))
            if 'evening' in fx:
                im = ImageChops.multiply(im, Image.new('RGB', im.size, (235, 236, 248)))
            if 'tense' in fx:
                im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.08)).enhance(.85)
            im = ImageChops.multiply(im, vig)
        for x in fx:
            if x.startswith('flash@'):
                q = t - float(x[6:]) * b['dur']
                if 0 <= q < .7:
                    im = Image.blend(im, Image.new('RGB', im.size, 'white'), [1, .2, .9, .6, .45, .3, .15, .05, 0][int(q * FPS)])
            if x.startswith('whiteout@'):
                q = t / b['dur'] - float(x[9:])
                if q > 0:
                    im = Image.blend(im, Image.new('RGB', im.size, 'white'), min(1, q / .25))
        if 'rec' in fx:
            d = ImageDraw.Draw(im)
            for x0, y0, sx, sy in ((150, 80, 1, 1), (1130, 80, -1, 1), (150, 640, 1, -1), (1130, 640, -1, -1)):
                d.line([x0, y0, x0 + 70 * sx, y0], fill='white', width=6)
                d.line([x0, y0, x0, y0 + 70 * sy], fill='white', width=6)
            d.rectangle([0, 0, 120, H], fill='black')
            d.rectangle([1160, 0, W, H], fill='black')
            if int(t * 2) % 2 == 0:
                d.ellipse([185, 112, 209, 136], fill='#ff3030')
            text(im, (260, 124), 'REC', font(30), 'white', 2)
        if 'fadein' in fx:
            im = ImageEnhance.Brightness(im).enhance(min(1, t / .9))
        if 'dark@.0' in fx:
            im = ImageEnhance.Brightness(im).enhance(min(1, .15 + t / 1.6))
        for tag in b['tags']:
            kind, s = tag[0], tag[1]
            o = tag[2] if len(tag) > 2 else {}
            at = o.get('at', .15)
            at = at * b['dur'] if isinstance(at, float) and at < 1 else at
            if at <= t < at + o.get('for', 99):
                comic(im, kind, s, t - at, o.get('x'), o.get('y'))
        ff.stdin.write(im.tobytes())
ff.stdin.close()
ff.wait()
print('done', nframes / FPS)
