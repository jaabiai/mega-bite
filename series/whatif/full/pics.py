# draws everything the given scenes need; skips finished files
import sys,os,gc,json,time,zlib,torch
import numpy as np
from PIL import Image
from diffusers import Flux2KleinPipeline
torch.set_num_threads(4); P=json.load(open('plan.json')); want={int(x) for x in sys.argv[1:]}
M='black-forest-labs/FLUX.2-klein-4B'; dt=torch.bfloat16
for d in ('chars','loc','pose','ins'): os.makedirs(d,exist_ok=True)
ST='2D cartoon animation film still, thick clean dark outlines, soft cel shading, detailed painted background, cinematic lighting. No text, no letters, no signs. '
CROP=(256,32,768,544)
def cref(n): r=P['C'][n][0]; return f'chars/{n}.png' if r=='new' else r
items=[i for s in P['S'] if s['n'] in want for i in s['items']]
poses=[]
for i in items:
    for k in ('from','pose'):
        x=i.get(k)
        if x:
            b=P['G'][x][0] if x in P['G'] else x
            for y in (b,x):
                if y not in poses: poses.append(y)
def owner(p): return P['P'][P['G'][p][0] if p in P['G'] else p]
J=[]   # (output, prompt, reference files, size, crop source)
for c in dict.fromkeys(owner(p)[0] for p in poses):
    if P['C'][c][0]=='new': J.append((f'chars/{c}.png',ST+f'Character sheet: {P["C"][c][1]}, standing, front view, plain light background.',[],(768,768),None))
for l in dict.fromkeys(owner(p)[1] for p in poses): J.append((f'loc/{l}.png',ST+f'Empty background, no people: {P["L"][l]}.',[],(1024,576),None))
for p in poses:
    c,l,e=owner(p)
    if p in P['P']:
        J.append((f'pose/{p}.png',ST+f'Image 1 shows {P["C"][c][1]}; keep exactly the same face, hair and clothes. Image 2 is the location, use it as a softly blurred background. Medium close-up, head and shoulders, facing the viewer, head in the centre of the picture, only this one person, mouth closed. The person is {e}.',[cref(c),f'loc/{l}.png'],(1024,576),None))
    else:   # edits of a pose kept the arms as they were: draw it afresh, same layout and seed as the base pose
        J.append((f'pose/{p}.png',ST+f'Image 1 shows {P["C"][c][1]}; keep exactly the same face, hair and clothes. Image 2 is the location, use it as a softly blurred background. Medium shot from the waist up, facing the viewer, head in the upper centre of the picture, only this one person, mouth closed. {P["G"][p][1]}. The hands are clearly visible and well drawn with five fingers.',[cref(c),f'loc/{l}.png'],(1024,576),None))
K='Keep this picture exactly the same, same face, same head position, same framing. Change only '
talk={i['pose'] for i in items if i['t']=='line'}
for p in poses:
    if p in talk:
        J.append((f'pose/{p}__open.png',K+'the mouth: the mouth is now open as if speaking, showing the dark inside and upper teeth.',[f'pose/{p}.png'],(512,512),True))
        J.append((f'pose/{p}__o.png',K+'the mouth: the lips are now pushed forward into a small round open O shape.',[f'pose/{p}.png'],(512,512),True))
    J.append((f'pose/{p}__blink.png',K+'the eyes: both eyes are now closed in a blink.',[f'pose/{p}.png'],(512,512),True))
WHO=[('dark teal hair','sam'),('mustard jacket','sam'),('old man','vale'),('pigtails','mia'),('short old woman','rosa'),('older woman with a grey bun','amma'),('blond man','leo')]
for i in items:
    if i['t']=='ins':
        refs=list(dict.fromkeys(cref(c) for k,c in WHO if k in i['prompt'].lower()))[:3]
        J.append((f"ins/{i['name']}.png",ST+('Use the same characters as in the reference images. ' if refs else '')+i['prompt'],refs,(1024,576),None))
SEED={f'pose/{g}.png':f'pose/{v[0]}.png' for g,v in P['G'].items()}
J=[j for j in J if not os.path.exists(j[0])]
print('todo',len(J),flush=True)
if not J: sys.exit()
p=Flux2KleinPipeline.from_pretrained(M,transformer=None,vae=None,torch_dtype=dt,local_files_only=True)
E={}
with torch.inference_mode():
    for j in J:
        if j[1] not in E: E[j[1]]=p.encode_prompt(prompt=j[1])[0]
del p; gc.collect(); print('encoded',len(E),flush=True)
p=Flux2KleinPipeline.from_pretrained(M,text_encoder=None,tokenizer=None,torch_dtype=dt,local_files_only=True)
for out,text,refs,(w,h),crop in J:
    t=time.time()
    kw=dict(prompt_embeds=E[text],width=w,height=h,num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator().manual_seed(zlib.crc32(SEED.get(out,out).encode())%10**6))
    if refs:
        ims=[Image.open(r).convert('RGB') for r in refs]
        if crop: full=ims[0]; ims=[full.crop(CROP)]
        kw['image']=ims
    im=p(**kw).images[0]
    if crop: g=full.copy(); g.paste(im,CROP[:2]); im=g
    im.save(out+'.tmp.png'); os.rename(out+'.tmp.png',out); print(out,round(time.time()-t),'s',flush=True)
