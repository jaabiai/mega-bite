import soundfile as sf,numpy as np,subprocess,os
T=open('ml.txt').read().strip().split('\n'); assert len(T)==141
font=subprocess.run(['fc-match','-f','%{family[0]}','Uroob:lang=ml'],capture_output=True,text=True).stdout
def ts(x): return f'{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}'
t=0;E=[]
for i,s in enumerate(T):
    d=sf.info(f'vo/{i:03d}.wav').duration; p=1.0 if i in (7,27,45,68,72,78,81,86,97,103,107,117,123,131,134) else .25
    E.append(f'Dialogue: 0,{ts(t)},{ts(t+d+p-.03)},M,,0,0,0,,{{\\pos(480,680)}}{s}'); t+=d+p
open('ml.ass','w').write(f'''[Script Info]
ScriptType: v4.00+
PlayResX: 960
PlayResY: 820
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: M,{font},68,&H00FFFFFF,&H00000000,&H00000000,0,1,0,0,5,20,20,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''+'\n'.join(E)+'\n')
subprocess.run('ffmpeg -v error -y -i story-preview.mp4 -vf pad=960:820:0:0:black,ass=ml.ass -c:v libx264 -preset veryfast -crf 28 -pix_fmt yuv420p -c:a copy -movflags +faststart story-malayalam.mp4',shell=True,check=True)
print(font,os.path.getsize('story-malayalam.mp4')//1000000,'MB')
