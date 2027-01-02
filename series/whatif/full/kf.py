# body movement between two drawn poses (first and last frames fixed)
import sys,os,glob,json,time,gc,torch
from PIL import Image
torch.set_num_threads(4); P=json.load(open('plan.json')); want={int(x) for x in sys.argv[1:]}
os.makedirs('kf',exist_ok=True)
J=list(dict.fromkeys((i['from'],i['pose']) for s in P['S'] if s['n'] in want for i in s['items'] if i.get('from')))
J=[(a,b) for a,b in J if not os.path.exists(f'kf/{a}__{b}.mp4')]
print('todo',len(J),flush=True)
if not J: sys.exit()
from diffusers import LTXConditionPipeline,LTXVideoTransformer3DModel,AutoencoderKLLTXVideo,FlowMatchEulerDiscreteScheduler
from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
from diffusers.utils import export_to_video
from transformers import T5EncoderModel,T5TokenizerFast
dt=torch.bfloat16
R=glob.glob('/root/.cache/huggingface/hub/models--Lightricks--LTX-Video/snapshots/*')[0]; C=R+'/ltxv-2b-0.9.8-distilled.safetensors'
tok=T5TokenizerFast.from_pretrained(R,subfolder='tokenizer'); te=T5EncoderModel.from_pretrained(R,subfolder='text_encoder',torch_dtype=dt); E={}
with torch.inference_mode():
    for a,b in J:
        t=tok(f"2D cartoon animation. The character smoothly moves: {P['G'][b][1]}. Mouth stays closed. Natural movement, static camera, same character.",padding='max_length',max_length=128,truncation=True,return_tensors='pt')
        E[b]=(te(t.input_ids)[0].clone(),t.attention_mask.bool())
del te; gc.collect()
tr=LTXVideoTransformer3DModel.from_single_file(C,torch_dtype=dt); vae=AutoencoderKLLTXVideo.from_single_file(C,torch_dtype=dt); vae.enable_tiling()
p=LTXConditionPipeline(scheduler=FlowMatchEulerDiscreteScheduler.from_pretrained(R,subfolder='scheduler',use_dynamic_shifting=False,shift_terminal=None),vae=vae,text_encoder=None,tokenizer=tok,transformer=tr)
for a,b in J:
    t0=time.time(); im=lambda x:Image.open(f'pose/{x}.png').convert('RGB').resize((768,448),Image.LANCZOS)
    v=p(conditions=[LTXVideoCondition(image=im(a),frame_index=0),LTXVideoCondition(image=im(b),frame_index=24)],prompt_embeds=E[b][0],prompt_attention_mask=E[b][1],
        width=768,height=448,num_frames=25,timesteps=[1000,993.7,987.5,981.2,975,909.4,725,421.9],guidance_scale=1.0,decode_timestep=0.05,decode_noise_scale=0.025,generator=torch.Generator().manual_seed(5)).frames[0]
    export_to_video(v,f'kf/{a}__{b}.tmp.mp4',fps=24); os.rename(f'kf/{a}__{b}.tmp.mp4',f'kf/{a}__{b}.mp4'); print(a,b,round(time.time()-t0),'s',flush=True)
