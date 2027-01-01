import sys,os,gc,time,torch
from PIL import Image
from diffusers import Flux2KleinPipeline
torch.set_num_threads(2)
M='black-forest-labs/FLUX.2-klein-4B'; dt=torch.bfloat16
ST='2D cartoon animation film still, thick clean dark outlines, soft cel shading, detailed painted background, cinematic thriller lighting. No text, no letters, no signs. '
HERO='Image 1 shows the man with dark teal hair, beard stubble, mustard jacket; keep the same face, hair and clothes. '
VALE='Image 1 shows the old man with white hair and black suit; keep the same face and hair. '
P={'wide':(['hero'],HERO+'Wide shot of a long city bridge at midnight in heavy rain, the man stands small in the middle holding a black duffel bag in one hand and a phone to his ear, far end of the bridge a parked red car with headlights on, city lights behind.'),
   'bag':(['hero'],'Flat 2D hand drawn cartoon like image 1, simple cel shaded shapes, not a photo. Exactly one arm and one hand, entering from the top right corner. Close-up of a man\'s right hand in a mustard jacket sleeve gripping the handles of a closed black duffel bag, heavy rain, wet bridge at night, blue light.'),
   'car':(['hero'],'Flat 2D hand drawn cartoon like image 1, simple cel shaded shapes, not a photo. No people. A single dark red sedan waiting at the end of a wet bridge at midnight, headlights shining through heavy rain toward the viewer, engine steam, windows completely dark.'),
   'sam':(['hero'],HERO+'Close-up, head and shoulders, front view, the man holds a smartphone to his right ear, frightened serious eyes, mouth closed, rain drops on his face, night bridge with blurred city lights.'),
   'vale':(['vale'],VALE+'Close-up, head and shoulders, front view, the old man holds a black telephone to his ear and a white teacup in his other hand, calm thin smile, mouth closed, dark study lit by a warm red lamp.')}
EDIT={'sam_open':('sam','Keep this picture exactly the same. Change only the mouth: the man\'s mouth is now open as if speaking, showing the dark inside of the mouth and upper teeth.'),
      'vale_open':('vale','Keep this picture exactly the same. Change only the mouth: the old man\'s mouth is now open as if speaking, showing the dark inside of the mouth.')}
names=[n for n in list(P)+list(EDIT) if not os.path.exists(n+'.png')]
text={**{n:v[1] for n,v in P.items()},**{n:v[1] for n,v in EDIT.items()}}
p=Flux2KleinPipeline.from_pretrained(M,transformer=None,vae=None,torch_dtype=dt,local_files_only=True)
with torch.inference_mode(): E={n:p.encode_prompt(prompt=text[n])[0] for n in names}
del p; gc.collect(); print('encoded',flush=True)
p=Flux2KleinPipeline.from_pretrained(M,text_encoder=None,tokenizer=None,torch_dtype=dt,local_files_only=True)
for k,n in enumerate(names):
    t=time.time(); refs=(['sam.png'] if n in ('bag','car') else [f'../img/c_{r}.png' for r in P[n][0]]) if n in P else [EDIT[n][0]+'.png']
    kw=dict(prompt_embeds=E[n],width=1024,height=576,num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator().manual_seed(23+k))
    if refs: kw['image']=[Image.open(r).convert('RGB') for r in refs]
    p(**kw).images[0].save(n+'.png'); print(n,round(time.time()-t),'s',flush=True)
