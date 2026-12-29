"""The story as a list of beats, plus the cut dialogue clips. No Blender imports here."""
import json, subprocess, numpy as np, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from text import T

FPS = 12
SR = 48000
AL = json.load(open(os.path.join(HERE, 'align.json')))
PICK = {'N': 1, 'A': 0, 'B': 1, 'K': 0, 'M': 0, 'T': 1, 'G': 0, 'C': 1}
WHO = {'N': None, 'A': 'appu', 'B': 'appu', 'K': 'dog', 'M': 'amma', 'T': 'thief', 'G': 'gran', 'C': 'cat'}
_cache = {}


def load(f):
    if f not in _cache:
        _cache[f] = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-']), np.float32).copy()
    return _cache[f]


def clip(blk, i):
    """Cut line i of block blk; returns samples and per-character times relative to the clip."""
    d = AL[f'{blk}{PICK[blk]}']
    a = load(d['file'])
    L = d['lines']
    lo = (L[i - 1]['end'] + .05) if i else 0.0
    hi = (L[i + 1]['start'] - .08) if i + 1 < len(L) else d['dur']
    s = max(lo, L[i]['start'] - .12)
    e = L[i]['end'] + .12
    w = SR // 50
    while e < hi and np.sqrt(np.mean(a[int(e * SR):int(e * SR) + w] ** 2) if int(e * SR) < len(a) else 0) > .012:
        e += .02
    e = min(e + .08, hi, d['dur'])
    x = a[int(s * SR):int(e * SR)].copy()
    n = min(len(x) // 4, int(.02 * SR))
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    rms = np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)) if np.any(np.abs(x) > .01) else .1
    x *= min((.1 if blk != 'T' else .08) / rms, 6)
    return x, [(c, t - s) for c, t in L[i]['chars']]


# ---------------------------------------------------------------- beats
BEATS = []


def B(set_, cam, line=None, dur=None, pre=.4, post=.7, sfx=(), fx=(), cap=None, **chars):
    BEATS.append(dict(set=set_, cam=cam, line=line, dur=dur and dur * 1.25, pre=pre, post=post, sfx=list(sfx), fx=list(fx), cap=cap, chars=chars))


def P(x=0, y=0, z=0, yaw=0, emo='neutral', arm='down', to=None, **kw):
    return dict(pos=(x, y, z), yaw=yaw, emo=emo, arm=arm, to=to, **kw)


D = dict  # short alias

# --- 1. cold open
a = P(-.8, 0, 0, .5, 'shock', 'shock'); d = P(.8, 0, 0, -.5, 'happy')
B('street_day', ('wide', 0, 6.2), None, 2.2, fx=['fadein', 'title'], appu=P(-.8, 0, 0, .5), dog=d, sfx=[('bark', .3, .7)])
B('street_day', ('two', 'appu', 'dog'), ('N', 0), appu=a, dog=d, sfx=[('bark', 3.5, .25)])
# intro
phone = P(-.3, 0, 0, .15, 'neutral', 'phone', sit=True)
B('room_day', ('wide', 0, 5.4), ('N', 1), appu=phone)
B('room_day', ('cu', 'appu'), ('M', 0), appu=P(-.3, 0, 0, .15, 'neutral', 'phone', sit=True), cap='(അടുക്കളയിൽനിന്ന് അമ്മ)')
B('kitchen', ('med', 'amma'), None, 1.6, amma=P(0, 0, 0, -.2, 'angry', 'hips'), sfx=[('whoosh', 0, .4)])
B('room_day', ('med', 'appu'), ('A', 0), appu=P(-.3, 0, 0, .15, 'bored', 'phone', sit=True))
B('room_day', ('two', 'appu', 'amma'), ('M', 1), appu=P(-.8, 0, 0, .5, 'neutral', 'phone', sit=True), amma=P(1.6, .3, 0, -.7, 'angry', 'hips', to=(.8, 0, 0)))
B('street_day', ('wide', .3, 5.5), ('N', 2), dog=P(.4, .1, 0, 0, 'happy'), sfx=[('bark', .2, .55), ('bark', 2.6, .5)])
B('room_day', ('cu', 'appu'), ('A', 1), appu=P(0, 0, 0, .3, 'angry', 'cover'), sfx=[('bark', 0, .22)], post=.6)

# --- 2. rain
W = ['rain', 'evening']
B('drain', ('wide', 0, 8), None, 2.6, fx=W, appu=P(-4.0, -.2, 0, 1.2, 'neutral', 'phone', to=(-2.6, -.2, 0)), sfx=[('thunder', .4, .6)])
B('drain', ('med', 'appu'), ('N', 3), fx=W, appu=P(-2.6, -.2, 0, 1.2, 'surprised', 'down', to=(-1.5, -.2, 0)), dog=P(.4, 0, -.42, -.4, 'sad'), sfx=[('whine', 3.6, .5), ('thunder2', 2.2, .45)])
B('drain', ('cu', 'dog'), None, 2.2, fx=W, dog=P(.4, 0, -.42, -.4, 'sad'), sfx=[('whine', .2, .6)])
B('drain', ('med', 'appu'), ('A', 2), fx=W, appu=P(-1.4, -.2, 0, .5, 'bored', 'hips'), dog=P(.4, 0, -.42, -.6, 'sad'))
B('drain', ('wide', -1, 6), None, 1.8, fx=W, appu=P(-1.5, -.2, 0, -1.4, 'bored', 'down', to=(-2.6, -.2, 0)), dog=P(.4, 0, -.42, -.8, 'sad'), sfx=[('whine', .3, .5)])
B('drain', ('cu', 'dog'), None, 2.0, fx=W, dog=P(.4, 0, -.42, -.7, 'plead'), sfx=[('whine', .1, .55)])
B('drain', ('cu', 'appu'), ('A', 3), fx=W, appu=P(-2.0, -.2, 0, .9, 'sad', 'down'))
B('drain', ('two', 'appu', 'dog'), ('A', 4), fx=W, appu=P(-1.3, -.15, 0, .9, 'effort', 'reach', crouch=True, to=(-.55, -.1, 0)), dog=P(.4, 0, -.42, -.9, 'sad'), sfx=[('whine', 1.2, .35)])
B('drain', ('med', 'appu'), None, 1.6, fx=W, appu=P(-.5, -.1, 0, .2, 'happy', 'hold'), dog=P(-.5, -.6, .08, .5, 'happy', held=True))
B('drain', ('wide', -.4, 5), ('N', 4), fx=W + ['flash@.75', 'shake@.75'], appu=P(-.5, -.1, 0, 0, 'shock', 'hold'), dog=P(-.5, -.6, .08, .3, 'surprised', held=True), sfx=[('thunder', 'at:.7', 1.0)], post=.9)
B('black', ('wide', 0, 5), None, 2.0, fx=['white_fade'])

# --- 3. waking up
B('room_morning', ('wide', 0, 5.6), None, 2.4, fx=['fadein'], appu=P(-.4, 0, 0, 0, 'sleep', 'down', lie=True))
B('room_morning', ('cu', 'dogwin'), ('K', 0), appu=P(-.4, 0, 0, 0, 'sleep', 'down', lie=True), dog=P(1.45, .9, .55, -.25, 'happy'), sfx=[('bark', 0, .3)])
B('room_morning', ('med', 'appu'), ('A', 5), appu=P(-.4, 0, 0, .1, 'surprised', 'down', sit=True, look=(1, 0)), dog=P(1.45, .9, .55, -.25, 'happy'))
B('room_morning', ('med', 'dogwin'), ('K', 1), appu=P(-.4, 0, 0, -.7, 'surprised', 'down', sit=True), dog=P(1.45, .9, .55, -.35, 'bored'))
B('room_morning', ('cu', 'appu'), None, 1.5, appu=P(-.4, 0, 0, -.5, 'shock', 'shock', sit=True), sfx=[('whoosh', 0, .5)])
B('room_morning', ('wide', -.3, 5.2), ('A', 6), appu=P(-.4, 0, 0, 0, 'shock', 'raise'), dog=P(1.45, .9, .55, -.35, 'bored'), fx=['shake@0'])
B('kitchen', ('med', 'amma'), ('M', 2), amma=P(0, 0, 0, -.2, 'bored', 'stir'))

# --- 4. test
B('street_day', ('two', 'appu', 'dog'), None, 1.8, appu=P(-1.7, 0, 0, .8, 'suspicious', 'down', to=(-.8, 0, 0)), dog=P(.8, 0, 0, -.6, 'bored'))
B('street_day', ('med', 'appu'), ('A', 7), appu=P(-.8, 0, 0, .6, 'suspicious', 'point'), dog=P(.8, 0, 0, -.6, 'bored'))
B('street_day', ('med', 'dog'), ('K', 2), appu=P(-.8, 0, 0, .6, 'suspicious', 'hips'), dog=P(.8, 0, 0, -.2, 'bored', spin_at=.62), sfx=[('whoosh', 'at:.62', .4), ('whoosh', 'at:.72', .4), ('whoosh', 'at:.82', .4)], post=.8)
B('street_day', ('cu', 'appu'), ('A', 8), appu=P(-.8, 0, 0, .4, 'shock', 'shock'), dog=P(.8, 0, 0, -.6, 'happy'), fx=['shake@0'])

# --- 5. friends
B('kitchen', ('med', 'dog'), ('K', 3), appu=P(-.9, -.2, 0, .6, 'surprised', 'down'), dog=P(.5, -.6, 0, -.5, 'sly'))
B('kitchen', ('cu', 'ricebin'), None, 2.2, sfx=[('whoosh', .1, .4)], fx=['sparkle'])
B('kitchen', ('med', 'appu'), ('B', 0), appu=P(-.7, -.2, 0, .2, 'happy', 'eat'), dog=P(.6, -.6, 0, -.5, 'happy'))
B('kitchen', ('cu', 'dog'), ('K', 4), appu=P(-.7, -.2, 0, .5, 'surprised', 'eat'), dog=P(.6, -.6, 0, -.2, 'sly'), sfx=[('bark', 'at:.9', .35)])
B('kitchen', ('wide', 0, 5.6), ('M', 3), appu=P(-.7, -.2, 0, .4, 'shock', 'eat'), dog=P(.6, -.6, 0, -.3, 'surprised'), amma=P(2.4, .2, 0, -.6, 'angry', 'hips', to=(1.6, .1, 0)))
B('kitchen', ('two', 'appu', 'amma'), ('B', 1), appu=P(-.7, -.2, 0, .5, 'innocent', 'behind'), amma=P(1.3, .1, 0, -.6, 'angry', 'hips'), dog=P(.1, -.7, 0, 0, 'surprised'))
B('kitchen', ('cu', 'dog'), None, 1.6, dog=P(.1, -.7, 0, 0, 'surprised'), sfx=[('bark', .2, .5)])

# --- 6. night
N = ['night']
B('wall_night', ('wide', 0, 6.4), ('N', 5), fx=N, dog=P(.2, 0, 0, 0, 'alert'), sfx=[('bark', 0, .5), ('bark', 2.4, .28), ('bark', 5.0, .22)])
B('wall_night', ('wide', 1.0, 6), None, 2.6, fx=N, dog=P(-1.6, -.3, 0, .7, 'alert'), thief=P(1.4, 3.0, -.7, 0, 'sly', 'down', to=(1.4, 3.0, .65)), sfx=[('bark', .6, .55)])
B('room_night', ('cu', 'dogwin'), ('K', 5), fx=N, appu=P(-.4, 0, 0, 0, 'sleep', 'down', lie=True), dog=P(1.45, .9, .55, -.25, 'alert'), sfx=[('bark', 0, .25)])
B('room_night', ('cu', 'appu'), ('B', 2), fx=N, appu=P(-.4, 0, 0, -.3, 'scared', 'plead', sit=True), dog=P(1.45, .9, .55, -.25, 'alert'))
B('room_night', ('two', 'appu', 'amma'), ('B', 3), fx=N, appu=P(.1, 0, 0, .9, 'scared', 'explain'), amma=P(1.5, .1, 0, -.7, 'sleepy', 'down'))
B('room_night', ('med', 'amma'), ('M', 4), fx=N, appu=P(.1, 0, 0, .9, 'sad', 'down'), amma=P(1.5, .1, 0, -.5, 'bored', 'point'))
B('room_night', ('cu', 'appu'), ('B', 4), fx=N, appu=P(.1, 0, 0, .1, 'determined', 'torch'), sfx=[('whoosh', 0, .3)], post=.7)

# --- 7. follow
B('lane', ('wide', 0, 7), None, 3.0, fx=N, appu=P(-3.6, 0, 0, 1.2, 'determined', 'torch', to=(-1.6, 0, 0)), dog=P(-2.5, -.5, 0, 1.2, 'alert', to=(-.5, -.5, 0)), thief=P(1.2, .5, 0, 1.4, 'sly', 'sneak', to=(3.2, .5, 0)), sfx=[('steps', 0, .5)])
B('lane', ('two', 'appu', 'dog'), ('K', 6), fx=N, appu=P(-1.3, 0, 0, .7, 'scared', 'torch'), dog=P(.1, -.4, 0, -.7, 'alert'))
B('lane', ('med', 'thief'), ('T', 0), fx=N, thief=P(1.6, .3, 0, .1, 'sly', 'rub'))
B('lane', ('wide', .5, 6.5), ('B', 5), fx=N, thief=P(2.0, .4, 0, 1.3, 'suspicious', 'sneak', turn_to=-1.2), appu=P(-1.4, 0, 0, .8, 'shock', 'shock', crouch=True), dog=P(-.4, -.4, 0, .8, 'surprised'), sfx=[('whoosh', 0, .35)])
B('lane', ('cu', 'thief'), ('T', 1), fx=N, thief=P(1.6, .4, 0, -.9, 'angry', 'hips'))
B('lane', ('cu', 'dog'), ('K', 7), fx=N, dog=P(-.4, -.4, 0, .1, 'sly'), appu=P(-1.4, 0, 0, .8, 'scared', 'cover', crouch=True))
B('lane', ('med', 'thief'), ('T', 2), fx=N, thief=P(1.6, .4, 0, -.2, 'happy', 'down'))
B('lane', ('cu', 'appu'), ('B', 6), fx=N, appu=P(-1.3, 0, 0, .7, 'surprised', 'down', crouch=True), dog=P(.1, -.4, 0, -.7, 'happy'))
B('lane', ('cu', 'dog'), ('K', 8), fx=N, appu=P(-1.3, 0, 0, .7, 'surprised', 'down', crouch=True), dog=P(.1, -.4, 0, -.3, 'sly'))

# --- 8. catch
B('gran_yard', ('wide', .3, 7), None, 2.4, fx=N, thief=P(-.2, .6, 0, 1.4, 'sly', 'sneak', to=(1.3, .7, 0)), appu=P(-3.2, -.2, 0, 1.2, 'scared', 'torch', to=(-2.0, -.2, 0)), dog=P(-2.4, -.6, 0, 1.2, 'alert', to=(-1.2, -.6, 0)), sfx=[('steps', 0, .45)])
B('gran_yard', ('med', 'appu'), ('B', 7), fx=N, appu=P(-1.9, -.2, 0, .6, 'scared', 'plead', crouch=True), dog=P(-1.0, -.6, 0, -.4, 'alert'))
B('gran_yard', ('two', 'dog', 'pots'), ('K', 9), fx=N, appu=P(-1.9, -.2, 0, .7, 'determined', 'down'), dog=P(-1.0, -.6, 0, .3, 'alert'))
B('gran_yard', ('wide', -.4, 5.6), None, 1.6, fx=N, appu=P(-1.7, -.2, 0, 1.2, 'effort', 'reach', to=(-.95, .25, 0)), thief=P(1.3, .7, 0, 1.2, 'sly', 'rub'))
B('gran_yard', ('wide', 0, 6.4), ('N', 6), fx=N + ['shake@0', 'boom'], pre=.5, appu=P(-.95, .25, 0, .6, 'shock', 'raise'), thief=P(1.3, .7, 0, -.6, 'shock', 'raise'), dog=P(-1.0, -.6, 0, .5, 'happy'), sfx=[('crash', 0, .9), ('crash', .7, .55), ('bark', 1.0, .4)], crash=True)
B('gran_yard', ('med', 'gran'), ('G', 0), fx=N + ['lights'], gran=P(2.6, 1.0, 0, -.3, 'shock', 'raise'), thief=P(.9, .5, 0, -.4, 'shock', 'raise'), dog=P(-.2, -.2, 0, 1.2, 'angry', to=(.35, .1, 0)), sfx=[('bark', 1.6, .35)])
B('gran_yard', ('med', 'thief'), ('T', 3), fx=N + ['lights', 'shake@.2'], thief=P(.9, .5, 0, -.3, 'scared', 'raise', jitter=True), dog=P(.45, 0, 0, 1.2, 'angry', pull=True))
B('gran_yard', ('cu', 'dog'), ('K', 10), fx=N + ['lights'], thief=P(.9, .5, 0, -.3, 'scared', 'raise', jitter=True), dog=P(.35, 0, 0, .6, 'angry', pull=True))
B('gran_yard', ('wide', .4, 7), None, 2.8, fx=N + ['lights'], thief=P(.9, .5, 0, 0, 'sad', 'behind', sit=True), dog=P(0, -.2, 0, .6, 'happy'), appu=P(-1.3, 0, 0, .5, 'happy', 'hips'), gran=P(2.4, .7, 0, -.6, 'happy'), amma=P(-4.0, .2, 0, 1.2, 'scared', to=(-2.4, .2, 0)), sfx=[('steps', 0, .4)])

# --- 9. ending
M_ = ['lights']
B('gran_yard', ('two', 'gran', 'appu'), ('G', 1), fx=M_, gran=P(.5, 0, 0, -.6, 'happy', 'bless'), appu=P(-.8, 0, 0, .7, 'happy', 'down'), dog=P(-1.7, -.4, 0, .5, 'happy'))
B('gran_yard', ('two', 'amma', 'appu'), ('M', 5), fx=M_, amma=P(.3, 0, 0, -.7, 'emotional', 'hug'), appu=P(-.7, 0, 0, .6, 'happy', 'down'), dog=P(-1.7, -.4, 0, .5, 'happy'))
B('gran_yard', ('med', 'appu'), ('B', 8), fx=M_, amma=P(.6, .1, 0, -.6, 'emotional'), appu=P(-.7, 0, 0, .2, 'happy', 'point_l'), dog=P(-1.6, -.4, 0, .5, 'happy'))
B('gran_yard', ('cu', 'dog'), ('K', 11), fx=M_, appu=P(-.7, 0, 0, -.6, 'happy'), dog=P(-1.6, -.4, 0, .3, 'sly'))
B('end_road', ('wide', 0, 6.5), ('N', 7), fx=N, appu=P(-2.2, 0, 0, 1.3, 'happy', 'down', to=(.2, 0, 0)), dog=P(-1.1, -.5, 0, 1.3, 'happy', to=(1.3, -.5, 0)), cat=P(1.9, 1.4, 1.38, -.3, 'sly'), sfx=[('steps', 0, .35), ('meow', 'at:.92', .6)])
B('end_road', ('cu', 'cat'), ('C', 0), fx=N + ['shake@.6'], cat=P(1.9, 1.4, 1.38, -.15, 'sly'), sfx=[('thunder2', 'at:.55', .3)], post=.8)
B('end_road', ('two', 'appu', 'dog'), None, 2.2, fx=N, appu=P(-.1, 0, 0, -.5, 'shock', 'shock'), dog=P(.9, -.4, 0, .5, 'surprised'), sfx=[('whoosh', 0, .5)])
B('end_road', ('wide', .4, 7.5), ('N', 8), fx=N + ['endcard'], appu=P(-.1, 0, 0, 0, 'surprised'), dog=P(.9, -.4, 0, 0, 'surprised'), cat=P(1.9, 1.4, 1.38, -.3, 'sly'), post=2.5)


def build():
    """Attach timing and clips to every beat; returns (beats, total seconds)."""
    t = 0.0
    for b in BEATS:
        b['crash'] = b['chars'].pop('crash', b.get('crash', False))
        if b['line']:
            blk, i = b['line']
            x, chars = clip(blk, i)
            b['audio'], b['chars_t'] = x, chars
            b['who'] = WHO[blk]
            b['adur'] = len(x) / SR
            b['dur'] = b['pre'] + b['adur'] + b['post']
            if b['cap'] is None:
                b['cap'] = T[blk][i]
        else:
            b['audio'], b['who'], b['adur'] = None, None, 0
        b['n'] = max(2, round(b['dur'] * FPS))
        b['dur'] = b['n'] / FPS
        b['t0'] = t
        t += b['dur']
    return BEATS, t


if __name__ == '__main__':
    beats, total = build()
    print(len(beats), 'beats', round(total, 1), 's', sum(b['n'] for b in beats), 'frames')
