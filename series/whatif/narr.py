import sys,json,re,os,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,'.')
from shots import S
from kokoro_onnx import Kokoro
from huggingface_hub import hf_hub_download as d
# voice, speed, pitch (1 = as is)
V={'N':('am_michael',.92,1),'hero':('am_puck',.95,1),'leo':('am_eric',1.0,1),'vale':('bm_george',.82,.95),'rosa':('bf_isabella',.9,.94),'nina':('af_heart',.95,1),
   'mum':('bf_emma',.9,.97),'mia':('af_sky',.92,1.2),'rider':('am_liam',1.0,1),'law':('bm_lewis',.95,1),'girl':('af_nicole',.95,1)}
np.savez('../tts/voices_all.npz',**{v:np.fromfile(d('onnx-community/Kokoro-82M-v1.0-ONNX',f'voices/{v}.bin'),dtype=np.float32).reshape(-1,1,256) for v,_,_ in V.values()})
k=Kokoro('../tts/model.onnx','../tts/voices_all.npz')
# who speaks each quoted part of a shot, in order; found by a piece of its text
Q={"We can't lose":['leo'],"my boy.\"":['vale'],"Just a formality":['vale'],"Forty-five days, my boy":['vale'],"says Nina, smiling":['nina','nina'],"I can't pay,\" you say":['hero','rosa'],
 "All of them?":['hero','hero'],"Especially that one":['rosa'],"What can you do that":['rosa'],"\"Nothing.\"":['hero'],"Who did that":['rosa','hero'],"Rosa doesn't laugh":['rosa','rosa'],
 "very small needle":['vale'],"lovely laugh":['vale','vale'],"past your warehouse":['nina','nina'],"forgive the money":['nina','nina'],"How many days?\"":['mum'],"Twenty-four":['hero'],"brown book and picks":['nina'],
 "tried so hard":['vale','vale'],"rather owe you":['hero','hero'],"I want to pay now":['rider','rider'],"And the interest":['vale'],"explain that rate":['law'],"\"I can't pay,\" she says":['girl','hero'],"Now. How many days":['hero']}
os.makedirs('nar',exist_ok=True); D=[]; used=set()
for i,(t,*_) in enumerate(S):
    who=next((w for key,w in Q.items() if key in t),None)
    parts=[p for p in re.split(r'("[^"]*")',t) if p.strip(' .')]; out=[]; q=0
    for p in parts:
        spk='N'
        if p.startswith('"') and who: spk=who[q]; q+=1; used.add(i)
        v,sp,pt=V[spk]; a,sr=k.create(p.strip(' "'),voice=v,speed=sp/pt)
        if pt!=1: a=np.interp(np.arange(0,len(a)-1,pt),np.arange(len(a)),a)
        out+=[a,np.zeros(int(sr*.18))]
    a=np.concatenate(out); sf.write(f'nar/{i:03d}.wav',a,24000); D.append(round(len(a)/24000,2))
    if who: assert q==len(who),(t,q,who)
    else: assert '"' not in t,t
json.dump(D,open('dur.json','w'))
a=np.concatenate([np.r_[sf.read(f'nar/{i:03d}.wav')[0],np.zeros(4000)] for i in range(len(S))]); sf.write('narration.wav',a,24000)
subprocess.run('ffmpeg -v error -y -i narration.wav -af loudnorm=I=-16 -b:a 96k voices.mp3',shell=True)
print(len(used),'dialogue shots',round(len(a)/24000/60,1),'min')
