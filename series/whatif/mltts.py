# Malayalam preview voices: one model, each character shifted to its own pitch and pace
import sys,re,os,json,numpy as np,soundfile as sf
sys.path.insert(0,'../mlm')
from indic_tiny_tts import TinyTTSOnnx
t=TinyTTSOnnx.from_pretrained('../mlm',threads=2); sr=t.sample_rate
# base voice, pitch factor, pace
W={'N':('male',1.0,1.0),'hero':('male',1.09,1.0),'leo':('male',1.2,1.08),'vale':('male',.85,.84),'rider':('male',1.14,1.04),'law':('male',.94,.98),
   'nina':('female',1.0,.98),'mum':('female',.9,.93),'rosa':('female',.83,.9),'girl':('female',1.12,.96),'mia':('female',1.3,1.0)}
exec('Q='+open('full.py').read().split('\nQ=')[1].split('\nm=None')[0])
T=open('ml.txt').read().strip().split('\n'); os.makedirs('ml',exist_ok=True)
def say(text,who):
    v,pt,pace=W[who]; a=t.synthesize(text,voice=v,speed=pace/pt)
    return np.interp(np.arange(0,len(a)-1,pt),np.arange(len(a)),a).astype(np.float32)
seg={}
for i,s in enumerate(T):
    out=[]; q=0; g=[]; pos=0
    for p in [p for p in re.split(r'("[^"]*")',s) if p.strip(' .,')]:
        who='N'
        if p.startswith('"') and i in Q: who=Q[i][min(q,len(Q[i])-1)][0]; q+=1
        a=say(p.strip(' ",'),who); a=a*(0.09/max(np.sqrt((a**2).mean()),1e-4))**0.7; a=np.r_[a,np.zeros(int(sr*.22))]
        g.append((who,round(pos/sr,2),round((pos+len(a))/sr,2))); pos+=len(a); out.append(a)

    sf.write(f'ml/{i:03d}.wav',np.concatenate(out),sr); seg[i]=g
json.dump(seg,open('ml/seg.json','w'))
print('ml done',sr,round(sum(sf.info(f'ml/{i:03d}.wav').duration for i in range(len(T)))/60,1),'min')
