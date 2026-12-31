import subprocess,soundfile as sf,numpy as np,os
P=[];L=[]
for i in range(28):
    a,sr=sf.read(f'vo/{i:03d}.wav'); a=np.r_[a,np.zeros(int(sr*(1.0 if i in (7,27) else .25)))]; P.append(a)
    n=int(round(len(a)/sr*24))+0; out=f'pv{i:02d}.mp4'
    z="min(1+0.0009*on,1.12)" if i%2==0 else "max(1.12-0.0009*on,1.0)"
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-i',f'../img/sc/{i:03d}.png','-vf',f"scale=2560:1440,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1280x720:fps=24",'-frames:v',str(n),'-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','-threads','1',out],check=True)
    L.append(f"file '{out}'")
sf.write('prev.wav',np.concatenate(P),sr); open('list.txt','w').write('\n'.join(L))
subprocess.run('ffmpeg -v error -y -f concat -i list.txt -i prev.wav -c:v copy -af loudnorm=I=-16:LRA=14 -c:a aac -b:a 128k -shortest preview.mp4',shell=True,check=True)
print('preview ready',flush=True)
