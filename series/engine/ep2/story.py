# episode 2 shot list: each scene = set + standing cast; one shot per line, plus silent action shots
W=['rain']
def A(e='neutral',a='down',**k): return dict(emo=e,arm=a,**k)
def scene(set_, cast, fx=(), props=(), tags_first=()):
    S=dict(set=set_,cast=cast,fx=list(fx),props=list(props),first=list(tags_first)); return S
def shot(S, line=None, cam=None, dur=None, who=None, mod=None, props=None, sfx=(), fx=(), card=None, pre=.3, post=.45, tags=()):
    cast={k:dict(v) for k,v in S['cast'].items()}
    for k,v in (mod or {}).items():
        if v is None: cast.pop(k,None)
        else: cast.setdefault(k,P(0)).update(v)
    if who is not None: cast={k:cast[k] for k in who}
    spk=WHO[LINES[line][2]] if line is not None else None
    if cam is None: cam=('cu' if LINES[line][3].__len__()<28 else 'med',spk) if spk in cast else ('wide',0,6.0)
    t=list(tags)+S['first']; S['first']=[]
    B(set_=S['set'],cam=cam,line=line,dur=dur,pre=pre,post=post,sfx=sfx,fx=S['fx']+list(fx),props=S['props'] if props is None else props,card=card,tags=t,**cast)
def PX(x,y,z): return ('px',x,y,z)
BOAT=Q('boat',(0,0,0))

# 1 doorstep
N=['rain','night']
d=scene('doorstep',{'appu':P(-1.0,-.1,0,.7,'scared','down'),'amma':P(1.0,-.1,0,-.7,'emotional','down')},fx=N,props=[Q('door',swing=(1.5,1.5,0,1)),BOAT,Q('steps_wet',(0,0,0))])
shot(d,0,cam=PX(0,720,1.3),pre=1.0,fx=['fadein'],sfx=[('thunder',.2,.6)])
C('title',3.2,sfx=[('boom',0,.9)])
shot(d,1,mod={'appu':A('scared','explain')})
shot(d,2,mod={'amma':A('scared','point_l')})
shot(d,3,mod={'appu':A('suspicious','point')})
shot(d,4,mod={'amma':A('angry','explain')})
shot(d,None,cam=PX(120,700,1.6),dur=2.2,props=[],mod={'amma':A('emotional','hold'),'appu':A('surprised','down')},sfx=[('knock',0,.4)],fx=['shake@0'])
H={'amma':A('emotional','hold')}
boatheld=[Q('boat',hand=('amma',1))]
shot(d,5,props=boatheld,mod={**H,'appu':A('plead','plead')})
shot(d,6,props=boatheld,mod={'amma':A('shock','hold')})
shot(d,7,props=boatheld,mod={**H,'appu':A('sad','down')})
shot(d,8,props=boatheld,mod={'amma':A('determined','point_l')})
shot(d,9,props=boatheld+[Q('phone',hand=('appu',1))],mod={**H,'appu':A('surprised','phone')})

# 2 morning
m=scene('room_morning',{'appu':P(-.6,-.1,0,.8,'sleepy','down',sit=True),'dog':P(1.45,.9,.55,-.5,'happy')},tags_first=[('place','പിറ്റേന്ന് രാവിലെ')])
shot(m,None,cam=('wide',0,6.0),dur=2.4,fx=['fadein'])
shot(m,10)
shot(m,11,mod={'appu':A('suspicious','explain')})
shot(m,12,mod={'dog':A('sly')})
shot(m,13,mod={'appu':A('bored','two')})
shot(m,14,mod={'dog':A('sly')})
shot(m,15,mod={'appu':A('determined','three')})
shot(m,16,mod={'dog':A('alert')})
shot(m,17,mod={'appu':A('plead','explain')})
shot(m,18,mod={'dog':A('happy',hop=True)})

# 3 kitchen
k=scene('kitchen',{'amma':P(-.5,0,0,-.8,'sad','stir'),'appu':P(1.3,0,0,-.9,'suspicious','down')},props=[Q('tawa',(0,0,0)),Q('ladle',hand=('amma',0))])
shot(k,19,cam=('two','amma','appu'))
shot(k,20,mod={'amma':A('bored','stir')})
shot(k,21,mod={'appu':A('bored','point_l')},sfx=[('heartbeat',.1,.3)])
shot(k,22,mod={'amma':A('angry','point',yaw=.9)})
shot(k,23,mod={'appu':A('determined','explain')})
shot(m if False else scene('dining_flip',{'amma':P(-2.6,.3,0,.8,'sad','reach')}),None,cam=PX(-400,460,1.8),dur=2.6)

# 4 yard
y=scene('yard',{'dog':P(-.2,-.3,0,.9,'alert'),'appu':P(-1.7,-.2,0,.9,'neutral','down')})
shot(y,None,cam=('track','dog'),dur=3.0,mod={'dog':dict(to=(1.0,-.3,0),sniff=True,pos=(-1.4,-.3,0)),'appu':dict(to=(-.4,-.2,0),pos=(-2.8,-.2,0))},sfx=[('steps',0,.4),('sniff',.3,.5)])
shot(y,24,mod={'dog':A('happy',sniff=True)})
shot(y,25,mod={'appu':A('surprised','shrug')})
shot(y,26,mod={'dog':A('happy')},props=[Q('fishbone',(.55,-.55,0))])
shot(y,27,mod={'appu':A('angry','hips')},props=[Q('fishbone',(.55,-.55,0))])
shot(y,28,mod={'dog':A('bored')},props=[Q('fishbone',(.55,-.55,0))])
r=scene('yard',{'cat':P(1.7,2.4,1.37,-.4,'sly'),'appu':P(-.3,-.1,0,1.0,'surprised','down'),'dog':P(-1.6,-.3,0,.9,'bored')},tags_first=[('name','റാണി\nപൂച്ച')])
CAT=PX(400,560,2.0); TWO=PX(110,640,1.15)
shot(r,29,cam=CAT,sfx=[('meow',0,.5)])
shot(r,30,cam=TWO,mod={'appu':A('plead','explain')})
shot(r,31,cam=CAT)
shot(r,32,mod={'appu':A('suspicious','shrug')})
shot(r,33,cam=CAT,mod={'cat':A('happy')})
shot(r,34,mod={'dog':A('bored')})
shot(r,35,mod={'appu':A('sly','point_l',yaw=-1.0)})
shot(r,36,mod={'dog':A('happy')})

# 5 tea shop
t=scene('teashop',{'chaya':P(-2.6,1.0,0,.4,'neutral','down'),'maniyan':P(-.9,.1,0,.6,'happy','down'),'gran':P(.5,.1,0,-.8,'neutral','down'),'appu':P(2.0,-.2,0,-1.0,'neutral','down')},tags_first=[('place','ചായക്കട')])
shot(t,None,cam=('wide',-.1,7.0),dur=2.2,fx=['fadein'])
shot(t,37,mod={'maniyan':A('surprised','explain')})
shot(t,38,mod={'gran':A('suspicious','point_l')})
shot(t,39,mod={'maniyan':A('innocent','chin')})
shot(t,40,mod={'gran':A('sly','hips')})
shot(t,41,mod={'maniyan':A('plead','explain')})
shot(t,42,mod={'appu':A('alert','explain')})
shot(t,43,mod={'maniyan':A('sly','two')})
shot(t,None,cam=('wide',-.1,7.0),dur=2.0,mod={'chaya':A('shock'),'maniyan':A('scared'),'gran':A('shock'),'appu':A('surprised')},sfx=[('heartbeat',.1,.8)])
shot(t,44,mod={'chaya':A('angry','point_l')},cam=PX(-610,560,2.0))
shot(t,45,mod={'appu':A('suspicious','shrug')})
shot(t,46,mod={'gran':A('sad','explain')})
shot(t,47,cam=PX(-610,560,2.0),mod={'chaya':A('angry','raise')})
shot(t,48,mod={'appu':A('plead','plead')})
shot(t,49,mod={'gran':A('sad','down',hz=.5)})

# 6 video
v=scene('yard',{'appu':P(-.6,-.2,0,.9,'neutral','down'),'neethu':P(.8,-.2,0,-.9,'happy','phone')},props=[Q('phone',hand=('neethu',1))])
shot(v,None,cam=('two','appu','neethu'),dur=2.0,mod={'neethu':dict(pos=(3.0,-.2,0),to=(.8,-.2,0))},sfx=[('steps',0,.5)])
shot(v,50,mod={'neethu':A('surprised','phone')})
shot(v,51,mod={'appu':A('surprised','shrug')})
shot(v,52,mod={'neethu':A('sly','phone')})
tw=scene('dam_eve',{},fx=['evening','rec','figure_full','tense'])
shot(tw,None,cam=PX(282,490,3.4),dur=3.0,sfx=[('heartbeat',.3,.8)])
shot(tw,53,cam=PX(282,500,4.0))
shot(v,54,mod={'appu':A('shock','down'),'neethu':A('suspicious','phone')})
shot(v,55,mod={'neethu':A('surprised','phone')})
shot(v,56,mod={'appu':A('emotional','chin')})

# 7 mash
s=scene('yard',{'mash':P(1.2,-.2,0,-.9,'happy','bars'),'appu':P(-.5,-.2,0,.9,'neutral','down'),'neethu':P(-1.8,-.1,0,.9,'neutral','down'),'dog':P(-3.0,-.6,0,.9,'alert')},props=[Q('cycle',(1.6,-.2,0))])
shot(s,None,cam=('wide',0,6.6),dur=2.6,mod={'mash':dict(pos=(4.5,-.2,0),to=(1.2,-.2,0),ride=True)},sfx=[('bell',.3,.7)])
shot(s,57)
shot(s,58,mod={'appu':A('bored','hips')})
shot(s,59,mod={'mash':A('suspicious','bars')})
shot(s,60,mod={'appu':A('innocent','point')})
shot(s,61,mod={'mash':A('suspicious','offer')})
shot(s,62,mod={'dog':A('angry')})
shot(s,63,mod={'appu':A('innocent','shrug')})
shot(s,64,mod={'mash':A('sly','point_l')})
shot(s,65,mod={'neethu':A('suspicious','explain')})
shot(s,66,mod={'mash':A('happy','bars')})

# 8 sardine
f=scene('yard',{'cat':P(1.7,2.4,1.37,-.4,'sly'),'appu':P(.5,-.1,0,1.0,'neutral','offer')},props=[Q('fish',hand=('appu',0))])
CAT=PX(400,560,2.0); TWO=PX(270,620,1.3)
shot(f,67,cam=TWO)
shot(f,68,cam=CAT,mod={'cat':A('bored')})
shot(f,69,mod={'appu':A('angry','offer')})
shot(f,70,cam=CAT)
shot(f,71,cam=TWO,props=[],mod={'appu':A('surprised','down')})
shot(f,72,cam=CAT,props=[])
shot(f,73,props=[],mod={'appu':A('suspicious','explain')})
shot(f,74,cam=CAT,props=[])
shot(f,75,props=[],mod={'appu':A('alert','shrug')})
shot(f,76,cam=CAT,props=[],mod={'cat':A('happy')},sfx=[('meow',.6,.4)])

# 9 dam evening
e=scene('shore_eve',{'appu':P(-1.0,-.3,0,.7,'surprised','down'),'neethu':P(-2.3,-.3,0,.8,'surprised','down'),'dog':P(.2,-.5,0,.9,'alert')},fx=['evening'],tags_first=[('place','ഡാം, സന്ധ്യ')])
shot(e,None,cam=PX(282,500,1.7),dur=2.8,who=[],fx=['fadein'])
shot(e,77,mod={'neethu':A('surprised','point')})
shot(e,78,mod={'appu':A('suspicious','chin')})
shot(e,79,mod={'dog':A('scared',sniff=True)})
shot(e,None,cam=PX(150,900,2.0),dur=2.4,who=[],props=[Q('prints',(.65,0,0))],sfx=[('heartbeat',.2,.8)])
shot(e,80,mod={'neethu':A('scared','explain')})
shot(e,81,mod={'appu':A('determined','down',hz=.4)})
shot(e,82,mod={'neethu':A('sly','explain')})
shot(e,83,mod={'appu':A('bored','hips')})
shot(e,84,mod={'neethu':A('sad','down')})

# 10 dinner
n=scene('dining_night',{'appu':P(-.5,.55,0,.9,'neutral','down',sit=True),'amma':P(1.55,.35,0,-.8,'sad','down')},tags_first=[('place','അന്ന് രാത്രി')])
shot(n,None,cam=('wide',0,5.6),dur=2.2,fx=['fadein'],mod={'amma':A('sad','stir')})
shot(n,85,mod={'appu':A('plead','explain',sit=True)})
shot(n,86,mod={'amma':A('angry','explain')})
shot(n,87,mod={'appu':A('sad','down',sit=True)})
shot(n,88,mod={'amma':A('emotional','clutch')},sfx=[('thunder',.1,.3)])
shot(n,89,mod={'appu':A('surprised','shrug',sit=True)})
shot(n,90,mod={'amma':A('sad','explain')})
shot(n,91,mod={'appu':A('plead','down',sit=True)})
shot(n,92,mod={'amma':A('emotional','clutch')})
shot(n,93,mod={'appu':A('suspicious','point',sit=True)})
shot(n,94,mod={'amma':A('scared','down')})

# 11 night
rn=['night','tense']
q=scene('room_night',{'appu':P(-.3,0,0,0,'sleep','down',lie=True),'amma':P(1.8,.1,0,-1.2,'determined','torch')},fx=rn,props=[Q('torch',hand=('amma',0))])
shot(q,None,cam=('wide',.3,5.8),dur=3.4,mod={'amma':dict(pos=(.6,.1,0),to=(3.6,.1,0),arm='torch')},sfx=[('steps',0,.4),('keys',.4,.6)])
qq=scene('room_night',{'appu':P(-.3,0,0,.6,'surprised','down',sit=True),'dog':P(1.5,0,0,-.9,'alert')},fx=rn)
shot(qq,95,mod={'dog':A('alert',hop=True)})
shot(qq,96,mod={'appu':A('surprised','shrug')})
shot(qq,97,mod={'dog':A('angry')})

# 12 the water, 2:17
C('watch',2.4,sfx=[('tick',0,.7)])
z=scene('shore_night',{'amma':P(-.3,-.1,0,.8,'scared','torch'),'appu':P(-3.0,-.4,0,.9,'scared','down',crouch=True),'dog':P(-4.7,-.6,0,.9,'alert')},fx=['night','tense'],props=[Q('torch',hand=('amma',0)),Q('vallam',(1.5,0,0))])
shot(z,None,cam=PX(0,650,.9),dur=3.0,fx=['fadein'])
shot(z,98,mod={'amma':A('emotional','torch')})
shot(z,99,cam=PX(282,480,2.6),sfx=[('whine',1.5,.2)])
shot(z,100,mod={'appu':A('scared','explain',crouch=True)})
shot(z,101,mod={'dog':A('scared')})
shot(z,None,cam=('cu','appu'),dur=1.8,props=[Q('phone',hand=('appu',1))],mod={'appu':A('surprised','phone')},sfx=[('vibrate',0,.7)])
C('call',2.2,sfx=[('vibrate',0,.8)])
shot(z,102,props=[Q('phone',hand=('appu',1))],mod={'appu':A('scared','ear')})
C('call_on',None,103,post=.8)
shot(z,None,cam=PX(330,640,1.15),dur=3.2,props=[Q('vallam_amma',(.3,0,0),to=(1.9,0))],mod={'amma':None,'appu':None,'dog':None},sfx=[('splash',.5,.5),('heartbeat',.3,.9)])
shot(z,104,cam=('cu','appu'),mod={'appu':A('shock','call',crouch=False)},fx=['shake@0'],sfx=[('boom',.6,.7)])
C('black',1.6,sfx=[('heartbeat',0,.9)])
C('tbc',5.0,sfx=[('boom',0,.8)])
