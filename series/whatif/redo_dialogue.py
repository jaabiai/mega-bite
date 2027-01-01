# re-records only the spoken dialogue: 4 takes each, keeps the clearest take closest to the character's usual pitch
import sys,re,os,numpy as np,soundfile as sf,torch
sys.path.insert(0,'../img'); from shots import S
from qwen_tts import Qwen3TTSModel
from transformers import pipeline
torch.set_num_threads(2)
src=open('full.py').read(); exec(src.split('torch.set_num_threads(2)')[1].split('\nm=None')[0])
natural=" Speak naturally, like a real person in this moment, conversational, never like reading aloud."
def f0(a,sr):
    out=[]
    for k in range(0,len(a)-2048,1024):
        x=a[k:k+2048]
        if np.sqrt((x**2).mean())<.03: continue
        x=x-x.mean(); f=np.fft.rfft(x,4096); r=np.fft.irfft(f*np.conj(f))[:2048]
        lo,hi=int(sr/400),int(sr/65); j=lo+int(np.argmax(r[lo:hi]))
        if r[j]>.4*r[0]: out.append(sr/j)
    return float(np.median(out)) if out else 0.0
def words(s): return re.sub(r"[^a-z ]"," ",s.lower().replace("'","")).split()
def err(ref,hyp):
    r,h=words(ref),words(hyp); d=list(range(len(h)+1))
    for i,x in enumerate(r,1):
        p,d[0]=d[0],i
        for j,y in enumerate(h,1): p,d[j]=d[j],min(d[j]+1,d[j-1]+1,p+(x!=y))
    return d[-1]/max(len(r),1)
m=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign',device_map='cpu',dtype=torch.bfloat16)
asr=pipeline('automatic-speech-recognition',model='openai/whisper-base.en')
T=[]
for i in sorted(Q):
    for k,p in enumerate(re.findall(r'"([^"]*)"',S[i][0])):
        who,how=Q[i][k]; desc,seed=W[who]; cap=len(p.split())*0.7+3; takes=[]
        for n in range(4):
            torch.manual_seed(seed+1000*n)
            a,sr=m.generate_voice_design(text=p,language='English',instruct=desc+' '+how+natural,max_new_tokens=int(cap*12)+12); a=a[0]
            if len(a)/sr>=cap: continue
            x=np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a).astype(np.float32)
            takes.append((a,err(p,asr(x)['text']),f0(a,sr)))
        assert takes,(i,k)
        T.append((i,k,who,takes)); print(i,k,who,[(round(e,2),round(f)) for _,e,f in takes],flush=True)
usual={w:np.median([f for _,_,x,t in T if x==w for _,_,f in t if f]) for w in {x for _,_,x,_ in T}}
new={}
for i,k,who,t in T:
    best=min(t,key=lambda v:2*v[1]+(abs(np.log2(v[2]/usual[who])) if v[2] else 1)); a=best[0]
    new[i,k]=a*(0.09/max(np.sqrt((a**2).mean()),1e-4))**0.6; print('pick',i,k,who,'err',round(best[1],2),'f0',round(best[2]),'usual',round(float(usual[who])),flush=True)
# put the new takes back between the narrator pieces already recorded
for i in sorted(Q):
    v,sr=sf.read(f'vo_old/{i:03d}.wav'); parts=[p for p in re.split(r'("[^"]*")',S[i][0]) if p.strip(' .')]
    z=np.r_[False,v==0,False]; e=np.flatnonzero(z[1:]!=z[:-1]).reshape(-1,2)
    cuts=[0]+[y for x,y in e if y-x>=int(sr*.24)][:len(parts)-1]+[len(v)]; assert len(cuts)==len(parts)+1,i
    out=[];k=0
    for n,p in enumerate(parts):
        if p.startswith('"'): out+=[new[i,k],np.zeros(int(sr*.25))]; k+=1
        else: out.append(v[cuts[n]:cuts[n+1]])
    sf.write(f'vo/{i:03d}.wav',np.concatenate(out),sr)
print('redo done',flush=True)
