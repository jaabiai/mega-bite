import subprocess,os,soundfile as sf,numpy as np
os.chdir('../q'); os.makedirs('fv',exist_ok=True)
L=[];P=[];t=0;done=0
for i in range(141):
    a,sr=sf.read(f'vo/{i:03d}.wav'); a=np.r_[a,np.zeros(int(sr*(1.0 if i in (7,27,45,68,72,78,81,86,97,103,107,117,123,131,134) else .25)))]; P.append(a)
    t+=len(a)/sr; n=round(t*24)-done; done+=n   # keeps pictures in step with the voice
    z="min(1+0.0009*on,1.12)" if i%2==0 else "max(1.12-0.0009*on,1.0)"
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-i',f'../img/sc/{i:03d}.png','-vf',f"scale=1920:1080,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=960x540:fps=24",'-frames:v',str(n),'-c:v','libx264','-preset','veryfast','-crf','28','-pix_fmt','yuv420p',f'fv/{i:03d}.mp4'],check=True)
    L.append(f"file 'fv/{i:03d}.mp4'")
sf.write('fv.wav',np.concatenate(P),sr); open('fvlist.txt','w').write('\n'.join(L))
subprocess.run('ffmpeg -v error -y -f concat -i fvlist.txt -i fv.wav -c:v copy -af loudnorm=I=-16:LRA=14 -ar 44100 -c:a aac -b:a 96k -movflags +faststart story-preview.mp4',shell=True,check=True)
print('video ready',os.path.getsize('story-preview.mp4')//1000000,'MB')
