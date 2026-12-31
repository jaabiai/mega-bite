# makes every shot picture; skips ones already done, so it can be restarted
import sys,json,gc,time,os,torch
sys.path.insert(0,'.')
from shots import S
from diffusers import Flux2KleinPipeline
from PIL import Image
torch.set_num_threads(4); os.makedirs('sc',exist_ok=True)
M='black-forest-labs/FLUX.2-klein-4B'; dt=torch.bfloat16
NAME={'h':('hero','the man with dark teal hair, beard stubble, mustard jacket'),'n':('nina','the woman with black bun and green cardigan'),'i':('mia','the little girl with two black pigtails in a yellow dress'),
 'm':('mother','the older woman with grey bun and round glasses'),'l':('leo','the slim blond man in a teal jacket'),'v':('vale','the old man with white hair and black suit'),'r':('rosa','the short old woman with red scarf and brown apron')}
ST='2D cartoon animation film still, thick clean dark outlines, soft cel shading, detailed painted background, cinematic lighting. No text, no letters, no signs. '
def prompt(c,p):
    who=''.join(f'Image {k+1} shows {NAME[x][1]}; keep the same face and hair. ' for k,x in enumerate(c))
    return ST+who+p
todo=[i for i in range(len(S)) if not os.path.exists(f'sc/{i:03d}.png')]
print('todo',len(todo),flush=True)
if todo:
    p=Flux2KleinPipeline.from_pretrained(M,transformer=None,vae=None,torch_dtype=dt,local_files_only=True)
    E={}
    with torch.inference_mode():
        for i in todo: E[i]=p.encode_prompt(prompt=prompt(S[i][1],S[i][2]))[0]
    del p; gc.collect(); print('encoded',flush=True)
    p=Flux2KleinPipeline.from_pretrained(M,text_encoder=None,tokenizer=None,torch_dtype=dt,local_files_only=True)
    for i in todo:
        t=time.time(); c=S[i][1]
        kw=dict(prompt_embeds=E[i],width=1024,height=576,num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator().manual_seed(100+i))
        if c: kw['image']=[Image.open(f'c_{NAME[x][0]}.png').convert('RGB') for x in c]
        p(**kw).images[0].save(f'sc/{i:03d}.tmp.png'); os.rename(f'sc/{i:03d}.tmp.png',f'sc/{i:03d}.png'); print(i,round(time.time()-t),'s',flush=True)
