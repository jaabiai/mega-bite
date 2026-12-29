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
d = P(.8, 0, 0, -.5, 'happy')
B('street_day', ('wide', 0, 6.2), None, 2.2, fx=['fadein', 'title'], appu=P(-.8, 0, 0, .5, 'neutral', 'down'), dog=d, sfx=[('bark', .3, .7)])
B('street_day', ('two', 'appu', 'dog'), ('N', 0), dog=d, sfx=[('bark', 1.2, .25), ('bark', 3.5, .25)],
  appu=P(-.8, 0, 0, .6, 'shock', 'shock', then=[('പേടി', dict(emo='scared', arm='cover')), ('അതോ', dict(emo='happy', arm='hips', hop=True))]))
# intro
B('room_day', ('wide', 0, 5.4), ('N', 1), appu=P(-.3, 0, 0, .15, 'neutral', 'phone', sit=True, then=[('ഊണി', dict(emo='happy'))]))
B('kitchen', ('med', 'amma'), ('M', 0), amma=P(0, 0, 0, -.5, 'angry', 'call', then=[('ചോറ്', dict(arm='point', hz=-.2))]))
B('room_day', ('med', 'appu'), ('A', 0), appu=P(-.3, 0, 0, .15, 'bored', 'phone', sit=True, then=[('അഞ്ച്', dict(arm='five'))]))
B('room_day', ('two', 'appu', 'amma'), ('M', 1), appu=P(-.8, 0, 0, .5, 'neutral', 'phone', sit=True, then=[(.55, dict(emo='surprised', hz=.35))]),
  amma=P(2.6, .2, 0, -.9, 'angry', 'hips', to=(.75, 0, 0), then=[(.5, dict(arm='point_l'))]))
B('street_day', ('wide', .3, 5.5), ('N', 2), dog=P(.4, .1, 0, 0, 'happy'), appu=P(-1.7, -.2, 0, .7, 'bored', 'hips', then=[('അപ്പുറ', dict(emo='angry'))]), sfx=[('bark', .2, .55), ('bark', 2.6, .5)])
B('room_day', ('two', 'appu', 'dog'), ('A', 1), appu=P(-.3, -.2, 0, .9, 'angry', 'cover', then=[('രാത്രി', dict(arm='point'))]),
  dog=P(1.45, .9, .55, -.6, 'happy'), sfx=[('bark', 0, .3), ('bark', 2.2, .25)], post=.6)

# --- 2. rain
W = ['rain', 'evening']
B('drain', ('wide', 0, 8), None, 2.6, fx=W, appu=P(-4.0, -.2, 0, 1.2, 'neutral', 'umbrella', to=(-2.6, -.2, 0)), sfx=[('thunder', .4, .6), ('steps', .2, .4)])
B('drain', ('med', 'appu'), ('N', 3), fx=W, appu=P(-2.6, -.2, 0, 1.2, 'neutral', 'umbrella', to=(-1.5, -.2, 0), then=[('അപ്പോഴാണ്', dict(emo='surprised', hz=.3))]),
  dog=P(.4, 0, -.42, -.4, 'sad', swim=True), sfx=[('whine', 3.6, .5), ('thunder2', 2.2, .45)])
B('drain', ('cu', 'dog'), None, 2.2, fx=W, dog=P(.4, 0, -.42, -.4, 'sad', swim=True), sfx=[('whine', .2, .6)])
B('drain', ('med', 'appu'), ('A', 2), fx=W, appu=P(-1.4, -.2, 0, .9, 'surprised', 'umbrella', then=[('എനിക്ക', dict(emo='bored', yaw=-.3)), ('ആരെങ്കി', dict(hz=-.3))]),
  dog=P(.4, 0, -.42, -.6, 'sad', swim=True))
B('drain', ('wide', -1, 6), None, 1.8, fx=W, appu=P(-1.5, -.2, 0, -1.4, 'bored', 'umbrella', to=(-2.6, -.2, 0)), dog=P(.4, 0, -.42, -.8, 'sad', swim=True), sfx=[('whine', .3, .5), ('steps', 0, .35)])
B('drain', ('cu', 'dog'), None, 2.0, fx=W, dog=P(.4, 0, -.42, -.7, 'plead', swim=True), sfx=[('whine', .1, .55)])
B('drain', ('med', 'appu'), ('A', 3), fx=W, appu=P(-2.3, -.2, 0, -.9, 'bored', 'umbrella', hz=.9, then=[('ശ്ശോ', dict(emo='sad', hz=0, yaw=.9)), ('വരുന്നു', dict(emo='determined', to=(-1.7, -.2, 0)))]),
  dog=P(.4, 0, -.42, -.9, 'plead', swim=True))
B('drain', ('two', 'appu', 'dog'), ('A', 4), fx=W + ['dropped'], appu=P(-1.0, -.15, 0, 1.25, 'effort', 'reach', crouch=True, to=(-.4, -.1, 0), then=[('പേടിക്കണ്ട', dict(emo='happy'))]),
  dog=P(.4, 0, -.42, -1.1, 'plead', to=(.25, -.1, -.22), swim=True), sfx=[('whine', 1.2, .35)])
B('drain', ('med', 'appu'), None, 1.6, fx=W + ['dropped'], appu=P(-.5, -.1, 0, .2, 'happy', 'hold'), dog=P(-.22, -.62, -.06, .7, 'happy', held=True))
B('drain', ('wide', -.4, 5), ('N', 4), fx=W + ['dropped', 'flash@.75', 'shake@.75'], appu=P(-.5, -.1, 0, 0, 'happy', 'hold', then=[(.68, dict(emo='shock', hop=False))]),
  dog=P(-.22, -.62, -.06, .7, 'happy', held=True, then=[(.72, dict(emo='surprised'))]), sfx=[('thunder', 'at:.7', 1.0)], post=.9)
B('black', ('wide', 0, 5), None, 2.0, fx=['white_fade'])

# --- 3. waking up
LIE = P(-.4, 0, 0, 0, 'sleep', 'down', lie=True)
B('room_morning', ('wide', 0, 5.6), None, 2.4, fx=['fadein'], appu=LIE)
B('room_morning', ('two', 'appu', 'dog'), ('K', 0), appu=P(-.4, 0, 0, 0, 'sleep', 'down', lie=True, then=[('ചത്തോ', dict(emo='sleepy'))]),
  dog=P(1.45, .9, .55, -.7, 'happy'), sfx=[('bark', 0, .3)])
B('room_morning', ('med', 'appu'), ('A', 5), appu=P(-.4, -.1, 0, 0, 'surprised', 'down', sit=True, hz=-.55, look=(-1, 0), then=[('ആരാസം', dict(hz=.3, look=(1, 0), arm='shrug'))]),
  dog=P(1.45, .9, .55, -.6, 'happy'))
B('room_morning', ('cu', 'dogwin'), ('K', 1), appu=P(-.4, -.1, 0, .2, 'surprised', 'down', sit=True), dog=P(1.45, .9, .55, -.45, 'happy'))
B('room_morning', ('two', 'appu', 'dog'), None, 1.6, appu=P(-.4, -.1, 0, 1.1, 'surprised', 'down', sit=True, then=[(.45, dict(emo='shock', arm='shock'))]),
  dog=P(1.45, .9, .55, -.8, 'happy'), sfx=[('whoosh', .9, .5)])
B('room_morning', ('wide', -.2, 5.6), ('A', 6), appu=P(.2, -.7, 0, -.3, 'shock', 'raise', hop=True, then=[('നായ', dict(arm='point', yaw=.9, hz=-.7, hop=False))]),
  dog=P(1.45, .9, .55, -.45, 'bored'), fx=['shake@0'])
B('room_morning', ('two', 'appu', 'amma'), ('M', 2), appu=P(-.7, -.4, 0, .9, 'scared', 'point'),
  amma=P(2.4, -.1, 0, -1.1, 'bored', 'hips', to=(.8, -.2, 0), then=[('മിണ്ടാതെ', dict(arm='point_l', emo='angry'))]), sfx=[('steps', 0, .35)])

# --- 4. test
B('street_day', ('two', 'appu', 'dog'), None, 1.8, appu=P(-2.0, 0, 0, 1.0, 'suspicious', 'down', to=(-.9, 0, 0)), dog=P(.8, 0, 0, -.7, 'happy'), sfx=[('steps', 0, .35)])
B('street_day', ('med', 'appu'), ('A', 7), appu=P(-.9, 0, 0, .7, 'suspicious', 'point', then=[('മൂന്ന്', dict(arm='three', yaw=.35))]), dog=P(.8, 0, 0, -.7, 'bored'))
B('street_day', ('two', 'appu', 'dog'), ('K', 2), sfx=[('whoosh', 'at:.66', .4), ('whoosh', 'at:.76', .4), ('whoosh', 'at:.86', .4)], post=1.0,
  appu=P(-.9, 0, 0, .7, 'suspicious', 'hips', then=[('ഒന്ന്', dict(arm='one', emo='surprised')), ('രണ്ട്', dict(arm='two', emo='shock')), ('മൂന്ന്', dict(arm='three'))]),
  dog=P(.8, 0, 0, -.5, 'bored', spins=['ഒന്ന്', 'രണ്ട്', 'മൂന്ന്'], then=[('മതിയോ', dict(emo='sly'))]))
B('street_day', ('cu', 'appu'), ('A', 8), appu=P(-.8, 0, 0, .4, 'shock', 'shock', hop=True, then=[('സത്യ', dict(emo='happy', arm='raise'))]), dog=P(.8, 0, 0, -.6, 'happy'), fx=['shake@0'])

# --- 5. friends
B('kitchen', ('two', 'appu', 'dog'), ('K', 3), appu=P(-.8, -.3, 0, 1.0, 'surprised', 'down', crouch=True, hz=-.2),
  dog=P(.3, -.5, 0, -1.2, 'sly', to=(.05, -.5, 0)))
B('kitchen', ('cu', 'ricebin'), None, 2.2, sfx=[('whoosh', .1, .4)], fx=['sparkle'])
B('kitchen', ('med', 'appu'), ('B', 0), appu=P(-.7, -.3, 0, .5, 'happy', 'eat', then=[('എടാ', dict(arm='point', emo='happy'))]), dog=P(.45, -.5, 0, -.8, 'happy'))
B('kitchen', ('two', 'appu', 'dog'), ('K', 4), appu=P(-.7, -.3, 0, .8, 'surprised', 'eat', then=[('ഇല്ലെങ്കിൽ', dict(emo='scared', arm='shush'))]),
  dog=P(.45, -.5, 0, -.8, 'sly', then=[('ഉറക്കെ', dict(emo='alert'))]), sfx=[('bark', 'at:.9', .35)])
B('kitchen', ('wide', 0, 5.6), ('M', 3), appu=P(-.7, -.3, 0, .9, 'shock', 'behind'), dog=P(.45, -.6, 0, .6, 'surprised', food=True),
  amma=P(3.0, .2, 0, -1.1, 'angry', 'hips', to=(1.6, .1, 0)), sfx=[('steps', 0, .35)])
B('kitchen', ('two', 'appu', 'amma'), ('B', 1), appu=P(-.7, -.3, 0, .5, 'innocent', 'behind', then=[('കുട്ടനോട്', dict(arm='point'))]),
  amma=P(1.3, .1, 0, -.6, 'angry', 'hips', then=[('കുട്ടനോട്', dict(emo='suspicious', hz=-.2))]), dog=P(.15, -.7, 0, 0, 'surprised', food=True))
B('kitchen', ('cu', 'dog'), None, 1.6, dog=P(.15, -.7, 0, 0, 'surprised', food=True), sfx=[('whine', .2, .3)])

# --- 6. night
N = ['night']
B('wall_night', ('wide', 0, 6.4), ('N', 5), fx=N, dog=P(.2, 0, 0, .3, 'alert', then=[(.5, dict(yaw=2.3)), ('പക്ഷേ', dict(yaw=.2))]),
  sfx=[('bark', 0, .5), ('bark', 2.4, .28), ('bark', 5.0, .22)])
B('wall_night', ('wide', 1.0, 6.4), None, 3.4, fx=N, dog=P(-1.6, -.3, 0, 1.9, 'alert'),
  thief=P(1.4, 3.2, -.9, 0, 'sly', 'sneak', path=[(0, (1.4, 3.2, -.9)), (.35, (1.4, 3.1, .75)), (.6, (1.35, 2.6, 1.38)), (.82, (1.3, 2.0, .7)), (1, (1.25, 1.6, 0))]), sfx=[('bark', .6, .55), ('bark', 2.8, .4)])
B('room_night', ('two', 'appu', 'dog'), ('K', 5), fx=N, appu=P(-.4, 0, 0, 0, 'sleep', 'down', lie=True, then=[('എണീക്ക്', dict(emo='sleepy'))]),
  dog=P(1.45, .9, .55, -.7, 'alert'), sfx=[('bark', 0, .3)])
B('room_night', ('cu', 'appu'), ('B', 2), fx=N, appu=P(-.4, -.1, 0, .5, 'scared', 'shock', sit=True, then=[('അവര്', dict(arm='plead'))]), dog=P(1.45, .9, .55, -.6, 'alert'))
B('amma_room', ('wide', -.2, 5.2), ('B', 3), fx=N, appu=P(-.55, .85, 0, -.1, 'scared', 'reach', lean=True, shaking=True, then=[('കുട്ടൻ', dict(arm='point_l', shaking=False, hz=.2))]),
  amma=P(-.4, 0, 0, 0, 'sleep', 'down', lie=True))
B('amma_room', ('two', 'appu', 'amma'), ('M', 4), fx=N, appu=P(.95, -.35, 0, -.9, 'sad', 'explain'),
  amma=P(-.55, -.2, .05, .5, 'sleepy', 'down', sit=True, then=[('പോയി', dict(arm='point_l', emo='angry')), (.88, dict(arm='down', emo='sleep', lie=True, sit=False, yaw=0, pos=(-.4, 0, 0)))]))
B('room_night', ('two', 'appu', 'dog'), ('B', 4), fx=N, appu=P(-.1, -.5, 0, .2, 'determined', 'torch', then=[('കുട്ടാ', dict(yaw=1.0, arm='torch', hz=.2))]),
  dog=P(1.45, .9, .55, -.7, 'happy'), sfx=[('whoosh', 0, .3)], post=.7)

# --- 7. follow
B('lane', ('wide', 0, 7), None, 3.0, fx=N, appu=P(-3.6, 0, 0, 1.2, 'determined', 'torch', crouch=True, to=(-1.6, 0, 0)), dog=P(-2.5, -.5, 0, 1.2, 'alert', to=(-.5, -.5, 0)), thief=P(1.2, .5, 0, 1.4, 'sly', 'sneak', to=(3.2, .5, 0)), sfx=[('steps', 0, .5)])
B('lane', ('two', 'appu', 'dog'), ('K', 6), fx=N, appu=P(-1.5, 0, 0, .9, 'scared', 'torch', crouch=True, to=(-1.0, 0, 0)), dog=P(0, -.4, 0, -1.0, 'alert', hz=-.2, to=(.4, -.4, 0)))
B('peek', ('wide', 0, 5.4), None, 2.6, fx=N, thief=P(2.6, .3, 0, -1.4, 'sly', 'sneak', to=(1.05, .45, 0), then=[(.72, dict(yaw=2.5, arm='hips'))]),
  gran=P(-.3, 1.95, .12, 0, 'sleep', 'down', lie=True), sfx=[('steps', 0, .35)])
B('peek', ('wide', .25, 4.7), ('T', 0), fx=N, thief=P(1.05, .45, 0, 2.5, 'sly', 'hips', then=[('ഇന്ന്', dict(yaw=.15, arm='rub', emo='happy'))]),
  gran=P(-.3, 1.95, .12, 0, 'sleep', 'down', lie=True))
B('peek', ('wide', -.4, 5.8), ('B', 5), fx=N, thief=P(1.05, .45, 0, 2.5, 'suspicious', 'sneak', turn_to=-1.3), gran=P(-.3, 1.95, .12, 0, 'sleep', 'down', lie=True),
  appu=P(-2.0, -.1, 0, .9, 'shock', 'shock', crouch=True, then=[(.45, dict(emo='scared', arm='shush'))]), dog=P(-1.25, -.75, 0, .9, 'surprised'), sfx=[('whoosh', 0, .35)])
B('peek', ('cu', 'thief'), ('T', 1), fx=N, thief=P(1.05, .45, 0, -.9, 'angry', 'hips', hz=-.2))
B('peek', ('two', 'appu', 'dog'), ('K', 7), fx=N, appu=P(-2.0, -.1, 0, .9, 'scared', 'shush', crouch=True), dog=P(-1.0, -.75, 0, .2, 'sly'))
B('peek', ('med', 'thief'), ('T', 2), fx=N, thief=P(1.05, .45, 0, -.3, 'happy', 'down', then=[('പൂച്ച', dict(yaw=2.5, arm='rub'))]), gran=P(-.3, 1.95, .12, 0, 'sleep', 'down', lie=True))
B('peek', ('two', 'appu', 'dog'), ('B', 6), fx=N, appu=P(-2.0, -.1, 0, 1.0, 'surprised', 'shrug', crouch=True), dog=P(-1.0, -.75, 0, -.8, 'happy'))
B('peek', ('two', 'appu', 'dog'), ('K', 8), fx=N, appu=P(-2.0, -.1, 0, 1.0, 'surprised', 'down', crouch=True), dog=P(-1.0, -.75, 0, -.6, 'sly'))

# --- 8. catch
B('gran_yard', ('wide', .3, 7), None, 2.4, fx=N, thief=P(-.2, .6, 0, 1.4, 'sly', 'sneak', to=(1.3, .7, 0)), appu=P(-3.2, -.2, 0, 1.2, 'scared', 'torch', crouch=True, to=(-2.0, -.2, 0)), dog=P(-2.4, -.6, 0, 1.2, 'alert', to=(-1.2, -.6, 0)), sfx=[('steps', 0, .45)])
B('gran_yard', ('med', 'appu'), ('B', 7), fx=N, appu=P(-1.9, -.2, 0, .9, 'scared', 'plead', crouch=True, then=[('വലിയ', dict(arm='raise'))]), dog=P(-1.0, -.6, 0, -.9, 'alert'))
B('gran_yard', ('two', 'dog', 'pots'), ('K', 9), fx=N, appu=P(-1.9, -.2, 0, 1.6, 'determined', 'down', crouch=True),
  dog=P(-1.0, -.6, 0, -.2, 'alert', then=[('പാത്രങ്ങൾ', dict(yaw=2.3)), ('തട്ടി', dict(yaw=.6, emo='determined'))]))
B('gran_yard', ('wide', -.4, 5.6), None, 2.0, fx=N, appu=P(-1.7, -.2, 0, 2.0, 'effort', 'reach', to=(-.55, .8, 0)), thief=P(1.3, .7, 0, 1.6, 'sly', 'rub'), dog=P(-1.0, -.6, 0, 2.2, 'alert'), sfx=[('steps', 0, .3)])
B('gran_yard', ('wide', 0, 6.4), ('N', 6), fx=N + ['shake@0', 'boom'], pre=.5, appu=P(-.55, .8, 0, 2.0, 'effort', 'reach', then=[(.35, dict(emo='shock', arm='cover', yaw=.5))]),
  thief=P(1.3, .7, 0, -.6, 'shock', 'raise', hop=True), dog=P(-1.0, -.6, 0, .5, 'happy'), sfx=[('crash', 0, .9), ('crash', .7, .55), ('bark', 1.0, .4)], crash=True)
B('gran_yard', ('med', 'gran'), ('G', 0), fx=N + ['lights'], gran=P(3.2, 2.0, 0, -.3, 'shock', 'raise', to=(2.4, .9, 0), then=[('ഓടി', dict(arm='call'))]),
  thief=P(1.1, .5, 0, -.4, 'shock', 'raise'), dog=P(-1.0, -.4, 0, 1.3, 'angry', to=(-.1, .2, 0)), sfx=[('bark', 1.6, .35), ('steps', 0, .3)])
B('gran_yard', ('wide', .4, 4.6), ('T', 3), fx=N + ['lights', 'bite', 'shake@.2'], thief=P(1.2, .4, 0, .25, 'scared', 'clutch', jitter=True, then=[('എന്റെ', dict(emo='shock'))]),
  dog=P(-.15, .05, 0, 1.25, 'angry', bite=True), sfx=[('whoosh', .2, .4)])
B('gran_yard', ('two', 'dog', 'thief'), ('K', 10), fx=N + ['lights', 'bite'], thief=P(1.2, .4, 0, .25, 'scared', 'clutch', jitter=True),
  dog=P(-.15, .05, 0, 1.25, 'angry', bite=True, to=(-.55, -.05, 0)))
B('gran_yard', ('wide', .4, 7), None, 2.8, fx=N + ['lights'], thief=P(.9, .5, 0, 0, 'sad', 'behind', sit=True), dog=P(0, -.2, 0, .9, 'happy'), appu=P(-1.3, 0, 0, .5, 'happy', 'hips'), gran=P(2.4, .7, 0, -.6, 'happy'), amma=P(-4.2, .2, 0, 1.2, 'scared', 'shock', to=(-2.4, .2, 0)), sfx=[('steps', 0, .4)])

# --- 9. ending
M_ = ['lights']
B('gran_yard', ('two', 'gran', 'appu'), ('G', 1), fx=M_, gran=P(-.05, 0, 0, -.6, 'happy', 'bless'), appu=P(-.78, -.05, 0, .8, 'happy', 'down', crouch=True), dog=P(-1.7, -.4, 0, .7, 'happy'))
B('gran_yard', ('two', 'amma', 'appu'), ('M', 5), fx=M_, amma=P(.5, 0, 0, -1.1, 'emotional', 'shock', to=(-.05, -.05, 0), then=[(.35, dict(arm='hug'))]),
  appu=P(-.7, 0, 0, .9, 'happy', 'down'), dog=P(-1.7, -.4, 0, .7, 'happy'))
B('gran_yard', ('med', 'appu'), ('B', 8), fx=M_, amma=P(.6, .1, 0, -.6, 'emotional'), appu=P(-.7, 0, 0, .2, 'happy', 'shrug', then=[('കുട്ടനാണ്', dict(arm='point_l', hz=-.3))]), dog=P(-1.6, -.4, 0, .5, 'happy', hop=True))
B('gran_yard', ('two', 'dog', 'appu'), ('K', 11), fx=M_, appu=P(-.7, 0, 0, -1.0, 'happy', 'down', then=[('ഉണ്ണിയപ്പം', dict(arm='eat'))]),
  dog=P(-1.6, -.4, 0, .8, 'sly', then=[('ഉണ്ണിയപ്പം', dict(emo='happy'))]))
B('end_road', ('wide', 0, 6.5), ('N', 7), fx=N, appu=P(-2.2, 0, 0, 1.3, 'happy', 'down', to=(.2, 0, 0)), dog=P(-1.1, -.5, 0, 1.3, 'happy', to=(1.3, -.5, 0), food=True), cat=P(1.9, 1.4, 1.38, -.3, 'sly'), sfx=[('steps', 0, .35), ('meow', 'at:.92', .6)])
B('end_road', ('cu', 'cat'), ('C', 0), fx=N + ['shake@.6'], cat=P(1.9, 1.4, 1.38, -.15, 'sly'), sfx=[('thunder2', 'at:.55', .3)], post=.8)
B('end_road', ('two', 'appu', 'dog'), None, 2.2, fx=N, appu=P(-.1, 0, 0, 1.2, 'surprised', 'down', hz=.5, then=[(.35, dict(emo='shock', arm='shock', yaw=-.9, hz=-.3))]),
  dog=P(.9, -.4, 0, 1.4, 'surprised', then=[(.45, dict(yaw=-.8))]), sfx=[('whoosh', 0, .5)])
B('end_road', ('wide', 0, 7.5), ('N', 8), fx=N + ['endcard', 'eyes2'], appu=P(-.1, 0, 0, 0, 'surprised'), dog=P(.9, -.4, 0, 0, 'surprised'), cat=P(1.9, 1.4, 1.38, -.3, 'sly'), post=2.5)


def when(b, w):
    """Seconds into the beat: a fraction of it, or the moment a word of the line is spoken."""
    if not isinstance(w, str):
        return w * b['dur']
    text = ''.join(c for c, _ in b['chars_t'])
    return b['pre'] + b['chars_t'][text.index(w)][1]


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
        for p in b['chars'].values():
            if p.get('then'):
                p['then'] = [(when(b, w), c) for w, c in p['then']]
            if p.get('spins'):
                p['spins'] = [when(b, w) for w in p['spins']]
        b['t0'] = t
        t += b['dur']
    return BEATS, t


if __name__ == '__main__':
    beats, total = build()
    print(len(beats), 'beats', round(total, 1), 's', sum(b['n'] for b in beats), 'frames')
