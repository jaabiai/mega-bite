import numpy as np,subprocess,random
from PIL import Image,ImageDraw,ImageEnhance
W,H,F=1280,720,24
out=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart','style-test.mp4'],stdin=subprocess.PIPE)
# (image, seconds, start(cx,cy,zoom), end, rain)
shots=[('s1',4.5,(.5,.5,1.0),(.40,.52,1.35),False),('s2',4,(.62,.5,1.3),(.55,.5,1.05),True),('s3',3.5,(.42,.45,1.05),(.52,.42,1.3),False),('s4',5,(.55,.62,1.35),(.5,.5,1.0),False)]
random.seed(3); prev=None
for n,sec,a,b,rain in shots:
    im=Image.open(n+'.png').convert('RGB'); iw,ih=im.size; N=int(sec*F)
    for i in range(N):
        t=i/(N-1); t=t*t*(3-2*t)
        cx,cy,z=[a[k]+(b[k]-a[k])*t for k in range(3)]
        w,h=iw/z,ih/z; x=min(max(cx*iw-w/2,0),iw-w); y=min(max(cy*ih-h/2,0),ih-h)
        fr=im.transform((W,H),Image.AFFINE,(w/W,0,x,0,h/H,y),Image.BICUBIC)
        if n=='s3': fr=ImageEnhance.Brightness(fr).enhance(1+.06*np.sin(i/3))
        if rain:
            d=ImageDraw.Draw(fr,'RGBA')
            for _ in range(160):
                rx,ry=random.randrange(W),random.randrange(H); d.line((rx,ry,rx-6,ry+28),fill=(200,220,255,90),width=2)
        if prev is not None and i<8: fr=Image.blend(prev,fr,(i+1)/9)
        out.stdin.write(fr.tobytes())
    prev=fr
out.stdin.close(); out.wait()
