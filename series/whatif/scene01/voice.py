# voices for one scene: 4 takes per line, keep the clearest one closest to the character's usual pitch
import sys,re,json,numpy as np,soundfile as sf,torch
from qwen_tts import Qwen3TTSModel
from transformers import pipeline
torch.set_num_threads(2)
W={'hero':("A thirty two year old man with a slightly rough, tired American voice.",41),
   'vale':("A seventy year old man with a soft, gentle, polite voice.",11)}
L=[('vale',"Sam. You made it to the bridge. There's a red car waiting on the other side.","Phone call. Calm, slow, friendly, completely in control."),
   ('vale',"Put the bag in that car, and every dollar you owe me is gone.","Phone call. Smooth and tempting, slow."),
   ('hero',"No. First, I need to know what's inside.","Standing in heavy rain, tense, breathing hard, voice shaking but firm."),
   ('vale',"No, you don't. Open it, and at nine o'clock tomorrow, your family sleeps on the street.","Very quiet and slow, the friendliness gone, a cold threat."),
   ('hero',"Forty four days ago, I had a home. I had a good life.","Talking to himself, low, full of regret, slow.")]
natural=" Speak naturally, like a real person in this moment, never like reading aloud."
def words(s): return re.sub(r"[^a-z ]"," ",s.lower().replace("'","")).split()
def err(ref,hyp):
    r,h=words(ref),words(hyp); d=list(range(len(h)+1))
    for i,x in enumerate(r,1):
        p,d[0]=d[0],i
        for j,y in enumerate(h,1): p,d[j]=d[j],min(d[j]+1,d[j-1]+1,p+(x!=y))
    return d[-1]/max(len(r),1)
def f0(a,sr):
    out=[]
    for k in range(0,len(a)-2048,1024):
        x=a[k:k+2048]
        if np.sqrt((x**2).mean())<.03: continue
        x=x-x.mean(); r=np.fft.irfft(np.abs(np.fft.rfft(x,4096))**2)[:2048]
        lo,hi=int(sr/400),int(sr/65); j=lo+int(np.argmax(r[lo:hi]))
        if r[j]>.4*r[0]: out.append(sr/j)
    return float(np.median(out)) if out else 0.0
m=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign',device_map='cpu',dtype=torch.bfloat16)
asr=pipeline('automatic-speech-recognition',model='openai/whisper-base.en')
T=[]
for k,(who,text,how) in enumerate(L):
    desc,seed=W[who]; cap=len(text.split())*.7+3; takes=[]
    for n in range(4):
        torch.manual_seed(seed+1000*n)
        a,sr=m.generate_voice_design(text=text,language='English',instruct=desc+' '+how+natural,max_new_tokens=int(cap*12)+12); a=a[0]
        if len(a)/sr>=cap: continue
        x=np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a).astype(np.float32)
        takes.append((a,err(text,asr(x)['text']),f0(a,sr)))
    T.append((k,who,takes,sr)); print(k,who,[(round(e,2),round(f)) for _,e,f in takes],flush=True)
usual={w:np.median([f for _,x,t,_ in T if x==w for _,_,f in t if f]) for w in W}
for k,who,t,sr in T:
    best=min(t,key=lambda v:2*v[1]+(abs(np.log2(v[2]/usual[who])) if v[2] else 1)); a=best[0]
    sf.write(f'v{k}.wav',a*(0.09/max(np.sqrt((a**2).mean()),1e-4))**.6,sr); print('pick',k,'err',round(best[1],2),round(len(a)/sr,1),'s',flush=True)
