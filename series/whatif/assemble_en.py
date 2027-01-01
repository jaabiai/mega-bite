# builds the preview for shots a..b: motion clips + Malayalam voices + own music and effects + name tags
import sys,os,json,subprocess,numpy as np,soundfile as sf
a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
SR=24000; FPS=24; seg=json.load(open('ml/seg.json')); rng=np.random.default_rng(1)
SPLIT={51:('hero','rosa'),59:('rosa','hero'),138:('girl','hero')}
NM={'hero':'നായകൻ','nina':'നീന (ഭാര്യ)','mum':'അമ്മ','vale':'വെയ്ൽ (പലിശക്കാരൻ)','rosa':'റോസ','leo':'ലിയോ (സുഹൃത്ത്)','rider':'ഡെലിവറിക്കാരൻ','law':'വക്കീൽ','girl':'പെൺകുട്ടി'}
GAP=(7,27,45,68,72,78,81,86,97,103,107,117,123,131,134)
def run(*c): subprocess.run(['ffmpeg','-v','error','-y',*c],check=True)
os.makedirs('as',exist_ok=True)
voice=[];start={};L=[];tags=[];subs=[];t=0;done=0
import re; sys.path.insert(0,'../img'); from shots import S
exec('Q='+open('full.py').read().split('\nQ=')[1].split('\nm=None')[0])
ML=open('ml.txt').read().strip().split('\n')
def parts_en(i,v):
    who=[]; q=0
    for p in [p for p in re.split(r'("[^"]*")',S[i][0]) if p.strip(' .')]:
        if p.startswith('"') and i in Q: who.append(Q[i][q][0]); q+=1
        else: who.append('N')
    z=np.r_[False,v==0,False]; e=np.flatnonzero(z[1:]!=z[:-1]).reshape(-1,2)
    gaps=[(x,y) for x,y in e if y-x>=int(SR*.24)]
    ends=[y for x,y in gaps][:len(who)-1]; cuts=[0]+ends+[len(v)]
    assert len(cuts)==len(who)+1,(i,len(cuts),len(who))
    return [(w,round(cuts[k]/SR,2),round(cuts[k+1]/SR,2)) for k,w in enumerate(who)]
for i in range(a,b+1):
    v,_=sf.read(f'vo/{i:03d}.wav'); seg[str(i)]=parts_en(i,v); v=np.r_[v,np.zeros(int(SR*(1.1 if i in GAP else .25)))]; d=len(v)/SR
    voice.append(v); start[i]=t
    if i in SPLIT:   # one close-up per speaker
        cut=next(s for w,s,e in seg[str(i)] if w==SPLIT[i][1]); cut=next((s for w,s,e in seg[str(i)][1:] if w!=seg[str(i)][0][0]),cut)
        parts=[(f'{i:03d}_0',cut),(f'{i:03d}_1',d-cut)]
    else: parts=[(f'{i:03d}',d)]
    for w,s,e in seg[str(i)]:
        tags.append((t+s,t+e,NM.get(w,'കഥ പറയുന്ന ആൾ'),'T' if w!='N' else 'U'))
    subs.append((t,t+d-.03,ML[i]))
    t+=d; acc=t-sum(p[1] for p in parts)
    for name,pd in parts:
        acc+=pd; n=round(acc*FPS)-done; done+=n; clip=f'../img/mv/{name}.mp4'; o=f'as/{name}.mp4'; L.append(f"file '{o}'")
        if os.path.exists(clip):
            slow=min(max(n/73,1.0),1.4)   # 73 frames = the clip; slow a little, then play back and forth
            run('-i',clip,'-filter_complex',f"setpts={slow}*PTS,fps=24,scale=960:540:flags=lanczos,split[x][y];[y]reverse[r];[x][r]concat=n=2,loop=loop=3:size=400",'-frames:v',str(n),'-an','-c:v','libx264','-preset','veryfast','-crf','25','-pix_fmt','yuv420p',o)
        else: raise SystemExit('missing clip '+name)
voice=np.concatenate(voice); N=len(voice)
# ---- music: soft chords that follow the mood ----
def hz(m): return 440*2**((m-69)/12)
MOOD={'dark':([45,41,43,40],'m',4.0,.0),'warm':([48,53,55,53],'M',3.0,.5),'tense':([45,46,45,44],'m',2.4,.35),'drive':([48,55,57,53],'M',2.0,1.0),'sad':([45,50,43,48],'m',4.0,.25),'hope':([48,52,53,55],'M',3.2,.6)}
RANGES=[(0,7,'dark'),(8,16,'warm'),(17,31,'dark'),(32,39,'tense'),(40,42,'drive'),(43,48,'sad'),(49,57,'warm'),(58,68,'hope'),(69,81,'sad'),(82,86,'hope'),(87,94,'drive'),(95,97,'warm'),(98,104,'dark'),(105,107,'hope'),(108,114,'tense'),(115,119,'sad'),(120,140,'hope')]
def note(f,dur,att):
    x=np.arange(int(dur*SR))/SR; env=np.minimum(x/att,1)*np.minimum((dur-x)/.6,1).clip(0)
    return (np.sin(2*np.pi*f*x)+.35*np.sin(4*np.pi*f*x)+.12*np.sin(6*np.pi*f*x))*env
music=np.zeros(N+SR*8)
blocks=[]
for lo,hi,m in RANGES:
    ids=[i for i in range(max(lo,a),min(hi,b)+1)]
    if ids: blocks.append((start[ids[0]], start.get(min(hi,b)+1, N/SR), m))
for s,e,m in blocks:
    roots,kind,bar,arp=MOOD[m]; third=4 if kind=='M' else 3; p=s; k=0
    while p<e-.2:
        r=roots[k%4]; dur=min(bar,e-p)+.5; at=int(p*SR)
        for j,iv in enumerate((0,third,7,12)):
            y=note(hz(r+iv+(12 if j else 0)),dur,.7)*.11; music[at:at+len(y)]+=y
        if arp:
            step=bar/8
            for q,iv in enumerate((0,7,12,12+third,19,12+third,12,7)):
                if p+q*step>=e: break
                y=note(hz(r+12+iv),step*2.2,.01)*np.exp(-np.arange(int(step*2.2*SR))/SR*3.5)*.16*arp; o=at+int(q*step*SR); music[o:o+len(y)]+=y
        p+=bar;k+=1
music=music[:N]
# ---- effects, synthesised here ----
fx=np.zeros(N+SR*8)
def noise(d,lp):
    x=rng.standard_normal(int(d*SR)); k=np.ones(lp)/lp; return np.convolve(x,k,'same')
def put(at,y,g):
    o=int(at*SR); y=y[:len(fx)-o]; fx[o:o+len(y)]+=y*g
def decay(y,r): return y*np.exp(-np.arange(len(y))/SR*r)
def fade(y): n=min(SR//2,len(y)//2); y[:n]*=np.linspace(0,1,n); y[-n:]*=np.linspace(1,0,n); return y
def dur(i): return (start[i+1] if i+1 in start else N/SR)-start[i]
RAIN={0,1,2,3,6,61,63,71,99,100,101,111,112,113,135,136,140}
for i in start:
    s,d=start[i],dur(i)
    if i in RAIN:
        y=noise(d,3)-noise(d,40); y+=(rng.random(len(y))<.002)*rng.standard_normal(len(y))*4; put(s,fade(y),.035)
    if i in (30,87,91,93,106,133):
        for q in np.arange(0,d-.05,.085): put(s+q,decay(noise(.05,4),90),.16)
    if i==82: put(s+.25,decay(noise(.08,2),70),.5); put(s+1.0,fade(noise(1.6,2)-noise(1.6,25)),.05)
    if i in (80,24,47):
        x=np.arange(int(.35*SR))/SR; put(s+d*.7,decay(np.sin(2*np.pi*85*x)+noise(.35,30)*3,18),.4)
    if i in (52,70,124):
        x=np.arange(int(.4*SR))/SR
        for q in (.3,.55,.75): put(s+q,decay(np.sin(2*np.pi*3100*x)+np.sin(2*np.pi*4700*x),14),.07)
    if i in (41,42):
        x=np.arange(int(.12*SR))/SR
        for q,f in enumerate((880,1100,1320,1760,1320,1760)): put(s+q*.11,decay(np.sin(2*np.pi*f*x),12),.12)
    if i in (101,102,108,110,111,113):
        x=np.arange(int(.25*SR))/SR; th=decay(np.sin(2*np.pi*55*x),14)
        for q in np.arange(0,d-.4,1.1): put(s+q,th,.45); put(s+q+.28,th,.3)
fx=fx[:N]
# music stays low while someone speaks
k=int(SR*.2); env=np.convolve(np.abs(voice),np.ones(k)/k,'same'); duck=1-.6*np.clip(env/.03,0,1)
mix=voice+music*duck*.28+fx*.8; mix/=max(1.0,np.abs(mix).max()/.98)
sf.write('as/mix.wav',mix,SR); open('as/list.txt','w').write('\n'.join(x.replace("as/","") for x in L))
def ts(x): return f'{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}'
open('as/tags.ass','w').write('''[Script Info]
ScriptType: v4.00+
PlayResX: 960
PlayResY: 820
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: T,Uroob,48,&H0000E5FF,&H50000000,&H50000000,0,3,5,0,7,18,18,14,1
Style: U,Uroob,40,&H00DDDDDD,&H50000000,&H50000000,0,3,5,0,7,18,18,14,1
Style: M,Uroob,64,&H00FFFFFF,&H00000000,&H00000000,0,1,0,0,5,20,20,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''+''.join(f'Dialogue: 0,{ts(s)},{ts(e)},{y},,0,0,0,,{n}\n' for s,e,n,y in tags)+''.join(f'Dialogue: 0,{ts(s)},{ts(e)},M,,0,0,0,,{{\\pos(480,680)}}{x}\n' for s,e,x in subs))
run('-f','concat','-i','as/list.txt','-i','as/mix.wav','-vf','pad=960:820:0:0:black,ass=as/tags.ass','-af','loudnorm=I=-16:LRA=14','-ar','44100','-c:v','libx264','-preset','veryfast','-crf','29','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-shortest','-movflags','+faststart',out)
print('made',out,round(N/SR,1),'s',os.path.getsize(out)//1000000,'MB')
