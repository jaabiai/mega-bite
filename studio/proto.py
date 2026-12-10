import sys, numpy as np, cv2, time
sys.path.insert(0,'/home/user/mega-bite/studio')
from calli import Line
from PIL import Image
t0=time.time()
fp="/usr/share/fonts/truetype/malayalam/Karumbi-Regular.ttf"
ln=Line("ഒരു ദിവസം ഈ കണ്ണുകൾ അടയും...", fp, 130)
print("built",time.time()-t0, ln.w, ln.h)
frames=[]
ivory=np.array([241,230,206],np.float32); gold=np.array([255,196,110],np.float32)
for p in [0.12,0.3,0.5,0.7,0.9,1.0]:
    a,g=ln.alpha_at(p)
    bg=np.full((ln.h,ln.w,3),(16,15,14),np.float32)
    col=ivory[None,None,:]*(1-g[...,None]*0.6)+gold[None,None,:]*(g[...,None]*0.6)
    out=bg*(1-a[...,None])+col*a[...,None]
    frames.append(out.clip(0,255).astype(np.uint8))
sheet=np.concatenate(frames,axis=0)
Image.fromarray(sheet).save("/tmp/claude-0/s/988578884311/scratchpad/work/proto.png")
print(sheet.shape)
