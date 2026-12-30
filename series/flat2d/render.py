import base64,json,wave,subprocess,math,sys,os
import numpy as np
ROOT='..'; FPS=24; SR=24000
A=json.load(open(f'{ROOT}/align1.json'))
def load(i):
    w=wave.open(f'{ROOT}/voice/{i:03d}.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
# line, speaker, gap before
seq=[(9,'a',1.0),(10,'s',.9),(11,'a',.5),(12,'s',.8),(13,'a',.5)]
t=0; L={}
for i,who,gap in seq:
    a=load(i); t+=gap; L[i]=dict(t=t,d=len(a)/SR,who=who,a=a); t+=len(a)/SR
TOTAL=t+1.2
mix=np.zeros(int(TOTAL*SR),np.float32)
for l in L.values():
    j=int(l['t']*SR); mix[j:j+len(l['a'])]+=l['a']
mix.tofile('mix.f32')
def at(i,word,line_text=json.load(open(f'{ROOT}/lines.json'))):
    s=line_text[i][3]; k=s.index(word); n=sum(1 for c in s[:k] if '\u0d00'<=c<='\u0d7f')
    al=A[str(i)]; return L[i]['t']+al[min(n,len(al)-1)][1]
def vis(i,t):
    l=L[i]; rel=t-l['t']
    if not 0<=rel<l['d']: return 0,'mid'
    j=int(rel*SR); e=np.sqrt(np.mean(l['a'][max(0,j-400):j+600]**2)+1e-9)
    ref=np.percentile(np.abs(l['a']),95)*.55
    v=min(1,e/ref); 
    ch='അ'
    for c,s in A[str(i)]:
        if s<=rel: ch=c
        else: break
    shape='round' if ch in 'ഉഊഒഓുൂൊോ' else 'wide' if ch in 'ഇഈഎഏിീെേ' else 'open' if ch in 'അആാ' else 'mid'
    if ch in 'മപബഭഫ': v*=.15
    return float(v),shape
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
T=lambda i:L[i]['t']; E=lambda i:L[i]['t']+L[i]['d']
# (start, centre x, centre y, zoom0, zoom1, blur)
shots=[(0,960,568,1.06,1.11,0),
 (at(9,'അച്ഛന്റെ'),560,560,1.9,2.02,5),
 (E(9)+.1,960,262,3.3,3.7,0),
 (T(10)-.15,1330,560,1.85,1.95,5),
 (T(11)-.2,560,550,2.0,2.1,5),
 (at(11,'പത്ത്'),560,525,2.45,2.65,7),
 (at(11,'എന്ത്'),960,590,1.15,1.2,0),
 (E(11)+.1,1330,540,2.2,2.45,6),
 (T(12)+.75,1280,815,2.5,2.65,0),
 (T(13)-.2,560,550,2.0,2.1,5),
 (E(13)+.15,960,568,1.13,1.06,0)]
def keys(t,ks):
    cur=ks[0][1].copy(); prev=cur.copy(); since=0
    for s,d in ks:
        if t>=s: prev=cur.copy(); cur.update(d); since=s
    u=ease((t-since)/.28); out={}
    for k,v in cur.items():
        out[k]=prev[k]+(v-prev[k])*u if isinstance(v,(int,float)) else v
    out['arm0']=prev['arm']; out['au']=u
    return out
N=dict(arm='rest',lid=.0,brow=0.,tilt=0.,smile=.3,lx=.3,ly=0.,turn=.3,tiltH=0.,wide=1.)
ak=[(0,{**N,'arm':'form','ly':.7,'lx':.1}),
 (at(9,'അമ്മേ'),dict(lx=.9,ly=0,turn=.8,brow=.3)),
 (at(9,'അച്ഛന്റെ'),dict(brow=.9,tilt=-.7,smile=-.1,wide=1.1,tiltH=.05)),
 (E(10),dict(arm='down',lid=.45,brow=-.1,tilt=.3,smile=-.4,tiltH=0,wide=1)),
 (T(11),dict(arm='explain',lid=.1,brow=-.3,tilt=1.0,smile=-.3)),
 (at(11,'പത്ത്'),dict(brow=-.5,tilt=1.4,smile=-.7,tiltH=-.04)),
 (at(11,'എന്ത്'),dict(brow=.6,tilt=-.6,wide=1.1)),
 (E(11)+.3,dict(arm='rest',brow=0,tilt=-.6,smile=-.6,wide=1,lx=.9)),
 (T(13)-.1,dict(lid=.55,brow=-.2,tilt=.2,smile=-.4,lx=-.8,turn=-.2,tiltH=-.07)),
 (E(13),dict(lx=.2,ly=.8,turn=.2))]
M={**N,'lx':-.3,'turn':-.3,'smile':.2}
sk=[(0,{**M,'ly':.6}),
 (at(9,'അമ്മേ')+.3,dict(lx=-.9,ly=0,turn=-.8,smile=.5)),
 (at(9,'അച്ഛന്റെ')+.3,dict(smile=-.2,brow=.8,tilt=-.8,wide=1.15)),
 (E(9)+.2,dict(lx=.8,ly=.5,turn=.3,smile=-.4,brow=.1,tilt=-1.2,lid=.25,wide=1,tiltH=.07)),
 (T(10)+.2,dict(arm='think',lx=.6,ly=-.5,smile=.1)),
 (T(11)+1.5,dict(arm='rest',lx=-.4,ly=.7,smile=-.5,lid=.35,tiltH=.1)),
 (E(11),dict(lx=.1,ly=.9,tilt=-1.4,lid=.4)),
 (T(12),dict(arm='push',lx=-.9,ly=.2,turn=-.7,lid=.0,brow=-.2,tilt=.5,smile=-.1,tiltH=0)),
 (at(12,'കഴിക്ക്'),dict(arm='point',brow=-.4,tilt=.9)),
 (E(13),dict(arm='rest',brow=.2,tilt=-1.0,lx=.7,ly=.5,turn=.2,smile=-.3,lid=.3,tiltH=.08))]
def state(t):
    a=keys(t,ak); s=keys(t,sk)
    for c,who,off in ((a,'a',0.0),(s,'s',1.3)):
        c['open'],c['shape']=0,'mid'
        for i,l in L.items():
            if l['who']==who and 0<=t-l['t']<l['d']:
                c['open'],c['shape']=vis(i,t)
                c['tiltH']+=.018*math.sin((t-l['t'])*4.2)
        p=(t+off)%3.3; c['blink']=1 if p<.09 else .5 if p<.17 else 0
        c['bob']=4*math.sin(t*2.1+off)
    cur=[x for x in shots if x[0]<=t][-1]
    k=shots.index(cur); end=shots[k+1][0] if k+1<len(shots) else TOTAL
    u=(t-cur[0])/max(.1,end-cur[0])
    tag='സുധ — അപ്പുവിന്റെ അമ്മ' if T(10)-.15<=t<E(10)+.3 else None
    return dict(t=t,a=a,s=s,cam=[cur[1],cur[2],cur[3]+(cur[4]-cur[3])*u],blur=cur[5],tag=tag)
states=[state(f/FPS) for f in range(int(TOTAL*FPS))]
if sys.argv[1:]==['stills']:
    states=[state(x) for x in (0.6,at(9,'അച്ഛന്റെ')+.5,E(9)+.6,T(10)+.6,at(11,'പത്ത്')+.4,at(11,'എന്ത്')+.6,E(11)+.6,at(12,'കഴിക്ക്')+.2,T(13)+.5)]
font=base64.b64encode(open('/usr/share/fonts/truetype/malayalam/Uroob-Regular.ttf','rb').read()).decode()
open('page.html','w').write(open('scene.html').read().replace('FONT',font))
json.dump(states,open('states.json','w'))
js='''
const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process');
(async()=>{const S=JSON.parse(fs.readFileSync('states.json'));const b=await chromium.launch();const p=await b.newPage();
p.on('pageerror',e=>{console.log(e);process.exit(1)});
await p.goto('file://'+process.cwd()+'/page.html');await p.evaluate(()=>document.fonts.load('40px Uroob','അ'));
const still=process.argv[2]=='stills';let ff;
if(!still)ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-r','24','-c:v','mjpeg','-i','-','-f','f32le','-ar','24000','-ac','1','-i','mix.f32','-af','loudnorm=I=-15:TP=-2','-ar','48000','-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','sample.mp4'],{stdio:['pipe','inherit','inherit']});
let i=0;for(const s of S){const d=await p.evaluate(s=>draw(s),s);const buf=Buffer.from(d.split(',')[1],'base64');
if(still)fs.writeFileSync('st'+(i++)+'.jpg',buf);else if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));}
if(ff){ff.stdin.end();await new Promise(r=>ff.on('close',r));}await b.close();})();
'''
open('cap.js','w').write(js)
subprocess.run(['node','cap.js']+sys.argv[1:],check=True)
print(TOTAL,len(states))
