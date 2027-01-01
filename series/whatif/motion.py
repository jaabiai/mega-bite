# one motion clip per shot part; the speaker's mouth moves, everyone else keeps it closed. Restartable.
import sys,os,gc,time,glob,json,torch
from PIL import Image
sys.path.insert(0,'.')
from shots import S
exec('Q='+open('../q/full.py').read().split('\nQ=')[1].split('\nm=None')[0])
D={'hero':'the man with dark teal hair','nina':'the woman with the black bun','mum':'the older woman with glasses','vale':'the old man in the black suit',
   'rosa':'the old woman with the red scarf','leo':'the blond man','rider':'the young man in the helmet','law':'the young man with glasses','girl':'the young woman'}
SPLIT={51:('hero','rosa'),59:('rosa','hero'),138:('girl','hero')}   # two speakers: show each one close
LEFT={'hero'}
os.makedirs('crop',exist_ok=True); os.makedirs('mv',exist_ok=True)
J=[]
for i,s in enumerate(S):
    base=s[3]
    if i in SPLIT:
        for k,who in enumerate(SPLIT[i]):
            im=Image.open(f'sc/{i:03d}.png'); x=60 if who in LEFT else 1024-620
            im.crop((x,40,x+560,40+331)).resize((704,416),Image.LANCZOS).save(f'crop/{i:03d}_{k}.png')
            J.append((f'{i:03d}_{k}',f'crop/{i:03d}_{k}.png',f'{D[who]} is talking, mouth opening and closing, expressive face, small head and hand movements.'))
    else:
        if i in Q:
            who=Q[i][0][0]; solo=len(s[1])<2
            p=f'{base}. {D[who]} is talking, mouth opening and closing clearly, expressive face and small gestures. '+('The same single person stays in view the whole time.' if solo else 'The listener keeps a closed mouth.')
        else: p=f'{base}. Natural gentle body movement, blinking, mouths closed.'
        J.append((f'{i:03d}',f'sc/{i:03d}.png',p))
first=list(range(73,87))
J.sort(key=lambda j:(int(j[0][:3]) not in first,j[0]))
J=[j for j in J if not os.path.exists(f'mv/{j[0]}.mp4')]
print('todo',len(J),flush=True)
if not J: sys.exit()
from diffusers import LTXConditionPipeline,LTXVideoTransformer3DModel,AutoencoderKLLTXVideo,FlowMatchEulerDiscreteScheduler
from diffusers.utils import export_to_video
from transformers import T5EncoderModel,T5TokenizerFast
torch.set_num_threads(4); dt=torch.bfloat16
R=glob.glob('/root/.cache/huggingface/hub/models--Lightricks--LTX-Video/snapshots/*')[0]; C=R+'/ltxv-2b-0.9.8-distilled.safetensors'
tok=T5TokenizerFast.from_pretrained(R,subfolder='tokenizer')
if not os.path.exists('emb.pt'): torch.save({},'emb.pt')
E=torch.load('emb.pt',weights_only=True)
need=[j for j in J if j[2] not in E]
if need:
    te=T5EncoderModel.from_pretrained(R,subfolder='text_encoder',torch_dtype=dt)
    with torch.inference_mode():
        for j in need:
            t=tok('2D cartoon animation. '+j[2]+' Static camera.',padding='max_length',max_length=128,truncation=True,return_tensors='pt')
            E[j[2]]=(te(t.input_ids)[0].clone(),t.attention_mask.bool())
    torch.save(E,'emb.pt'); del te; gc.collect()
print('encoded',flush=True)
tr=LTXVideoTransformer3DModel.from_single_file(C,torch_dtype=dt); vae=AutoencoderKLLTXVideo.from_single_file(C,torch_dtype=dt); vae.enable_tiling()
p=LTXConditionPipeline(scheduler=FlowMatchEulerDiscreteScheduler.from_pretrained(R,subfolder='scheduler',use_dynamic_shifting=False,shift_terminal=None),vae=vae,text_encoder=None,tokenizer=tok,transformer=tr)
for name,img,pr in J:
    t0=time.time(); e,m=E[pr]
    v=p(image=Image.open(img).convert('RGB').resize((704,416),Image.LANCZOS),prompt_embeds=e,prompt_attention_mask=m,width=704,height=416,num_frames=73,
        timesteps=[1000,993.7,987.5,981.2,975,909.4,725,421.9],guidance_scale=1.0,decode_timestep=0.05,decode_noise_scale=0.025,generator=torch.Generator().manual_seed(5)).frames[0]
    export_to_video(v,f'mv/{name}.tmp.mp4',fps=24); os.rename(f'mv/{name}.tmp.mp4',f'mv/{name}.mp4'); print(name,round(time.time()-t0),'s',flush=True)
