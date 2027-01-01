# scene 1: layered animation (camera, rain, lights, lightning) + mouth driven by the voice
import subprocess,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFilter,ImageChops
FPS=24; W,H=1280,720; rng=np.random.default_rng(3)
def load(p): return Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS)
def mouth(base,op):
    a,b=load(base),load(op)
    d=np.array(ImageChops.difference(a,b).convert('L').filter(ImageFilter.GaussianBlur(7)),float)
    d[:int(H*.35)]=0; d[int(H*.85):]=0; d[:,:int(W*.3)]=0; d[:,int(W*.7):]=0
    y,x=np.unravel_index(d.argmax(),d.shape); ys,xs=np.where(d>.4*d.max()); near=(abs(ys-y)<110)&(abs(xs-x)<130)
    box=(xs[near].min()-14,ys[near].min()-14,xs[near].max()+14,ys[near].max()+14)
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).ellipse(box,fill=255); m=m.filter(ImageFilter.GaussianBlur(7))
    half=Image.blend(a,b,.5); print(base,'mouth box',[int(v) for v in box])
    return [a,Image.composite(half,a,m),Image.composite(b,a,m)]
def rain(n,length,speed,alpha,width):
    x=rng.random(n)*(W+200)-100; y=rng.random(n)*H
    def layer(f):
        L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L)
        for xx,yy in zip(x,y):
            Y=(yy+f*speed)%(H+length)-length; X=(xx-f*speed*.18)%(W+200)-100
            d.line([(X,Y),(X-length*.18,Y+length)],fill=alpha,width=width)
        return L
    return layer
far,near=rain(420,22,30,70,1),rain(90,55,62,105,2)
V=[sf.read(f'v{k}.wav')[0] for k in range(5)]; SR=24000
def phone(a):   # voice heard through the phone
    f=np.fft.rfft(a); h=np.fft.rfftfreq(len(a),1/SR); f[(h<380)|(h>3200)]=0; return np.fft.irfft(f,len(a))*1.25
MB={'vale':mouth('vale.png','vale_open.png'),'sam':mouth('sam.png','sam_open.png')}
HOUSE=load('../img/sc/001.png')
# (picture, seconds or None, voice index, voice delay, mouth moves, zoom from, zoom to, focus x, focus y, rain, phone filter)
S=[('wide',4.2,None,0,False,1.0,1.14,.47,.55,True,False),
   ('bag',2.4,None,0,False,1.1,1.02,.5,.45,True,False),
   ('vale',None,0,.35,True,1.0,1.08,.5,.42,False,False),
   ('car',None,1,.25,False,1.0,1.22,.5,.5,True,True),
   ('sam',None,2,.3,True,1.04,1.1,.5,.45,True,False),
   ('vale',None,3,.5,True,1.12,1.28,.48,.38,False,False),
   ('sam',None,4,1.6,False,1.12,1.34,.5,.38,True,False),
   ('house',3.2,None,0,False,1.15,1.0,.5,.5,True,False)]
dur=[s[1] or (s[3]+len(V[s[2]])/SR+.35) for s in S]
T=np.r_[0,np.cumsum(np.round(np.array(dur)*FPS))].astype(int); N=T[-1]; total=N/FPS
voice=np.zeros(int(total*SR)+SR); spans=[]
for k,s in enumerate(S):
    if s[2] is not None:
        a=V[s[2]]; a=phone(a) if s[10] else a; o=int((T[k]/FPS+s[3])*SR); voice[o:o+len(a)]+=a; spans.append((k,s[2],T[k]/FPS+s[3],len(a)/SR))
voice=voice[:int(total*SR)]
hop=SR//FPS; env=np.array([np.sqrt((voice[i*hop:(i+1)*hop]**2).mean()) if (i+1)*hop<=len(voice) else 0 for i in range(N)])
state=np.where(env>.07,2,np.where(env>.022,1,0))
for i in range(1,N-1):
    if state[i]!=state[i-1] and state[i]!=state[i+1]: state[i]=state[i-1]
flash={int(.9*FPS):.75,int(.9*FPS)+1:.3,int(.9*FPS)+3:.55,T[5]+2:.5,T[5]+4:.3}
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','video.mp4'],stdin=subprocess.PIPE)
white=Image.new('RGB',(W,H),(205,220,255)); drop=Image.new('RGB',(W,H),(200,215,240)); yy,xx=np.mgrid[0:H,0:W]
glow=sum(np.exp(-(((xx-cx)/90.)**2+((yy-cy)/60.)**2)) for cx,cy in ((W*.41,H*.59),(W*.66,H*.59)))
for k,s in enumerate(S):
    name=s[0]; n=T[k+1]-T[k]
    for j in range(n):
        f=T[k]+j; u=j/max(n-1,1); e=u*u*(3-2*u)
        if name in MB: im=MB[name][state[f] if s[4] else 0]
        elif name=='house': im=HOUSE
        else: im=load(name+'.png') if j==0 else hold
        if name not in MB: hold=im
        if name=='car':
            g=glow*(.20+.07*np.sin(f*1.7)+.05*np.sin(f*.53))+glow*.45*max(0,u-.6)
            im=Image.fromarray(np.clip(np.array(im,float)+g[...,None]*np.array([255,240,200]),0,255).astype(np.uint8))
        z=s[5]+(s[6]-s[5])*e; cw,ch=W/z,H/z
        dx=3*np.sin(f*.11)+2*np.sin(f*.047); dy=2.5*np.sin(f*.083)
        cx=min(max(W*s[7]+dx,cw/2),W-cw/2); cy=min(max(H*s[8]+dy,ch/2),H-ch/2)
        im=im.resize((W,H),Image.BICUBIC,box=(cx-cw/2,cy-ch/2,cx+cw/2,cy+ch/2))
        if s[9]: im=Image.composite(drop,Image.composite(drop,im,far(f)),near(f))
        if f in flash: im=Image.blend(im,white,flash[f])
        fade=1.0
        if k==len(S)-1 and j<12: im=Image.blend(white,im,j/12)
        if f<12: fade=f/12
        if f>N-14: fade=(N-f)/14
        if fade<1: im=Image.blend(Image.new('RGB',(W,H)),im,max(fade,0))
        p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
# ---- sound ----
M=len(voice); t=np.arange(M)/SR
def noise(m,a,b):
    x=rng.standard_normal(m); f=np.fft.rfft(x); h=np.fft.rfftfreq(m,1/SR); f[(h<a)|(h>b)]=0; y=np.fft.irfft(f,m); return y/(np.abs(y).max()+1e-9)
def put(at,y,g):
    o=int(at*SR); y=y[:max(0,M-o)]; fx[o:o+len(y)]+=y*g
fx=np.zeros(M); rm=np.ones(M)
for k,s in enumerate(S):
    if not s[9]: rm[int(T[k]/FPS*SR):int(T[k+1]/FPS*SR)]=.12   # indoors: rain far away
rm=np.convolve(rm,np.ones(1200)/1200,'same')
fx+=noise(M,500,7000)*.10*rm+noise(M,100,600)*.05*rm
for at,g in ((.95,.8),(T[5]/FPS+.1,.5)):
    x=np.arange(int(2.8*SR))/SR; put(at,noise(len(x),25,220)*np.minimum(x/.05,1)*np.exp(-x*1.4),g)
for at in (1.7,2.9):   # phone vibrating
    x=np.arange(int(.7*SR))/SR; put(at,np.sign(np.sin(2*np.pi*150*x))*(.5+.5*np.sin(2*np.pi*22*x))*np.minimum((.7-x)/.05,1),.10)
drone=(np.sin(2*np.pi*55*t)+.6*np.sin(2*np.pi*58.3*t)+.35*np.sin(2*np.pi*110*t))*(.5+.5*t/total)
beat=np.arange(int(.25*SR))/SR; th=np.sin(2*np.pi*55*beat)*np.exp(-beat*18)
q=T[4]/FPS
while q<T[7]/FPS-.5: put(q,th,.30); put(q+.27,th,.2); q+=1.05 if q<T[6]/FPS else .85
for i,mi in enumerate((69,72,76,74,72,69)): 
    x=np.arange(int(1.4*SR))/SR; put(T[6]/FPS+i*.85,np.sin(2*np.pi*440*2**((mi-69)/12)*x)*np.exp(-x*2.6),.06)
k_=int(SR*.2); duck=1-.55*np.clip(np.convolve(np.abs(voice),np.ones(k_)/k_,'same')/.03,0,1)
mix=voice*1.15+drone*.05*duck+fx*(.55+.45*duck); mix*=np.minimum(t/.4,1)*np.minimum((total-t)/.6,1).clip(0); mix/=max(1,np.abs(mix).max()/.97)
sf.write('mix.wav',mix,SR)
# ---- Malayalam review text ----
def ts(x): return f'0:{int(x//60):02d}:{x%60:05.2f}'
SUB=["സാം, നീ പാലത്തിൽ എത്തിയല്ലോ. അപ്പുറത്ത് ഒരു ചുവന്ന കാർ കിടപ്പുണ്ട്.","ആ ബാഗ് അതിൽ കൊടുത്താൽ നിന്റെ കടം മുഴുവൻ തീർന്നു.","ഇല്ല. ആദ്യം ഇതിനകത്ത് എന്താണെന്ന് എനിക്ക് അറിയണം.","അറിയേണ്ട. തുറന്നാൽ രാവിലെ ഒമ്പത് മണിക്ക് നിന്റെ കുടുംബം റോഡിലാകും.","നാൽപ്പത്തിനാല് ദിവസം മുമ്പ് എനിക്ക് ഒരു വീടും സമാധാനവും ഉണ്ടായിരുന്നു."]
WHO=['വെയ്ൽ (പലിശക്കാരൻ) - ഫോണിൽ','വെയ്ൽ (പലിശക്കാരൻ) - ഫോണിൽ','സാം','വെയ്ൽ (പലിശക്കാരൻ) - ഫോണിൽ','സാം (മനസ്സിൽ)']
ev=[f'Dialogue: 0,{ts(a)},{ts(a+d+.25)},M,,0,0,0,,{{\\pos(640,840)}}{SUB[v]}\nDialogue: 0,{ts(a)},{ts(a+d+.1)},T,,0,0,0,,{WHO[v]}' for k,v,a,d in spans]
ev.append(f'Dialogue: 0,{ts(.4)},{ts(T[2]/FPS)},C,,0,0,0,,{{\\fad(300,200)}}ദിവസം 44  •  രാത്രി 12 മണി\\Nവീട് പോകാൻ ഇനി 9 മണിക്കൂർ')
ev.append(f'Dialogue: 0,{ts(T[7]/FPS+.3)},{ts(total)},C,,0,0,0,,{{\\fad(300,300)}}44 ദിവസം മുമ്പ്')
open('sub.ass','w').write('''[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 960
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: M,Uroob,84,&H00FFFFFF,&H00000000,&H00000000,0,1,0,0,5,40,40,0,1
Style: T,Uroob,56,&H0000E5FF,&H60000000,&H60000000,0,3,6,0,7,24,24,20,1
Style: C,Uroob,88,&H00FFFFFF,&H40000000,&H40000000,0,3,10,0,8,40,40,40,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''+'\n'.join(ev)+'\n')
subprocess.run(['ffmpeg','-v','error','-y','-i','video.mp4','-i','mix.wav','-vf','pad=1280:960:0:0:black,ass=sub.ass','-af','loudnorm=I=-16:LRA=14','-ar','44100','-c:v','libx264','-crf','23','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart','scene1.mp4'],check=True)
print('done',round(total,1),'s')
