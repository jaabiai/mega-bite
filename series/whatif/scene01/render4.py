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
def patch(base,var,y0,y1):   # feathered mask of what differs between two pictures inside a band
    d=np.array(ImageChops.difference(load(base),load(var)).convert('L').filter(ImageFilter.GaussianBlur(7)),float)
    d[:int(H*y0)]=0; d[int(H*y1):]=0; d[:,:int(W*.3)]=0; d[:,int(W*.7):]=0
    y,x=np.unravel_index(d.argmax(),d.shape); ys,xs=np.where(d>.4*d.max()); near=(abs(ys-y)<80)&(abs(xs-x)<170)
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).ellipse((xs[near].min()-14,ys[near].min()-12,xs[near].max()+14,ys[near].max()+12),fill=255)
    return m.filter(ImageFilter.GaussianBlur(7))
def clip(n,rev=False):
    raw=subprocess.run(['ffmpeg','-v','error','-i',n+'.mp4','-vf',f'scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    F=[Image.frombytes('RGB',(W,H),raw[i:i+W*H*3]) for i in range(0,len(raw),W*H*3)]
    return F[::-1] if rev else F
MB={'vale':mouth('vale.png','vale_open.png'),'sam':mouth('sam.png','sam_open.png'),
    'sam_gest':mouth('sam_gest.png','sam_gest_open.png'),'vale_gest':mouth('vale_gest.png','vale_gest_open.png')}
MB={n:v+[mouth(n+'.png',n+'_o.png')[2]] for n,v in MB.items()}
import json
AL=json.load(open('align.json'))
BL={'sam':(load('sam_blink.png'),patch('sam.png','sam_blink.png',.25,.62)),'vale':(load('vale_blink.png'),patch('vale.png','vale_blink.png',.25,.6))}
STILL={n:load(p) for n,p in (('bag','bag.png'),('look','sam_look.png'),('wide','wide.png'),('car','car.png'),('hang','vale_down.png'),('house','../img/sc/001.png'))}
def shut(F,box,runs):   # movement clips talk on their own: keep the mouth closed while the body moves
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).ellipse(box,fill=255); m=m.filter(ImageFilter.GaussianBlur(6)); G=[f.copy() for f in F]
    ring=Image.new('L',(W,H),0); d=ImageDraw.Draw(ring); d.ellipse((box[0]-16,box[1]-14,box[2]+16,box[3]+14),fill=255); d.ellipse(box,fill=0); R=np.array(ring)>0
    for first,last,src in runs:
        a=np.array(F[src],float)
        for i in range(first,last+1):   # match the lighting of the frame being patched
            off=np.median(np.array(F[i],float)[R],0)-np.median(a[R],0)
            G[i].paste(Image.fromarray(np.clip(a+off,0,255).astype(np.uint8)),(0,0),m)
    return G
low=shut(clip('lower'),(566,452,716,540),[(1,11,0),(12,17,20)])
CL={'answer':low[::-1],'lower':low,'sgest':shut(clip('sgest'),(566,452,716,540),[(1,24,0)]),'vgest':shut(clip('vgest'),(575,345,712,425),[(4,18,0)])}
MB['sam_gest'][0]=CL['sgest'][-1]   # lips fully closed when silent
# name, seconds, picture, intro clip, clip start, zoom from, zoom to, focus x, focus y, rain
S=[('bag',2.6,'bag',None,0,1.12,1.0,.5,.45,True),
   ('ring',2.2,'look',None,0,1.0,1.1,.5,.42,True),
   ('answer',1.5,'sam','answer',.15,1.1,1.05,.5,.42,True),
   ('wide',2.2,'wide',None,0,1.0,1.12,.47,.55,True),
   ('car',None,'car',None,0,1.0,1.2,.5,.5,True),
   ('bag2',None,'bag',None,0,1.0,1.18,.52,.5,True),
   ('vale1',None,'vale',None,0,1.04,1.12,.5,.42,False),
   ('sam',None,'sam_gest','sgest',.15,1.03,1.1,.5,.45,True),
   ('vale2',None,'vale_gest','vgest',.2,1.08,1.2,.5,.4,False),
   ('hang',1.9,'hang',None,0,1.3,1.38,.48,.34,False),
   ('lower',2.6,'look','lower',.5,1.05,1.14,.5,.42,True),
   ('think',None,'look',None,0,1.14,1.32,.5,.36,True),
   ('house',3.2,'house',None,0,1.15,1.0,.5,.5,True)]
n=[x[0] for x in S]; lv=[len(v)/SR for v in V]
# voice: (line, shot where it starts, delay in that shot, through the phone)
SAY=[(0,'wide',.5,True),(1,'bag2',.15,True),(2,'sam',1.25,False),(3,'vale2',1.3,False),(4,'think',.3,False)]
dur=[x[1] for x in S]
w0=AL[0]['words']; w1=AL[1]['words']; cut0=w0[7][1]; cut1=w1[6][1]
dur[n.index('wide')]=.5+cut0-.1; dur[n.index('car')]=lv[0]-cut0+.25
dur[n.index('bag2')]=.15+cut1-.1; dur[n.index('vale1')]=lv[1]-cut1+.4
dur[n.index('sam')]=1.25+lv[2]+.35; dur[n.index('vale2')]=1.3+lv[3]+.3; dur[n.index('think')]=.3+lv[4]+.8
T=np.r_[0,np.cumsum(np.round(np.array(dur)*FPS))].astype(int); N=T[-1]; total=N/FPS
def at(name,d=0): return T[n.index(name)]/FPS+d
voice=np.zeros(int(total*SR)+SR); spans=[]
for v,shot,d,ph in SAY:
    a=phone(V[v]) if ph else V[v]; o=int(at(shot,d)*SR); voice[o:o+len(a)]+=a; spans.append((v,at(shot,d),lv[v]))
voice=voice[:int(total*SR)]
hop=SR//FPS; env=np.array([np.sqrt((voice[i*hop:(i+1)*hop]**2).mean()) if (i+1)*hop<=len(voice) else 0 for i in range(N)])
# mouth shape for every frame, taken from the letter being spoken
def shape(c): return 0 if c in 'MBP' else 3 if c in 'OUWQ' else 2 if c in 'AI' else 1
state=np.zeros(N,int)
for v,a,d in spans:
    ch=AL[v]['chars']; heard=False
    for i in range(int(a*FPS),min(N,int((a+d)*FPS)+1)):
        t=(i+.5)/FPS-a
        if not heard and env[i]<.03: continue   # nothing moves before the voice is audible
        heard=True
        if t<ch[0][1] or env[i]<.012: continue
        q=max(k for k,(c,x) in enumerate(ch) if x<=t); c=ch[q][0]
        if c in "|'": c=ch[q-1][0] if env[i]>.04 else 'M'
        state[i]=shape(c)
    for c,x in ch:   # lips must visibly close on m, b, p
        if c in 'MBP':
            i=int((a+x)*FPS); state[i:i+2]=0
for i in range(1,N-1):
    if state[i]!=state[i-1] and state[i]!=state[i+1] and state[i]!=0: state[i]=state[i-1]
blink=set()
f=30
while f<N: blink.update((f,f+1,f+2)); f+=int(rng.integers(55,100))
b=T[n.index('wide')]
flash={b+8:.75,b+9:.3,b+11:.55,T[n.index('vale2')]-3:.4}
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','video.mp4'],stdin=subprocess.PIPE)
white=Image.new('RGB',(W,H),(205,220,255)); drop=Image.new('RGB',(W,H),(200,215,240)); yy,xx=np.mgrid[0:H,0:W]
glow=sum(np.exp(-(((xx-cx)/90.)**2+((yy-cy)/60.)**2)) for cx,cy in ((W*.41,H*.59),(W*.66,H*.59)))
for k,s in enumerate(S):
    name,_,pic,cl,cs,z0,z1,fx_,fy_,wet=s; m=T[k+1]-T[k]; start=int(cs*FPS)
    for j in range(m):
        f=T[k]+j; u=j/max(m-1,1); e=u*u*(3-2*u)
        talking=any(v in {'vale':(0,1),'sam_gest':(2,),'vale_gest':(3,),'sam':()}.get(pic,()) and a<=f/FPS<a+d for v,a,d in spans)
        st=state[f] if talking else 0
        im=MB[pic][st].copy() if pic in MB else STILL[pic].copy()
        if pic in BL and f in blink: im.paste(BL[pic][0],(0,0),BL[pic][1])
        if cl:   # movement first, then hold the final pose
            F=CL[cl]; i=j-start
            if i<0: im=F[0]
            elif i<len(F): im=F[i]
            elif i<len(F)+4: im=Image.blend(F[-1],im,(i-len(F)+1)/5)
        if name=='car':
            g=glow*(.20+.07*np.sin(f*1.7)+.05*np.sin(f*.53))+glow*.45*max(0,u-.6)
            im=Image.fromarray(np.clip(np.array(im,float)+g[...,None]*np.array([255,240,200]),0,255).astype(np.uint8))
        z=z0+(z1-z0)*e; cw,ch=W/z,H/z
        dx=3*np.sin(f*.11)+2*np.sin(f*.047); dy=2.5*np.sin(f*.083)
        if name=='ring': dx+=4*np.sin(f*2.6)*((j%28)<16)   # phone vibrating
        cx=min(max(W*fx_+dx,cw/2),W-cw/2); cy=min(max(H*fy_+dy,ch/2),H-ch/2)
        im=im.resize((W,H),Image.BICUBIC,box=(cx-cw/2,cy-ch/2,cx+cw/2,cy+ch/2))
        if wet: im=Image.composite(drop,Image.composite(drop,im,far(f)),near(f))
        if f in flash: im=Image.blend(im,white,flash[f])
        if name=='house' and j<12: im=Image.blend(white,im,j/12)
        fade=1.0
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
    if not s[9]: rm[int(T[k]/FPS*SR):int(T[k+1]/FPS*SR)]=.12
rm=np.convolve(rm,np.ones(1200)/1200,'same')
fx+=noise(M,500,7000)*.10*rm+noise(M,100,600)*.05*rm
for t_,g in ((at('wide',.4),.8),(at('vale2',.0),.5)):
    x=np.arange(int(2.8*SR))/SR; put(t_,noise(len(x),25,220)*np.minimum(x/.05,1)*np.exp(-x*1.4),g)
for t_ in (.7,1.9,at('ring',.15),at('ring',1.35)):   # phone vibrating
    x=np.arange(int(.7*SR))/SR; put(t_,np.sign(np.sin(2*np.pi*150*x))*(.5+.5*np.sin(2*np.pi*22*x))*np.minimum((.7-x)/.05,1),.10)
x=np.arange(int(.07*SR))/SR; put(at('answer',.05),np.sin(2*np.pi*900*x)*np.exp(-x*50),.25)   # tap to answer
put(at('hang',.25),noise(int(.12*SR),200,3000)*np.exp(-np.arange(int(.12*SR))/SR*30),.6)   # receiver down
for i in range(3):   # call-ended tone in Sam's phone
    x=np.arange(int(.22*SR))/SR; put(at('lower',0)+i*.38,np.sin(2*np.pi*480*x)*np.minimum(x/.01,1)*np.minimum((.22-x)/.02,1),.10)
drone=(np.sin(2*np.pi*55*t)+.6*np.sin(2*np.pi*58.3*t)+.35*np.sin(2*np.pi*110*t))*(.5+.5*t/total)
beat=np.arange(int(.25*SR))/SR; th=np.sin(2*np.pi*55*beat)*np.exp(-beat*18)
q=at('sam')
while q<at('house')-.5: put(q,th,.30); put(q+.27,th,.2); q+=1.05 if q<at('think') else .85
for i,mi in enumerate((69,72,76,74,72,69)): 
    x=np.arange(int(1.4*SR))/SR; put(at('think')+i*.85,np.sin(2*np.pi*440*2**((mi-69)/12)*x)*np.exp(-x*2.6),.06)
k_=int(SR*.2); duck=1-.55*np.clip(np.convolve(np.abs(voice),np.ones(k_)/k_,'same')/.03,0,1)
mix=voice*1.15+drone*.05*duck+fx*(.55+.45*duck); mix*=np.minimum(t/.4,1)*np.minimum((total-t)/.6,1).clip(0); mix/=max(1,np.abs(mix).max()/.97)
sf.write('mix.wav',mix,SR)
# ---- Malayalam review text ----
def ts(x): return f'0:{int(x//60):02d}:{x%60:05.2f}'
SUB=["സാം, നീ പാലത്തിൽ എത്തിയല്ലോ. അപ്പുറത്ത് ഒരു ചുവന്ന കാർ കിടപ്പുണ്ട്.","ആ ബാഗ് അതിൽ കൊടുത്താൽ നിന്റെ കടം മുഴുവൻ തീർന്നു.","ഇല്ല. ആദ്യം ഇതിനകത്ത് എന്താണെന്ന് എനിക്ക് അറിയണം.","അറിയേണ്ട. തുറന്നാൽ രാവിലെ ഒമ്പത് മണിക്ക് നിന്റെ കുടുംബം റോഡിലാകും.","നാൽപ്പത്തിനാല് ദിവസം മുമ്പ് എനിക്ക് ഒരു വീടും സമാധാനവും ഉണ്ടായിരുന്നു."]
WHO=['വെയ്ൽ (പലിശക്കാരൻ) - ഫോണിൽ','വെയ്ൽ (പലിശക്കാരൻ) - ഫോണിൽ','സാം','വെയ്ൽ (പലിശക്കാരൻ) - ഫോണിൽ','സാം (മനസ്സിൽ)']
PH={0:[(0,"സാം, നീ പാലത്തിൽ എത്തിയല്ലോ."),(7,"അപ്പുറത്ത് ഒരു ചുവന്ന കാർ കിടപ്പുണ്ട്.")],
    1:[(0,"ആ ബാഗ് അതിൽ കൊടുത്താൽ"),(6,"നിന്റെ കടം മുഴുവൻ തീർന്നു.")],
    2:[(0,"ഇല്ല."),(1,"ആദ്യം"),(2,"ഇതിനകത്ത് എന്താണെന്ന് എനിക്ക് അറിയണം.")],
    3:[(0,"അറിയേണ്ട."),(3,"തുറന്നാൽ"),(5,"രാവിലെ ഒമ്പത് മണിക്ക്"),(10,"നിന്റെ കുടുംബം റോഡിലാകും.")],
    4:[(0,"നാൽപ്പത്തിനാല് ദിവസം മുമ്പ്"),(4,"എനിക്ക് ഒരു വീട് ഉണ്ടായിരുന്നു."),(8,"നല്ലൊരു ജീവിതം ഉണ്ടായിരുന്നു.")]}
ev=[]
for v,a,d in spans:
    w=AL[v]['words']; P=PH[v]
    for k,(i,x) in enumerate(P):
        st=a+w[i][1]; en=a+(w[P[k+1][0]][1] if k+1<len(P) else min(w[-1][2]+.3,d+.25))
        ev.append(f'Dialogue: 0,{ts(st)},{ts(en)},M,,0,0,0,,{{\\pos(640,840)}}{x}')
    ev.append(f'Dialogue: 0,{ts(a+w[0][1])},{ts(a+d)},T,,0,0,0,,{WHO[v]}')
def card(a,b,x,st='C'): ev.append(f'Dialogue: 0,{ts(a)},{ts(b)},{st},,0,0,0,,{{\\fad(200,150)}}{x}')
card(.3,at('ring'),'ദിവസം 44  •  രാത്രി 12 മണി\\Nവീട് പോകാൻ ഇനി 9 മണിക്കൂർ')
card(at('ring',.2),at('answer'),'വെയ്ൽ വിളിക്കുന്നു...')
card(at('lower',.1),at('think'),'കോൾ അവസാനിച്ചു')
card(at('house',.3),total,'44 ദിവസം മുമ്പ്')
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
subprocess.run(['ffmpeg','-v','error','-y','-i','video.mp4','-i','mix.wav','-vf','pad=1280:960:0:0:black,ass=sub.ass','-af','loudnorm=I=-16:LRA=14','-ar','44100','-c:v','libx264','-crf','23','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart','scene1_v5.mp4'],check=True)
print('done',round(total,1),'s')
for v,a,d in spans:
    o=np.flatnonzero(state[int(a*FPS):])[0]+int(a*FPS); au=np.flatnonzero(np.abs(voice[int(a*SR):])>.03)[0]/SR+a
    print('line',v,'voice starts',round(au,2),'mouth starts',round(o/FPS,2))
