"""3D toon renderer. Usage: film.py <start> <end> [step]  |  film.py stills f1 f2 ..."""
import bpy, math, sys, os, random
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import timeline as TL

FPS = TL.FPS
# ---------- primitives (from the approved sample) ----------
exec(open(os.path.join(HERE, 'scene.py')).read().split('# ---------- Appu')[0].replace('FPS = 12\nSHOT = 48  # frames per shot (4 s)', ''))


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
             'thief': dict(skin='a96f4c', top='35304f', leg='3b6ea5', hair='14101f', h=1.12)}[kind]
        self.c = c
        self.root = empty()
        self.body = joint((0, 0, 0), self.root)
        skin = c['skin']
        skirt = kind in ('amma', 'gran', 'thief')
        self.hips = []
        for s in (-1, 1):
            h = joint((s * .15, 0, .52), self.body)
            seg(h, .46, .1, skin if kind == 'thief' else c['leg'])
            ball((0, -.07, -.47), (.11, .17, .07), '3a2430', h, line=.018)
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
}
HANDS = {  # (left, right) finger shapes
    'down': ('rest', 'rest'), 'phone': ('hold', 'hold'), 'shock': ('open', 'open'), 'raise': ('open', 'open'),
    'hips': ('hold', 'hold'), 'point': ('rest', 'one'), 'point_l': ('one', 'rest'), 'reach': ('open', 'open'),
    'hold': ('hold', 'hold'), 'cover': ('open', 'open'), 'plead': ('open', 'open'), 'explain': ('open', 'open'),
    'torch': ('rest', 'fist'), 'eat': ('rest', 'hold'), 'stir': ('rest', 'fist'), 'rub': ('open', 'open'),
    'five': ('hold', 'open'), 'one': ('rest', 'one'), 'two': ('rest', 'two'), 'three': ('rest', 'three'),
    'behind': ('rest', 'rest'), 'hug': ('open', 'open'), 'sneak': ('open', 'open'), 'bless': ('open', 'rest'), 'call': ('hold', 'open'),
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
    def __init__(self):
        fur, light = 'b9652f', 'f1d2a8'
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
            ball((s * .04, 0, -.17), (.1, .12, .24), '6e3418', e)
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


def pose_dog(d, p, prev, beat, t, origin, talking):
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


def palm(parent, x, y, h=2.6):
    limb((x, y, 0), (x + .15, y, h), .12, '5a3a26', parent)
    for i in range(9):
        a = i * math.tau / 9
        stroke([(x + .15, y - .05, h), (x + .15 + .6 * math.cos(a), y - .05, h + .15 + .4 * math.sin(a)),
                (x + .15 + 1.15 * math.cos(a), y - .05, h - .1 + .7 * math.sin(a))], .08, '2e8a57', parent)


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

# ---------- build the world ----------
beats, TOTAL = TL.build()
names = []
for b in beats:
    if b['set'] not in names:
        names.append(b['set'])
SETS = {n: make_set(n, i) for i, n in enumerate(names)}
CH = {'appu': Human('appu'), 'amma': Human('amma'), 'gran': Human('gran'), 'thief': Human('thief'), 'dog': Dog(), 'cat': Cat()}
POSE = {'appu': pose_human, 'amma': pose_human, 'gran': pose_human, 'thief': pose_human, 'dog': pose_dog, 'cat': pose_cat}

cloth = []
for width, col, lift in ((1.0, '3b6ea5', 0), (.1, 'e9e4f5', .45), (.1, 'e9e4f5', -.45)):
    me = bpy.data.meshes.new('cloth')
    n = 9
    me.from_pydata([(i * .1, 0, j * .1) for i in range(n) for j in range(2)], [],
                   [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)])
    ob = bpy.data.objects.new('cloth', me)
    ob.data.materials.append(toon(col, True))
    sc.collection.objects.link(ob)
    cloth.append((ob, width, lift))


def drape(t):
    bpy.context.view_layer.update()
    hip = CH['thief'].torso.matrix_world @ Vector((-.12, -.3, -.08))
    mouth = CH['dog'].mouth.matrix_world.translation + Vector((0, -.06, 0))
    for ob, width, lift in cloth:
        n = len(ob.data.vertices) // 2
        for i in range(n):
            u = i / (n - 1)
            c = hip.lerp(mouth, u)
            c.z -= .09 * math.sin(u * math.pi) - .015 * math.sin(u * 9 + t * 13)
            half = (.2 * (1 - u) + .05 * u)
            mid = c.z + lift * half
            front = c.y - (.004 if width < 1 else 0)
            ob.data.vertices[2 * i].co = (c.x, front, mid - half * width)
            ob.data.vertices[2 * i + 1].co = (c.x, front, mid + half * width)
        ob.data.update()


# rain
rain = empty()
random.seed(5)
drops = []
for i in range(230):
    x, y, z = random.uniform(-6, 6), random.uniform(-3, 2.2), random.uniform(0, 4.5)
    d = box((x, y, z), (.009, .009, random.uniform(.14, .26)), 'b8d4f0', rain, line=0, bevel=0, flat=True, rot=(0, .12, 0))
    drops.append((d, x, y, z))
# sparkles
spark = empty()
sparks = [ball((0, 0, 0), (.05, .02, .05), 'fff6a0', spark, line=0, flat=True) for _ in range(10)]

world = bpy.data.worlds.new('w')
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']

cam = bpy.data.cameras.new('cam')
co = bpy.data.objects.new('cam', cam)
sc.collection.objects.link(co)
sc.camera = co
cam.dof.use_dof = True

HEAD_Z = {'appu': 1.5, 'amma': 1.6, 'gran': 1.47, 'thief': 1.66, 'dog': .9, 'cat': .5}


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


def point_of(b, what, k, t):
    if what in b['chars']:
        return place(what, b['chars'][what], k, t, b['dur'])
    if what == 'dogwin':
        return place('dog', b['chars']['dog'], k, t, b['dur'])
    if what == 'ricebin':
        return Vector((-1.45, 1.25, .75))
    if what == 'pots':
        return Vector((.2, 1.25, .7))
    raise KeyError(what + str(b['cam']))


def camera_for(b, idx, t):
    """Returns (position, target, lens, focus point, f-stop)."""
    kind = b['cam'][0]
    u = t / b['dur']
    side = 1 if idx % 2 else -1
    # aim at where the subject is half way, and follow walkers gently
    k = .5 + (ease(u) - .5) * .6
    if kind == 'wide':
        cx, dist = b['cam'][1], b['cam'][2]
        tgt = Vector((cx, .2, 1.05))
        speaker = b['who'] if b['who'] in b['chars'] else next(iter(b['chars']), None)
        focus = place(speaker, b['chars'][speaker], k, t, b['dur']) if speaker else tgt
        d = dist * (1.04 - .09 * u)
        pos = tgt + Vector((side * (.7 - .5 * u), -d, .75))
        return pos, tgt, 45, focus, .9
    if kind == 'two':
        a, c = point_of(b, b['cam'][1], k, 0), point_of(b, b['cam'][2], k, 0)
        tgt = (a + c) / 2
        tgt.z = max(tgt.z - .15, .75)
        span = abs(a.x - c.x)
        d = 2.9 + span * 1.25
        d *= 1.03 - .08 * u
        pos = tgt + Vector((side * .45, -d, .4))
        focus = point_of(b, b['who'], k, t) if b['who'] in b['chars'] else tgt
        return pos, tgt, 52, focus, .55
    what = b['cam'][1]
    h = point_of(b, what, k, 0)
    p = b['chars'].get('dog' if what == 'dogwin' else what)
    yaw = p['yaw'] if p else 0
    off = max(-.45, min(.45, yaw * .55))
    if what in ('dog', 'dogwin', 'cat'):
        d, lens, dz = (2.9 if kind == 'cu' else 3.9), 58, -.05
    else:
        d, lens, dz = (3.5 if kind == 'cu' else 5.0), 62, (-.12 if kind == 'cu' else -.35)
    if what == 'ricebin':
        d, dz = 3.4, .0
    tgt = h + Vector((0, 0, dz))
    d *= 1.04 - .1 * ease(u)
    if what == 'ricebin':
        off = .6
    pos = tgt + Vector((math.sin(off) * d + side * .12 * (u - .5), -math.cos(off) * d, .18 if what != 'ricebin' else .9))
    return pos, tgt, lens, h + Vector((0, -.3, 0)), .35


def set_frame(bi, f):
    b = beats[bi]
    t = f / FPS
    sname = b['set']
    origin = Vector((names.index(sname) * SPACING, 0, 0))
    for n, (o, extra) in SETS.items():
        show(o, n == sname)
    bg.inputs[0].default_value = (*srgb(SKY[sname]), 1)
    prev = beats[bi - 1] if bi and beats[bi - 1]['set'] == sname else None
    for name, c in CH.items():
        on = name in b['chars']
        show(c.root, on)
        if on:
            pp = prev['chars'].get(name) if prev else None
            POSE[name](c, b['chars'][name], pp, b, t, origin, b['who'] == name)
    extra = SETS[sname][1]
    biting = 'bite' in b['fx']
    for ob, *_ in cloth:
        ob.hide_render = not biting
    if biting:
        drape(b['t0'] + t)
    if 'dropped' in extra:
        show(extra['dropped'], 'dropped' in b['fx'])
    if 'bolt' in extra:
        on = any(x.startswith('flash@') and 0 <= t - float(x[6:]) * b['dur'] < .45 for x in b['fx'])
        show(extra['bolt'], on)
    if 'eyes2' in extra:
        show(extra['eyes2'], 'eyes2' in b['fx'] and t > b['pre'] + .6 and int(t * 12) % 30 > 1)
    raining = 'rain' in b['fx']
    show(rain, raining)
    if raining:
        rain.location = origin
        for d, x, y, z in drops:
            d.location = (x, y, (z - (b['t0'] + t) * 5.5) % 4.5)
    if 'ripple' in extra:
        s = 1 + .05 * math.sin((b['t0'] + t) * 6)
        extra['ripple'].scale = (s, s, 1)
        extra['ripple'].location = (.4 * (1 - s), -.1 * (1 - s), 0)
    if 'pots' in extra:
        fell = -1
        for j, x in enumerate(beats):
            if x.get('crash'):
                fell = j
        for i, (pot, home) in enumerate(extra['pots']):
            random.seed(40 + i)
            vx, vy, spin = random.uniform(-1.6, 1.4), random.uniform(-1.6, -.2), random.uniform(-9, 9)
            tt = -1 if bi < fell or fell < 0 else (t - .1 if bi == fell else 9)
            if tt <= 0:
                pot.location, pot.rotation_euler = home, (0, 0, 0)
                continue
            vz = random.uniform(1.0, 3.2)
            tg = (vz + math.sqrt(vz * vz + 2 * 9.8 * max(0, home.z - .15))) / 9.8
            q = min(tt, tg)
            pot.location = (home.x + vx * q, home.y + vy * q, max(.13, home.z + vz * q - 4.9 * q * q))
            pot.rotation_euler = (spin * q * .4, spin * q * .3, 0)
    show(spark, 'sparkle' in b['fx'])
    if 'sparkle' in b['fx']:
        spark.location = origin + extra.get('snacks', Vector((0, 0, 1)))
        for i, s in enumerate(sparks):
            a = i * 2.4 + t * 2
            s.location = (math.cos(a) * (.25 + .18 * (i % 3)), -.3, .15 + .5 * ((i * .37 + t * .5) % 1))
            v = .5 + .5 * math.sin(t * 9 + i)
            s.scale = (v, v, v)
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
sc.cycles.samples = 12
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = .03
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 2
sc.cycles.transparent_max_bounces = 48
sc.cycles.filter_width = 1.3
sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 93

index = [(bi, f) for bi, b in enumerate(beats) for f in range(b['n'])]
args = sys.argv[1:]
os.makedirs(os.path.join(HERE, 'frames'), exist_ok=True)
if args and args[0] == 'stills':
    todo = [int(a) for a in args[1:]]
    force = True
else:
    a, z = (int(args[0]), int(args[1])) if args else (0, len(index))
    todo = range(a, min(z, len(index)))
    force = False
for g in todo:
    path = os.path.join(HERE, 'frames', f'{g:05d}.jpg')
    if os.path.exists(path) and not force:
        continue
    bi, f = index[g]
    set_frame(bi, f)
    sc.render.filepath = path + '.tmp.jpg'
    bpy.ops.render.render(write_still=True)
    os.replace(path + '.tmp.jpg', path)
    print('FRAME', g, flush=True)
