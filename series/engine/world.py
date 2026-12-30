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
    prev = beats[bi - 1] if bi and beats[bi - 1]['set'] == sname and not beats[bi - 1]['card'] else None
    for name, c in CH.items():
        on = name in b['chars']
        show(c.root, on)
        if on:
            pp = prev['chars'].get(name) if prev else None
            p = b['chars'][name]
            POSE[name](c, p, pp, b, t, origin, b['who'] == name)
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
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 2
sc.cycles.transparent_max_bounces = 48
sc.cycles.filter_width = 1.4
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
    a, z, step = (int(args[0]), int(args[1]), int(args[2])) if len(args) > 2 else (0, len(index), 1)
    todo = range(a, min(z, len(index)), step)
    force = False
for g in todo:
    bi, f = index[g]
    path = os.path.join(HERE, 'frames', f'b{bi:03d}_{f:04d}.jpg')
    if beats[bi]['card'] or (os.path.exists(path) and not force):
        continue
    set_frame(bi, f)
    sc.render.filepath = path + '.tmp.jpg'
    bpy.ops.render.render(write_still=True)
    os.replace(path + '.tmp.jpg', path)
    print('FRAME', g, flush=True)
