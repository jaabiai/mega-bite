# body movement: the model fills in the motion between two drawn poses (first and last frame are fixed)
import sys,os,glob,time,gc,torch
from PIL import Image
from diffusers import LTXConditionPipeline,LTXVideoTransformer3DModel,AutoencoderKLLTXVideo,FlowMatchEulerDiscreteScheduler
from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
from diffusers.utils import export_to_video
from transformers import T5EncoderModel,T5TokenizerFast
torch.set_num_threads(4); dt=torch.bfloat16
J=[('lower','sam','sam_look','the man smoothly lowers the phone from his ear to his chest and looks down at it'),
   ('sgest','sam','sam_gest','the man raises his free hand to his chest while talking on the phone, head leaning forward'),
   ('vgest','vale','vale_gest','the old man tilts his head and raises one index finger in warning'),
   ('vdown','vale','vale_down','the old man smoothly puts the telephone down and keeps holding his teacup')]
J=[j for j in J if not os.path.exists(j[0]+'.mp4') and all(os.path.exists(x+'.png') for x in j[1:3])]
R=glob.glob('/root/.cache/huggingface/hub/models--Lightricks--LTX-Video/snapshots/*')[0]; C=R+'/ltxv-2b-0.9.8-distilled.safetensors'
tok=T5TokenizerFast.from_pretrained(R,subfolder='tokenizer'); te=T5EncoderModel.from_pretrained(R,subfolder='text_encoder',torch_dtype=dt); E={}
with torch.inference_mode():
    for n,a,b,pr in J:
        t=tok('2D cartoon animation. '+pr+'. Natural smooth movement, static camera, same character.',padding='max_length',max_length=128,truncation=True,return_tensors='pt')
        E[n]=(te(t.input_ids)[0].clone(),t.attention_mask.bool())
del te; gc.collect(); print('encoded',flush=True)
tr=LTXVideoTransformer3DModel.from_single_file(C,torch_dtype=dt); vae=AutoencoderKLLTXVideo.from_single_file(C,torch_dtype=dt); vae.enable_tiling()
p=LTXConditionPipeline(scheduler=FlowMatchEulerDiscreteScheduler.from_pretrained(R,subfolder='scheduler',use_dynamic_shifting=False,shift_terminal=None),vae=vae,text_encoder=None,tokenizer=tok,transformer=tr)
for n,a,b,pr in J:
    t0=time.time(); im=lambda x:Image.open(x+'.png').convert('RGB').resize((768,448),Image.LANCZOS)
    v=p(conditions=[LTXVideoCondition(image=im(a),frame_index=0),LTXVideoCondition(image=im(b),frame_index=24)],prompt_embeds=E[n][0],prompt_attention_mask=E[n][1],
        width=768,height=448,num_frames=25,timesteps=[1000,993.7,987.5,981.2,975,909.4,725,421.9],guidance_scale=1.0,decode_timestep=0.05,decode_noise_scale=0.025,generator=torch.Generator().manual_seed(5)).frames[0]
    export_to_video(v,n+'.mp4',fps=24); print(n,round(time.time()-t0),'s',flush=True)
