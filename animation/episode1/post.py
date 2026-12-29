"""Mixes the sound and composites captions, grades and effects into the final video."""
import os, sys, subprocess, numpy as np, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import timeline as TL

SR, FPS = TL.SR, TL.FPS
beats, TOTAL = TL.build()
N = int((TOTAL + .5) * SR)
voice, fxa, amb = np.zeros(N, np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32)


def sfx(name, start=0, length=None, rate=1.0, lp=0):
    x = TL.load(os.path.join(HERE, 'sfx', name + '.mp3'))[int(start * SR):]
    if length:
        x = x[:int(length * SR)]
    if rate != 1.0:
        x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x).astype(np.float32)
    x = x / (np.percentile(np.abs(x), 99.8) + 1e-6) * .35
    if lp:
        k = np.ones(lp) / lp
        x = np.convolve(x, k, 'same').astype(np.float32)
    n = min(len(x) // 2, int(.04 * SR))
    x[:n] *= np.linspace(0, 1, n)
    m = min(len(x) // 2, int(.15 * SR))
    x[-m:] *= np.linspace(1, 0, m)
    return x


def add(bus, x, t, vol=1.0):
    i = int(t * SR)
    if i < N:
        n = min(len(x), N - i)
        bus[i:i + n] += x[:n] * vol


def synth_whine(dur=1.0):
    t = np.arange(int(dur * SR)) / SR
    f = 750 - 220 * (t / dur) + 25 * np.sin(2 * np.pi * 7 * t)
    env = np.minimum(1, t / .12) * np.minimum(1, (dur - t) / .3)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return ((np.sin(ph) + .25 * np.sin(2 * ph)) * env * .12).astype(np.float32)


def synth_steps(dur):
    out = np.zeros(int(dur * SR), np.float32)
    rng = np.random.default_rng(2)
    for t in np.arange(.1, dur - .1, .39):
        n = int(.07 * SR)
        x = np.convolve(rng.standard_normal(n), np.ones(40) / 40, 'same') * np.exp(-np.arange(n) / (.015 * SR))
        out[int(t * SR):int(t * SR) + n] += x.astype(np.float32) * .9
    return out


def pad(dur, notes, vol=.02):
    """Soft background music chord."""
    t = np.arange(int(dur * SR)) / SR
    x = sum(np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 2 * t) for f in notes) / len(notes)
    env = np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / 1.5)
    return (x * env * vol * (1 + .15 * np.sin(2 * np.pi * .4 * t))).astype(np.float32)


BARK = lambda i: sfx('bark', [0, 1.95, 4.65, 7.55][i % 4], 1.7, 1.1)
SOUNDS = {'bark': BARK, 'whine': lambda i: synth_whine(), 'thunder': lambda i: sfx('thunder', 0, 6),
          'thunder2': lambda i: sfx('thunder2', 0, 6), 'whoosh': lambda i: sfx('whoosh'),
          'crash': lambda i: sfx('crash'), 'meow': lambda i: sfx('meow')}
bn = 0
for b in beats:
    t0 = b['t0']
    if b['audio'] is not None:
        x = b['audio']
        if b['line'] == ('K', 7):  # the dog's cat impression
            x = x * 1.1
        add(voice, x, t0 + b['pre'])
    for name, at, vol in b['sfx']:
        at_ = float(at[3:]) * b['dur'] if isinstance(at, str) else at
        if name == 'steps':
            add(fxa, synth_steps(b['dur']), t0 + at_, vol)
            continue
        bn += 1
        add(fxa, SOUNDS[name](bn), t0 + at_, vol)

# ambience and music, per run of similar beats
runs = []
for b in beats:
    key = ('rain' if 'rain' in b['fx'] else 'night' if 'night' in b['fx'] else 'day')
    if runs and runs[-1][0] == key:
        runs[-1][2] += b['dur']
    else:
        runs.append([key, b['t0'], b['dur']])
rainx, crick = sfx('rain', 5, 100), sfx('cricket', 5, 140)
for key, t0, d in runs:
    n = int(d * SR)
    if key == 'rain':
        x = np.resize(rainx, n).copy()
        v = .55
    elif key == 'night':
        x = np.resize(crick, n).copy()
        v = .1
    else:
        x, v = None, 0
    if x is not None:
        r = min(n // 2, int(.5 * SR))
        x[:r] *= np.linspace(0, 1, r)
        x[-r:] *= np.linspace(1, 0, r)
        add(amb, x, t0, v)
    chord = {'day': (261.6, 329.6, 392.0), 'rain': (220.0, 261.6, 329.6), 'night': (196.0, 233.1, 293.7)}[key]
    add(amb, pad(d, chord), t0)

# duck effects and ambience under speech
w = SR // 4
cs = np.concatenate([[0], np.cumsum(np.abs(voice) > .01, dtype=np.float64)])
idx = np.arange(N)
env = ((cs[np.minimum(N, idx + w // 2)] - cs[np.maximum(0, idx - w // 2)]) / w).astype(np.float32)
duck = 1 - .62 * np.clip(env * 3, 0, 1)
mix = voice * 1.6 + (fxa * (1 - .4 * (1 - duck)) + amb * duck)
mix = np.tanh(mix * 1.1) * .95
mix.astype(np.float32).tofile(os.path.join(HERE, 'mix.f32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', os.path.join(HERE, 'mix.f32'),
                '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', str(SR), os.path.join(HERE, 'mix.wav')], check=True)
if 'audio' in sys.argv:
    sys.exit()

# ---------- picture ----------
F = '/usr/share/fonts/opentype/malayalam/Manjari-Bold.otf'
font = lambda s: ImageFont.truetype(F, s, layout_engine=ImageFont.Layout.RAQM)
CAP, BIG, MID = font(40), font(72), font(46)
W, H = 1280, 720
INK = '#1b1233'


def chunks(beat):
    """Split a long caption into pieces of at most two lines, timed by length."""
    text = beat['cap']
    d = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    lines, cur = [], ''
    for w in text.split():
        if d.textlength((cur + ' ' + w).strip(), font=CAP) > 1100 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + ' ' + w).strip()
    lines.append(cur)
    parts = ['\n'.join(lines[i:i + 2]) for i in range(0, len(lines), 2)]
    total = sum(map(len, parts))
    out, t = [], beat['pre']
    for p in parts:
        span = beat['adur'] * len(p) / total
        out.append((t, t + span, p))
        t += span
    out[-1] = (out[-1][0], out[-1][1] + .35, out[-1][2])
    return out


def text(im, xy, s, f, fill='white', stroke=5):
    ImageDraw.Draw(im).multiline_text(xy, s, font=f, fill=fill, anchor='mm', align='center', stroke_width=stroke, stroke_fill=INK, spacing=14)


nframes = sum(b['n'] for b in beats)
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', os.path.join(HERE, 'mix.wav'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p',
                       '-r', '24', '-af', 'volume=-1.5dB', '-c:a', 'aac', '-b:a', '160k', '-t', str(nframes / FPS), '-movflags', '+faststart',
                       os.path.join(HERE, 'appu-kuttan-episode1.mp4')], stdin=subprocess.PIPE)
# vignette
yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
vig = Image.fromarray((255 * (1 - .28 * np.clip(r - .6, 0, 1))).astype(np.uint8)).convert('RGB')
g = 0
for b in beats:
    cc = chunks(b) if b['cap'] else []
    for f in range(b['n']):
        t = f / FPS
        im = Image.open(os.path.join(HERE, 'frames', f'{g:05d}.jpg')).convert('RGB')
        g += 1
        fx = b['fx']
        if 'night' in fx and 'lights' not in fx:
            im = ImageChops.multiply(im, Image.new('RGB', im.size, (178, 192, 255)))
        elif 'night' in fx:
            im = ImageChops.multiply(im, Image.new('RGB', im.size, (228, 228, 255)))
        if 'evening' in fx:
            im = ImageChops.multiply(im, Image.new('RGB', im.size, (205, 210, 235)))
        im = ImageChops.multiply(im, vig)
        for x in fx:
            if x.startswith('flash@'):
                q = t - float(x[6:]) * b['dur']
                if 0 <= q < .7:
                    a = [1, .2, .9, .6, .45, .3, .15, .05, 0][int(q * FPS)]
                    im = Image.blend(im, Image.new('RGB', im.size, 'white'), a)
        if 'white_fade' in fx:
            im = Image.blend(Image.new('RGB', im.size, 'white'), Image.new('RGB', im.size, 'black'), min(1, t / b['dur'] * 1.3))
        if 'fadein' in fx:
            im = ImageEnhance.Brightness(im).enhance(min(1, t / .8))
        if 'title' in fx:
            text(im, (640, 110), 'നായ പറയുന്നത്\nനിനക്ക് മാത്രം മനസ്സിലായാൽ?', BIG, '#ffe36b', 8)
        if 'boom' in fx and b['pre'] - .4 < t < b['pre'] + 1.6:
            j = 6 if f % 2 else -6
            text(im, (640 + j, 140), 'ഠേ! ഠണാർ!', font(120), '#ffd93b', 10)
        for s, e, p in cc:
            if s <= t < e and not ('endcard' in fx and t > b['pre'] + b['adur']):
                text(im, (640, 650), p, CAP)
        if 'endcard' in fx and t > b['pre'] + b['adur'] * .25:
            text(im, (640, 120), 'തുടരും...', BIG, '#ffe36b', 8)
            if t > b['pre'] + b['adur']:
                text(im, (640, 560), 'നീ ആയിരുന്നെങ്കിൽ എന്ത് ചെയ്യുമായിരുന്നു?\nകമന്റിൽ പറയൂ', MID, 'white', 7)
        ff.stdin.write(im.tobytes())
ff.stdin.close()
ff.wait()
print('done', nframes / FPS)
