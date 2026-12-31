"""Episode 1 of 2:17 as a list of beats. No Blender imports."""
import json, os, subprocess, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FPS, SR = 12, 48000
LINES = json.load(open(os.path.join(ROOT, os.environ.get('LINES') or 'lines.json')))
VOICE = os.environ.get('VOICE') or 'voice'
EPISODE = int(os.environ.get('EPISODE') or 1)
WHO = {'ആഖ്യാതാവ്': None, 'അപ്പു': 'appu', 'സുധ': 'amma', 'കുട്ടൻ': 'dog', 'അമ്മിണിയമ്മ': 'gran', 'നീതു': 'neethu', 'മണിയൻ': 'maniyan',
       'രാഘവൻ മാഷ്': 'mash', 'റാണി': 'cat', 'അജ്ഞാതൻ': 'suresh', 'ഫോണിലെ ശബ്ദം': None, 'നായ 1': 'dog2', 'നായ 2': 'dog', 'ചായക്കടക്കാരൻ': 'chaya'}
_cache = {}


def load(f):
    if f not in _cache:
        _cache[f] = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-']), np.float32).copy()
    return _cache[f]


TITLES = {1: ('എപ്പിസോഡ് 1: അവൻ തിരിച്ചുവന്നു', 'ആരാണ് തിരിച്ചുവന്നത്?\nനിങ്ങളുടെ ഊഹം കമന്റിൽ പറയൂ'),
          2: ('എപ്പിസോഡ് 2: നനഞ്ഞ കാൽപ്പാടുകൾ', 'സുധയെ വിളിക്കുന്നത് ആരാണ്?\nനിങ്ങളുടെ ഊഹം കമന്റിൽ പറയൂ')}
PREVIEW = bool(os.environ.get('PREVIEW'))


def clip(i):
    if PREVIEW and not os.path.exists(os.path.join(ROOT, VOICE, f'{i:03d}.wav')):
        return np.zeros(int((.8 + .075 * len(LINES[i][3])) * SR), np.float32), 0
    a = load(os.path.join(ROOT, VOICE, f'{i:03d}.wav'))
    w = SR // 100
    env = np.array([np.sqrt(np.mean(a[j:j + w] ** 2)) for j in range(0, len(a) - w, w)])
    on = np.where(env > .012)[0]
    s, e = (max(0, on[0] * w - SR // 20), min(len(a), (on[-1] + 1) * w + SR // 8)) if len(on) else (0, len(a))
    x = a[s:e].copy()
    n = min(len(x) // 4, int(.015 * SR))
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    loud = x[np.abs(x) > .01]
    rms = np.sqrt(np.mean(loud ** 2)) if len(loud) else .1
    x *= min(.1 / rms, 8)
    return x, s / SR


BEATS = []


def B(set_, cam, line=None, dur=None, pre=.3, post=.45, sfx=(), fx=(), props=(), card=None, cap=None, tags=(), **chars):
    BEATS.append(dict(set=set_, cam=cam, line=line, dur=dur, pre=pre, post=post, sfx=list(sfx), fx=list(fx), props=list(props), card=card, cap=cap, tags=list(tags), chars=chars))


def P(x=0, y=0, z=0, yaw=0, emo='neutral', arm='down', to=None, **kw):
    return dict(pos=(x, y, z), yaw=yaw, emo=emo, arm=arm, to=to, **kw)


def Q(name, pos=(0, 0, 0), **kw):
    return dict(name=name, pos=pos, **kw)


def F(p0, t0, lens, p1=None, t1=None, f=2.0):
    return ('free', p0, t0, lens, p1 or p0, t1 or t0, f)


def C(name, dur=None, line=None, **kw):
    B('none', None, line, dur, card=name, **kw)


exec(open(os.path.join(ROOT, os.environ.get('STORY') or 'ep1/story.py')).read())


def when(b, w):
    if not isinstance(w, str):
        return w * b['dur']
    text = ''.join(c for c, _ in b['chars_t'])
    key = w.replace(' ', '')
    if key in text:
        return b['pre'] + b['chars_t'][text.index(key)][1]
    print('word not found', b['line'], w, file=__import__('sys').stderr)
    return .5 * b['dur']


def build():
    al = {}
    if os.path.exists(os.path.join(ROOT, 'align1.json')):
        al = json.load(open(os.path.join(ROOT, f'align{EPISODE}.json'))) if os.path.exists(os.path.join(ROOT, f'align{EPISODE}.json')) else {}
    t = 0.0
    # until every take exists, stop at the first beat whose voice is missing
    for k, b in enumerate([] if PREVIEW else BEATS):
        if b['line'] is not None and b['line'] != 48 and not os.path.exists(os.path.join(ROOT, 'voice', f"{b['line']:03d}.wav")):
            del BEATS[k:]
            break
    for b in BEATS:
        i = b['line']
        if i is not None and not (EPISODE == 1 and i == 48):
            x, shift = clip(i)
            b['audio'], b['adur'] = x, len(x) / SR
            b['chars_t'] = [(c, ct - shift) for c, ct in al.get(str(i), [])]
            b['who'] = WHO[LINES[i][2]]
            b['speaker'] = LINES[i][2]
            b['dur'] = max(b['pre'] + b['adur'] + b['post'], b['dur'] or 0)
        else:
            b['audio'], b['who'], b['adur'], b['chars_t'], b['speaker'] = None, None, 0, [], None
        if i is not None and b['cap'] is None:
            b['cap'] = LINES[i][3]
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
    used = [b['line'] for b in beats if b['line'] is not None]
    print(len(beats), 'beats', round(total / 60, 2), 'min', sum(b['n'] for b in beats if not b['card']), '3d frames')
    print('missing lines', sorted(set(range(len(LINES))) - set(used)), 'out of order', [u for u, v in zip(used, used[1:]) if v != u + 1])
