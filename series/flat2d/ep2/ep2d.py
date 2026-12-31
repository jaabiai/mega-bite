import os,sys,json,math,subprocess,base64
import numpy as np
os.environ['PREVIEW']='1'; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../ep1'))
SRC=os.path.dirname(os.path.abspath(__file__))
os.chdir(os.environ.get('WORK') or SRC)
import ep1 as TL
FPS,SR=TL.FPS,TL.SR; U=235; GY=900
beats,TOTAL=TL.build()
EP=TL.EPISODE
TABLE=('dining','dining_night'); DARK=('dam_night','yard_night','room_night','dining_night','doorstep')
BEDX={'home_room':-70,'room_morning':-80,'room_night':0}
clamp=lambda v,a,b:max(a,min(b,v))
def ease(u): u=clamp(u,0,1); return u*u*(3-2*u)
def wx(set_,who,x):
    if set_ in TABLE:
        if who=='appu' and -.8<x<0: return -240
        if who=='amma' and x>.9: return 240
    return x*U
def depth(y): return clamp(1/(1+y*.07),.75,1.1)
SC={'appu':.88,'amma':1.04,'gran':.9,'neethu':.9,'maniyan':.98,'mash':1.04,'chaya':.95,'suresh':1.04}
TALL={'amma':58,'mash':44,'maniyan':36,'suresh':44}
def vis(b,t):
    a=b['audio']; rel=t-b['pre']
    if a is None or not 0<=rel<b['adur']: return 0,'mid'
    j=int(rel*SR); e=math.sqrt(float(np.mean(a[max(0,j-800):j+1200]**2))+1e-9)
    ref=float(np.percentile(np.abs(a[::7]),95))*.55
    v=min(1,e/(ref+1e-6)); ch='അ'
    for c,s in b['chars_t']:
        if s<=rel: ch=c
        else: break
    sh='round' if ch in 'ഉഊഒഓുൂൊോ' else 'wide' if ch in 'ഇഈഎഏിീെേ' else 'open' if ch in 'അആാ' else 'mid'
    if ch in 'മപബഭഫ': v*=.15
    return v,sh
def state_of(p,t,dur,set_,who):
    """pose of one character at time t, applying its timed changes"""
    d=dict(shaking=p.get('shaking',False),emo=p['emo'],arm=p['arm'],yaw=p['yaw'],arm0=p['arm'],au=1,hz=p.get('hz',0),look=p.get('look'),sit=p.get('sit',False),lie=p.get('lie',False),crouch=p.get('crouch',False),hop=p.get('hop',False),barefoot=p.get('barefoot',False))
    pos=list(p['pos']); moving=False; start=0; frm=list(p['pos']); to=p.get('to')
    for w,c in p.get('then',[]):
        if t>=w:
            if 'arm' in c: d['arm0']=d['arm']; d['au']=ease((t-w)/.3)
            for k,v in c.items():
                if k=='to': to=v; start=w
                else: d[k]=v
    if to:
        u=ease((t-start)/max(.4,(dur-start)*.85)); tz=(to[0],to[1],0)
        dist=math.hypot(tz[0]-frm[0],tz[1]-frm[1])
        pos=[frm[0]+(tz[0]-frm[0])*u,frm[1]+(tz[1]-frm[1])*u,0]; moving=0<u<.99 and dist>.15
    d['dx']=(to[0]-frm[0]) if to else 0; d['z']=0
    path=p.get('path')
    if path:
        u=clamp(t/dur,0,1); prev=path[0]; nxt=path[-1]
        for i in range(len(path)-1):
            if path[i][0]<=u<=path[i+1][0]: prev,nxt=path[i],path[i+1]; break
        else: prev=nxt
        q=(u-prev[0])/max(1e-3,nxt[0]-prev[0]); a,c=prev[1],nxt[1]
        pos=[a[i]+(c[i]-a[i])*q for i in range(3)]; d['dx']=c[0]-a[0]; moving=math.hypot(c[0]-a[0],c[1]-a[1])>.2; d['z']=pos[2]
    d['pos']=pos; d['moving']=moving
    return d
def entity(b,who,p,t,gt,k):
    set_=b['set']; d=state_of(p,t,b['dur'],set_,who)
    x0,y0=d['pos'][0],d['pos'][1]
    x=wx(set_,who,x0); y=GY-y0*55; s=depth(y0); clip=0
    if who=='cat': y=592; s=.72
    elif who=='dog' and y0>2 and set_=='yard': y=655; s=.85; clip=588
    if set_ in TABLE and who in SC: y=GY; s=1
    if d['lie']: x=BEDX.get(set_,0)-125; y=GY; s=1
    elif d['sit'] and set_ in BEDX: y=862; s=1
    if set_=='room_morning' and who=='amma' and x0<-1.8 and not d['moving'] and x<-400: x=-640
    if who=='neethu' and set_=='yard' and y0>2: y=690; s=.85; clip=588
    yaw=d['yaw']
    if d['moving'] and abs(d['dx'])>.3: yaw=1.3 if d['dx']>0 else -1.3
    side=math.sin(yaw); f=1 if side>.12 else -1 if side<-.12 else (1 if x0<=0 else -1)
    emo=d['emo']
    st=dict(who=who,x=x,y=y,s=s,clip=clip,f=f,turn=clamp(side+d['hz']*.8,-1.2,1.2),back=bool(math.cos(yaw)<-.55 and who!='suresh' or (who=='suresh' and math.cos(yaw)<-.9)),
        emo=emo,arm=d['arm'],arm0=d['arm0'],au=d['au'],sit=bool(d['sit']),lie=bool(d['lie']),crouch=bool(d['crouch']),hop=bool(d['hop']),barefoot=bool(d['barefoot']),
        walk=(t*math.pi/.52 if d['moving'] else 0),table=set_ in TABLE,lx=clamp(side*.9,-1,1),ly=0,tiltH=0,open=0,shape='mid',tear=emo=='emotional',props=[])
    if d['look']: st['lx'],st['ly']=d['look'][0]*.9,-d['look'][1]*.6
    if b['who']==who:
        st['open'],st['shape']=vis(b,t)
        if st['open']>0: st['tiltH']=.03*math.sin((t-b['pre'])*5)
    if EP==1 and b['line']==48 and who=='dog': st['open']=.9 if (t%.5)<.22 and t<1.6 else 0
    ph=(k*1.3+len(who)*.7)
    q=(gt+ph)%3.4; st['blink']=1 if q<.1 else .5 if q<.18 else 0
    st['bob']=3*math.sin(gt*2.1+ph)
    if emo=='scared': st['x']+=2.5*math.sin(gt*31)
    st['swim']=bool(p.get('swim'))
    z=d['z']
    if p.get('path') and who=='cat': y=592-(z-1.37)*230 if z>.3 else GY
    if p.get('path') and who=='dog' and y0>2:
        y=655+(clamp((1-z/.72) if y0>2.5 else 1,0,1))*120-max(0,z-.72)*400
        clip=588 if (y0>2.5 and z<.73) else 0
    if p.get('fly'): y-=max(0,z)*230; st['fly']=z>.3
    if p.get('path') or p.get('to'):
        if d['moving']: st['f']=1 if d['dx']>0 else -1; st['turn']=st['f']*.9; st['lx']=st['f']*.8
    st.update(y=y,clip=clip,run=bool(p.get('path') and d['moving']))
    if p.get('path') and d['moving']: st['walk']=t*math.pi/.2
    if p.get('ride'): st.update(ride=True,walk=t*7 if d['moving'] else .01,arm='bars',arm0='bars',f=1 if (p['to'][0]>p['pos'][0]) else -1); st['turn']=st['f']*.8
    if d['hop'] is False and p.get('hopping'): st['hop']=True
    if d.get('shaking') or p.get('shiver'): st['x']+=5*math.sin(gt*47)
    st['jitter']=math.sin(gt*31) if p.get('jitter') or (who=='maniyan' and b['set']=='teashop' and b['line'] in (71,74,75,76)) else 0
    st['sniff']=bool(p.get('sniff'))
    for ts in p.get('spins',[]):
        q=(t-(ts-.1))/.7
        if 0<=q<1: st['spin']=q
    if EP==1 and b['set']=='teashop' and b['line'] in (22,23) and who=='maniyan': st['x']=-285
    if set_=='room_morning' and who=='dog' and y0>.5:
        st.update(win=True,f=-1,turn=-.6 if st['turn']<0 else st['turn']*.5,x=640+82,y=705,s=1,clip=0,walk=0); st['lx']=-.7
    for pr in b['props']:
        h=pr.get('hand')
        if h and h[0]==who: st['props'].append(dict(name=pr['name'],i=h[1]))
    return st
def head(e): 
    h={'dog':190,'dog2':190,'cat':175,'rooster':150}.get(e['who'],(366+TALL.get(e['who'],0)*(.55 if e['sit'] else 1))*SC.get(e['who'],1))
    if e['lie']: return e['x']-130,e['y']-170
    return e['x']+(e['f']*82*e['s'] if e['who'].startswith('dog') else 0), e['y']-h*e['s']+(62*e['s'] if e['sit'] else 0)
TOWER=282
FREE={0:((-330,720,.72),(-200,700,.86),0),2:((100,640,2.2),(100,630,2.5),3),4:((130,650,1.55),(130,620,1.75),2),5:((95,660,1.0),(95,660,1.08),0),
 6:((400,1600,1.0),(400,1650,1.2),0),7:((150,860,2.1),(170,880,2.5),0),9:((0,500,.78),(0,720,1.05),0),11:((-250,640,.95),(-420,620,1.2),0),
 18:((-60,610,1.12),(-120,620,1.2),0),19:((-270,310,3.3),(-270,305,3.8),0),25:((-200,600,1.12),(-350,600,1.3),0),26:((-440,580,1.75),(-450,560,2.0),3),
 40:((150,600,1.15),(180,590,1.25),0),63:((-90,770,1.5),(-90,750,1.75),2),66:((-250,700,1.3),(-250,700,1.4),0),67:((-260,700,1.38),(-260,700,1.45),0),68:((-260,700,1.45),(-260,700,1.5),0),69:((-150,690,1.25),(-150,690,1.3),0),
 88:((120,640,1.05),(100,630,1.15),0),94:((423,520,2.1),(423,500,2.5),3),112:((-500,650,.92),(-150,630,1.0),0),114:((-260,610,1.35),(-180,590,1.45),1),
 115:((TOWER,500,1.7),(TOWER,420,2.6),0),116:((TOWER,385,3.6),(TOWER,378,4.1),0),122:((TOWER,490,3.1),(TOWER,505,4.6),0),124:((TOWER,500,3.6),(TOWER,510,4.0),0),
 130:((0,620,1.08),(0,630,1.16),0),137:((120,600,1.15),(220,590,1.3),0),141:((-80,670,1.35),(-80,670,1.5),0),148:((-200,700,1.2),(-400,720,1.45),0),
 152:((0,540,1.05),(0,540,1.15),0),153:((0,700,1.15),(0,760,1.45),0),154:((0,850,2.2),(0,845,2.7),0),155:((0,660,1.4),(0,650,1.65),0)}
def camera(k,b,ents,t,u):
    if b['cam'][0]=='px':
        _,x,y,z=b['cam']; return [x,y,z*(1+.06*u)],0
    if EP==1 and k in FREE:
        a,z,bl=FREE[k]; e=ease(u); return [a[i]+(z[i]-a[i])*e for i in range(3)],bl
    cam=b['cam']; kind=cam[0]; by={e['who']:e for e in ents}; push=1+.05*u
    if kind in ('cu','med') and cam[1] in by:
        hx,hy=head(by[cam[1]])
        if kind=='cu': return [hx,hy+25,2.25*push],5
        return [hx,hy+105,1.6*push],3
    if kind=='two':
        hs=[head(by[w]) for w in cam[1:3] if w in by]
        if hs:
            xs=[h[0] for h in hs]; cx=sum(xs)/len(xs); cy=sum(h[1] for h in hs)/len(hs)
            z=clamp(1920/(max(xs)-min(xs)+760),.85,1.55); return [cx,cy+110/z*1.3,z*push],0
    if kind=='track' and cam[1] in by:
        e=by[cam[1]]; return [e['x']+e['f']*120,650,1.12*push],0
    if kind=='wide':
        z=clamp(1920/(cam[2]*U*1.18),.72,1.15); return [cam[1]*U,630,z*push],0
    xs=[e['x'] for e in ents] or [0]
    return [sum(xs)/len(xs),630,1.05*push],0
def props_world(b,t,u,k):
    back=[];front=[];door=0
    for pr in b['props']:
        n=pr['name']
        if pr.get('hand'): continue
        if n=='door':
            sw=pr.get('swing')
            if sw and not door: a0,a1,s0,s1=sw; door=(abs(a0)+(abs(a1)-abs(a0))*ease((u-s0)/max(.01,s1-s0)))/1.5
            continue
        x,y,z=pr['pos']; 
        if pr.get('to'): e=ease(u/.85); x+=(pr['to'][0]-x)*e; y+=(pr['to'][1]-y)*e
        it=dict(name=n,x=x*U,y=GY-y*55-z*230,s=depth(y)*pr.get('scale',1) if n!='pocketboat' else .5,roll=x*4)
        if n=='chain' and b['set']=='drain' and b['chars'].get('dog',{}).get('swim'): it.update(x=150,y=805,s=1)
        if n=='key' and b['set']=='drain': it.update(x=-190+10*math.sin(u*6),y=790+min(1,u*1.2)*60,s=.75)
        if EP==2 and n in ('boat',): it.update(y=880,x=0,s=1.1)
        if EP==2 and n in ('tawa',): it.update(y=632,x=-330)
        if n=='prints': it.update(x=x*U,y=985,s=1)
        if n=='fishbone': it.update(y=935)
        if n in ('vallam','vallam_amma'): it.update(y=770,s=1)
        if n=='cloth': it.update(x=-397,y=728,s=1)
        if n=='splash' and b['set']=='dam_night': it.update(y=1740,s=1.4)
        if n=='pocketboat': it.update(x=36,y=705)
        if n=='glass': continue
        if n=='bananas' and b['set']=='teashop': continue
        if n=='cycle' and 'mash' in b['chars']: continue
        if b['set']=='drain' and b['chars'].get('dog',{}).get('held'):
            if n=='chain': continue
        if n in ('tawa',): it.update(y=632,x=-330,s=1)
        if n=='bananas' and b['set']=='teashop' and z>1.5: it.update(x=-390,y=430)
        if n=='drawer': it.update(x=-605,y=875)
        if n=='shutter': it.update(x=800,y=330,s=1)
        if b['set'] in TABLE and n in ('key','glass'): it.update(y=848,x=0 if n=='key' else 60)
        if n=='shards': it.update(y=848,x=390)
        if n=='steps_wet': it.update(y=880)
        if n in ('boat',) and b['set']=='doorstep': it.update(y=880,x=0,s=1.1)
        if n=='sandal' and b['set']=='yard': it.update(y=900-200,x=x*U-60)
        fr=((y<=-.26 or (n=='chain' and b['set']=='drain')) or n in ('fishbone','prints','vallam','vallam_amma') or n in ('blanket','drawer','key','shards','cloth','boat') or b['set'] in TABLE) and n!='steps_wet'
        (front if fr else back).append(it)
    return back,front,door
states=[]; gt_frames=0
for k,b in enumerate(beats):
    for f in range(b['n']):
        t=f/FPS; gt=b['t0']+t; u=t/b['dur']
        if b['card']: continue
        ents=[entity(b,w,p,t,gt,k) for w,p in b['chars'].items()]
        ents.sort(key=lambda e:e['y'])
        by={x['who']:x for x in ents}
        if 'cycle' in [q['name'] for q in b['props']] and 'mash' in by:
            m=by['mash']; m['cycle']=True
            if not m.get('ride') and m['arm']!='bars': m['cyc_at']=m['x']+m['f']*150
        if b['set']=='drain' and 'appu' in by:
            a=by['appu']
            if a['arm']=='reach' and 'dog' in by and by['dog']['swim']:
                g_=by['dog']; near=ease((t/b['dur']-.55)*3) if b['line'] is None else 1
                if b['line']==37: a['x']=g_['x']-250; a['y']=GY
                a['f']=1; a['turn']=.7; a['lx']=.8
                if near>0 and (b['line']==37 or near>.5): a['grab']=[g_['x']+g_['f']*62, g_['y']-112+ (5*math.sin(gt*23) if b['line']==37 else 0), g_['x']+g_['f']*128, g_['y']-135]
        if 'appu' in by and 'dog' in by and b['chars']['dog'].get('held'):
            a,g_=by['appu'],by['dog']; a.update(arm='hold',arm0='hold',f=1,turn=.3,held_dog=dict(g_)); a['x']=-400; a['y']=GY
            ents=[x for x in ents if x['who']!='dog']
            back_extra=True
        if EP==1 and b['line']==9 and 'appu' in by: by['appu']['props'].append(dict(name='paper',i=1))
        cam,blur=camera(k,b,ents,t,u)
        focus=None
        if any(e.get('win') for e in ents) and b['cam'][0]!='wide' and b['who'] in ('dog','appu','amma'):
            focus=b['who']; blur=4
        back,front,door=props_world(b,t,u,k)
        shake=0
        for x in b['fx']:
            if x.startswith('shake@'):
                q=t-float(x[6:])*b['dur']
                if 0<=q<.8: shake=18*(1-q/.8)
        cam=[cam[0]+shake*math.sin(gt*67),cam[1]+shake*math.cos(gt*83),cam[2]]
        for p in front:
            if p['name']=='sandal' and b['set']=='teashop' and 'mash' in b['chars'] and 'cycle' in [q['name'] for q in b['props']]:
                m=next(e for e in ents if e['who']=='mash')
                if not any(q['i']>=0 and q['name']=='sandal' for q in m['props']): p.update(x=m['x']+m['f']*110,y=m['y']-200)
            if p['name']=='sandal' and b['set']=='yard' and 'dog' in b['chars']:
                d=next(e for e in ents if e['who']=='dog')
                if t>b['dur']*.42: p.update(x=d['x']+d['f']*90,y=d['y']-140)
                else: p.update(x=-9999)
        states.append(dict(file=f'b{k:03d}_{f:04d}',mid=f==int(b['n']*.6),set=b['set'],cam=cam,blur=blur,focus=focus,ch=ents,back=back,front=front,door=door,
            figure=1 if 'figure_full' in b['fx'] else ease((u-.25)*2.5) if 'figure' in b['fx'] else 0,rain='rain' in b['fx'],night='night' in b['fx'] and b['set'] not in DARK,t=t,gt=gt))
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'all'
    sel=states
    if mode=='stills': sel=[s for s in states if s['mid']]
    elif mode.startswith('beats:'):
        ks={int(x) for x in mode[6:].split(',')}; sel=[s for s in states if int(s['file'][1:4]) in ks]
    out='stills' if mode=='stills' else 'frames'
    os.makedirs(out,exist_ok=True)
    with open(out+'.jsonl','w') as fh:
        for s in sel: fh.write(json.dumps(s)+'\n')
    font=base64.b64encode(open('/usr/share/fonts/truetype/malayalam/Uroob-Regular.ttf','rb').read()).decode()
    js=''.join(open(f'{SRC}/../{n}').read() for n in ('lib.js','sets.js','chars.js','page.js'))
    open('page.html','w').write('<!doctype html><meta charset=utf-8><style>@font-face{font-family:Uroob;src:url(data:font/ttf;base64,'+font+')}body{margin:0}</style><canvas id=c width=1280 height=720></canvas><script>'+js+'</script>')
    open('cap.js','w').write('''const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const [src,out,a,n]=process.argv.slice(2);const S=fs.readFileSync(src,'utf8').trim().split('\\n');const b=await chromium.launch();const p=await b.newPage();
let errs=0;p.on('pageerror',e=>{console.log(String(e));process.exit(1)});await p.goto('file://'+process.cwd()+'/page.html');await p.evaluate(()=>document.fonts.load('40px Uroob','അ'));
for(let i=+a;i<S.length;i+=+n){const s=JSON.parse(S[i]);const d=await p.evaluate(s=>draw(s),s);fs.writeFileSync(out+'/'+s.file+'.jpg',Buffer.from(d.split(',')[1],'base64'));}
await b.close();})();''')
    ps=[subprocess.Popen(['node','cap.js',out+'.jsonl',out,str(i),'3']) for i in range(3)]
    print(len(sel),'frames',[p.wait() for p in ps])
