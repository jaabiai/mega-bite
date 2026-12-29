src = open('film.py').read()
head = src[:src.index('# ---------- places ----------')]
places = src[src.index('# ---------- places ----------'):src.index('# ---------- build the world ----------')]
def sub(old, new):
    global head
    assert old in head, old[:70]
    head = head.replace(old, new, 1)

sub("import timeline as TL", "import ep1 as TL")
# ---- more people
sub("""             'thief': dict(skin='a96f4c', top='35304f', leg='3b6ea5', hair='14101f', h=1.12)}[kind]""",
"""             'thief': dict(skin='a96f4c', top='35304f', leg='3b6ea5', hair='14101f', h=1.12),
             'neethu': dict(skin='cd9066', top='e8578a', leg='5b4a9c', hair='1d1426', h=.95),
             'mash': dict(skin='b37b52', top='eef2ff', leg='e9dfc4', hair='c9c6d4', h=1.1),
             'suresh': dict(skin='b97f55', top='5d86b0', leg='44485a', hair='1d1426', h=1.15),
             'maniyan': dict(skin='a96f4c', top='6b8f4e', leg='8a4a6a', hair='14101f', h=1.08),
             'chaya': dict(skin='a5714c', top='d8d2c0', leg='7a5a3a', hair='55505c', h=1.05)}[kind]""")
sub("skirt = kind in ('amma', 'gran', 'thief')", "skirt = kind in ('amma', 'gran', 'thief', 'neethu', 'mash', 'maniyan', 'chaya')")
sub("seg(h, .46, .1, skin if kind == 'thief' else c['leg'])", "seg(h, .46, .1, skin if kind in ('thief', 'maniyan', 'chaya', 'neethu') else c['leg'])")
sub("""        if kind == 'thief':
            self._cone((0, 0, -.14)""", """        if kind == 'neethu':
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
            self._cone((0, 0, -.14)""")
sub("""    def reach(self, arm, target):""", """    def _hair_neethu(self, head, hair):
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

    def reach(self, arm, target):""")
sub("""    'shrug': ((-.66, -.28, .36), (.66, -.28, .36)),
}""", """    'shrug': ((-.66, -.28, .36), (.66, -.28, .36)),
    'ear': ((-.45, -.08, -.02), (.43, -.3, .95)),
    'selfie': ((-.45, -.08, -.02), (.62, -.5, .82)),
    'broom': ((-.12, -.5, .3), (.22, -.45, .1)),
    'sackhold': ((-.45, -.08, -.02), (.38, -.2, .72)),
    'bars': ((-.3, -.62, .25), (.3, -.62, .25)),
    'chin': ((-.35, -.3, .2), (.08, -.55, .62)),
    'offer': ((-.45, -.08, -.02), (.28, -.66, .3)),
    'both_up': ((-.3, -.5, .65), (.3, -.5, .65)),
}""")
sub("""    'umbrella': ('hold', 'fist'), 'shush'""", """    'ear': ('rest', 'hold'), 'selfie': ('rest', 'fist'), 'broom': ('fist', 'fist'), 'sackhold': ('rest', 'fist'),
    'bars': ('fist', 'fist'), 'chin': ('hold', 'hold'), 'offer': ('rest', 'open'), 'both_up': ('open', 'open'),
    'umbrella': ('hold', 'fist'), 'shush'""")
sub("""    if arm == 'sneak':""", """    if p.get('ride'):
        z += .12
    if arm == 'sneak':""")
sub("""        if p.get('sit'):
            sw = -1.45""", """        if p.get('sit'):
            sw = -1.45
        if p.get('ride'):
            sw = -1.0 + .45 * math.sin(t * 7 + i * math.pi)""")
sub("""        if arm == 'eat' and i == 1:""", """        if arm == 'broom':
            tgt.x += .16 * math.sin(t * 4)
        if arm == 'eat' and i == 1:""")
sub("""def pose_dog(d, p, prev, beat, t, origin, talking):""", """def pose_dog(d, p, prev, beat, t, origin, talking):
    if p.get('run'):
        p = dict(p)""")
# ---- dog colours and collar
sub("""class Dog:
    def __init__(self):
        fur, light = 'b9652f', 'f1d2a8'""", """class Dog:
    def __init__(self, fur='b9652f', light='f1d2a8', ear='6e3418', collar=True):""")
sub("ball((s * .04, 0, -.17), (.1, .12, .24), '6e3418', e)", "ball((s * .04, 0, -.17), (.1, .12, .24), ear, e)")
sub("""        self.food = ball((0, -.47, -.17), (.11, .09, .085), '8a4a1f', H)
""", """        self.food = ball((0, -.47, -.17), (.11, .09, .085), '8a4a1f', H)
        if collar:
            stroke([(.23 * math.cos(a), -.14 + .2 * math.sin(a), .69) for a in [i * math.tau / 24 for i in range(25)]], .035, 'd8404f', self.body)
            ball((0, -.37, .66), (.05, .03, .055), 'ffd23f', self.body)
""")
head = head.replace("h.kind == 'thief'", "h.kind == 'thief'")
open('ep1/film.py', 'w').write(head + places + open('world.py').read())
print('ok')

# ----- later patches: a bare foot after the theft, and palm crowns that sway -----
s = open('ep1/film.py').read()
def patch(a, b):
    global s
    assert a in s, a[:60]
    s = s.replace(a, b, 1)
patch("ball((0, -.07, -.47), (.11, .17, .07), '3a2430', h, line=.018)",
      "self.__dict__.setdefault('shoes', []).append(ball((0, -.07, -.47), (.11, .17, .07), '3a2430', h, line=.018))\n            self.__dict__.setdefault('bare', []).append(ball((0, -.06, -.47), (.085, .14, .05), skin, h, line=.015))")
patch("def pose_human(", "def set_feet(h, bare):\n    for k, (shoe, foot) in enumerate(zip(h.shoes, h.bare)):\n        show(shoe, not (bare and k == 0))\n        show(foot, bool(bare and k == 0))\n\n\ndef pose_human(")
patch("            POSE[name](c, p, pp, b, t, origin, b['who'] == name)\n", "            POSE[name](c, p, pp, b, t, origin, b['who'] == name)\n            if hasattr(c, 'shoes'):\n                set_feet(c, stage(p, t)[0].get('barefoot'))\n")
patch("def palm(parent, x, y, h=2.6):\n    limb((x, y, 0), (x + .15, y, h), .12, '5a3a26', parent)\n",
      "SWAY = []\n\n\ndef palm(parent, x, y, h=2.6):\n    limb((x, y, 0), (x + .15, y, h), .12, '5a3a26', parent)\n    crown = empty((x + .15, y, h), parent)\n    SWAY.append(crown)\n")
patch("""        stroke([(x + .15, y - .05, h), (x + .15 + .6 * math.cos(a), y - .05, h + .15 + .4 * math.sin(a)),
                (x + .15 + 1.15 * math.cos(a), y - .05, h - .1 + .7 * math.sin(a))], .08, '2e8a57', parent)""",
      """        stroke([(0, -.05, 0), (.6 * math.cos(a), -.05, .15 + .4 * math.sin(a)),
                (1.15 * math.cos(a), -.05, -.1 + .7 * math.sin(a))], .08, '2e8a57', crown)""")
open('ep1/film.py', 'w').write(s)
