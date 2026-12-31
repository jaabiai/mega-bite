import sys,json,gc,time,glob,torch
from diffusers import LTXConditionPipeline,LTXVideoTransformer3DModel,AutoencoderKLLTXVideo,FlowMatchEulerDiscreteScheduler
from diffusers.utils import export_to_video
from transformers import T5EncoderModel,T5TokenizerFast
from PIL import Image
torch.set_num_threads(4)
R=glob.glob('/root/.cache/huggingface/hub/models--Lightricks--LTX-Video/snapshots/*')[0]
C=R+'/ltxv-2b-0.9.8-distilled.safetensors'; dt=torch.bfloat16
jobs=json.load(open(sys.argv[1]))
tok=T5TokenizerFast.from_pretrained(R,subfolder='tokenizer'); te=T5EncoderModel.from_pretrained(R,subfolder='text_encoder',torch_dtype=dt)
E=[]
with torch.inference_mode():
    for j in jobs:
        t=tok(j['prompt'],padding='max_length',max_length=128,truncation=True,return_tensors='pt')
        E.append((te(t.input_ids)[0],t.attention_mask.bool()))
del te; gc.collect(); print('encoded',flush=True)
tr=LTXVideoTransformer3DModel.from_single_file(C,torch_dtype=dt); vae=AutoencoderKLLTXVideo.from_single_file(C,torch_dtype=dt); vae.enable_tiling()
p=LTXConditionPipeline(scheduler=FlowMatchEulerDiscreteScheduler.from_pretrained(R,subfolder='scheduler',use_dynamic_shifting=False,shift_terminal=None),vae=vae,text_encoder=None,tokenizer=tok,transformer=tr)
for j,(e,m) in zip(jobs,E):
    t0=time.time()
    v=p(image=Image.open(j['img']).convert('RGB').resize((704,416),Image.LANCZOS),prompt_embeds=e,prompt_attention_mask=m,width=704,height=416,num_frames=j.get('n',49),
        timesteps=[1000,993.7,987.5,981.2,975,909.4,725,421.9],guidance_scale=1.0,decode_timestep=0.05,decode_noise_scale=0.025,generator=torch.Generator().manual_seed(5)).frames[0]
    export_to_video(v,j['out'],fps=24); print(j['out'],round(time.time()-t0),'s',flush=True)
