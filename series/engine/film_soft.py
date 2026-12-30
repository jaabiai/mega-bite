"""3D toon renderer. Usage: film.py <start> <end> [step]  |  film.py stills f1 f2 ..."""
import bpy, math, sys, os, random
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ep1 as TL

FPS = TL.FPS
# ---------- primitives (from the approved sample) ----------
exec(open(os.path.join(HERE, 'scene.py')).read().split('# ---------- Appu')[0].replace('FPS = 12\nSHOT = 48  # frames per shot (4 s)', ''))


exec(open(os.path.join(HERE, 'softstyle.py')).read())


def joint(loc, parent):
    return empty(loc, parent)


def seg(parent, length, r, color):
    """A limb segment hanging along -Z from its joint."""
    limb((0, 0, 0), (0, 0, -length), r, color, parent)
    ball((0, 0, 0), (r, r, r), color, parent, line=.018)


DOWN = Vector((0, 0, -1))


# ---------- humans ----------
class Human:
    def __init__(self, kind):
        self.kind = kind
        c = {'appu': dict(skin='c98a5e', top='f2b01e', leg='2f5d8a', hair='241a2e', h=1.0),
             'amma': dict(skin='c48459', top='1f8a80', leg='1f8a80', hair='1d1426', h=1.1),
             'gran': dict(skin='b97c56', top='f4efe2', leg='f4efe2', hair='d9d6de', h=.98),
             'thief': dict(skin='a96f4c', top='35304f', leg='3b6ea5', hair='14101f', h=1.12),
             'neethu': dict(skin='cd9066', top='e8578a', leg='5b4a9c', hair='1d1426', h=.95),
             'mash': dict(skin='b37b52', top='eef2ff', leg='e9dfc4', hair='c9c6d4', h=1.1),
             'suresh': dict(skin='b97f55', top='5d86b0', leg='44485a', hair='1d1426', h=1.15),
             'maniyan': dict(skin='a96f4c', top='6b8f4e', leg='8a4a6a', hair='14101f', h=1.08),
             'chaya': dict(skin='a5714c', top='d8d2c0', leg='7a5a3a', hair='55505c', h=1.05)}[kind]
        self.c = c
        self.root = empty()
        self.body = joint((0, 0, 0), self.root)
        skin = c['skin']
        skirt = kind in ('amma', 'gran', 'thief', 'neethu', 'mash', 'maniyan', 'chaya')
        self.hips = []
        for s in (-1, 1):
            h = joint((s * .15, 0, .52), self.body)
            seg(h, .46, .1, skin if kind in ('thief', 'maniyan', 'chaya', 'neethu') else c['leg'])
            self.__dict__.setdefault('shoes', []).append(ball((0, -.07, -.47), (.11, .17, .07), '3a2430', h, line=.018))
            self.__dict__.setdefault('bare', []).append(ball((0, -.06, -.47), (.085, .14, .05), skin, h, line=.015))
            self.hips.append(h)
        self.torso = joint((0, 0, .5), self.body)
        T = self.torso
        ball((0, 0, .29), (.33, .25, .42), c['top'], T)
        if kind == 'appu':
            box((0, -.255, .3), (.04, .02, .42), 'fff3c4', T, line=0, bevel=0)
        if kind in ('amma', 'gran'):
            self._cone((0, 0, -.19), .44, .27, .66, c['leg'], T)
            border = 'e8b53a' if kind == 'gran' else 'f06a4d'
            self._cone((0, 0, -.49), .465, .455, .07, border, T)
            stroke([(.27, -.2, .55), (.05, -.29, .3), (-.22, -.25, .08), (-.3, -.1, -.05)], .045, border, T)
        if kind == 'neethu':
            self._cone((0, 0, -.08), .42, .28, .4, c['leg'], T)
        if kind in ('mash', 'chaya'):
            self._cone((0, 0, -.16), .37, .29, .58, c['leg'], T)
            self._cone((0, 0, -.44), .375, .372, .05, 'c9a23a', T)
        if kind == 'mash':
            box((0, -.262, .3), (.025, .02, .5), 'b8c0d8', T, line=0, bevel=0)
            box((.14, -.27, .4), (.1, .02, .11), 'd8def0', T, line=.008)
        if kind == 'maniyan':
            self._cone((0, 0, -.16), .37, .29, .56, c['leg'], T)
            for z in (-.3, -.1):
                self._cone((0, 0, z), .36 - (z + .3) * .14, .357 - (z + .3) * .14, .03, 'f2c14e', T)
        if kind == 'thief':
            self._cone((0, 0, -.14), .36, .29, .52, c['leg'], T)
            for z in (-.3, -.14, .02):
                self._cone((0, 0, z), .355 - (z + .3) * .14, .352 - (z + .3) * .14, .025, 'e9e4f5', T)
        self.arms = []
        self.hands = []
        for s in (-1, 1):
            sh = joint((s * .31, 0, .5), T)
            seg(sh, .36, .085, c['top'])
            el = joint((0, 0, -.36), sh)
            seg(el, .32, .065, skin)
            hand = joint((0, 0, -.34), el)
            hand.scale = (1.3, 1.3, 1.3)
            ball((0, 0, -.028), (.068, .044, .066), skin, hand, line=.012)
            fingers = []
            for n in range(4):  # index first, on the body side
                fj = joint((s * (n - 1.5) * .036, 0, -.072), hand)
                ln = (.085, .095, .09, .07)[n]
                limb((0, 0, 0), (0, 0, -ln), .0175, skin, fj, line=.008)
                fingers.append(fj)
            th = joint((-s * .058, -.012, -.02), hand)
            limb((0, 0, 0), (0, 0, -.066), .021, skin, th, line=.008)
            self.arms.append((sh, el, hand, s))
            self.hands.append((s, fingers, th))
        self.head = joint((0, 0, 1.5), self.body)
        self._face(self.head, skin)
        getattr(self, '_hair_' + kind)(self.head, c['hair'])
        if kind == 'appu':
            self.phone = empty((0, -.52, .5), T)
            box((0, 0, 0), (.26, .04, .42), '14101f', self.phone)
            box((0, -.025, 0), (.21, .01, .35), '7fd8ff', self.phone, line=0, flat=True, bevel=0)
            self.torch = empty((0, 0, 0), self.arms[1][2])
            limb((0, 0, .02), (0, -.3, .02), .055, '444a66', self.torch)
            ball((0, -.32, .02), (.075, .04, .075), 'fff6b0', self.torch, flat=True)
            self.snack = empty((0, -.05, .08), self.arms[1][2])
            ball((0, 0, 0), (.09, .09, .08), '8a4a1f', self.snack)
            self.umbrella = empty((0, 0, 0), self.body)
            limb((.4, -.36, 1.1), (.12, -.08, 2.5), .02, '444a66', self.umbrella, line=.008)
            self._cone((.12, -.08, 2.45), 1.0, .05, .34, 'd8404f', self.umbrella)
            ball((.12, -.08, 2.66), (.05, .05, .08), '444a66', self.umbrella)
        self.cur = None

    def _cone(self, loc, r1, r2, depth, color, parent):
        bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r1, radius2=r2, depth=depth, location=loc)
        return finish(bpy.context.object, 'c', color, parent, .022, False, smooth=False)

    def _face(self, head, skin):
        ball((0, 0, 0), (.46, .42, .44), skin, head)
        for s in (-1, 1):
            ball((s * .46, .02, -.03), (.08, .06, .11), skin, head)
        ball((0, -.43, -.09), (.045, .045, .04), 'b5734c', head, line=0)
        self.eyes = []
        for s in (-1, 1):
            ex = s * .165
            white = ball((ex, -.395, .02), (.095, .042, .105), 'ffffff', head, line=.012)
            pup = empty((ex, -.44, .015), head)
            ball((0, 0, 0), (.05, .02, .06), '1b1233', pup, line=0, flat=True)
            ball((-.016, -.022, .026), (.015, .008, .015), 'ffffff', pup, line=0, flat=True)
            lid = ball((ex, -.415, .1), (.108, .068, .11), skin, head, line=0)
            lash = stroke([(-.1, 0, 0), (-.05, -.012, -.008), (0, -.016, -.01), (.05, -.012, -.008), (.1, 0, 0)], .011, parent=head)
            lash.location = (ex, -.49, 0)
            brow = empty((ex, -.43, .19), head)
            stroke([(-.095, .01, -.008), (0, -.02, .012), (.095, .01, -.008)], .022, parent=brow)
            self.eyes.append((s, ex, white, pup, lid, lash, brow))
        self.mouth = ball((0, -.405, -.23), (1, 1, 1), '45102c', head, line=0)
        self.teeth = box((0, -.44, -.2), (.1, .02, .028), 'ffffff', head, line=0, bevel=.008, flat=True)
        self.smile = stroke([(-.12, -.405, -.2), (-.06, -.428, -.235), (0, -.435, -.245), (.06, -.428, -.235), (.12, -.405, -.2)], .016, parent=head)
        self.frown = stroke([(-.11, -.41, -.255), (-.055, -.432, -.23), (0, -.437, -.222), (.055, -.432, -.23), (.11, -.41, -.255)], .016, parent=head)

    def _hair_appu(self, head, hair):
        random.seed(3)
        ball((0, .08, .17), (.48, .41, .36), hair, head)
        for _ in range(34):
            a = random.uniform(-math.pi, math.pi)
            r = random.uniform(0, .42)
            x, y = r * math.cos(a), r * math.sin(a) * .8
            z = .45 - r * r * .9
            if y < -.2:
                z = max(z, .36)
            ball((x, y, z), (.12, .12, .11), hair, head, line=.018)

    def _hair_amma(self, head, hair):
        ball((0, .09, .12), (.49, .42, .42), hair, head)
        ball((0, .42, -.12), (.23, .2, .21), hair, head)
        for s in (-1, 1):
            ball((s * .2, -.2, .32), (.25, .2, .13), hair, head, line=.015, rot=(0, s * .42, 0))
            ball((s * .47, -.03, -.17), (.045, .045, .06), 'f5c542', head, line=.012)
        ball((0, -.425, .2), (.028, .012, .028), 'd92b3a', head, line=0, flat=True)
        for i in range(7):
            ball((-.2 + i * .067, .5, .03 - .02 * (i % 2)), (.05, .05, .05), 'ffffff', head, line=.01)

    def _hair_gran(self, head, hair):
        ball((0, .09, .12), (.48, .42, .4), hair, head)
        ball((0, .42, .1), (.2, .18, .19), hair, head)
        for s in (-1, 1):
            pts = [(s * .165 + .12 * math.cos(a), -.5, .02 + .11 * math.sin(a)) for a in [i * math.tau / 16 for i in range(17)]]
            stroke(pts, .011, '6a5a3a', head)
        stroke([(-.05, -.5, .04), (0, -.52, .06), (.05, -.5, .04)], .01, '6a5a3a', head)

    def _hair_thief(self, head, hair):
        ball((0, .1, .12), (.5, .43, .43), '2b2346', head)
        ball((0, -.34, .03), (.37, .09, .13), hair, head, line=0)
        for s in (-1, 1):
            pts = [(s * .165 + .12 * math.cos(a), -.455, .02 + .125 * math.sin(a)) for a in [i * math.tau / 20 for i in range(21)]]
            stroke(pts, .045, hair, head)
        for i in range(30):
            random.seed(100 + i)
            ball((random.uniform(-.2, .2), -.41 + random.uniform(0, .02), random.uniform(-.34, -.29)), (.012, .008, .012), '3a2a30', head, line=0, flat=True)

    def _hair_neethu(self, head, hair):
        ball((0, .08, .16), (.49, .42, .37), hair, head)
        for x in (-.24, -.08, .08, .24):
            ball((x, -.3, .33), (.12, .13, .09), hair, head, line=.012)
        ball((0, .46, .22), (.15, .15, .15), hair, head)
        ball((0, .58, -.05), (.12, .11, .28), hair, head)
        ball((0, .45, .3), (.17, .05, .06), 'ffd23f', head)
        for s in (-1, 1):
            ball((s * .47, -.03, -.16), (.035, .035, .05), 'ff5a7a', head, line=.01)

    def _specs(self, head, col):
        for s in (-1, 1):
            pts = [(s * .165 + .125 * math.cos(a), -.5, .02 + .115 * math.sin(a)) for a in [i * math.tau / 16 for i in range(17)]]
            stroke(pts, .012, col, head)
        stroke([(-.04, -.5, .05), (0, -.515, .065), (.04, -.5, .05)], .01, col, head)

    def _hair_mash(self, head, hair):
        for s in (-1, 1):
            ball((s * .37, .08, .08), (.16, .3, .24), hair, head)
        ball((0, .25, .08), (.45, .24, .3), hair, head)
        for x in (-.12, 0, .12):
            stroke([(x, -.22, .4), (x * 1.3, 0, .455), (x * 1.5, .2, .42)], .012, hair, head)
        self._specs(head, '3a2a20')
        ball((0, -.43, -.17), (.14, .03, .032), hair, head, line=.008)

    def _hair_suresh(self, head, hair):
        ball((0, .08, .17), (.485, .42, .37), hair, head)
        ball((0, -.43, -.165), (.13, .03, .034), hair, head, line=.008)

    def _hair_maniyan(self, head, hair):
        ball((0, .08, .16), (.49, .42, .36), hair, head)
        for s in (-1, 1):
            stroke([(0, -.445, -.15), (s * .1, -.45, -.17), (s * .2, -.43, -.14), (s * .24, -.4, -.09)], .026, hair, head)
        stroke([(-.45, -.1, .24), (-.25, -.36, .28), (0, -.43, .29), (.25, -.36, .28), (.45, -.1, .24)], .045, 'd8404f', head)

    def _hair_chaya(self, head, hair):
        for s in (-1, 1):
            ball((s * .37, .08, .1), (.16, .3, .24), hair, head)
        ball((0, .22, .1), (.45, .26, .3), hair, head)
        ball((0, -.43, -.17), (.15, .03, .036), hair, head, line=.008)

    def reach(self, arm, target):
        """Two-bone IK; target is in torso space."""
        sh, el, hand, s = arm
        L1, L2 = .36, .34
        v = Vector(target) - sh.location
        d = max(.08, min(v.length, L1 + L2 - .005))
        u = v.normalized()
        ca = max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)))
        pole = Vector((s * .8, .45, -.3))
        n = (pole - u * pole.dot(u)).normalized()
        e = u * (L1 * ca) + n * (L1 * math.sqrt(1 - ca * ca))
        q1 = DOWN.rotation_difference(e.normalized())
        q2 = DOWN.rotation_difference((u * d - e).normalized())
        sh.rotation_mode = el.rotation_mode = 'QUATERNION'
        sh.rotation_quaternion = q1
        el.rotation_quaternion = q1.inverted() @ q2


ARMS = {  # hand targets (torso space): left, right
    'down': ((-.47, -.06, -.1), (.47, -.06, -.1)),
    'phone': ((-.13, -.52, .42), (.13, -.52, .42)),
    'shock': ((-.55, -.3, .78), (.55, -.3, .78)),
    'raise': ((-.66, -.15, 1.12), (.66, -.15, 1.12)),
    'hips': ((-.36, -.02, .14), (.36, -.02, .14)),
    'point': ((-.47, -.06, -.1), (.62, -.6, .52)),
    'point_l': ((-.62, -.6, .42), (.47, -.06, -.1)),
    'reach': ((-.2, -.66, .12), (.2, -.66, .12)),
    'hold': ((-.3, -.52, .08), (.3, -.52, .08)),
    'cover': ((-.5, -.12, 1.02), (.5, -.12, 1.02)),
    'plead': ((-.07, -.5, .52), (.07, -.5, .52)),
    'explain': ((-.5, -.4, .38), (.5, -.4, .48)),
    'torch': ((-.45, -.08, -.02), (.42, -.55, .36)),
    'eat': ((-.45, -.1, -.05), (.1, -.52, .72)),
    'behind': ((-.2, .38, .02), (.2, .38, .02)),
    'stir': ((-.4, -.3, .2), (.2, -.58, .3)),
    'rub': ((-.05, -.5, .34), (.05, -.5, .34)),
    'sneak': ((-.42, -.45, .42), (.42, -.45, .42)),
    'hug': ((-.55, -.38, .4), (-.1, -.6, .25)),
    'bless': ((-.45, -.45, 1.15), (.45, -.1, -.05)),
    'five': ((-.12, -.52, .4), (.55, -.4, .72)),
    'one': ((-.45, -.08, -.02), (.5, -.45, .7)),
    'two': ((-.45, -.08, -.02), (.5, -.45, .7)),
    'three': ((-.45, -.08, -.02), (.5, -.45, .7)),
    'umbrella': ((-.14, -.5, .42), (.4, -.36, .6)),
    'shush': ((-.45, -.08, -.02), (.05, -.6, .76)),
    'call': ((-.36, -.02, .14), (.3, -.5, .78)),
    'clutch': ((-.2, -.36, .05), (.2, -.36, .05)),
    'shrug': ((-.66, -.28, .36), (.66, -.28, .36)),
    'ear': ((-.45, -.08, -.02), (.43, -.3, .95)),
    'selfie': ((-.45, -.08, -.02), (.62, -.5, .82)),
    'broom': ((-.12, -.5, .3), (.22, -.45, .1)),
    'sackhold': ((-.45, -.08, -.02), (.38, -.2, .72)),
    'bars': ((-.3, -.62, .25), (.3, -.62, .25)),
    'chin': ((-.35, -.3, .2), (.08, -.55, .62)),
    'offer': ((-.45, -.08, -.02), (.28, -.66, .3)),
    'both_up': ((-.3, -.5, .65), (.3, -.5, .65)),
}
HANDS = {  # (left, right) finger shapes
    'down': ('rest', 'rest'), 'phone': ('hold', 'hold'), 'shock': ('open', 'open'), 'raise': ('open', 'open'),
    'hips': ('hold', 'hold'), 'point': ('rest', 'one'), 'point_l': ('one', 'rest'), 'reach': ('open', 'open'),
    'hold': ('hold', 'hold'), 'cover': ('open', 'open'), 'plead': ('open', 'open'), 'explain': ('open', 'open'),
    'torch': ('rest', 'fist'), 'eat': ('rest', 'hold'), 'stir': ('rest', 'fist'), 'rub': ('open', 'open'),
    'five': ('hold', 'open'), 'one': ('rest', 'one'), 'two': ('rest', 'two'), 'three': ('rest', 'three'),
    'behind': ('rest', 'rest'), 'hug': ('open', 'open'), 'sneak': ('open', 'open'), 'bless': ('open', 'rest'), 'call': ('hold', 'open'),
    'ear': ('rest', 'hold'), 'selfie': ('rest', 'fist'), 'broom': ('fist', 'fist'), 'sackhold': ('rest', 'fist'),
    'bars': ('fist', 'fist'), 'chin': ('hold', 'hold'), 'offer': ('rest', 'open'), 'both_up': ('open', 'open'),
    'umbrella': ('hold', 'fist'), 'shush': ('rest', 'one'), 'clutch': ('fist', 'fist'), 'shrug': ('open', 'open'),
}


def set_hand(hand, shape):
    s, fingers, th = hand
    up = {'open': 4, 'one': 1, 'two': 2, 'three': 3}.get(shape, 0)
    for n, f in enumerate(fingers):
        curl = -{'rest': .45 + n * .12, 'hold': 1.3, 'fist': 2.35, 'open': 0}.get(shape, 0 if n < up else 2.5)
        spread = -s * (n - 1.5) * (.2 if shape in ('open', 'two', 'three') else .03)
        f.rotation_euler = (curl, spread, 0)
    th.rotation_euler = (-.35, s * (.95 if shape == 'open' else .55), 0)


def stage(p, t):
    """The pose in force at time t, the arm it came from, and when it began."""
    q, before, since = dict(p), None, 0
    for at, change in p.get('then', ()):
        if t >= at:
            before, since = q['arm'], at
            q.update(change)
    return q, before, since


def position(p, t, dur, k):
    """(position, is walking)"""
    if p.get('path'):
        pts = p['path']
        u = min(1, t / dur)
        for (a, x), (b, y) in zip(pts, pts[1:]):
            if u <= b:
                return Vector(x).lerp(Vector(y), ease((u - a) / (b - a))), False
        return Vector(pts[-1][1]), False
    pos = Vector(p['pos'])
    if p['to']:
        to = Vector(p['to'])
        walking = (to - pos).length > .15 and k < .98
        return pos.lerp(to, k), walking
    return pos, False
EMO = {  # lid (0 open..1 shut), brow height, brow tilt (+ = inner end up), mouth curve, eye size
    'neutral': (.12, .19, 0, 1, 1), 'happy': (.18, .21, .05, 1, 1), 'shock': (0, .26, .18, -1, 1.18),
    'surprised': (0, .25, .1, -1, 1.1), 'angry': (.3, .15, -.42, -1, 1), 'bored': (.48, .17, 0, -1, 1),
    'sad': (.25, .2, .35, -1, 1), 'scared': (0, .23, .38, -1, 1.08), 'sleepy': (.62, .18, .1, -1, 1),
    'sleep': (1, .17, .05, 1, 1), 'suspicious': (.45, .17, -.2, -1, 1), 'sly': (.42, .17, -.3, 1, 1),
    'effort': (.6, .15, -.3, -1, 1), 'determined': (.22, .16, -.34, 1, 1), 'innocent': (0, .25, .25, 1, 1.06),
    'emotional': (.3, .22, .4, 1, 1), 'alert': (0, .22, -.15, -1, 1.05), 'plead': (0, .24, .45, -1, 1.15),
}
VIS = {}
for chars, shape in (('അആാഐൈ', (.105, .11)), ('ഇഈിീഎഏെേ', (.125, .06)), ('ഉഊുൂഒഓൊോൗഔ', (.06, .085)), ('പഫബഭമ', (.085, .008))):
    for ch in chars:
        VIS[ch] = shape


def mouth_shape(beat, t):
    """(half width, half height) for the speaking character at time t within the beat."""
    x = beat['audio']
    s = t - beat['pre']
    if x is None or s < 0 or s >= beat['adur']:
        return None
    i = int(s * TL.SR)
    rms = float(TL.np.sqrt(TL.np.mean(x[i:i + TL.SR // FPS] ** 2))) if i < len(x) else 0
    if rms < .012:
        return None
    w, h = .085, .045
    for ch, ct in beat['chars_t']:
        if ct > s + .04:
            break
        if ch in VIS:
            w, h = VIS[ch]
    k = min(1.25, .55 + rms * 6)
    return w, h * k


def ease(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def show(obj, on):
    obj.hide_render = not on
    for c in obj.children_recursive:
        c.hide_render = not on


def set_feet(h, bare):
    for k, (shoe, foot) in enumerate(zip(h.shoes, h.bare)):
        show(shoe, not (bare and k == 0))
        show(foot, bool(bare and k == 0))


def pose_human(h, p, prev, beat, t, origin, talking):
    dur = beat['dur']
    p, before, since = stage(p, t)
    pos, walking = position(p, t, dur, ease(t / (dur * .92)))
    lid, bz, bt, curve, esize = EMO[p['emo']]
    arm = p['arm']
    A = [Vector(v) for v in ARMS[arm]]
    if before is None and prev is not None:
        before = stage(prev, 1e9)[0]['arm']
    if before is not None and before != arm:
        B_ = [Vector(v) for v in ARMS[before]]
        a = ease((t - since) / .4)
        A = [b.lerp(v, a) for b, v in zip(B_, A)]
    amp = 0
    ms = mouth_shape(beat, t) if talking else None
    if ms:
        amp = ms[1]
    seed = len(h.kind)
    breathe = .008 * math.sin(t * 2.4 + seed)
    yaw = p['yaw']
    if p.get('turn_to') is not None:
        yaw = yaw + (p['turn_to'] - yaw) * ease((t - beat['pre'] - .2) / .5)
    z = 0
    if walking:
        z = abs(math.sin(t * 8)) * .06
    if p.get('hop'):
        z += abs(math.sin(t * 9)) * .13
    lean = .0
    if p.get('crouch'):
        z -= .22
        lean = .18
    if p.get('sit'):
        z -= .3
    if p.get('ride'):
        z += .12
    if arm == 'sneak':
        lean, z = .22, z - .08
    if arm in ('reach',) or p.get('lean'):
        lean = .3
    jit = .025 * math.sin(t * 47) if p.get('jitter') else 0
    h.root.location = origin + pos + Vector((jit, 0, 0))
    h.root.rotation_euler = (0, 0, yaw)
    h.body.location = (0, 0, z)
    h.body.rotation_euler = (0, 0, 0)
    h.head.location = (0, -lean * .35, 1.5 + breathe - lean * .08)
    if p.get('lie'):
        h.body.rotation_euler = (0, -math.pi / 2, 0)
        h.body.location = (1.0, 0, .78)
        h.head.location = (0, 0, 1.5)
    h.torso.rotation_euler = (lean, 0, 0)
    for i, hip in enumerate(h.hips):
        sw = math.sin(t * 8 + i * math.pi) * .55 if walking else 0
        if p.get('sit'):
            sw = -1.45
        if p.get('ride'):
            sw = -1.0 + .45 * math.sin(t * 7 + i * math.pi)
        hip.rotation_euler = (sw, 0, 0)
    for i, a in enumerate(h.arms):
        tgt = A[i].copy()
        tgt.z += breathe
        if walking and arm in ('down', 'neutral'):
            tgt.y += math.sin(t * 8 + i * math.pi) * .25
        if talking and ms and arm in ('down', 'explain', 'point', 'point_l', 'raise', 'shock'):
            side = 1 if i else -1
            if arm == 'down' and i == 1:
                g = ease((t - beat['pre']) / .4)
                tgt = tgt.lerp(Vector((.52, -.45, .36 + .12 * math.sin(t * 3.1))), g)
            else:
                tgt += Vector((side * .05 * math.sin(t * 5), 0, .08 * math.sin(t * 4.3 + i)))
        if arm == 'stir' and i == 1:
            tgt += Vector((.1 * math.cos(t * 6), .08 * math.sin(t * 6), 0))
        if arm == 'rub':
            tgt.z += .06 * math.sin(t * 9 + i * math.pi)
        if arm == 'broom':
            tgt.x += .16 * math.sin(t * 4)
        if arm == 'eat' and i == 1:
            tgt.z += .07 * math.sin(t * 5)
        if p.get('shaking'):
            tgt.y += .09 * math.sin(t * 14)
        h.reach(a, tgt)
        set_hand(h.hands[i], HANDS[arm][i])
    nod = amp * .9 * math.sin(t * 9) if talking else 0
    tilt = {'sad': .14, 'emotional': .08, 'suspicious': -.1, 'sly': -.09, 'innocent': .12, 'bored': .05}.get(p['emo'], 0)
    h.head.rotation_euler = (lean * .3 + nod + (.14 if arm == 'phone' else 0) + (.12 if p['emo'] == 'sad' else 0),
                             tilt, .06 * math.sin(t * 1.3 + seed) + p.get('hz', 0))
    if p.get('lie'):
        h.head.rotation_euler = (0, 0, p.get('hz', 0))
        h.head.location = (.0, 0, 1.5)
    blink = 1 if ((t + beat['t0'] + seed * .7) % 3.3) < .17 else 0
    lid = max(lid, blink)
    lx, lz = p.get('look', (0, 0))
    if arm in ('phone', 'umbrella'):
        lz = -1
    for s, ex, white, pup, lido, lash, brow in h.eyes:
        white.scale = (esize, 1, esize)
        pup.location = (ex + lx * .03, -.44, .015 + lz * .03)
        eh = .105 * esize
        cover = lid * 2 * eh
        lido.hide_render = lid < .03
        lido.scale = (1, 1, max(.01, cover / .2))
        lido.location = (ex, -.415, .02 + eh - cover / 2 + .004)
        lash.hide_render = lid < .12
        lash.location = (ex, -.492, .02 + eh - cover)
        if h.kind == 'thief':
            lido.hide_render = True
            lash.location = (ex, -.46, .02 + eh - cover)
        brow.location = (ex, -.44 if h.kind != 'thief' else -.47, bz + (.015 * math.sin(t * 7) if talking and ms else 0))
        brow.rotation_euler = (0, s * bt, 0)
    open_ = ms is not None or p['emo'] == 'shock'
    h.mouth.hide_render = not open_
    h.teeth.hide_render = not (open_ and (ms[1] if ms else .1) > .05)
    h.smile.hide_render = open_ or curve < 0
    h.frown.hide_render = open_ or curve >= 0
    if open_:
        w, hh = ms if ms else (.08, .11)
        h.mouth.scale = (w, .035, max(hh, .012))
        h.teeth.location = (0, -.443, -.23 + hh * .72)
        h.teeth.scale = (w / .11, 1, 1)
    if h.kind == 'appu':
        show(h.phone, arm in ('phone', 'umbrella', 'five'))
        show(h.umbrella, arm == 'umbrella')
        show(h.torch, arm == 'torch')
        show(h.snack, arm == 'eat')


# ---------- the dog ----------
class Dog:
    def __init__(self, fur='b9652f', light='f1d2a8', ear='6e3418', collar=True):
        self.root = empty()
        self.body = joint((0, 0, 0), self.root)
        self.trunk = joint((0, .25, .42), self.body)
        ball((.0, 0, 0), (.33, .5, .32), fur, self.trunk)
        ball((0, -.34, .03), (.22, .2, .24), light, self.trunk)
        self.legs = []
        for x in (-.2, .2):
            for y in (-.04, .54):
                j = joint((x, y, .38), self.body)
                limb((0, 0, 0), (0, -.03, -.3), .085, fur, j)
                ball((0, -.08, -.31), (.11, .14, .07), light, j)
                self.legs.append(j)
        self.tail = joint((0, .68, .55), self.body)
        stroke([(0, 0, 0), (.05, .24, .2), (0, .3, .46)], .065, fur, self.tail)
        self.head = joint((0, -.17, .98), self.body)
        H = self.head
        ball((0, 0, 0), (.36, .32, .33), fur, H)
        ball((0, -.29, -.09), (.19, .17, .14), light, H)
        ball((0, -.45, -.03), (.075, .05, .055), '1b1233', H, line=0)
        self.ears = []
        for s in (-1, 1):
            e = joint((s * .3, .02, .16), H)
            ball((s * .04, 0, -.17), (.1, .12, .24), ear, e)
            self.ears.append(e)
        self.eyes = []
        for s in (-1, 1):
            ex = s * .13
            eye = empty((ex, -.3, .07), H)
            ball((0, 0, 0), (.065, .03, .08), '1b1233', eye, line=0, flat=True)
            ball((-.014, -.03, .03), (.02, .01, .02), 'ffffff', eye, line=0, flat=True)
            lid = ball((ex, -.3, .14), (.08, .045, .09), fur, H, line=0)
            brow = empty((s * .14, -.3, .2), H)
            stroke([(-.075, .01, 0), (0, -.012, .006), (.075, .01, 0)], .016, parent=brow)
            self.eyes.append((s, ex, eye, lid, brow))
        self.jaw = joint((0, -.3, -.19), H)
        ball((0, -.03, -.02), (.14, .13, .05), light, self.jaw, line=.015)
        self.mouth = ball((0, -.355, -.19), (.095, .06, .06), '45102c', H, line=0)
        self.tongue = ball((0, -.41, -.21), (.055, .045, .022), 'f2708a', H, line=.01)
        self.food = ball((0, -.47, -.17), (.11, .09, .085), '8a4a1f', H)
        if collar:
            stroke([(.23 * math.cos(a), -.14 + .2 * math.sin(a), .69) for a in [i * math.tau / 24 for i in range(25)]], .035, 'd8404f', self.body)
            ball((0, -.37, .66), (.05, .03, .055), 'ffd23f', self.body)


def pose_dog(d, p, prev, beat, t, origin, talking):
    if p.get('run'):
        p = dict(p)
    dur = beat['dur']
    p = stage(p, t)[0]
    pos, walking = position(p, t, dur, ease(t / (dur * .92)))
    lid, bz, bt, curve, esize = EMO[p['emo']]
    ms = mouth_shape(beat, t) if talking else None
    barking = 0
    for name, at, vol in beat['sfx']:
        if name in ('bark', 'whine') and vol >= .2:
            at_ = float(at[3:]) * dur if isinstance(at, str) else at
            if 0 <= t - at_ < (1.7 if name == 'bark' else 1.2):
                barking = .5 + .5 * math.sin((t - at_) * 16)
    op = min(1, ms[1] / .09) if ms else (barking if not talking else 0)
    if p.get('bite'):
        op = .12 + .3 * op
    yaw = p['yaw']
    z = 0
    for ti in p.get('spins', ()):
        a = ease((t - ti) / .5)
        yaw += a * math.tau
        z += math.sin(a * math.pi) * .22
    if p.get('swim'):
        z += .05 * math.sin(t * 6)
    if walking:
        z += abs(math.sin(t * 11)) * .07
    if p.get('pull'):
        pos = pos + Vector((.06 * math.sin(t * 13), 0, 0))
        yaw += .15 * math.sin(t * 11)
    d.root.location = origin + pos + Vector((0, 0, z))
    d.root.rotation_euler = (-.13 if p.get('bite') else 0, 0, yaw)
    for i, leg in enumerate(d.legs):
        sw = math.sin(t * 11 + (i % 3 > 0) * math.pi) * .6 if walking else 0
        if p.get('swim') and i in (0, 2):
            sw = -1.1 + .5 * math.sin(t * 9 + i)
        if p.get('bite'):
            sw = -.35 + .12 * math.sin(t * 13 + i)
        leg.rotation_euler = (sw, 0, 0)
    happy = p['emo'] in ('happy', 'sly', 'surprised')
    d.tail.rotation_euler = (0, math.sin(t * (13 if happy else 3)) * (.55 if happy else .15), 0)
    droop = p['emo'] in ('sad', 'plead')
    d.head.location = (0, -.17, .98 - (.08 if droop else 0) - (.22 if p.get('bite') else 0))
    d.head.rotation_euler = (-op * .16 + (.12 if droop else 0) - (.15 if p['emo'] == 'alert' else 0),
                             (.2 if p['emo'] in ('plead', 'surprised') else 0) + .04 * math.sin(t * 1.7),
                             .08 * math.sin(t * 1.1) + p.get('hz', 0))
    if p.get('bite'):
        d.head.rotation_euler = (.1 + .12 * math.sin(t * 13), .1 * math.sin(t * 9), 0)
    show(d.food, bool(p.get('food')))
    for s, e in zip((-1, 1), d.ears):
        e.rotation_euler = (0, -s * (.3 + (.45 if p['emo'] in ('alert', 'shock', 'surprised') else 0)) - s * .06 * op, 0)
    blink = 1 if ((t + beat['t0'] + 1.9) % 2.9) < .17 else 0
    lid = max(lid * .8, blink)
    for s, ex, eye, lido, brow in d.eyes:
        eye.scale = (esize, 1, esize)
        lido.hide_render = lid < .05
        lido.scale = (1, 1, max(.01, lid))
        lido.location = (ex, -.31, .07 + .09 - lid * .085)
        brow.location = (s * .14, -.3, .07 + bz * .72 + (.02 * math.sin(t * 7) if ms else 0))
        brow.rotation_euler = (0, s * bt, 0)
    d.jaw.location = (0, -.3, -.19 - .1 * op)
    d.mouth.hide_render = op < .08
    d.mouth.scale = (1, 1, .4 + op)
    d.tongue.hide_render = bool(p.get('food') or p.get('bite')) or not (op > .35 or p['emo'] == 'happy')


# ---------- the cat ----------
class Cat:
    def __init__(self):
        fur = '7d7f9c'
        self.root = empty()
        ball((0, .1, .2), (.24, .3, .23), fur, self.root)
        self.head = joint((0, -.08, .56), self.root)
        H = self.head
        ball((0, 0, 0), (.27, .23, .22), fur, H)
        for s in (-1, 1):
            bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=.11, radius2=0, depth=.22, location=(s * .16, 0, .23), rotation=(0, s * .35, .6))
            finish(bpy.context.object, 'ear', fur, H, .018, False, smooth=False)
        self.eyes = []
        for s in (-1, 1):
            ball((s * .105, -.21, .02), (.065, .025, .065), 'd9f24a', H, line=.01, flat=True)
            ball((s * .105, -.236, .02), (.018, .01, .055), '14101f', H, line=0, flat=True)
            lid = ball((s * .105, -.215, .07), (.075, .045, .05), fur, H, line=0)
            self.eyes.append(lid)
            for dz in (-.05, -.09):
                stroke([(s * .08, -.23, dz), (s * .36, -.2, dz + .02 * (1 if dz > -.07 else -1))], .006, 'eeeeff', H)
        ball((0, -.232, -.055), (.028, .02, .022), 'f2708a', H, line=0)
        self.mouth = ball((0, -.215, -.11), (.05, .02, .035), '45102c', H, line=0)
        self.tail = joint((0, .34, .14), self.root)
        stroke([(0, 0, 0), (.3, .1, -.12), (.46, 0, -.42), (.4, -.1, -.66)], .055, fur, self.tail)


def pose_cat(c, p, prev, beat, t, origin, talking):
    c.root.location = origin + Vector(p['pos'])
    c.root.rotation_euler = (0, 0, p['yaw'])
    ms = mouth_shape(beat, t) if talking else None
    c.mouth.hide_render = ms is None
    if ms:
        c.mouth.scale = (.8 + ms[0] * 3, 1, .3 + ms[1] * 9)
    c.tail.rotation_euler = (0, .3 * math.sin(t * 2.2), 0)
    c.head.rotation_euler = (0, .12 * math.sin(t * .9), .1 * math.sin(t * .6))
    blink = 1 if ((t + 1.1) % 3.7) < .2 else 0
    for lid in c.eyes:
        lid.scale = (1, 1, 1 + blink * 1.6)
        lid.location.z = .085 - blink * .06


# ---------- places ----------
SPACING = 60


def flat_box(loc, size, color, parent, line=0, flat=False, bevel=0):
    return box(loc, size, color, parent, line=line, flat=flat, bevel=bevel)


SWAY = []


def palm(parent, x, y, h=2.6):
    limb((x, y, 0), (x + .15, y, h), .12, '5a3a26', parent)
    crown = empty((x + .15, y, h), parent)
    SWAY.append(crown)
    for i in range(9):
        a = i * math.tau / 9
        stroke([(0, -.05, 0), (.6 * math.cos(a), -.05, .15 + .4 * math.sin(a)),
                (1.15 * math.cos(a), -.05, -.1 + .7 * math.sin(a))], .08, '2e8a57', crown)


def bush(parent, x, y, s=1):
    random.seed(int(x * 10 + y * 100) & 1023)
    for _ in range(9):
        ball((x + random.uniform(-.4, .4) * s, y + random.uniform(-.2, .2), random.uniform(.1, .45) * s), (.25 * s, .2 * s, .22 * s), '3f7d45', parent, line=.015)


def compound_wall(parent, y, x0=-9, x1=9, col='b5604c'):
    for row in range(4):
        i = x0
        while i < x1:
            box((i + (row % 2) * .3, y, .16 + row * .3), (.57, .3, .28), col, parent, line=.014, bevel=.025)
            i += .6
    box(((x0 + x1) / 2, y, 1.31), (x1 - x0, .42, .12), 'd8d2e4', parent, line=.015, bevel=.03)


def house(parent, x, y, wall='f0c27a', roof='c2503d'):
    box((x, y, 1.15), (3.0, 1.2, 2.3), wall, parent)
    for s in (-1, 1):
        box((x + s * .82, y - .1, 2.6), (1.95, 1.7, .16), roof, parent, rot=(0, s * .42, 0))
    box((x - .65, y - .61, .72), (.72, .06, 1.44), '7a4a2c', parent)
    box((x + .65, y - .61, 1.25), (.9, .06, .8), '34406e', parent)
    for dx in (-.22, .22):
        box((x + .65 + dx, y - .65, 1.25), (.05, .03, .8), 'e9d7b0', parent, line=0)


def outdoors(o, ground='5f8f4e', sky=True):
    box((0, 2, -.15), (30, 16, .3), ground, o, line=0, bevel=0)


def make_set(name, idx):
    o = empty((idx * SPACING, 0, 0))
    random.seed(idx + 7)
    extra = {}
    if name in ('street_day', 'drain'):
        outdoors(o)
        compound_wall(o, 2.4)
        house(o, -3.4, 4.3)
        house(o, 3.6, 4.6, '8fc7c2', 'a9503c')
        for x in (-6, -1, 1.2, 6):
            palm(o, x, 3.4 + random.uniform(0, 1.2), random.uniform(2.5, 3.4))
        for x in (-4.5, -2.4, 2.6, 4.8):
            bush(o, x, 1.9)
        box((0, -.2, .005), (30, 1.7, .01), 'c99a6b', o, line=0, bevel=0)
    if name == 'drain':
        box((.45, -.1, .012), (1.7, 1.3, .012), '23324f', o, line=0, bevel=0)
        for dx in (-.95, .95):
            box((.45 + dx, -.1, .09), (.22, 1.5, .18), '9a96a8', o)
        box((.45, .64, .09), (2.1, .2, .18), '9a96a8', o)
        water = empty((0, 0, 0), o)
        for z, r in ((.14, .62), (.1, .78)):
            pts = [(.4 + r * math.cos(a), -.1 + r * .6 * math.sin(a), z) for a in [i * math.tau / 30 for i in range(31)]]
            stroke(pts, .022, '9fc6e8', water)
        ball((.4, -.1, .02), (.82, .5, .1), '37507a', water, line=0)
        extra['ripple'] = water
    if name in ('room_day', 'room_morning', 'room_night'):
        wall = {'room_day': '7f86d6', 'room_morning': 'e3a6a0', 'room_night': '3f4390'}[name]
        sky = {'room_day': '8fd6ff', 'room_morning': 'ffd69a', 'room_night': '14204a'}[name]
        box((0, 1.7, 2), (12, .2, 6), wall, o, line=0, bevel=0)
        box((0, 0, -.15), (12, 8, .3), '9a6b55', o, line=0, bevel=0)
        box((1.45, 1.56, 1.55), (1.6, .06, 1.5), sky, o, line=0, flat=True, bevel=0)
        ball((1.85, 1.5, 1.95), (.2, .02, .2), 'fff2b0', o, line=0, flat=True)
        for dx in (-.83, 0, .83):
            box((1.45 + dx, 1.46, 1.55), (.09, .1, 1.6), 'd99b5b', o)
        for dz in (-.78, .78):
            box((1.45, 1.46, 1.55 + dz), (1.8, .12, .1), 'd99b5b', o)
        box((1.45, 1.3, .72), (1.9, .3, .1), 'd99b5b', o)
        box((-1.7, 1.55, 2.0), (.8, .06, 1.0), 'ff8a5c', o, line=.02)
        ball((-1.7, 1.49, 2.05), (.24, .02, .24), 'ffe08a', o, line=0, flat=True)
        box((-2.9, 1.3, .8), (.9, .5, 1.6), '6a4a7c', o)
        for i, col in enumerate(('e05a6d', '4fb3a9', 'f2c14e', '8a7be0', 'e05a6d')):
            box((-3.2 + i * .15, 1.05, 1.73), (.12, .2, .3 + .04 * (i % 3)), col, o, line=.012)
        box((-.4, .12, .14), (2.9, 1.0, .3), '6b4a3a', o, bevel=.05)
        box((-.4, .12, .33), (2.8, .95, .14), 'e05a6d', o, bevel=.07)
        box((-1.45, .15, .5), (.6, .7, .18), 'f7f0ff', o, bevel=.08)
        if name == 'room_night':
            extra['blanket'] = None
    if name == 'kitchen':
        box((0, 1.8, 2), (12, .2, 6), 'f2d7a0', o, line=0, bevel=0)
        box((0, 0, -.15), (12, 8, .3), '8d5a48', o, line=0, bevel=0)
        for x in range(-8, 9):
            box((x * .5, 1.69, .9), (.015, .01, 1.8), 'd9bc86', o, line=0, bevel=0)
        for z in (2.15, 2.75):
            box((-1.4, 1.5, z), (2.6, .35, .08), '8a5a36', o)
            for i in range(6):
                x = -2.45 + i * .42
                limb((x, 1.5, z + .04), (x, 1.5, z + .3 + .08 * (i % 3)), .13, ('c9ced9', 'e0a13c', 'c9ced9')[i % 3], o)
        box((1.9, 1.3, .5), (2.0, .7, 1.0), '9b6a44', o)
        box((1.9, 1.3, 1.04), (2.15, .8, .08), 'd9d2c5', o)
        limb((-1.95, 1.05, 0), (-1.95, 1.05, .9), .42, 'b9c0cc', o)
        ball((-1.95, 1.05, .93), (.45, .45, .09), '8e97a8', o)
        box((-1.38, 1.15, .24), (.66, .5, .48), '8a5a36', o, line=.02)
        plate = empty((-1.38, 1.1, .52), o)
        ball((0, 0, 0), (.36, .36, .045), 'e8e8f0', plate)
        for x, y, z in ((-.15, 0, .11), (.13, .05, .11), (0, -.16, .11), (0, .03, .24), (-.04, .2, .1)):
            ball((x, y, z), (.12, .12, .1), '8a4a1f', plate)
        extra['snacks'] = Vector((-1.38, 1.1, .66))
        box((.9, 1.6, 2.2), (1.2, .08, 1.0), 'bfe6ff', o, line=.03, flat=True)
        for dx in (-.3, 0, .3):
            box((.9 + dx, 1.52, 2.2), (.05, .05, 1.05), '8a5a36', o, line=0)
    if name == 'amma_room':
        box((0, 1.7, 2), (12, .2, 6), '4a3f7c', o, line=0, bevel=0)
        box((0, 0, -.15), (12, 8, .3), '7a5346', o, line=0, bevel=0)
        box((1.9, 1.56, 1.7), (1.2, .06, 1.1), '14204a', o, line=0, flat=True, bevel=0)
        ball((2.1, 1.5, 1.95), (.14, .02, .14), 'fff2b0', o, line=0, flat=True)
        for dx in (-.62, 0, .62):
            box((1.9 + dx, 1.46, 1.7), (.08, .1, 1.2), 'd99b5b', o)
        for dz in (-.6, .6):
            box((1.9, 1.46, 1.7 + dz), (1.35, .12, .09), 'd99b5b', o)
        box((-2.8, 1.3, 1.0), (1.1, .5, 2.0), '6b4a3a', o)
        box((-.4, .12, .14), (2.9, 1.0, .3), '6b4a3a', o, bevel=.05)
        box((-.4, .12, .33), (2.8, .95, .14), '4fb3a9', o, bevel=.07)
        box((-1.45, .15, .5), (.6, .7, .18), 'f7f0ff', o, bevel=.08)
    if name == 'peek':
        outdoors(o, '3f5a4a')
        wall = 'b8936a'
        for x, z, w, hh in ((-3.6, 1.6, 4.5, 3.2), (2.6, 1.6, 3.7, 3.2), (-.3, .375, 2.1, .75), (-.3, 2.65, 2.1, 1.1)):
            box((x, 1.0, z), (w, .25, hh), wall, o, line=.012, bevel=0)
        box((0, 3.2, 1.6), (9, .2, 3.4), '7a5a66', o, line=0, bevel=0)
        box((-.3, 1.95, .66), (2.3, .9, .26), 'e8a24a', o, bevel=.07)
        box((-1.15, 1.95, .9), (.55, .7, .2), 'f7f0ff', o, bevel=.08)
        ball((.55, 3.05, 2.0), (.12, .05, .12), 'ffd27a', o, line=0, flat=True)
        for x, w in ((-1.35, .12), (-.3, .07), (.75, .12)):
            box((x, .84, 1.42), (w, .1, 1.4), '6b4226', o)
        for z in (.75, 2.1):
            box((-.3, .84, z), (2.25, .2, .12), '6b4226', o)
        box((0, .7, 3.25), (10, 1.0, .18), '8a3f34', o)
        for x in (-2.35, -2.0):
            bush(o, x, -.55, 1.15)
    if name in ('wall_night', 'lane', 'gran_yard', 'end_road'):
        outdoors(o, '3f5a4a')
        wy = 2.6 if name != 'end_road' else 1.4
        compound_wall(o, wy)
        for x in (-5.5, -2.8, 3.1, 6):
            palm(o, x, wy + 1.1, random.uniform(2.6, 3.5))
        ball((-2.0, 7, 4.6), (.6, .05, .6), 'fff2b0', o, line=0, flat=True)
        for _ in range(90):
            ball((random.uniform(-12, 12), 8, random.uniform(1.5, 8)), (.025, .01, .025), 'ffffff', o, line=0, flat=True)
        for x in (-7, 6.5):
            house(o, x, 5.4, '6e6a9c', '55406a')
        if name != 'end_road':
            box((0, -.2, .005), (30, 1.8, .01), '6f6478', o, line=0, bevel=0)
            for x in (-4.4, 4.4):
                bush(o, x, 2.1)
        if name == 'lane':
            limb((-.2, 2.0, 0), (-.2, 2.0, 2.7), .07, '555a70', o)
            ball((-.2, 1.9, 2.75), (.18, .18, .14), 'ffe9a0', o, flat=True)
        if name == 'gran_yard':
            house(o, 3.9, 3.0, 'd9b47c', '9c4a3c')
            pots = []
            for i, (x, z, r) in enumerate(((-.3, .2, .24), (.18, .2, .24), (.66, .2, .24), (-.06, .56, .2), (.42, .56, .2), (.18, .87, .17), (.18, 1.15, .14))):
                pot = empty((x, 1.25, z), o)
                ball((0, 0, 0), (r, r, r * .78), ('c9ced9', 'e0a13c')[i % 2], pot)
                ball((0, 0, r * .72), (r * .7, r * .7, r * .18), '8e97a8', pot, line=.015)
                pots.append((pot, Vector((x, 1.25, z))))
            extra['pots'] = pots
    if name == 'drain':
        down = empty((-1.6, -.75, .12), o)
        bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=.62, radius2=.04, depth=.3, location=(0, 0, .2), rotation=(1.9, .35, 0))
        finish(bpy.context.object, 'umb', 'd8404f', down, .022, False, smooth=False)
        limb((0, 0, .2), (.5, -.1, -.05), .02, '444a66', down, line=.008)
        extra['dropped'] = down
        bolt = empty((0, 0, 0), o)
        stroke([(1.6, 2.0, 4.2), (1.0, 2.0, 3.0), (1.5, 2.0, 2.9), (.7, 2.0, 1.6), (1.1, 2.0, 1.55), (.5, 1.6, .5)], .05, 'fff9c0', bolt)
        extra['bolt'] = bolt
    if name == 'end_road':
        eyes = empty((-1.9, 1.75, 1.6), o)
        for x in (-.13, .13):
            ball((x, 0, 0), (.075, .03, .05), 'fff27a', eyes, line=0, flat=True)
            ball((x, -.035, 0), (.022, .01, .03), '14101f', eyes, line=0, flat=True)
        extra['eyes2'] = eyes
    if name == 'black':
        box((0, 2, 0), (30, .2, 20), '000000', o, line=0, flat=True, bevel=0)
    return o, extra


SKY = {'street_day': '8fd6ff', 'drain': '55627f', 'room_day': '7f86d6', 'room_morning': 'e3a6a0', 'room_night': '3f4390',
       'kitchen': 'f2d7a0', 'amma_room': '4a3f7c', 'peek': '182558', 'wall_night': '182558', 'lane': '182558', 'gran_yard': '182558', 'end_road': '182558', 'black': '000000'}

# ---------- extra places ----------
def face_disc(parent, x, y, z, r):
    ball((x, y, z), (r, .05, r), 'f7f3e3', parent, line=.03)
    for i in range(12):
        a = i * math.tau / 12
        ball((x + .78 * r * math.sin(a), y - .06, z + .78 * r * math.cos(a)), (.022, .01, .022), '1b1233', parent, line=0, flat=True)
    for ang, ln, w in ((math.radians(68.5), .5, .032), (math.radians(102), .74, .022)):  # 2:17
        stroke([(x, y - .075, z), (x + ln * r * math.sin(ang), y - .075, z + ln * r * math.cos(ang))], w, '1b1233', parent)


def dam_set(o, night, tower):
    water = '1c3350' if night else '4f8fb0'
    box((0, 14, -1.7), (46, 27, .2), water, o, line=0, bevel=0, flat=True)
    random.seed(11)
    for _ in range(70):
        x, y = random.uniform(-12, 12), random.uniform(2, 20)
        box((x, y, -1.58), (random.uniform(.3, 1.2), .03, .01), '6f8fc0' if night else 'bfe0ee', o, line=0, flat=True, bevel=0)
    box((0, -.3, -.9), (30, 2.4, 1.8), '8d8a9a', o, line=0, bevel=0)
    box((0, .86, .05), (30, .22, .12), 'b8b5c4', o, line=.012)
    for i in range(-14, 15):
        box((i * .9, .88, .42), (.11, .11, .72), 'b8b5c4', o, line=.012)
    box((0, .88, .82), (30, .16, .12), 'd8d4e2', o, line=.014)
    for x, w, h in ((-14, 9, 4.2), (-4, 8, 2.8), (7, 9, 3.6), (17, 8, 4.6)):
        ball((x, 28, -1.6), (w, 2, h), '1d2f3f' if night else '4a7a5a', o, line=0)
    extra = {}
    if night:
        # the face of the dam below the walkway: buttresses, spillway gates and falling water
        box((0, -1.3, -4.6), (34, .5, 5.8), '6f6c80', o, line=0, bevel=0)
        for i in range(-8, 9):
            box((i * 2.1, -1.62, -4.4), (.45, .35, 5.6), '8d8a9a', o, line=.02)
        for i in (-3, -1, 1, 3):
            box((i * 1.05 * 2, -1.57, -2.55), (1.5, .08, 1.0), '23202f', o, line=.02)
            for k in range(7):
                box((i * 2.1 - .6 + k * .2, -1.72, -4.7), (.1, .02, 3.3), 'bfe0ee', o, line=0, flat=True, bevel=0)
        box((0, -4.0, -7.7), (40, 6, .2), '1c3350', o, line=0, bevel=0, flat=True)
        for x in (-5.5, -1.8, 2.6, 6.5):
            limb((x, .55, 0), (x, .55, 2.5), .05, '444a66', o)
            ball((x, .5, 2.55), (.14, .1, .14), 'ffd97a', o, line=0, flat=True)
    if tower:
        box((1.2, 9, -.1), (2.0, 1.8, 3.2), '9a8a78', o, line=.03)
        for z in (-.9, -.2, .5, 1.2):
            box((1.2, 8.06, z), (2.02, .06, .05), '6f6255', o, line=0, bevel=0)
        for s in (-1, 1):
            box((1.2 + s * .58, 8.9, 1.85), (1.4, 2.1, .14), 'a8503c', o, line=.03, rot=(0, s * .5, 0))
        face_disc(o, 1.2, 8.02, 1.02, .5)
        box((1.2, 8.035, -.08), (.62, .06, .8), '141022', o, line=.03, bevel=0, flat=True)
        fig = empty((1.2, 7.98, -.2), o)
        ball((0, 0, .2), (.12, .02, .13), '8d86a8', fig, line=0, flat=True)
        ball((0, 0, -.1), (.19, .02, .22), '8d86a8', fig, line=0, flat=True)
        ball((.2, -.03, -.06), (.06, .02, .06), 'fff6b0', fig, line=0, flat=True)
        extra['figure'] = fig
    if night:
        for _ in range(60):
            ball((random.uniform(-14, 14), 30, random.uniform(2, 12)), (.05, .01, .05), 'ffffff', o, line=0, flat=True)
    return extra


def make_set2(name, idx):
    base = {'yard': 'street_day', 'home_room': 'room_day', 'yard_night': 'wall_night'}.get(name, name)
    if base in ('street_day', 'drain', 'room_day', 'room_morning', 'room_night', 'kitchen', 'wall_night', 'black'):
        o, extra = make_set(base, idx)
        if name == 'drain':
            box((.45, -.1, .02), (1.66, 1.2, .012), '3f6a92', o, line=0, bevel=0, flat=True)
        return o, extra
    o = empty((idx * SPACING, 0, 0))
    random.seed(idx + 7)
    extra = {}
    if name == 'teashop':
        o, extra = make_set('street_day', idx)
        box((-2.6, 1.55, .55), (2.2, .6, 1.1), '8a5a36', o)
        box((-2.6, 1.55, 1.14), (2.4, .75, .08), 'd9d2c5', o)
        for x in (-3.75, -1.45):
            limb((x, 1.2, 0), (x, 1.2, 2.45), .06, '6b4226', o)
        box((-2.6, 1.45, 2.55), (2.8, 1.2, .14), 'b08a3a', o, rot=(.22, 0, 0))
        for x in (-3.3, -2.95, -2.6):
            limb((x, 1.45, 1.18), (x, 1.45, 1.42), .09, 'e8e8f0', o)
        ball((-1.95, 1.45, 1.36), (.2, .2, .2), 'b9c0cc', o)
    elif name in ('dam_eve', 'dam_night'):
        extra = dam_set(o, name == 'dam_night', name == 'dam_eve')
    elif name == 'village':
        box((0, 8, -.2), (60, 40, .3), '6fa050', o, line=0, bevel=0)
        box((0, 34, -.02), (60, 16, .05), '4f8fb0', o, line=0, bevel=0, flat=True)
        for _ in range(26):
            x, y = random.uniform(-16, 16), random.uniform(1, 24)
            box((x, y, -.04), (random.uniform(2, 4), random.uniform(1.4, 3), .04), random.choice(('8ab84a', '5c9146', 'a8c65a')), o, line=0, bevel=0)
        box((0, 12, .0), (1.0, 30, .02), 'c99a6b', o, line=0, bevel=0)
        for x, y, w, r in ((-5, 6, 'f0c27a', 'c2503d'), (4.5, 8, '8fc7c2', 'a9503c'), (-7, 13, 'e8a0a0', '8a3f34'), (7.5, 15, 'f0e0b0', 'a8503c'), (-3, 18, 'b0c8f0', '9c4a3c'), (3, 3.5, 'd9b47c', '9c4a3c'), (10, 5, 'c8e0b0', 'a9503c'), (-11, 4, 'f0c27a', '8a3f34')):
            house(o, x, y, w, r)
        for _ in range(34):
            x, y = random.uniform(-15, 15), random.uniform(3, 24)
            if abs(x) > 1.2:
                palm(o, x, y, random.uniform(2.4, 3.8))
        for x, w, h in ((-22, 14, 6), (0, 12, 4), (21, 15, 7)):
            ball((x, 44, 0), (w, 2, h), '3f6a5a', o, line=0)
    elif name in ('dining', 'dining_night'):
        night = name == 'dining_night'
        box((0, 1.9, 2), (12, .2, 6), '6a5a90' if night else 'e8b98a', o, line=0, bevel=0)
        box((0, 0, -.15), (12, 8, .3), '8d5a48', o, line=0, bevel=0)
        box((.1, -.1, .66), (2.3, .9, .09), 'a86a3c', o)
        for x in (-.95, 1.15):
            for y in (-.45, .25):
                limb((x, y, 0), (x, y, .62), .045, '7a4a2c', o)
        for x in (-.55, .7):
            ball((x, -.25, .72), (.27, .2, .02), 'e8e8f0', o, line=.012)
            ball((x, -.25, .745), (.2, .14, .018), 'e0b060', o, line=.01)
        box((-2.7, 1.55, 1.1), (1.1, .5, 2.2), '6b4a3a', o)
        for x in (-2.93, -2.47):
            box((x, 1.28, 1.15), (.42, .03, 1.8), '7d5844', o, line=.012)
        ball((-2.6, 1.24, 1.15), (.035, .03, .035), 'f5c542', o)
        box((2.9, 1.77, 1.15), (1.05, .06, 2.3), '7a4a2c', o)
        ball((2.55, 1.7, 1.1), (.05, .03, .05), 'f5c542', o)
        box((1.55, 1.78, 1.85), (.9, .05, .8), '14204a' if night else 'bfe6ff', o, line=.03, flat=True)
        for dx in (-.22, .22):
            box((1.55 + dx, 1.73, 1.85), (.04, .03, .85), '8a5a36', o, line=0)
        box((-1.15, 1.77, 2.15), (.78, .05, .92), 'c9a23a', o, line=.02)
        box((-1.15, 1.73, 2.15), (.62, .03, .76), 'cfc6b0', o, line=.008, bevel=0)
        ball((-1.15, 1.7, 2.0), (.2, .01, .22), '5d86b0', o, line=0, flat=True)
        ball((-1.15, 1.69, 2.28), (.12, .01, .13), '4a3830', o, line=0, flat=True)
        ball((-1.15, 1.675, 2.36), (.135, .01, .08), '241c24', o, line=0, flat=True)
        ball((0, .9, 3.0), (.16, .16, .13), 'ffe9a0', o, flat=True)
        stroke([(0, .9, 3.1), (0, .9, 4.2)], .01, '1b1233', o)
        extra['lamp'] = None
    elif name == 'doorstep':
        box((0, 0, -.15), (14, 8, .3), '4a4458', o, line=0, bevel=0)
        for x, w in ((-2.6, 3.4), (2.6, 3.4)):
            box((x, 1.2, 1.7), (w, .25, 3.4), 'b8936a', o, line=.012, bevel=0)
        box((0, 1.2, 2.95), (1.8, .25, .9), 'b8936a', o, line=.012, bevel=0)
        for x in (-.93, .93):
            box((x, 1.08, 1.25), (.13, .12, 2.5), '6b4226', o)
        box((0, 1.08, 2.52), (2.0, .12, .13), '6b4226', o)
        box((0, 2.6, 1.6), (4, .2, 3.4), '6a5a90', o, line=0, bevel=0)
        ball((.6, 2.45, 2.0), (.13, .05, .13), 'ffd27a', o, line=0, flat=True)
        box((0, .65, .06), (2.4, .8, .12), '9a96a8', o)
    if name in ('village', 'dam_eve', 'teashop'):
        add_clouds(o, extra)
    return o, extra


def add_clouds(o, extra):
    cl = empty((0, 0, 0), o)
    for x, z in ((-9, 5.2), (-3, 6.1), (3.5, 5.0), (10, 5.8), (16, 5.3)):
        y = 27 if 'figure' in extra else 14
        for dx, dz, r in ((0, 0, .7), (.7, -.1, .5), (-.7, -.12, .48), (.25, .3, .5)):
            ball((x + dx, y, z + dz), (r, .2, r * .62), 'ffffff', cl, line=0, flat=True)
    extra['clouds'] = cl


SKY.update({'yard': '8fd6ff', 'teashop': '8fd6ff', 'village': 'ffd9a0', 'dam_eve': 'f59a6a', 'dam_night': '10183a', 'home_room': '7f86d6',
            'dining': 'e8b98a', 'dining_night': '6a5a90', 'doorstep': '141c40', 'yard_night': '141c44', 'none': '000000'})


# ---------- animals that are not people ----------
class Rooster:
    def __init__(self):
        self.root = empty()
        r = self.root
        ball((0, 0, .34), (.2, .28, .22), 'c2502d', r)
        for dz, col in ((.12, '1f5a4a'), (.0, '14303a'), (-.1, '1f5a4a')):
            stroke([(0, .24, .36), (0, .45, .55 + dz), (0, .6, .4 + dz)], .045, col, r)
        ball((0, -.2, .62), (.12, .12, .13), 'e0862d', r)
        for y, z in ((-.24, .77), (-.18, .79), (-.12, .76)):
            ball((0, y, z), (.025, .045, .06), 'd8282f', r)
        ball((0, -.34, .6), (.035, .07, .035), 'f5c542', r)
        for x in (-.07, .07):
            ball((x, -.29, .66), (.022, .012, .022), '14101f', r, line=0, flat=True)
            limb((x, 0, .18), (x, -.02, 0), .018, 'f5a020', r, line=.008)


# ---------- props ----------
def _ring(parent, cx, cy, cz, r, w, col, flat_axis='y'):
    pts = []
    for i in range(21):
        a = i * math.tau / 20
        pts.append((cx + r * math.cos(a), cy, cz + r * math.sin(a)) if flat_axis == 'y' else (cx + r * math.cos(a), cy + r * math.sin(a), cz))
    stroke(pts, w, col, parent)


def make_prop(name):
    o = empty()
    if name == 'boat':
        ball((0, 0, .07), (.3, .13, .09), 'd8282f', o)
        box((0, 0, .14), (.42, .2, .03), '8a2f2a', o, line=.012)
        limb((0, 0, .14), (0, 0, .48), .012, '7a4a2c', o, line=.008)
        box((.1, 0, .37), (.17, .015, .17), 'ffffff', o, line=.012, bevel=0)
    elif name == 'key':
        _ring(o, -.09, 0, 0, .065, .022, 'd8a030')
        limb((-.03, 0, 0), (.17, 0, 0), .022, 'd8a030', o, line=.01)
        for x in (.1, .16):
            box((x, 0, -.045), (.03, .035, .07), 'd8a030', o, line=.008)
    elif name == 'chain':
        for i in range(9):
            _ring(o, i * .075, 0, -.02 * math.sin(i * .5), .045, .012, '9aa0b0', 'y' if i % 2 else 'z')
    elif name == 'sandal':
        ball((0, 0, .03), (.11, .21, .03), '2f6fd0', o)
        stroke([(-.09, .02, .05), (0, -.09, .1), (.09, .02, .05)], .018, 'ffd23f', o)
    elif name == 'cycle':
        for x in (-.55, .55):
            _ring(o, x, 0, .33, .31, .035, '1b1233')
            for a in range(4):
                stroke([(x - .3 * math.cos(a * math.pi / 4), 0, .33 - .3 * math.sin(a * math.pi / 4)), (x + .3 * math.cos(a * math.pi / 4), 0, .33 + .3 * math.sin(a * math.pi / 4))], .006, '9aa0b0', o)
        for a, b in (((-.55, 0, .33), (-.1, 0, .33)), ((-.1, 0, .33), (-.25, 0, .75)), ((-.25, 0, .75), (-.55, 0, .33)), ((-.25, 0, .72), (.38, 0, .72)), ((-.1, 0, .33), (.38, 0, .72)), ((.55, 0, .33), (.34, 0, .98))):
            limb(a, b, .028, '2e8a57', o, line=.012)
        box((-.27, 0, .8), (.24, .14, .07), '3a2430', o)
        limb((.34, -.22, .98), (.34, .22, .98), .022, '444a66', o, line=.01)
    elif name == 'glass':
        limb((0, 0, 0), (0, 0, .2), .07, 'bfe6ff', o, line=.012)
    elif name == 'shards':
        random.seed(3)
        for _ in range(14):
            box((random.uniform(-.3, .3), random.uniform(-.25, .2), .02), (random.uniform(.03, .09), random.uniform(.02, .06), .012), 'dff4ff', o, line=.008, bevel=0, rot=(0, 0, random.uniform(0, 3)))
    elif name == 'brush':
        limb((0, 0, 0), (0, -.02, .3), .022, '2f9fd0', o, line=.008)
        box((0, -.035, .3), (.05, .05, .09), 'ffffff', o, line=.008)
    elif name == 'ladle':
        limb((0, 0, 0), (0, -.25, .12), .02, '9aa0b0', o, line=.008)
        ball((0, -.3, .13), (.09, .08, .025), '9aa0b0', o)
    elif name == 'broom':
        limb((0, 0, .25), (0, -.25, -.45), .025, '8a5a36', o, line=.008)
        for i in range(9):
            stroke([(0, -.25, -.45), ((i - 4) * .05, -.34, -.68)], .012, 'c9a23a', o)
    elif name == 'stick':
        limb((0, 0, 0), (0, -.06, .3), .014, '444a66', o, line=.008)
        box((0, -.08, .4), (.2, .03, .3), '14101f', o)
        box((0, -.062, .4), (.16, .008, .25), '7fd8ff', o, line=0, flat=True, bevel=0)
    elif name == 'phone':
        box((0, 0, .06), (.15, .03, .27), '14101f', o)
        box((0, -.02, .06), (.12, .008, .22), '7fd8ff', o, line=0, flat=True, bevel=0)
    elif name == 'torch':
        limb((0, 0, 0), (.3, 0, 0), .06, '444a66', o)
        ball((.33, 0, 0), (.04, .08, .08), 'fff6b0', o, flat=True)
        ball((.75, 0, -.07), (.4, .2, .012), 'ffefa0', o, line=0, flat=True)
    elif name == 'sack':
        ball((0, 0, -.2), (.26, .2, .3), 'b89a68', o)
        limb((0, 0, .02), (0, 0, .16), .05, 'b89a68', o)
    elif name == 'bananas':
        limb((0, 0, .1), (0, 0, -.3), .035, '5a7a2a', o)
        for i in range(12):
            a = i * 1.7
            stroke([(0, 0, -.03 * (i % 6)), (.14 * math.cos(a), .14 * math.sin(a), -.1 - .03 * (i % 6)), (.19 * math.cos(a), .19 * math.sin(a), .02 - .03 * (i % 6))], .038, 'f5d030', o)
    elif name == 'cloth':
        box((0, 0, 0), (.36, .06, .11), 'dff4ff', o, line=.012)
    elif name == 'watch':
        face_disc(o, 0, 0, 0, .12)
    elif name == 'steps_wet':
        for i in range(8):
            x, y = .25 * (-1) ** i, -2.0 + i * .34
            ball((x, y, .125 if y > .25 else .008), (.085, .14, .006), '1c2a55', o, line=0, flat=True)
    elif name == 'pocketboat':
        ball((0, 0, 0), (.1, .05, .05), 'd8282f', o)
        box((.02, -.01, .09), (.07, .012, .08), 'ffffff', o, line=.008, bevel=0)
    elif name == 'blanket':
        ball((0, 0, .02), (.62, .56, .62), '5a7fc4', o)
        ball((0, 0, -.55), (.8, .5, .4), '5a7fc4', o)
        for x in (-.42, -.2, .2, .42):
            stroke([(x * .3, -.3, .6), (x * .8, -.56, .25), (x, -.56, -.2), (x * 1.3, -.46, -.6)], .03, '4a6aaa', o)
        ball((0, -.54, .06), (.3, .05, .17), '141022', o, line=.02, flat=True)
        for x in (-.11, .11):
            ball((x, -.6, .07), (.065, .02, .08), 'ffffff', o, line=0, flat=True)
            ball((x + .02, -.625, .06), (.03, .012, .038), '1b1233', o, line=0, flat=True)
    elif name == 'drawer':
        box((0, 0, .3), (.8, .6, .6), '7a4a2c', o)
        box((.12, -.05, .64), (.8, .56, .1), '8a5a36', o)
        box((.14, -.08, .71), (.2, .32, .04), '14101f', o)
        box((.14, -.08, .735), (.16, .26, .012), '7fd8ff', o, line=0, flat=True, bevel=0)
        ball((.55, -.05, .62), (.03, .06, .03), 'f5c542', o)
    elif name == 'stone':
        ball((0, 0, .03), (.3, .24, .09), '8d8a9a', o)
    elif name == 'tawa':
        box((0, 0, -.14), (.62, .5, .24), '55505c', o)
        ball((0, 0, 0), (.3, .26, .03), '23202f', o)
        ball((0, 0, .035), (.23, .2, .012), 'e8b45a', o, line=.008)
    elif name == 'rope':
        stroke([(0, 0, 0), (.08, -.02, -.25), (.02, -.03, -.55), (.16, -.04, -.68)], .022, '8a6a3a', o)
        _ring(o, .24, -.04, -.68, .09, .022, '8a6a3a')
    elif name == 'door':
        box((-.87, 0, 1.25), (1.72, .09, 2.42), '7a4a2c', o)
        for z in (.7, 1.75):
            box((-.87, -.06, z), (1.3, .03, .8), '8a5a36', o, line=.012)
        ball((-1.55, -.09, 1.2), (.06, .04, .06), 'f5c542', o)
    elif name == 'splash':
        random.seed(17)
        for _ in range(40):
            a, r = random.uniform(0, math.tau), random.uniform(.05, .9)
            ball((r * math.cos(a), r * .4 * math.sin(a), random.uniform(0, 1.2) * (1.1 - r)), (.045, .045, .09), 'dff4ff', o, line=0, flat=True)
        for r in (.6, 1.1, 1.6):
            _ring(o, 0, 0, .02, r, .025, 'bfe0ee', 'z')
    elif name == 'shutter':
        box((0, 0, 0), (1.02, .06, .92), '7a4a2c', o, line=.02)
        box((0, -.04, 0), (.04, .02, .9), '5a3420', o, line=0)
    elif name == 'bulge':
        ball((0, 0, 0), (.12, .09, .1), 'e05a6d', o)
    return o


# ---------- build the world ----------
beats, TOTAL = TL.build()
names = []
for b in beats:
    if not b['card'] and b['set'] not in names:
        names.append(b['set'])
SETS = {n: make_set2(n, i) for i, n in enumerate(names)}
CH = {k: Human(k) for k in ('appu', 'amma', 'gran', 'neethu', 'mash', 'suresh', 'maniyan', 'chaya')}
CH['dog'] = Dog()
CH['dog2'] = Dog('6a6478', 'd8d2e4', '3a3450', False)
CH['cat'] = Cat()
CH['rooster'] = Rooster()
for k in ('neethu', 'mash', 'suresh'):
    s = {'neethu': .93, 'mash': 1.07, 'suresh': 1.12}[k]
    CH[k].root.scale = (s, s, s)


def pose_rooster(c, p, prev, beat, t, origin, talking):
    p = stage(p, t)[0]
    pos, moving = position(p, t, beat['dur'], ease(t / (beat['dur'] * .92)))
    flap = p.get('fly')
    z = abs(math.sin(t * 9)) * .35 if flap else 0
    c.root.location = origin + pos + Vector((0, 0, z))
    c.root.rotation_euler = (math.sin(t * 14) * .2 if flap else 0, 0, p['yaw'])


POSE = {k: pose_human for k in ('appu', 'amma', 'gran', 'neethu', 'mash', 'suresh', 'maniyan', 'chaya')}
POSE.update(dog=pose_dog, dog2=pose_dog, cat=pose_cat, rooster=pose_rooster)
PROPS = {}
for b in beats:
    for i, pr in enumerate(b['props']):
        PROPS.setdefault((pr['name'], i), None)
for k in PROPS:
    PROPS[k] = make_prop(k[0])

# rain
rain = empty()
random.seed(5)
drops = []
for i in range(230):
    x, y, z = random.uniform(-6, 6), random.uniform(-3, 2.2), random.uniform(0, 4.5)
    d = box((x, y, z), (.009, .009, random.uniform(.14, .26)), 'b8d4f0', rain, line=0, bevel=0, flat=True, rot=(0, .12, 0))
    drops.append((d, x, y, z))
world = bpy.data.worlds.new('w')
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
cam = bpy.data.cameras.new('cam')
co = bpy.data.objects.new('cam', cam)
sc.collection.objects.link(co)
sc.camera = co
cam.dof.use_dof = True

HEAD_Z = {'appu': 1.5, 'amma': 1.6, 'gran': 1.47, 'neethu': 1.4, 'mash': 1.66, 'suresh': 1.72, 'maniyan': 1.6, 'chaya': 1.55,
          'dog': .9, 'dog2': .9, 'cat': .5, 'rooster': .55}


def place(name, p, k, t, dur):
    p = stage(p, t)[0]
    pos = position(p, t, dur, k)[0]
    z = HEAD_Z[name]
    if p.get('sit'):
        z -= .3
    if p.get('crouch'):
        z -= .22
    if p.get('lie'):
        return pos + Vector((-.5, 0, .8))
    return pos + Vector((0, 0, z))


def camera_for(b, idx, t):
    """(position, target, lens, focus point, f-stop)."""
    kind = b['cam'][0]
    u = t / b['dur']
    side = 1 if idx % 2 else -1
    k = .5 + (ease(u) - .5) * .6

    def pt(n, tt):
        return place(n, b['chars'][n], k, tt, b['dur'])
    if kind == 'track':
        _, who, dist, lens, dz = b['cam']
        h = place(who, b['chars'][who], k, t, b['dur'])
        tgt = Vector((h.x, h.y, max(.8, h.z + dz)))
        return tgt + Vector((.25, -dist, .55)), tgt, lens, h, .8
    if kind == 'free':
        _, p0, t0, lens, p1, t1, fst = b['cam']
        e = ease(u)
        pos = Vector(p0).lerp(Vector(p1), e)
        tgt = Vector(t0).lerp(Vector(t1), e)
        return pos, tgt, lens, tgt, fst
    if kind == 'wide':
        cx, dist = b['cam'][1], b['cam'][2]
        tgt = Vector((cx, .2, 1.05))
        speaker = b['who'] if b['who'] in b['chars'] else next(iter(b['chars']), None)
        focus = pt(speaker, t) if speaker else tgt
        d = dist * (1.04 - .09 * u)
        return tgt + Vector((side * (.7 - .5 * u), -d, .75)), tgt, 45, focus, .9
    if kind == 'two':
        a, c = pt(b['cam'][1], 0), pt(b['cam'][2], 0)
        tgt = (a + c) / 2
        tgt.z = max(tgt.z - .15, .75)
        d = (3.2 + abs(a.x - c.x) * 1.3) * (1.03 - .08 * u)
        focus = pt(b['who'], t) if b['who'] in b['chars'] else tgt
        return tgt + Vector((side * .45, -d, .4)), tgt, 52, focus, .55
    what = b['cam'][1]
    h = pt(what, 0)
    p = b['chars'][what]
    off = max(-.45, min(.45, p['yaw'] * .55))
    if what in ('dog', 'dog2', 'cat', 'rooster'):
        d, lens, dz = (3.0 if kind == 'cu' else 4.0), 58, -.05
    else:
        d, lens, dz = (3.6 if kind == 'cu' else 5.0), 62, (-.12 if kind == 'cu' else -.35)
    tgt = h + Vector((0, 0, dz))
    d *= 1.04 - .1 * ease(u)
    pos = tgt + Vector((math.sin(off) * d + side * .12 * (u - .5), -math.cos(off) * d, .18))
    return pos, tgt, lens, h + Vector((0, -.3, 0)), .35


def set_frame(bi, f):
    b = beats[bi]
    t = f / FPS
    sname = b['set']
    origin = Vector((names.index(sname) * SPACING, 0, 0))
    for n, (o, extra) in SETS.items():
        show(o, n == sname)
    bg.inputs[0].default_value = (*srgb(SKY[sname]), 1)
    dark = 'night' in b['fx'] or sname in ('dam_night', 'room_night', 'yard_night', 'doorstep', 'dining_night')
    bg.inputs[1].default_value = 1.15 if dark else .68
    so.data.energy = 1.8 if dark else 2.4
    so.data.color = (.6, .7, 1) if dark else (1, .92, .8)
    prev = beats[bi - 1] if bi and beats[bi - 1]['set'] == sname and not beats[bi - 1]['card'] else None
    for name, c in CH.items():
        on = name in b['chars']
        show(c.root, on)
        if on:
            pp = prev['chars'].get(name) if prev else None
            p = b['chars'][name]
            POSE[name](c, p, pp, b, t, origin, b['who'] == name)
            if hasattr(c, 'shoes'):
                set_feet(c, stage(p, t)[0].get('barefoot'))
            if p.get('hopping'):
                c.root.location.z += abs(math.sin(t * 7)) * .12
            if p.get('shiver'):
                c.root.location.x += .012 * math.sin(t * 53)
            if p.get('sniff'):
                c.head.rotation_euler.x = .25 + .12 * math.sin(t * 15)
    used = set()
    bpy.context.view_layer.update()
    for i, pr in enumerate(b['props']):
        ob = PROPS[(pr['name'], i)]
        used.add((pr['name'], i))
        on = pr.get('after', 0) <= t / b['dur'] < pr.get('before', 2)
        show(ob, on)
        rot = Vector(pr.get('rot', (0, 0, 0)))
        sc_ = pr.get('scale', 1)
        if pr.get('swing'):
            a0, a1, s0, s1 = pr['swing']
            ob.location = origin + Vector(pr.get('pos', (0, 0, 0)))
            ob.rotation_euler = (0, 0, a0 + (a1 - a0) * ease((t / b['dur'] - s0) / max(.01, s1 - s0)))
        elif pr.get('hand'):
            who, side = pr['hand']
            m = CH[who].arms[side][2].matrix_world
            ob.location = m.translation + Vector(pr.get('pos', (0, -.02, 0)))
            ob.rotation_euler = (rot.x, rot.y, rot.z + CH[who].root.rotation_euler.z)
        elif pr.get('on'):
            who = pr['on']
            root = CH[who].body if hasattr(CH[who], 'body') else CH[who].root
            ob.location = root.matrix_world @ Vector(pr.get('pos', (0, 0, 0)))
            ob.rotation_euler = (rot.x, rot.y, rot.z + CH[who].root.rotation_euler.z)
        else:
            pos = Vector(pr.get('pos', (0, 0, 0)))
            if pr.get('to'):
                pos = pos.lerp(Vector(pr['to']), ease(t / (b['dur'] * .92)))
            ob.location = origin + pos
            if pr.get('spin'):
                rot.z += t * pr['spin']
            ob.rotation_euler = rot
        if pr.get('wiggle'):
            ob.rotation_euler.y += .25 * math.sin(t * 17)
            sc_ *= 1 + .08 * math.sin(t * 23)
        ob.scale = (sc_, sc_, sc_)
    for key, ob in PROPS.items():
        if key not in used:
            show(ob, False)
    extra = SETS[sname][1]
    if 'figure' in extra:
        show(extra['figure'], 'figure' in b['fx'])
    if 'dropped' in extra:
        show(extra['dropped'], 'dropped' in b['fx'])
    if 'bolt' in extra:
        on = any(x.startswith('flash@') and 0 <= t - float(x[6:]) * b['dur'] < .45 for x in b['fx'])
        show(extra['bolt'], on)
    if 'pots' in extra:
        for pot, home in extra['pots']:
            pot.location = home
    for crown in SWAY:
        crown.rotation_euler = (0, .09 * math.sin((b['t0'] + t) * (2.6 if 'rain' in b['fx'] else 1.3) + crown.location.x), 0)
    if 'clouds' in extra:
        extra['clouds'].location.x = ((b['t0'] + t) * .16) % 5 - 2.5
    raining = 'rain' in b['fx']
    show(rain, raining)
    if raining:
        rain.location = origin + Vector((0, -1.5 if sname == 'doorstep' else 0, 0))
        for d, x, y, z in drops:
            d.location = (x, y, (z - (b['t0'] + t) * 5.5) % 4.5)
    if 'ripple' in extra:
        s = 1 + .05 * math.sin((b['t0'] + t) * 6)
        extra['ripple'].scale = (s, s, 1)
        extra['ripple'].location = (.4 * (1 - s), -.1 * (1 - s), 0)
    pos, tgt, lens, focus, fstop = camera_for(b, bi, t)
    pos, tgt, focus = pos + origin, tgt + origin, focus + origin
    for x in b['fx']:
        if x.startswith('shake@'):
            at = float(x[6:]) * b['dur']
            if 0 <= t - at < .9:
                amp = .09 * (1 - (t - at) / .9)
                v = Vector((math.sin(t * 61) * amp, 0, math.cos(t * 47) * amp))
                pos += v
                tgt += v
    co.location = pos
    co.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
    cam.lens = lens
    cam.dof.focus_distance = (focus - pos).length
    cam.dof.aperture_fstop = fstop


sc.render.engine = 'CYCLES'
sc.cycles.samples = 8
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = .03
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.cycles.transparent_max_bounces = 48
sc.cycles.filter_width = 1.4
sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 93

sun = bpy.data.lights.new('sun', 'SUN')
sun.angle = .12
so = bpy.data.objects.new('sun', sun)
sc.collection.objects.link(so)
so.rotation_euler = (math.radians(48), 0, math.radians(-32))
index = [(bi, f) for bi, b in enumerate(beats) for f in range(b['n'])]
args = sys.argv[1:]
os.makedirs(os.path.join(HERE, 'frames'), exist_ok=True)
if args and args[0] == 'stills':
    todo = [int(a) for a in args[1:]]
    force = True
else:
    a, z, step = (int(args[0]), int(args[1]), int(args[2])) if len(args) > 2 else (0, len(index), 1)
    todo = range(a, min(z, len(index)), step)
    force = False
for g in todo:
    bi, f = index[g]
    path = os.path.join(HERE, 'frames', f'b{bi:03d}_{f:04d}.jpg')
    _l = beats[bi]['line']
    if _l is not None and _l != 48 and not force and not os.path.exists(os.path.join(HERE, '..', 'voice', f'{_l:03d}.wav')):
        continue
    if beats[bi]['card'] or (os.path.exists(path) and not force):
        continue
    set_frame(bi, f)
    sc.render.filepath = path + '.tmp.jpg'
    bpy.ops.render.render(write_still=True)
    os.replace(path + '.tmp.jpg', path)
    print('FRAME', g, flush=True)
