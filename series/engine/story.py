W = ['rain']
# ===== 1. the dam, ten years ago =====
B('dam_night', F((-3.0, -30, 1.5), (0, 0, -2.2), 40, (-1.5, -22, .8), (-1.5, 0, -1.4), 16), 111, pre=1.2, post=1.2, fx=W + ['night', 'fadein'],
  suresh=P(-7.0, -.35, 0, 1.57, 'scared', 'torch', to=(-2.0, -.35, 0)), props=[Q('torch', (0, 0, -.02), hand=('suresh', 1), rot=(0, 0, -1.57), scale=.9)],
  tags=[('place', 'പത്തു വർഷം മുമ്പ്\nകരിമ്പാറ ഡാം', {'at': .2})], sfx=[('thunder', .3, .7)])
B('dam_night', ('track', 'suresh', 6.5, 50, -.5), None, 3.2, fx=W + ['night'],
  suresh=P(-5.0, -.35, 0, 1.57, 'scared', 'torch', to=(.4, -.35, 0), then=[(.72, dict(hz=2.2))]), props=[Q('torch', (0, 0, -.02), hand=('suresh', 1), rot=(0, 0, -1.57), scale=.8)],
  sfx=[('steps', 0, 1.0)])
B('dam_night', F((.4, -4.2, 1.15), (.4, -.35, 1.05), 70, (.4, -3.7, 1.1), (.4, -.35, 1.05), 2.5), None, 2.4, fx=W + ['night'],
  suresh=P(.4, -.35, 0, 0, 'scared', 'down'), props=[Q('pocketboat', (.16, -.31, .99), on='suresh')], sfx=[('thunder2', .6, .5)])
C('watch', 2.6, sfx=[('tick', 0, .7)])
B('dam_night', F((-3.4, -2.3, 2.2), (.5, -.3, 1.45), 50, (-2.7, -1.9, 2.1), (.5, -.3, 1.5), 2), 0, fx=W + ['night'], post=.6,
  suresh=P(.4, -.35, 0, 1.75, 'scared', 'ear'), props=[Q('phone', (0, -.02, -.05), hand=('suresh', 1))], tags=[('name', 'അജ്ഞാതൻ (ഫോണിൽ)')])
B('dam_night', F((.4, -9, 1.6), (.4, 0, .6), 45, (.4, -8, 1.5), (.4, 0, .5), 3), None, 2.8, fx=W + ['night', 'flash@0', 'shake@0'],
  suresh=P(.4, -.2, 0, 3.14, 'scared', 'both_up', then=[(.45, dict(hz=.5))]), sfx=[('thunder', 0, 1.0), ('splash', 'at:.8', 1.0)])
B('dam_night', F((1.4, -1.6, 4.2), (.4, 3.4, -1.55), 42, (1.0, -1.1, 3.8), (.4, 3.4, -1.55), 3), None, 3.0, fx=W + ['night'],
  props=[Q('splash', (.4, 3.4, -1.55), scale=1.4)], sfx=[('splash', 0, .8)])
B('dam_night', F((-2.6, -4.4, 3.0), (.5, -.5, .1), 48, (-2.0, -3.6, 2.4), (.6, -.55, .1), 3), 112, pre=1.2, post=1.0, fx=W + ['night'],
  props=[Q('torch', (.2, -.5, .1), spin=2.4, scale=.6), Q('boat', (1.05, -.8, .0), rot=(0, 0, .5))], sfx=[('howl', 2.4, .5)])
C('title', 3.2, sfx=[('boom', 0, .9)])

# ===== 2. the village =====
B('village', F((0, -9, 11), (0, 12, 0), 32, (0, -6, 5.5), (0, 10, 1), 8), 1, pre=1.0, post=.6, fx=['fadein'])
C('underwater', None, 2, post=.6)
B('teashop', F((3.5, -8.5, 3.0), (-1.0, 1.0, 1.1), 40, (1.2, -7.0, 2.2), (-1.8, 1.2, 1.2), 2.5), 3, post=.7,
  chaya=P(-2.6, 1.0, 0, 0, 'happy', 'explain'), gran=P(.6, .2, 0, -1.2, 'happy', 'down', to=(-.4, .5, 0)), props=[Q('bananas', (-1.55, 1.15, 2.1))])

# ===== 3. home =====
B('home_room', ('wide', 0, 5.4), None, 2.2, appu=P(-.3, 0, 0, 0, 'neutral', 'phone', lie=True))
B('kitchen', ('med', 'amma'), 4, amma=P(0, 0, 0, -.7, 'neutral', 'call'), props=[Q('ladle', (0, 0, 0), hand=('amma', 0)), Q('tawa', (-1.05, -.45, .8))])
B('home_room', ('med', 'appu'), 5, appu=P(-.3, 0, 0, .15, 'bored', 'phone', sit=True))
B('home_room', ('two', 'appu', 'amma'), 6, appu=P(-.9, 0, 0, .7, 'neutral', 'phone', sit=True, then=[(.55, dict(emo='surprised', hz=.4))]),
  amma=P(2.4, .1, 0, -1.0, 'suspicious', 'offer', to=(.7, -.1, 0)), props=[Q('brush', (0, -.03, -.03), hand=('amma', 1))], sfx=[('steps', 0, .35)])
B('home_room', ('cu', 'appu'), 7, appu=P(-.9, 0, 0, .7, 'innocent', 'chin', sit=True, hz=.3))
B('home_room', ('med', 'appu'), 8, appu=P(-.3, 0, 0, .1, 'neutral', 'phone', sit=True, then=[('ഫോണില്ലാതെ', dict(emo='happy')), ('ചാർജിലിട്ട', dict(emo='sleepy'))]))
B('dining', F((-.3, -5.2, 2.2), (-.5, .4, 1.35), 50, (-.4, -4.8, 2.1), (-.7, .6, 1.45), 3), None, 2.6,
  appu=P(-.5, .55, 0, -.2, 'neutral', 'down', sit=True, then=[(.45, dict(hz=-.6, look=(-1, 1)))]), amma=P(1.55, .35, 0, -.5, 'happy', 'stir'), props=[Q('ladle', (0, 0, 0), hand=('amma', 1))])
B('dining', F((-1.15, -1.3, 2.1), (-1.15, 1.7, 2.15), 75, (-1.15, -.7, 2.15), (-1.15, 1.7, 2.18), 1.2), None, 2.0)
B('dining', ('med', 'appu'), 9, appu=P(-.5, .55, 0, .9, 'neutral', 'offer', sit=True, then=[('അച്ഛന്റെ', dict(hz=-.1))]))
B('dining', ('med', 'amma'), 10, pre=1.1, amma=P(1.55, .35, 0, -.8, 'happy', 'stir', then=[(.15, dict(arm='chin', emo='surprised')), (.5, dict(emo='sad', hz=.45))]), props=[Q('ladle', (0, 0, 0), hand=('amma', 1))], sfx=[('heartbeat', .2, .6)])
B('dining', ('cu', 'appu'), 11, appu=P(-.5, .55, 0, .9, 'sad', 'shrug', sit=True, then=[('പത്ത്', dict(emo='angry')), ('എന്ത് ജോലി', dict(arm='explain'))]))
B('dining', ('two', 'appu', 'amma'), 12, appu=P(-.5, .55, 0, .9, 'angry', 'down', sit=True), amma=P(1.55, .35, 0, -1.0, 'sad', 'point_l'))
B('dining', ('med', 'appu'), 13, appu=P(-.5, .55, 0, .2, 'bored', 'chin', sit=True, hz=-.35))
B('dining', F((-.6, -4.4, 2.0), (-1.9, .8, 1.2), 55, (-1.0, -3.8, 1.8), (-2.2, .9, 1.15), 2), None, 2.4,
  amma=P(1.0, .6, 0, -1.6, 'sad', 'down', to=(-1.9, .95, 0), then=[(.75, dict(yaw=3.0, arm='offer'))]), sfx=[('steps', 0, .3)])
B('dining', F((-.2, -2.6, 1.7), (-2.0, .95, .95), 65, (-.6, -2.0, 1.55), (-2.1, .95, .95), 1.6), None, 2.4,
  amma=P(-1.9, .95, 0, -1.3, 'scared', 'offer'), props=[Q('key', (-.03, -.06, -.02), hand=('amma', 1), rot=(0, 1.3, 0))], sfx=[('keys', .5, .7)])

# ===== 4. the neighbour =====
B('yard', ('track', 'appu', 6.2, 45, -.45), None, 3.2, appu=P(-3.2, -.2, 0, 1.0, 'neutral', 'phone', to=(-.9, -.1, 0)),
  dog=P(.9, 2.95, -.4, -.3, 'happy', path=[(0, (.9, 2.95, -.4)), (.65, (.9, 2.95, -.4)), (.8, (.9, 2.95, .78)), (1, (.9, 2.95, .72))]), sfx=[('steps', 0, .4), ('bark', 2.4, .9)])
B('yard', ('two', 'appu', 'dog'), 14, appu=P(-.9, -.1, 0, 1.3, 'shock', 'shock', hop=True, then=[('നിനക്ക്', dict(emo='angry', arm='point', hop=False))]),
  dog=P(.9, 2.95, .72, -.6, 'happy'), props=[Q('phone', (0, -.04, -.02), hand=('appu', 0))], sfx=[('bark', 0, .4)])
B('yard', ('med', 'gran'), 15, gran=P(1.9, .4, 0, -.6, 'happy', 'broom'), props=[Q('broom', (0, 0, 0), hand=('gran', 1))], sfx=[('sweep', 0, .5)])
B('yard', ('two', 'appu', 'gran'), 16, appu=P(-.9, -.1, 0, 1.0, 'angry', 'shrug', then=[('ചെരിപ്പ്', dict(arm='point'))]), gran=P(1.7, .3, 0, -1.0, 'happy', 'broom'),
  props=[Q('broom', (0, 0, 0), hand=('gran', 1))])
B('yard', ('track', 'dog', 6.8, 45, .15), None, 3.6, dog=P(.2, -.5, 0, 1.5, 'sly', path=[(0, (.9, 2.9, .72)), (.18, (.4, 1.6, 1.5)), (.32, (-.5, -.6, 0)), (.45, (-.4, -.6, 0)), (1, (4.6, -.6, 0))]),
  appu=P(-.9, -.1, 0, 1.3, 'shock', 'raise', path=[(0, (-.9, -.1, 0)), (.5, (-.9, -.1, 0)), (1, (3.0, -.1, 0))], then=[(.5, dict(emo='angry', hop=True))]),
  props=[Q('sandal', (0, -.56, .74), on='dog', after=.4)], sfx=[('bark', .3, .5), ('whoosh', 1.2, .5), ('steps', 1.8, .8)])

# ===== 5. the tea shop =====
NV = P(-.2, -.6, 0, -.25, 'happy', 'selfie')
STICK = Q('stick', (0, -.02, -.02), hand=('neethu', 1))
B('teashop', ('track', 'neethu', 6.4, 45, -.4), None, 2.6, neethu=P(2.6, -.6, 0, -.6, 'happy', 'selfie', to=(.3, -.6, 0)), appu=P(-4.4, -.2, 0, 1.2, 'bored', 'down', to=(-2.4, -.3, 0)), props=[STICK], sfx=[('steps', 0, .45)])
B('teashop', ('med', 'neethu'), 17, neethu=P(.3, -.6, 0, -.2, 'happy', 'selfie', then=[('ഇന്നത്തെ', dict(emo='surprised')), ('ഒറ്റച്ചെരി', dict(emo='sly', hz=-.3))]), props=[STICK])
APP5 = dict(appu=P(-1.2, -.5, 0, 1.0, 'angry', 'point'), neethu=P(.5, -.6, 0, -.7, 'happy', 'selfie'), props=[STICK])
B('teashop', ('two', 'appu', 'neethu'), 18, **APP5)
B('teashop', ('med', 'neethu'), 19, neethu=P(.5, -.6, 0, -.6, 'sly', 'selfie'), props=[STICK])
B('teashop', ('two', 'appu', 'neethu'), 20, appu=P(-1.2, -.5, 0, 1.0, 'sly', 'hips'), neethu=P(.5, -.6, 0, -.8, 'bored', 'selfie'), props=[STICK])
B('teashop', ('med', 'neethu'), 21, neethu=P(.5, -.6, 0, -.6, 'determined', 'selfie', then=[('ഇന്നലെ', dict(emo='happy'))]), props=[STICK])
B('teashop', ('wide', -1.2, 5.8), 22, neethu=P(.5, -.6, 0, -1.9, 'happy', 'selfie'), maniyan=P(-1.6, .7, 0, 2.6, 'sly', 'both_up', then=[(.65, dict(yaw=.3, arm='behind', emo='shock'))]),
  props=[STICK, Q('bananas', (-1.55, 1.15, 2.1), before=.65), Q('bananas', (0, .36, .65), on='maniyan', after=.65, scale=.8)], sfx=[('whoosh', 1.4, .4)])
B('teashop', ('med', 'maniyan'), 23, maniyan=P(-1.6, .5, 0, .35, 'innocent', 'behind', then=[('കുലയുടെ', dict(emo='happy'))]), props=[Q('bananas', (0, .36, .65), on='maniyan', scale=.8)])
B('teashop', F((.9, -4.6, 1.9), (.7, 1.6, 1.4), 55, (1.0, -4.0, 1.85), (.9, 2.0, 1.5), 1.6), 24, neethu=P(.0, -.4, 0, 1.9, 'suspicious', 'point'), appu=P(-1.2, -.3, 0, 1.4, 'neutral', 'down'),
  cat=P(1.6, 2.4, 1.37, -.3, 'sly'), sfx=[('meow', 'at:.85', .4)])
B('teashop', ('cu', 'appu'), 25, appu=P(-1.2, -.3, 0, .3, 'bored', 'shrug'))
CYC = dict(name='cycle')
B('teashop', ('track', 'mash', 6.4, 45, -.55), None, 2.6, appu=P(-1.3, -.3, 0, .9, 'neutral', 'down'), mash=P(4.2, -.3, 0, -1.57, 'happy', 'bars', ride=True, to=(.5, -.3, 0)),
  props=[Q('cycle', (4.2, -.3, 0), to=(.5, -.3, 0)), Q('sandal', (.0, -.3, 1.0), to=None, after=2)], sfx=[('bell', .3, .7)])
CY = Q('cycle', (.62, -.28, 0))
SD = Q('sandal', (0, -.05, .02), hand=('mash', 0), rot=(1.2, 0, 0))
AP = P(-1.0, -.4, 0, 1.0, 'happy', 'down')
MS = P(.7, -.2, 0, -1.0, 'happy', 'offer')
B('teashop', ('two', 'appu', 'mash'), 26, appu=P(-1.0, -.4, 0, 1.0, 'neutral', 'down'), mash=P(.7, -.2, 0, -1.0, 'happy', 'offer'), props=[CY, Q('sandal', (0, -.08, .04), hand=('mash', 1), rot=(1.1, 0, 0))])
B('teashop', ('med', 'appu'), 27, appu=P(-1.0, -.4, 0, .8, 'happy', 'offer'), props=[Q('sandal', (0, -.08, .04), hand=('appu', 1), rot=(1.1, 0, 0))])
B('teashop', ('med', 'mash'), 28, mash=P(.7, -.2, 0, -.7, 'suspicious', 'hips'), props=[CY])
B('teashop', ('two', 'appu', 'mash'), 29, appu=P(-1.0, -.4, 0, 1.0, 'innocent', 'chin'), mash=P(.7, -.2, 0, -1.0, 'bored', 'hips'), props=[CY])
B('teashop', ('med', 'mash'), 30, mash=P(.7, -.2, 0, -.7, 'happy', 'point_l', then=[(.6, dict(arm='bars'))]), props=[CY])
B('teashop', ('med', 'mash'), 31, pre=.9, mash=P(.7, -.2, 0, 1.9, 'determined', 'bars', then=[('ഡാമിലെ', dict(hz=-.25))]), props=[CY], fx=['tense'])
B('teashop', ('cu', 'appu'), 32, appu=P(-1.0, -.4, 0, 1.0, 'surprised', 'down'), fx=['tense'])
B('teashop', ('med', 'mash'), 33, post=.8, mash=P(.7, -.2, 0, -.5, 'suspicious', 'bars'), props=[CY], fx=['tense'])
B('teashop', ('track', 'mash', 7.0, 45, -.55), None, 2.8, appu=P(-1.0, -.4, 0, 1.4, 'surprised', 'down'), mash=P(.7, -.3, 0, 1.57, 'neutral', 'bars', ride=True, to=(5.0, -.3, 0)),
  props=[Q('cycle', (.62, -.3, 0), to=(4.92, -.3, 0))], sfx=[('bell', .2, .6)], fx=['tense'])
C('tower_tip', 3.4, sfx=[('boom', .4, .6)])

# ===== 6. the drain =====
R = ['rain', 'evening']
CHN = Q('chain', (.62, -.45, .13), rot=(0, 0, .25))
B('drain', ('track', 'appu', 6.6, 45, -.5), None, 3.4, fx=R, appu=P(-4.0, -.2, 0, 1.2, 'neutral', 'umbrella', to=(-1.6, -.2, 0)), dog=P(.4, 0, -.42, -.8, 'plead', swim=True), props=[CHN],
  sfx=[('thunder', .2, .6), ('whine', 1.8, .7), ('steps', 0, .4)])
B('drain', ('two', 'appu', 'dog'), 34, fx=R, appu=P(-1.4, -.2, 0, .9, 'sly', 'umbrella'), dog=P(.4, 0, -.42, -.8, 'plead', swim=True), props=[CHN])
B('drain', ('cu', 'dog'), None, 1.8, fx=R, dog=P(.4, 0, -.42, -.5, 'plead', swim=True), props=[CHN], sfx=[('whine', .1, .8)])
B('drain', ('med', 'appu'), 35, fx=R, appu=P(-1.4, -.2, 0, .5, 'bored', 'umbrella', then=[('എനിക്കൊന്നു', dict(yaw=-1.3))]), dog=P(.4, 0, -.42, -.8, 'sad', swim=True), props=[CHN])
B('drain', ('track', 'appu', 6.6, 45, -.5), None, 3.0, fx=R, appu=P(-1.5, -.2, 0, -1.4, 'bored', 'umbrella', to=(-3.0, -.2, 0), then=[(.7, dict(emo='sad', hz=.7))]),
  dog=P(.4, 0, -.46, -1.0, 'sad', swim=True), props=[CHN], sfx=[('whine', .4, .6), ('whine', 1.8, .35), ('steps', 0, .35)])
B('drain', ('cu', 'dog'), None, 2.0, fx=R, dog=P(.4, 0, -.52, -.6, 'plead', swim=True), props=[CHN], sfx=[('splash', .4, .7)])
B('drain', ('cu', 'appu'), 36, fx=R, appu=P(-3.0, -.2, 0, .9, 'angry', 'umbrella', then=[(.4, dict(emo='determined'))]))
B('drain', ('wide', -.6, 6.0), None, 2.2, fx=R + ['dropped'], appu=P(-3.0, -.2, 0, 1.4, 'determined', 'down', to=(-.55, -.12, 0), then=[(.8, dict(arm='reach', crouch=True))]),
  dog=P(.4, 0, -.5, -1.2, 'plead', swim=True), props=[CHN, Q('phone', (-1.2, -.75, .13), rot=(1.57, 0, .4), after=.55), Q('stone', (-1.2, -.75, 0))], sfx=[('steps', 0, .8), ('splash', 1.7, .6)])
B('drain', ('two', 'appu', 'dog'), 37, fx=R + ['dropped'], appu=P(-.45, -.1, 0, 1.3, 'effort', 'reach', crouch=True, shaking=True, then=[('പേടിക്കണ്ട', dict(emo='happy', shaking=False))]),
  dog=P(.4, 0, -.45, -1.3, 'plead', swim=True, to=(.3, -.08, -.3)), props=[CHN], sfx=[('splash', .5, .5), ('whine', 2.0, .4)])
B('drain', ('med', 'appu'), 38, fx=R + ['dropped'], appu=P(-.5, -.1, 0, .2, 'happy', 'hold'), dog=P(-.24, -.62, -.08, .7, 'happy', held=True),
  props=[Q('chain', (-.2, -.72, .62), rot=(0, 1.2, 0)), Q('key', (.0, -.74, .16), rot=(0, 1.57, 0))], sfx=[('splash', 0, .7)])
B('drain', F((-1.5, -4.0, 1.4), (-.35, -.5, .65), 75, (-1.3, -3.4, 1.3), (-.45, -.5, .62), 2), None, 2.6, fx=R + ['dropped'], appu=P(-.5, -.1, 0, .2, 'happy', 'hold'),
  dog=P(-.24, -.62, -.08, .7, 'happy', held=True), props=[Q('key', (-.12, -1.05, .75), to=(-.66, -.5, .5), rot=(0, 1.3, 0), before=.85, scale=1.5)], sfx=[('keys', .6, .7)])
B('drain', ('wide', -.4, 5.4), None, 3.2, fx=R + ['dropped', 'flash@.45', 'shake@.45', 'whiteout@.7'], appu=P(-.5, -.1, 0, 0, 'happy', 'hold', then=[(.42, dict(emo='shock'))]),
  dog=P(-.24, -.62, -.08, .7, 'happy', held=True, then=[(.45, dict(emo='surprised'))]), sfx=[('thunder', 'at:.45', 1.0), ('heartbeat', 'at:.75', .9)])
C('black', 2.4, sfx=[('heartbeat', .2, .9)])

# ===== 7. next morning =====
LIE = P(-.4, 0, 0, 0, 'sleep', 'clutch', lie=True)
BED = F((-.6, -5.6, 3.3), (-1.0, .1, .8), 50, (-.6, -5.1, 3.1), (-1.0, .1, .8), 2.8)
CLOTH = Q('cloth', (-1.14, -.42, .83), rot=(0, 1.45, 0))
B('room_morning', BED, None, 2.8, fx=['fadein'], appu=LIE, amma=P(-2.05, .15, 0, 1.15, 'sad', 'reach', crouch=True), props=[CLOTH])
B('room_morning', BED, 39, appu=LIE, amma=P(-2.05, .15, 0, 1.15, 'emotional', 'reach', crouch=True, then=[('ആ ഒരു', dict(arm='chin', hz=.35))]), props=[CLOTH])
B('room_morning', BED, 40, appu=P(-.4, 0, 0, 0, 'sleepy', 'clutch', lie=True), amma=P(-2.05, .15, 0, 1.15, 'surprised', 'chin', crouch=True), props=[CLOTH])
B('room_morning', BED, 41, post=.8, amma=P(-2.05, .15, 0, 1.15, 'sad', 'down', then=[(.65, dict(yaw=1.4, to=(2.6, .5, 0)))]), appu=LIE, props=[CLOTH], sfx=[('steps', 'at:.7', .3)])
B('room_morning', ('two', 'appu', 'dog'), 42, appu=LIE, dog=P(1.45, .9, .55, -.7, 'happy'), props=[CLOTH], sfx=[('bark', 0, .25)])
B('room_morning', ('cu', 'appu'), 43, appu=LIE | dict(emo='sleep'), props=[CLOTH], cap=None)
B('room_morning', ('cu', 'dog'), 44, dog=P(1.45, .9, .55, -.35, 'sad', then=[('അതൊന്നും', dict(emo='bored'))]))
B('room_morning', ('med', 'appu'), 45, appu=P(-.4, -.1, 0, 0, 'surprised', 'down', sit=True, hz=-.55, look=(-1, 0), then=[('ആരാസം', dict(hz=.55, look=(1, 0), arm='shrug'))]))
B('room_morning', ('cu', 'dog'), 46, dog=P(1.45, .9, .55, -.45, 'happy', hopping=True))
B('room_morning', ('two', 'appu', 'dog'), None, 3.0, appu=P(-.4, -.1, 0, 1.1, 'shock', 'down', sit=True, then=[(.3, dict(arm='cover')), (.7, dict(arm='chin'))]),
  dog=P(1.45, .9, .55, -.8, 'happy'), props=[Q('blanket', (-.4, -.18, 1.38), after=.3, before=.7)], sfx=[('whoosh', .9, .5), ('bark', 2.2, .3)])
B('room_morning', ('wide', -.1, 5.6), 47, appu=P(.0, -.7, 0, .9, 'shock', 'point', hop=True, hz=-.7), dog=P(1.45, .9, .55, -.45, 'surprised'), fx=['shake@0'])
B('room_morning', ('wide', .1, 6.0), 48, 3.0, appu=P(.0, -.7, 0, .6, 'shock', 'point'), dog=P(1.45, .9, .55, -.9, 'happy'),
  amma=P(-3.4, -.2, 0, 1.2, 'scared', 'shock', to=(-1.5, -.3, 0)), sfx=[('steps', 0, .7), ('bark', 1.3, .9)])
B('room_morning', ('two', 'amma', 'appu'), 49, appu=P(.0, -.6, 0, -.9, 'happy', 'explain', hop=True), amma=P(-1.5, -.3, 0, 1.1, 'surprised', 'down'), dog=P(1.45, .9, .55, -.6, 'happy'))
B('room_morning', ('two', 'amma', 'appu'), 50, appu=P(-.1, -.5, 0, -1.0, 'happy', 'down'), amma=P(-1.45, -.4, 0, 1.2, 'sad', 'offer'), dog=P(1.45, .9, .55, -.6, 'bored'))
B('room_morning', ('two', 'amma', 'appu'), 51, appu=P(-.1, -.5, 0, -1.0, 'plead', 'plead', then=[('അമ്മ ഒന്നു', dict(arm='point_l', yaw=-.4))]), amma=P(-1.3, -.4, 0, 1.0, 'bored', 'hips'))
B('room_morning', ('cu', 'dog'), 52, dog=P(1.45, .9, .55, -.45, 'sly'), sfx=[('bark', 0, .15)])
B('room_morning', ('wide', -.2, 5.8), 53, post=1.2, appu=P(.1, -.5, 0, -.9, 'sad', 'down', then=[(.7, dict(arm='shock', emo='shock'))]),
  amma=P(-1.3, -.4, 0, 1.0, 'angry', 'point_l', then=[('ഇനി', dict(arm='offer')), (.75, dict(yaw=-1.4, to=(-3.6, -.3, 0)))]),
  props=[Q('phone', (0, -.04, -.02), hand=('amma', 1))], sfx=[('steps', 'at:.8', .4)])

# ===== 8. the test =====
B('yard', ('two', 'appu', 'dog'), 54, appu=P(-.8, -.2, 0, 1.0, 'suspicious', 'point', crouch=True, then=[('മൂന്ന്', dict(arm='three'))]), dog=P(.7, -.2, 0, -1.0, 'bored'))
B('yard', ('med', 'dog'), 55, dog=P(.7, -.2, 0, -.35, 'bored', then=[('സർക്കസ', dict(emo='angry'))]))
B('yard', ('med', 'appu'), 56, appu=P(-.8, -.2, 0, .6, 'bored', 'shrug'))
B('yard', ('two', 'appu', 'dog'), 57, post=1.0, appu=P(-.8, -.2, 0, 1.0, 'bored', 'hips', then=[('ഒന്ന്', dict(arm='one', emo='surprised')), ('രണ്ട്', dict(arm='two', emo='shock')), ('മൂന്ന്', dict(arm='three'))]),
  dog=P(.7, -.2, 0, -.9, 'bored', spins=['ഒന്ന്', 'രണ്ട്', 'മൂന്ന്']), sfx=[('whoosh', 'at:.62', .35), ('whoosh', 'at:.76', .35), ('whoosh', 'at:.88', .35)])
B('yard', ('cu', 'appu'), 58, appu=P(-.8, -.2, 0, .6, 'shock', 'cover'))
B('yard', F((-.2, -6.6, 2.1), (.1, 1.2, 1.1), 45, (-.1, -5.8, 2.0), (.1, 1.4, 1.2), 2.0), 59, neethu=P(1.7, 2.9, .45, -.3, 'sly', 'selfie'),
  appu=P(-.8, -.2, 0, 1.0, 'happy', 'explain', crouch=True), dog=P(.6, -.2, 0, -1.0, 'happy'), props=[STICK], sfx=[('bark', .4, .5), ('bark', 3.0, .4)])
B('yard', ('two', 'appu', 'neethu'), 60, appu=P(-.8, -.2, 0, 1.0, 'determined', 'explain', then=[('ഇവൻ', dict(arm='point_l', yaw=.4))]), neethu=P(1.1, .1, 0, -1.0, 'suspicious', 'hips'), dog=P(-1.9, -.4, 0, .8, 'happy'))
B('yard', ('med', 'neethu'), 61, neethu=P(1.1, .1, 0, -.6, 'sly', 'selfie', then=[('ഇന്നലെ', dict(emo='determined'))]), props=[STICK])
B('yard', ('two', 'dog', 'neethu'), 62, dog=P(.1, -.3, 0, 1.2, 'sly', to=(.35, -.2, 0), sniff=True), neethu=P(1.3, .1, 0, -1.0, 'surprised', 'selfie'), props=[STICK], sfx=[('sniff', 0, .6)])
B('yard', ('med', 'appu'), 63, appu=P(-.8, -.2, 0, .5, 'sly', 'one', then=[('ബീഫ്', dict(arm='two')), ('പിന്നെ', dict(arm='three'))]))
B('yard', ('cu', 'neethu'), 64, pre=1.0, neethu=P(1.3, .1, 0, -.4, 'shock', 'selfie', then=[(.25, dict(arm='down', emo='scared'))]), props=[STICK], sfx=[('heartbeat', .2, .5)])
B('yard', F((.4, -3.2, 2.0), (1.7, 2.4, 1.75), 70, (.8, -2.4, 1.95), (1.75, 2.4, 1.8), 1.2), 65, pre=1.4, post=.8, cat=P(1.8, 2.4, 1.37, -.25, 'sly', path=[(0, (1.8, 2.4, 1.37)), (.84, (1.8, 2.4, 1.37)), (.92, (2.3, 2.8, 2.0)), (1, (2.9, 3.6, 0))]), fx=['tense'], sfx=[('meow', .2, .6)])
B('yard', ('two', 'appu', 'dog'), 66, appu=P(-.8, -.2, 0, 1.0, 'surprised', 'down', hz=.4), dog=P(.7, -.2, 0, -.9, 'sad'))
B('yard', ('cu', 'dog'), 67, dog=P(.7, -.2, 0, -.5, 'sad', then=[('വെറുതെ', dict(hz=.3))]))
B('yard', ('cu', 'dog'), 68, pre=1.0, post=1.0, dog=P(.7, -.2, 0, -.15, 'alert'), fx=['tense'])

# ===== 9. the missing rooster =====
SCK = Q('sack', (0, -.02, -.03), hand=('maniyan', 1), scale=.95)
SCK2 = Q('sack', (0, -.02, -.03), hand=('maniyan', 1), scale=.95, wiggle=True)
ROPE = Q('rope', (0, -.02, 0), hand=('gran', 0))
CAST = dict(gran=P(1.1, .1, 0, -.7, 'angry', 'shock'), maniyan=P(-.8, .2, 0, .6, 'sad', 'sackhold'), chaya=P(-2.6, 1.0, 0, 0, 'surprised', 'down'), appu=P(2.4, -.3, 0, -1.0, 'neutral', 'down'), dog=P(1.5, -.9, 0, -1.1, 'alert'))
B('teashop', ('wide', .0, 7.0), 69, gran=P(1.1, .1, 0, -.3, 'angry', 'shock', shaking=True), maniyan=P(-.8, .2, 0, .9, 'sad', 'sackhold'), chaya=P(-2.6, 1.0, 0, 0, 'surprised', 'down'),
  appu=P(2.6, -.3, 0, -1.0, 'neutral', 'down'), dog=P(1.9, -.9, 0, -1.1, 'alert'), props=[SCK, ROPE])
B('teashop', ('med', 'maniyan'), 70, maniyan=P(-.8, .2, 0, .5, 'emotional', 'sackhold', then=[('ഞാൻ', dict(emo='determined', arm='sackhold'))]), props=[SCK])
B('teashop', ('two', 'maniyan', 'dog'), 71, maniyan=P(-.8, .2, 0, .9, 'happy', 'sackhold'), dog=P(.6, -.7, 0, -.9, 'sly', to=(.3, -.4, 0), sniff=True), props=[SCK2], sfx=[('cluck', 'at:.75', .5)])
B('teashop', ('cu', 'appu'), 72, appu=P(2.4, -.3, 0, -.6, 'surprised', 'shush', crouch=True))
B('teashop', ('med', 'dog'), 73, dog=P(1.5, -.9, 0, -.2, 'sly'))
B('teashop', ('two', 'maniyan', 'appu'), 74, appu=P(.8, -.3, 0, -1.0, 'sly', 'point_l'), maniyan=P(-.8, .2, 0, 1.0, 'surprised', 'sackhold'), props=[SCK])
B('teashop', ('med', 'maniyan'), 75, maniyan=P(-.8, .2, 0, .4, 'innocent', 'sackhold', then=[('ഇത്', dict(emo='scared'))]), props=[SCK2])
B('teashop', ('cu', 'appu'), 76, appu=P(.8, -.3, 0, -.6, 'suspicious', 'hips'))
B('teashop', ('med', 'maniyan'), None, 1.6, maniyan=P(-.8, .2, 0, .4, 'shock', 'sackhold', jitter=True), props=[SCK2], sfx=[('crow', 0, 1.0)], fx=['shake@0'])
B('teashop', ('med', 'maniyan'), 77, maniyan=P(-.8, .2, 0, .3, 'happy', 'sackhold', jitter=True), props=[SCK2])
B('teashop', ('wide', .2, 7.2), None, 3.0, rooster=P(-.5, -.1, 1.0, 1.2, fly=True, path=[(0, (-.5, -.1, 1.0)), (.35, (.2, -.5, 1.9)), (1, (3.4, -.8, 0))]),
  maniyan=P(-.8, .2, 0, -1.4, 'scared', 'raise', path=[(0, (-.8, .2, 0)), (.35, (-.8, .2, 0)), (1, (-3.2, -.5, 0))]),
  gran=P(1.1, .1, 0, -1.3, 'angry', 'broom', path=[(0, (1.1, .1, 0)), (.45, (1.1, .1, 0)), (1, (-1.0, -.2, 0))]), appu=P(2.4, -.3, 0, -1.0, 'happy', 'hips'),
  dog=P(1.5, -.9, 0, -1.1, 'happy', hopping=True), chaya=P(-2.6, 1.0, 0, 0, 'happy', 'raise'),
  props=[Q('broom', (0, 0, 0), hand=('gran', 1)), Q('sack', (-.9, -.3, .25), rot=(1.3, 0, .5), after=.2)], sfx=[('crow', .2, .8), ('whoosh', .3, .6), ('steps', 1.0, .9), ('bark', 1.4, .5)])
B('teashop', ('two', 'maniyan', 'appu'), 78, maniyan=P(-1.4, -.5, 0, 1.3, 'surprised', 'shrug', hop=True), appu=P(.6, -.3, 0, -1.1, 'happy', 'hips'))
B('teashop', ('med', 'appu'), 79, appu=P(.6, -.3, 0, -.3, 'sly', 'point_l', then=[('സുഹൃത്ത്', dict(emo='happy'))]), dog=P(-.5, -.8, 0, .6, 'happy'))
B('teashop', ('cu', 'dog'), 80, post=.8, dog=P(-.5, -.8, 0, .3, 'happy', then=[('സുഹൃത്തോ', dict(emo='surprised')), ('ഉണ്ണിയപ്പം', dict(emo='sly'))]))

# ===== 10. the tower =====
TW = (1.2, 8.0, 1.02)
TRIO = dict(appu=P(-.9, -.35, 0, .5, 'surprised', 'down'), neethu=P(.5, -.35, 0, -.4, 'happy', 'selfie'), dog=P(-2.0, -.6, 0, .6, 'neutral'), props=[STICK])
B('dam_eve', F((-5.5, -8.5, 3.6), (.6, 4.0, .6), 38, (-2.4, -7.0, 2.4), (.6, 4.0, .9), 8), None, 4.0, fx=['fadein', 'tense'],
  appu=P(-3.0, -.35, 0, 1.57, 'neutral', 'down', to=(-.9, -.35, 0)), neethu=P(-4.2, -.35, 0, 1.57, 'happy', 'selfie', to=(-2.1, -.35, 0)), dog=P(-1.9, -.6, 0, 1.57, 'happy', to=(.2, -.6, 0)), props=[STICK], sfx=[('boom', .2, .5), ('steps', .5, .4)])
B('dam_eve', ('wide', -.3, 5.8), 81, neethu=P(.3, -.45, 0, -.2, 'happy', 'selfie', then=[('പത്തിരുപത്', dict(emo='surprised'))]), appu=P(-1.3, -.2, 0, 2.5, 'surprised', 'down'), dog=P(-2.3, -.5, 0, 2.4, 'alert'), props=[STICK])
B('dam_eve', F((-.5, -4.0, 2.1), (-.2, 3.0, 1.0), 50, (-.3, -3.5, 2.05), (.2, 4.0, 1.05), 2.4), 82, appu=P(-1.7, -.35, 0, 2.3, 'surprised', 'point'))
B('dam_eve', F((.6, 2.0, .9), (1.2, 8.0, .7), 55, (1.2, 4.4, 1.05), (1.2, 8.0, 1.0), 4), 83, fx=['rec'], sfx=[('zoom', 1.8, .6)])
B('dam_eve', F((1.2, 4.4, 1.05), TW, 68, (1.2, 5.2, 1.02), TW, 2), 84, pre=.6, post=.9, fx=['tense'], sfx=[('tick', 0, .5)])
B('dam_eve', ('med', 'dog'), 85, dog=P(-1.0, -.6, 0, 1.9, 'angry', to=(-1.7, -.75, 0), then=[('പോകാം', dict(yaw=.5, emo='alert'))]), sfx=[('growl', 0, .6)])
B('dam_eve', ('two', 'appu', 'dog'), 86, appu=P(-.6, -.35, 0, -1.0, 'surprised', 'shrug'), dog=P(-1.8, -.7, 0, .9, 'alert'))
B('dam_eve', ('cu', 'dog'), 87, dog=P(-1.8, -.7, 0, .3, 'scared', then=[('ആ വഴി', dict(hz=1.0))]), fx=['tense'])
B('dam_eve', ('two', 'appu', 'neethu'), 88, appu=P(-.9, -.35, 0, .9, 'neutral', 'down'), neethu=P(.5, -.35, 0, -.8, 'scared', 'phone', then=[('ആ ഗോപുര', dict(arm='point', yaw=-2.3))]), props=[Q('phone', (0, -.04, -.02), hand=('neethu', 0))], fx=['tense'])
B('dam_eve', ('cu', 'appu'), 89, appu=P(-.9, -.35, 0, .7, 'suspicious', 'shrug'), fx=['tense'])
B('dam_eve', F((1.2, 4.0, .25), (1.2, 8.0, .1), 58, (1.2, 5.4, .05), (1.2, 8.0, -.08), 2), 90, pre=.6, post=1.2, fx=['rec', 'figure', 'tense'], sfx=[('boom', 'at:.8', .8), ('zoom', .2, .5)])
B('dam_eve', F((.5, 1.9, 2.0), (-.9, -.35, 1.4), 62, (.35, 1.6, 1.95), (-.9, -.35, 1.45), 1.4), None, 1.6, appu=P(-.9, -.35, 0, 2.2, 'shock', 'down'), fx=['tense'])
B('dam_eve', F((1.2, 3.6, .3), (1.2, 8.0, .1), 70, (1.2, 4.0, .25), (1.2, 8.0, .05), 3), None, 1.8, fx=['tense'], sfx=[('bell', 1.2, .8)])
B('dam_eve', ('wide', .3, 6.4), 91, mash=P(3.0, -.4, 0, -1.3, 'neutral', 'bars', to=(1.8, -.4, 0)), appu=P(-.9, -.35, 0, 1.2, 'shock', 'down'), neethu=P(.3, -.35, 0, 1.2, 'scared', 'phone'), dog=P(-2.0, -.7, 0, 1.2, 'alert'),
  props=[Q('cycle', (2.9, -.4, 0), to=(1.7, -.4, 0)), Q('phone', (0, -.04, -.02), hand=('neethu', 0))])
B('dam_eve', ('two', 'neethu', 'mash'), 92, neethu=P(.3, -.35, 0, 1.1, 'scared', 'point', then=[('ആരോ', dict(yaw=2.4))]), mash=P(1.8, -.4, 0, -1.0, 'neutral', 'hips'), fx=['tense'])
B('dam_eve', ('med', 'mash'), 93, pre=2.2, post=.8, mash=P(1.6, -.4, 0, -.5, 'neutral', 'phone', then=[(.3, dict(emo='suspicious')), (.62, dict(emo='happy', arm='offer'))]),
  props=[Q('phone', (0, -.04, -.02), hand=('mash', 1)), Q('cycle', (2.4, -.3, 0))], fx=['tense'])
C('deleted', 2.6, sfx=[('beep', .5, .7)])
B('dam_eve', ('two', 'appu', 'neethu'), 94, post=1.4, appu=P(-.9, -.35, 0, .8, 'shock', 'down'), neethu=P(.5, -.35, 0, -.8, 'scared', 'phone'), props=[Q('phone', (0, -.04, -.02), hand=('neethu', 0))], fx=['tense'], sfx=[('heartbeat', 'at:.7', .6)])

# ===== 11. supper =====
R2 = ['rainsnd', 'night', 'lights']
KT = Q('key', (.05, -.3, .73), rot=(0, 0, .5))
AS = P(-.5, .55, 0, .8, 'neutral', 'offer', sit=True)
B('dining_night', F((0, -5.6, 2.3), (0, .4, 1.3), 48, (0, -4.9, 2.1), (0, .4, 1.3), 3), None, 2.6, fx=R2,
  appu=P(-.5, .55, 0, .5, 'neutral', 'down', sit=True, then=[(.55, dict(arm='offer'))]), amma=P(1.6, .35, 0, -.7, 'happy', 'offer'), props=[Q('glass', (0, -.05, 0), hand=('amma', 1)), Q('key', (.05, -.3, .73), after=.75)], sfx=[('thunder2', .2, .4), ('keys', 1.9, .5)])
B('dining_night', ('two', 'appu', 'amma'), 95, fx=R2, appu=AS, amma=P(1.6, .35, 0, -.9, 'happy', 'offer'), props=[KT, Q('glass', (0, -.05, 0), hand=('amma', 1))])
B('dining_night', ('med', 'amma'), None, 2.4, fx=R2 + ['shake@.45'], amma=P(1.6, .0, 0, -.9, 'happy', 'offer', then=[(.45, dict(emo='shock', arm='shock'))]),
  props=[KT, Q('glass', (0, -.05, 0), hand=('amma', 1), before=.45), Q('shards', (1.25, -.75, 0), after=.55)], sfx=[('glass', 'at:.55', 1.0), ('thunder', 'at:.45', .7)])
B('dining_night', ('med', 'amma'), 96, fx=R2, amma=P(1.6, .0, 0, -.8, 'scared', 'plead', shaking=True), props=[KT])
B('dining_night', ('cu', 'appu'), 97, fx=R2, appu=P(-.5, .55, 0, .9, 'surprised', 'down', sit=True))
B('dining_night', ('med', 'amma'), 98, fx=R2 + ['tense'], amma=P(1.2, .0, 0, -.6, 'sad', 'offer', hz=.3, then=[('പഴയ', dict(arm='clutch', hz=0))]), props=[Q('key', (0, -.08, 0), hand=('amma', 1))], sfx=[('keys', .1, .5)])
B('dining_night', ('two', 'appu', 'amma'), 99, fx=R2, appu=P(-.5, .55, 0, .8, 'neutral', 'explain', sit=True), amma=P(1.3, .2, 0, -.9, 'sad', 'clutch', then=[('താഴുമെന്ന്', dict(emo='shock'))]))
B('dining_night', F((.4, -5.4, 2.2), (.9, .9, 1.6), 45, (.8, -4.4, 2.0), (1.4, 1.2, 1.7), 2.5), 100, pre=2.6, post=1.0, fx=R2 + ['tense'],
  amma=P(1.3, .2, 0, 2.6, 'scared', 'down', to=(1.55, 1.2, 0), then=[(.22, dict(arm='reach')), (.4, dict(arm='down', yaw=-.5))]),
  appu=P(-.5, .55, 0, 1.2, 'surprised', 'down', sit=True), props=[Q('shutter', (2.6, 1.7, 1.85), to=(1.55, 1.7, 1.85))], sfx=[('steps', 0, .4), ('slam', 'at:.32', .9)])

# ===== 12. 2:17 =====
C('clock', 5.0, sfx=[('tick', 0, .9), ('boom', 3.4, .7)])
B('yard_night', ('wide', 0, 6.6), None, 3.0, fx=['night', 'tense'], dog2=P(1.0, -.3, 0, .9, 'alert'), sfx=[('howl', .1, .7), ('howl', 1.0, .45), ('howl', 1.8, .3)])
B('yard_night', ('cu', 'dog2'), 101, fx=['night', 'tense'], dog2=P(1.0, -.3, 0, .2, 'alert'), post=.8, sfx=[('howl', 0, .25)])
B('room_night', F((-.4, -4.8, 2.3), (-.4, 0, 1.2), 52, (-.4, -4.3, 2.2), (-.4, 0, 1.25), 2), None, 2.0, fx=['night', 'tense'], appu=P(-.4, 0, 0, 0, 'sleep', 'down', lie=True, then=[(.45, dict(lie=False, sit=True, emo='shock', arm='shock'))]), sfx=[('howl', 0, .5)])
B('yard_night', ('cu', 'dog'), 102, fx=['rain', 'night', 'tense'], dog=P(-.5, -.3, 0, .3, 'scared'), post=.8)
AN = P(-1.6, -.2, 0, 1.0, 'scared', 'explain', crouch=True)
B('yard_night', ('wide', -.4, 5.8), None, 2.6, fx=['rain', 'night', 'tense'], dog=P(.0, -.3, 0, 2.5, 'scared', shiver=True), appu=P(-3.6, -.2, 0, 1.3, 'scared', 'torch', to=(-1.6, -.2, 0)), sfx=[('steps', 0, .6), ('whine', 1.4, .5)])
B('yard_night', ('two', 'appu', 'dog'), 103, fx=['rain', 'night', 'tense'], appu=AN, dog=P(.0, -.3, 0, 2.5, 'scared', shiver=True))
B('yard_night', ('cu', 'dog'), 104, pre=.8, fx=['rain', 'night', 'tense'], dog=P(.0, -.3, 0, -.5, 'scared', shiver=True))
B('yard_night', ('cu', 'appu'), 105, fx=['rain', 'night', 'tense'], appu=P(-1.6, -.2, 0, .9, 'angry', 'explain', crouch=True))
B('yard_night', ('cu', 'dog'), 106, pre=1.2, post=1.2, fx=['rain', 'night', 'tense'], dog=P(.0, -.3, 0, -.2, 'scared', shiver=True), sfx=[('thunder', 'at:.75', .8), ('heartbeat', .2, .7)])
B('room_night', F((.2, -4.9, 2.6), (-1.5, 0, .8), 52, (-.6, -3.6, 2.3), (-2.1, -.1, .75), 2), None, 2.6, fx=['night', 'tense'], props=[Q('drawer', (-2.45, -.15, 0))],
  appu=P(.4, -.2, 0, -1.2, 'scared', 'down', to=(-1.65, .05, 0), then=[(.8, dict(arm='reach', crouch=True))]), sfx=[('vibrate', 0, .9), ('vibrate', 1.3, .9), ('steps', .3, .4)])
C('call', None, 107, post=1.6, sfx=[('vibrate', 0, .9), ('vibrate', 1.6, .9), ('vibrate', 3.2, .7)])
B('room_night', ('cu', 'appu'), 108, pre=1.2, post=1.0, fx=['night', 'tense'], appu=P(-1.2, -.3, 0, .2, 'scared', 'ear'), props=[Q('phone', (0, -.02, -.05), hand=('appu', 1))], sfx=[('static', 0, .5), ('splash', .5, .2)])
C('call_on', None, 109, pre=.8, post=1.4, sfx=[('static', 0, .7), ('splash', .2, .35)])
B('doorstep', F((0, -5.6, 1.7), (0, 1.0, 1.2), 50, (0, -5.0, 1.6), (0, 1.0, 1.15), 4), None, 2.6, fx=['rain', 'night', 'lights', 'tense', 'dark@.0'],
  props=[Q('door', (.87, 1.08, 0))], sfx=[('knock', .1, 1.0), ('knock', .7, 1.0), ('knock', 1.3, 1.0)])
B('doorstep', F((1.4, -4.2, 2.6), (0, -.3, .1), 50, (.6, -3.6, 2.2), (0, -.1, .05), 3), None, 3.0, fx=['rain', 'night', 'lights', 'tense'],
  appu=P(0, 1.75, 0, 0, 'shock', 'down', to=(0, 1.5, 0)), props=[Q('door', (.87, 1.08, 0), swing=(0, -1.5, .0, .35)), Q('steps_wet', (0, 0, 0)), Q('door', (.87, 1.08, 0), swing=(-1.5, -1.5, 0, 1)), Q('boat', (0, .5, .13), rot=(0, 0, .35))], sfx=[('boom', .2, .7)])
B('doorstep', F((.5, -2.2, .9), (0, .5, .3), 80, (.2, -1.6, .75), (0, .5, .27), 1.2), None, 2.4, fx=['rain', 'night', 'lights', 'tense'], props=[Q('door', (.87, 1.08, 0), swing=(-1.5, -1.5, 0, 1)), Q('boat', (0, .5, .13), rot=(0, 0, .35)), Q('steps_wet', (0, 0, 0))])
B('doorstep', F((-.2, -4.4, 1.8), (0, 1.2, 1.25), 60, (-.2, -3.4, 1.7), (.2, 1.4, 1.35), 2), 110, pre=1.2, post=1.6, fx=['rain', 'night', 'lights', 'tense'],
  appu=P(-.45, 1.45, 0, .5, 'shock', 'down'), amma=P(.5, 2.0, 0, -.3, 'emotional', 'shush'), props=[Q('door', (.87, 1.08, 0), swing=(-1.5, -1.5, 0, 1)), Q('boat', (0, .5, .13), rot=(0, 0, .35)), Q('steps_wet', (0, 0, 0))], sfx=[('heartbeat', .2, .8)])
C('tbc', 5.0, sfx=[('boom', 0, 1.0), ('howl', 1.5, .4)])


# ----- the missing sandal -----
_on = False
for _b in BEATS:
    _c = _b['chars'].get('appu')
    if _b['set'] == 'yard' and 'dog' in _b['chars'] and any(q['name'] == 'sandal' for q in _b['props']):
        _b['chars']['appu'] = dict(_c, then=_c.get('then', []) + [(.42, dict(barefoot=True))])
        _on = True
        continue
    if _on and _c:
        _b['chars']['appu'] = dict(_c, barefoot=True)
    if _b['line'] == 27:
        _on = False

# ----- comic lettering -----
NAMES = {4: 'സുധ\nഅപ്പുവിന്റെ അമ്മ', 8: 'അപ്പു\nവയസ്സ് 15', 14: 'കുട്ടൻ\nഅയൽവീട്ടിലെ നായ', 15: 'അമ്മിണിയമ്മ\nഅയൽക്കാരി', 17: 'നീതു\nവ്ലോഗർ, അപ്പുവിന്റെ കൂട്ടുകാരി',
         23: 'മണിയൻ', 24: 'റാണി\nപൂച്ച', 26: 'രാഘവൻ മാഷ്'}
PLACES = {1: 'കരിമ്പാറ ഗ്രാമം\nപത്തു വർഷത്തിനു ശേഷം', 34: 'അന്ന് വൈകുന്നേരം', 39: 'പിറ്റേന്ന് രാവിലെ', 54: 'അന്ന് ഉച്ചയ്ക്ക്', 69: 'ചായക്കടയുടെ മുന്നിൽ', 81: 'ഡാം, സന്ധ്യ', 95: 'അന്ന് രാത്രി'}
SOUND_WORDS = {'bark': 'ബൗ! ബൗ!', 'crow': 'കൊക്കരക്കോ!!', 'meow': 'മ്യാവൂ', 'bell': 'ട്രിങ്! ട്രിങ്!', 'glass': 'ഛിലീം!', 'knock': 'ടക്! ടക്! ടക്!', 'howl': 'ഔ... ഊ...', 'slam': 'ഠപ്പ്!'}
_seen = set()
for _b in BEATS:
    tags = _b['tags']
    if _b['line'] in NAMES:
        tags.append(('name', NAMES[_b['line']]))
    if _b['line'] in PLACES:
        tags.append(('place', PLACES[_b['line']]))
    if _b['card'] or _b['set'] == 'dam_night':
        continue
    for _n, _at, _v in _b['sfx']:
        if _n in SOUND_WORDS and _v >= .4 and _n not in _seen:
            _seen.add(_n)
            _at = float(_at[3:]) * (_b['dur'] or 3) if isinstance(_at, str) else _at
            _w = 'ഢണം! ഢണം!' if _n == 'bell' and _b['set'].startswith('dam') else SOUND_WORDS[_n]
            tags.append(('sfx', _w, {'at': max(.05, _at) if _at >= 1 else max(.05, _at), 'for': 1.4, 'x': 1010, 'y': 170}))
    _seen.clear()
    if _b['line'] == 48:
        tags.append(('sfx', 'ബൗ! ബൗ ബൗ!', {'at': .15, 'x': 900, 'y': 150}))
    if _b['set'] == 'dining' and _b['cam'][0] == 'free' and _b['cam'][1][0] == -1.15:
        tags.append(('think', 'അച്ഛൻ...?', {'at': .3, 'x': 280, 'y': 170}))
