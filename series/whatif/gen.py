import sys,json,gc,time,torch
from diffusers import Flux2KleinPipeline
from PIL import Image
torch.set_num_threads(4)
M='black-forest-labs/FLUX.2-klein-4B'
jobs=json.load(open(sys.argv[1]))   # [{out,prompt,ref,w,h}]
dt=torch.bfloat16
p=Flux2KleinPipeline.from_pretrained(M,transformer=None,vae=None,torch_dtype=dt,local_files_only=True)
with torch.inference_mode():
    E=[p.encode_prompt(prompt=j['prompt'])[0] for j in jobs]
del p; gc.collect(); print('encoded',flush=True)
p=Flux2KleinPipeline.from_pretrained(M,text_encoder=None,tokenizer=None,torch_dtype=dt,local_files_only=True)
for j,e in zip(jobs,E):
    t=time.time()
    kw=dict(prompt_embeds=e,width=j.get('w',1024),height=j.get('h',576),num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator().manual_seed(j.get('seed',7)))
    if j.get('ref'): kw['image']=Image.open(j['ref']).convert('RGB')
    p(**kw).images[0].save(j['out']); print(j['out'],round(time.time()-t),'s',flush=True)
