# finds when every letter and word is spoken (forced alignment with a CTC speech model)
import json,re,numpy as np,soundfile as sf,torch
from transformers import Wav2Vec2ForCTC,Wav2Vec2Processor
N='facebook/wav2vec2-base-960h'; P=Wav2Vec2Processor.from_pretrained(N); m=Wav2Vec2ForCTC.from_pretrained(N).eval()
L=["Sam. You made it to the bridge. There's a red car waiting on the other side.","Put the bag in that car, and every dollar you owe me is gone.",
   "No. First, I need to know what's inside.","No, you don't. Open it, and at nine o'clock tomorrow, your family sleeps on the street.",
   "Forty four days ago, I had a home. I had a good life."]
V=P.tokenizer.get_vocab(); out=[]
for k,text in enumerate(L):
    a,sr=sf.read(f'v{k}.wav'); x=np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a).astype(np.float32)
    with torch.inference_mode(): e=torch.log_softmax(m(P(x,sampling_rate=16000,return_tensors='pt').input_values).logits[0],-1).numpy()
    words=re.sub(r"[^A-Z' ]",'',text.upper()).split(); t=[V[c] for c in '|'.join(words)]; T,n=len(e),len(t)
    D=np.full((T+1,n+1),-1e18); B=np.zeros((T+1,n+1),int); D[0,0]=0
    for i in range(1,T+1):   # stay on the current letter (blank or repeat) or step to the next
        stay=D[i-1]+np.r_[e[i-1,0],np.maximum(e[i-1,0],e[i-1,t])]
        step=np.r_[-1e18,D[i-1,:-1]+e[i-1,t]]
        B[i]=step>stay; D[i]=np.maximum(stay,step)
    j=n; start=[0]*n
    for i in range(T,0,-1):
        if B[i,j]: start[j-1]=i-1; j-=1
    dt=len(x)/16000/T; chars=[('|' if c=='|' else c,round(start[q]*dt,3)) for q,c in enumerate('|'.join(words))]
    W=[]; q=0
    for w in words:
        end=chars[q+len(w)][1] if q+len(w)<n else len(x)/16000
        W.append((w,chars[q][1],end)); q+=len(w)+1
    out.append({'chars':chars,'words':W}); print(k,[(w,a_) for w,a_,_ in W])
json.dump(out,open('align.json','w'))
