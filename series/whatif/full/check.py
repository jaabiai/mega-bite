# contact sheets for the given scenes: poses with mouth variants, inserts, movement clips, video frames, voice errors
import json,sys,glob,os,subprocess
from PIL import Image,ImageDraw
P=json.load(open('plan.json')); want=[int(x) for x in sys.argv[1:]]
items=[i for s in P['S'] if s['n'] in want for i in s['items']]
poses=list(dict.fromkeys(i[k] for i in items for k in ('from','pose') if i.get(k)))
def grid(ims,w,h,cols,f):
    s=Image.new('RGB',(w*cols,h*((len(ims)+cols-1)//cols)),'white')
    for k,(n,im) in enumerate(ims):
        t=im.resize((w,h)); ImageDraw.Draw(t).text((3,3),n,fill='yellow'); s.paste(t,((k%cols)*w,(k//cols)*h))
    s.save(f,quality=88)
ims=[(p,Image.open(f'pose/{p}.png')) for p in poses]+[(i['name'],Image.open(f"ins/{i['name']}.png")) for i in items if i['t']=='ins']
grid(ims,384,216,3,'c_pose.jpg')
V=[]
for p in poses:
    for k in ('','__open','__o','__blink'):
        f=f'pose/{p}{k}.png'
        im=Image.open(f if os.path.exists(f) else f'pose/{p}.png'); w,h=im.size
        V.append((p+k,im.crop((w//4,h//20,w*3//4,h*19//20))))
for a in range(0,len(poses),7): grid(V[a*4:(a+7)*4],232,228,4,f'c_var{a//7}.jpg')
kf=list(dict.fromkeys(f"kf/{i['from']}__{i['pose']}.mp4" for i in items if i.get('from')))
for n,f in enumerate(kf):
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-vf',"select='not(mod(n,4))',scale=256:-1,tile=7x1",'-frames:v','1',f'c_k{n}.jpg'],check=True)
if kf: grid([(kf[n],Image.open(f'c_k{n}.jpg')) for n in range(len(kf))],1792,150,1,'c_kf.jpg')
for s in want:
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'out/scene_{s:02d}.mp4','-vf','fps=1/3,scale=240:-1,tile=6x8','-frames:v','1',f'c_fr{s}.jpg'],check=True)
for i in items:
    if i['t']=='line':
        m=json.load(open(f"vo/{i['id']}.json"))
        if m['err']>.12: print('VOICE',i['id'],m['err'],i['en'])
