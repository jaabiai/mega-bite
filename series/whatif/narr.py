import sys,json,numpy as np,soundfile as sf
sys.path.insert(0,'.')
from shots import S
from kokoro_onnx import Kokoro
k=Kokoro('../tts/model.onnx','../tts/voices.npz'); D=[]
import os; os.makedirs('nar',exist_ok=True)
for i,(t,*_) in enumerate(S):
    a,sr=k.create(t,voice='am_michael',speed=0.92); sf.write(f'nar/{i:03d}.wav',a,sr); D.append(round(len(a)/sr,2))
json.dump(D,open('dur.json','w')); print(len(S),'shots',round(sum(D)/60,1),'min, longest',max(D))
