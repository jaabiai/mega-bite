# renders each given scene, then joins them. FINAL=1 leaves out the Malayalam review text
import sys,os,re,json,subprocess,zlib,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFilter,ImageChops
FPS=24; W,H=1280,720; SR=24000; FINAL=os.environ.get('FINAL')=='1'
P=json.load(open('plan.json')); want=[int(x) for x in sys.argv[1:]]
os.makedirs('out',exist_ok=True)
def load(p): return Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS)
def soft(box,r=7):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).ellipse(box,fill=255); return m.filter(ImageFilter.GaussianBlur(r))
def region(a,b,y0,y1):   # where a variant picture differs from the base inside a band
    d=np.array(ImageChops.difference(a,b).convert('L').filter(ImageFilter.GaussianBlur(7)),float)
    d[:int(H*y0)]=0; d[int(H*y1):]=0; d[:,:int(W*.3)]=0; d[:,int(W*.7):]=0
    y,x=np.unravel_index(d.argmax(),d.shape); ys,xs=np.where(d>.4*d.max()); near=(abs(ys-y)<80)&(abs(xs-x)<150)
    return (int(xs[near].min())-14,int(ys[near].min())-12,int(xs[near].max())+14,int(ys[near].max())+12)
CACHE={}
def pose(n):
    if n in CACHE: return CACHE[n]
    base=load(f'pose/{n}.png'); st=[base,base,base,base]; box=None
    if os.path.exists(f'pose/{n}__open.png'):
        op=load(f'pose/{n}__open.png'); box=region(base,op,.35,.88); m=soft(box)
        st=[base,Image.composite(Image.blend(base,op,.5),base,m),Image.composite(op,base,m),Image.composite(load(f'pose/{n}__o.png'),base,m)]
    bl=load(f'pose/{n}__blink.png'); bb=region(base,bl,.18,.62)
    CACHE[n]=(st,bl,soft(bb),box); return CACHE[n]
def moves(a,b):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'kf/{a}__{b}.mp4','-vf',f'scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    F=[Image.frombytes('RGB',(W,H),raw[i:i+W*H*3]) for i in range(0,len(raw),W*H*3)]
    box=pose(a)[3] or pose(b)[3]
    if box:   # the movement model talks on its own: keep the mouth closed
        m=soft((box[0]-6,box[1]-6,box[2]+6,box[3]+6),6)
        ring=Image.new('L',(W,H),0); d=ImageDraw.Draw(ring); d.ellipse((box[0]-22,box[1]-20,box[2]+22,box[3]+20),fill=255); d.ellipse((box[0]-6,box[1]-6,box[2]+6,box[3]+6),fill=0); R=np.array(ring)>0
        src=np.array(F[0],float)
        for i in range(1,len(F)-3):
            off=np.median(np.array(F[i],float)[R],0)-np.median(src[R],0)
            F[i].paste(Image.fromarray(np.clip(src+off,0,255).astype(np.uint8)),(0,0),m)
    return F
def shape(c): return 0 if c in 'MBP' else 3 if c in 'OUWQ' else 2 if c in 'AI' else 1
def wcount(s): return len(re.sub(r"[^A-Z' ]",' ',s.upper().replace('-',' ')).split())
def phone(a):
    f=np.fft.rfft(a); h=np.fft.rfftfreq(len(a),1/SR); f[(h<380)|(h>3200)]=0; return np.fft.irfft(f,len(a))*1.25
def ts(x): return f'{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}'
NAME={'sam':'സാം','vale':'വെയ്ൽ','nina':'നീന','amma':'അമ്മ','mia':'മിയ','rosa':'റോസ','leo':'ലിയോ','rider':'ഡെലിവറിക്കാരൻ','police':'പോലീസ് ഓഫീസർ','law':'വക്കീൽ','girl':'പെൺകുട്ടി'}
def hz(m): return 440*2**((m-69)/12)
def note(f,d,att):
    x=np.arange(int(d*SR))/SR; env=np.minimum(x/att,1)*np.minimum((d-x)/.6,1).clip(0)
    return (np.sin(2*np.pi*f*x)+.35*np.sin(4*np.pi*f*x)+.12*np.sin(6*np.pi*f*x))*env
MOOD={'tense':([45,46,45,44],'m',3.2,0),'sad':([45,50,43,48],'m',4.0,.2),'warm':([48,53,55,53],'M',3.0,.5),'hope':([48,52,53,55],'M',3.0,.7)}
def music(mood,M):
    roots,kind,bar,arp=MOOD[mood]; third=4 if kind=='M' else 3; out=np.zeros(M+SR*6); p=0.; k=0
    while p<M/SR:
        r=roots[k%4]
        for j,iv in enumerate((0,third,7,12)):
            y=note(hz(r+iv+(12 if j else 0)),bar+.5,.8)*.11; o=int(p*SR); y=y[:max(0,len(out)-o)]; out[o:o+len(y)]+=y
        if arp:
            for q,iv in enumerate((0,7,12,12+third,19,12+third,12,7)):
                y=note(hz(r+12+iv),bar/8*2.2,.01)*np.exp(-np.arange(int(bar/8*2.2*SR))/SR*3.5)*.16*arp; o=int((p+q*bar/8)*SR); y=y[:max(0,len(out)-o)]; out[o:o+len(y)]+=y
        p+=bar; k+=1
    return out[:M]
def sfx(kind,rng):
    def t(d): return np.arange(int(d*SR))/SR
    def noise(d,a,b):
        x=rng.standard_normal(int(d*SR)); f=np.fft.rfft(x); h=np.fft.rfftfreq(len(x),1/SR); f[(h<a)|(h>b)]=0; y=np.fft.irfft(f,len(x)); return y/(np.abs(y).max()+1e-9)
    def seq(d,ev):
        y=np.zeros(int(d*SR))
        for at,s,g in ev: o=int(at*SR); s=s[:len(y)-o]; y[o:o+len(s)]+=s*g
        return y
    thud=np.sin(2*np.pi*110*t(.2))*np.exp(-t(.2)*30)+noise(.2,100,900)*np.exp(-t(.2)*40)
    if kind=='knock': return seq(1.4,[(q,thud,.6) for q in (.2,.5,.8)])
    if kind=='thunder': x=t(2.8); return noise(2.8,25,220)*np.minimum(x/.05,1)*np.exp(-x*1.4)*.7
    if kind=='crash': x=t(1.2); return seq(1.2,[(q,noise(.25,1500,9000)*np.exp(-t(.25)*18),.5) for q in (0,.08,.19,.33)])
    if kind=='beep': b=np.sin(2*np.pi*480*t(.22))*np.minimum(t(.22)/.01,1)*np.minimum((.22-t(.22))/.02,1); return seq(1.2,[(i*.38,b,.12) for i in range(3)])
    if kind=='ring': x=t(.7); v=np.sign(np.sin(2*np.pi*150*x))*(.5+.5*np.sin(2*np.pi*22*x))*np.minimum((.7-x)/.05,1); return seq(2.2,[(0,v,.1),(1.2,v,.1)])
    if kind=='water': return noise(3.0,300,5000)*np.minimum(t(3.0)/.5,1)*np.minimum((3.0-t(3.0))/.5,1)*.25
    if kind=='machine': c=noise(.05,800,6000)*np.exp(-t(.05)*90); return seq(2.5,[(q,c,.25) for q in np.arange(0,2.45,.085)])
    if kind=='coins': c=(np.sin(2*np.pi*3100*t(.4))+np.sin(2*np.pi*4700*t(.4)))*np.exp(-t(.4)*14); return seq(2.5,[(q,c,.06) for q in (.3,.55,.75,1.4,1.55,2.0)])
    if kind=='message': b=np.sin(2*np.pi*t(.18)*1200)*np.exp(-t(.18)*18); return seq(.6,[(0,b,.2),(.16,b,.2)])
    if kind=='door': return seq(1.2,[(.1,noise(.6,200,1400)*np.sin(np.pi*t(.6)/.6),.12),(.8,thud,.5)])
    if kind=='heartbeat': th=np.sin(2*np.pi*55*t(.25))*np.exp(-t(.25)*18); return seq(3.0,[(q+d,th,g) for q in (0,.95,1.9) for d,g in ((0,.4),(.27,.28))])
    return np.zeros(1)
yy,xx=np.mgrid[0:H,0:W]
def render_scene(s):
    out=f"out/scene_{s['n']:02d}{'_final' if FINAL else ''}.mp4"
    if os.path.exists(out): return out
    rng=np.random.default_rng(s['n'])
    def rain(n,length,speed,alpha,width):
        x=rng.random(n)*(W+200)-100; y=rng.random(n)*H
        def layer(f):
            L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L)
            for a,b in zip(x,y):
                Y=(b+f*speed)%(H+length)-length; X=(a-f*speed*.18)%(W+200)-100; d.line([(X,Y),(X-length*.18,Y+length)],fill=alpha,width=width)
            return L
        return layer
    far,near=rain(420,22,30,70,1),rain(90,55,62,105,2); drop=Image.new('RGB',(W,H),(200,215,240)); white=Image.new('RGB',(W,H),(205,220,255))
    # ---- timeline ----
    items=s['items']; dur=[]; lead=[]; audio=[]
    for it in items:
        if it['t']=='line':
            a,_=sf.read(f"vo/{it['id']}.wav"); meta=json.load(open(f"vo/{it['id']}.json")); audio.append((phone(a) if it['phone'] else a,meta))
            l=1.2 if it['from'] else .35; lead.append(l); dur.append(l+len(a)/SR+.35)
        else: audio.append(None); lead.append(0); dur.append(it['sec'])
    dur[0]=max(dur[0],3.0); T=np.r_[0,np.cumsum(np.round(np.array(dur)*FPS))].astype(int); N=T[-1]; total=N/FPS
    voice=np.zeros(int(total*SR)+SR); state=np.zeros(N,int)
    for k,it in enumerate(items):
        if it['t']!='line': continue
        a,meta=audio[k]; at=T[k]/FPS+lead[k]; o=int(at*SR); voice[o:o+len(a)]+=a
        ch=meta['chars']; heard=False
        for i in range(int(at*FPS),min(N,int((at+len(a)/SR)*FPS)+1)):
            t=(i+.5)/FPS-at
            seg=voice[int(i/FPS*SR):int((i+1)/FPS*SR)]; e=np.sqrt((seg**2).mean()) if len(seg) else 0
            if t<ch[0][1] or e<.012 or (not heard and e<.03): continue
            heard=True; q=max(j for j,(c,x) in enumerate(ch) if x<=t); c=ch[q][0]
            if c in "|'": c=ch[q-1][0] if e>.04 else 'M'
            state[i]=shape(c)
        for c,x in ch:
            if c in 'MBP': i=int((at+x)*FPS); state[i:i+2]=0
    for i in range(1,N-1):
        if state[i]!=state[i-1] and state[i]!=state[i+1] and state[i]!=0: state[i]=state[i-1]
    voice=voice[:int(total*SR)]
    blink=set(); f=30
    while f<N: blink.update((f,f+1,f+2)); f+=int(rng.integers(55,100))
    # ---- picture ----
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','out/v.mp4'],stdin=subprocess.PIPE)
    current=None
    for k,it in enumerate(items):
        m=T[k+1]-T[k]; F=None
        if it['t']=='ins':
            still=load(f"ins/{it['name']}.png"); pr=it['prompt'].lower(); wet=s['rain'] and 'rain' in pr and 'window' not in pr; z0,z1=(1.0,1.14)
        else:
            name=it['pose']; st,bl,bm,_=pose(name); owner=P['P'][P['G'][name][0] if name in P['G'] else name]
            wet=owner[1] in ('stall','bridge'); z0,z1=((1.02,1.09),(1.13,1.06))[k%2]
            if it.get('from'): F=moves(it['from'],name)
        for j in range(m):
            fr=T[k]+j; u=j/max(m-1,1); e=u*u*(3-2*u)
            if it['t']=='ins': im=still.copy()
            else:
                im=st[state[fr] if it['t']=='line' else 0].copy()
                if fr in blink: im.paste(bl,(0,0),bm)
                if F:
                    i=j-3
                    if i<0: im=F[0].copy()
                    elif i<len(F): im=F[i].copy()
                    elif i<len(F)+4: im=Image.blend(F[-1],im,(i-len(F)+1)/5)
            z=z0+(z1-z0)*e; cw,chh=W/z,H/z; dx=3*np.sin(fr*.11)+2*np.sin(fr*.047); dy=2.5*np.sin(fr*.083)
            cx=min(max(W*.5+dx,cw/2),W-cw/2); cy=min(max(H*.45+dy,chh/2),H-chh/2)
            im=im.resize((W,H),Image.BICUBIC,box=(cx-cw/2,cy-chh/2,cx+cw/2,cy+chh/2))
            if wet: im=Image.composite(drop,Image.composite(drop,im,far(fr)),near(fr))
            if it.get('sfx')=='thunder' and j in (3,4,6): im=Image.blend(im,white,{3:.7,4:.3,6:.5}[j])
            fade=min(1.0,(fr+1)/10,(N-fr)/10)
            if fade<1: im=Image.blend(Image.new('RGB',(W,H)),im,fade)
            p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
    # ---- sound ----
    M=len(voice); t=np.arange(M)/SR; fx=np.zeros(M+SR*6)
    if s['rain']:
        x=rng.standard_normal(M); fq=np.fft.rfft(x); h=np.fft.rfftfreq(M,1/SR); fq[(h<500)|(h>7000)]=0; y=np.fft.irfft(fq,M); y/=np.abs(y).max()
        lvl=np.full(M,.035)
        for k,it in enumerate(items):
            n=it.get('pose'); o=P['P'][P['G'][n][0] if n in P['G'] else n] if n else None
            if (o and o[1] in ('stall','bridge')) or (it['t']=='ins' and 'rain' in it['prompt'].lower() and 'window' not in it['prompt'].lower()): lvl[int(T[k]/FPS*SR):int(T[k+1]/FPS*SR)]=.12
        fx[:M]+=y*np.convolve(lvl,np.ones(2400)/2400,'same')
    for k,it in enumerate(items):
        if it.get('sfx'): y=sfx(it['sfx'],rng); o=int((T[k]/FPS+.1)*SR); y=y[:len(fx)-o]; fx[o:o+len(y)]+=y
    fx=fx[:M]
    w=int(SR*.2); duck=1-.6*np.clip(np.convolve(np.abs(voice),np.ones(w)/w,'same')/.03,0,1)
    mix=voice*1.15+music(s['music'],M)*duck*.22+fx*(.6+.4*duck); mix*=np.minimum(t/.4,1)*np.minimum((total-t)/.5,1).clip(0); mix/=max(1,np.abs(mix).max()/.97)
    sf.write('out/mix.wav',mix,SR)
    # ---- text ----
    ev=[]
    def add(a,b,style,text): ev.append(f'Dialogue: 0,{ts(a)},{ts(b)},{style},,0,0,0,,{text}')
    add(.3,min(3.2,total),'C','{\\fad(300,200)}'+(s['en'] if FINAL else s['ml']))
    for k,it in enumerate(items):
        if it['t']=='hold':
            x=it['en'] if FINAL else it['ml']
            if x: add(T[k]/FPS+.2,T[k+1]/FPS,'C2',x)
        if it['t']!='line' or FINAL: continue
        a,meta=audio[k]; at=T[k]/FPS+lead[k]; w_=meta['words']; end=at+len(a)/SR
        E=re.split(r'(?<=[.?!])\s+',it['en']); Ml=re.split(r'(?<=[.?!])\s+',it['ml'])
        if len(E)!=len(Ml): E,Ml=[it['en']],[it['ml']]
        starts=[]; c=0
        for x in E: starts.append(at+w_[min(c,len(w_)-1)][1]); c+=wcount(x)
        for i,x in enumerate(Ml):   # long text goes on screen in short pieces, timed by length
            b0=starts[i]; b1=starts[i+1] if i+1<len(Ml) else end; cut=['']
            for q in x.split():
                if cut[-1] and len(cut[-1])+len(q)>(62 if len(x)>100 else 100): cut.append(q)
                else: cut[-1]=(cut[-1]+' '+q).strip()
            tot=sum(map(len,cut)); at_=b0
            for c_ in cut:
                to_=at_+(b1-b0)*len(c_)/tot; add(at_,to_,'M','{\\pos(640,840)}'+c_); at_=to_
        add(at+w_[0][1],end,'T',NAME[it['char']]+(' - ഫോണിൽ' if it['phone'] else ''))
    open('out/sub.ass','w').write(f'''[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: {720 if FINAL else 960}
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: M,Uroob,72,&H00FFFFFF,&H00000000,&H00000000,0,1,0,0,5,30,30,0,1
Style: T,Uroob,52,&H0000E5FF,&H60000000,&H60000000,0,3,6,0,7,24,24,20,1
Style: C,Uroob,76,&H00FFFFFF,&H40000000,&H40000000,0,3,10,0,8,40,40,40,1
Style: C2,Uroob,64,&H0000E5FF,&H40000000,&H40000000,0,3,10,0,2,40,40,{30 if FINAL else 270},1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''+'\n'.join(ev)+'\n')
    vf=('' if FINAL else 'pad=1280:960:0:0:black,')+'ass=out/sub.ass'
    subprocess.run(['ffmpeg','-v','error','-y','-i','out/v.mp4','-i','out/mix.wav','-vf',vf,'-af','loudnorm=I=-16:LRA=14','-ar','44100','-ac','1','-r','24','-c:v','libx264','-preset','veryfast','-crf','25','-pix_fmt','yuv420p','-c:a','aac','-b:a','112k','-shortest',out+'.tmp.mp4'],check=True)
    os.rename(out+'.tmp.mp4',out); print(out,round(total,1),'s',flush=True); return out
made=[render_scene(s) for s in P['S'] if s['n'] in want]
tag='-'.join(map(str,want)) if len(want)<6 else 'all'
open('out/list.txt','w').write(''.join(f"file '{os.path.basename(x)}'\n" for x in made))
name=f"out/{'final' if FINAL else 'batch'}_{tag}.mp4"
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','out/list.txt','-c','copy','-movflags','+faststart',name],check=True)
print('made',name,os.path.getsize(name)//1000000,'MB')
