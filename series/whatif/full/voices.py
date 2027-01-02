# records every spoken line of the given scenes and finds the time of each letter
import sys,os,re,json,numpy as np,soundfile as sf,torch
from qwen_tts import Qwen3TTSModel
from transformers import pipeline,Wav2Vec2ForCTC,Wav2Vec2Processor
torch.set_num_threads(4); P=json.load(open('plan.json')); want={int(x) for x in sys.argv[1:]}
os.makedirs('vo',exist_ok=True)
todo=[i for s in P['S'] if s['n'] in want for i in s['items'] if i['t']=='line' and not os.path.exists(f"vo/{i['id']}.json")]
print('lines',len(todo),flush=True)
if not todo: sys.exit()
m=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign',device_map='cpu',dtype=torch.bfloat16)
asr=pipeline('automatic-speech-recognition',model='openai/whisper-base.en')
N='facebook/wav2vec2-base-960h'; proc=Wav2Vec2Processor.from_pretrained(N); am=Wav2Vec2ForCTC.from_pretrained(N).eval(); VOC=proc.tokenizer.get_vocab()
natural=" Speak naturally, like a real person in this moment, never like reading aloud."
F=json.load(open('vo/f0.json')) if os.path.exists('vo/f0.json') else {}
def words(s): return re.sub(r"[^A-Z' ]",' ',s.upper().replace('-',' ')).split()
def err(ref,hyp):
    r,h=[w.replace("'",'') for w in words(ref)],[w.replace("'",'') for w in words(hyp)]; d=list(range(len(h)+1))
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
        lo,hi=int(sr/450),int(sr/65); j=lo+int(np.argmax(r[lo:hi]))
        if r[j]>.4*r[0]: out.append(sr/j)
    return float(np.median(out)) if out else 0.0
def to16(a,sr): return np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a).astype(np.float32)
def align(x,text):
    with torch.inference_mode(): e=torch.log_softmax(am(proc(x,sampling_rate=16000,return_tensors='pt').input_values).logits[0],-1).numpy()
    W=words(text); s='|'.join(W); t=[VOC[c] for c in s]; T,n=len(e),len(t)
    D=np.full((T+1,n+1),-1e18); B=np.zeros((T+1,n+1),bool); D[0,0]=0
    for i in range(1,T+1):
        stay=D[i-1]+np.r_[e[i-1,0],np.maximum(e[i-1,0],e[i-1,t])]; step=np.r_[-1e18,D[i-1,:-1]+e[i-1,t]]
        B[i]=step>stay; D[i]=np.maximum(stay,step)
    j=n; start=[0]*n
    for i in range(T,0,-1):
        if j and B[i,j]: start[j-1]=i-1; j-=1
    dt=len(x)/16000/T; chars=[(c,round(start[q]*dt,3)) for q,c in enumerate(s)]
    out=[]; q=0
    for w in W:
        end=chars[q+len(w)][1] if q+len(w)<n else len(x)/16000
        out.append((w,chars[q][1],end)); q+=len(w)+1
    return {'chars':chars,'words':out}
for it in todo:
    seed,desc=P['V'][it['char']]; text=it['en']; cap=len(text.split())*.7+3.5; takes=[]
    for n in range(4):
        if n>=2 and takes and min(t[1] for t in takes)<=.08: break
        torch.manual_seed(seed+1000*n)
        a,sr=m.generate_voice_design(text=text,language='English',instruct=desc+' '+it['how']+natural,max_new_tokens=int(cap*12)+12); a=a[0]
        if len(a)/sr>=cap and takes: continue
        takes.append((a,err(text,asr(to16(a,sr))['text'])+(1 if len(a)/sr>=cap else 0),f0(a,sr)))
    F.setdefault(it['char'],[]).extend(round(t[2],1) for t in takes if t[2]); usual=float(np.median(F[it['char']])) if F[it['char']] else 150
    best=min(takes,key=lambda v:2*v[1]+(abs(np.log2(v[2]/usual)) if v[2] else 1)); a=best[0]
    a=a*(0.09/max(np.sqrt((a**2).mean()),1e-4))**.6; sf.write(f"vo/{it['id']}.wav",a,sr)
    meta=align(to16(a,sr),text); meta['err']=round(best[1],2); meta['dur']=len(a)/sr
    json.dump(meta,open(f"vo/{it['id']}.json",'w')); json.dump(F,open('vo/f0.json','w'))
    print(it['id'],it['char'],'err',meta['err'],round(meta['dur'],1),'s',flush=True)
