# new prompts for faulty shots; redraws them into sc/, keeping the old ones in old/
import os,shutil,shots
KIT='inside the small warm family kitchen, indoors'
F={26:('v',"Over-the-shoulder view in a dim study: only the old man holds a white teapot and calmly pours tea into a cup on the table, smiling gently. A young man with dark hair sits opposite with his back to the viewer, hands in his lap."),
101:('',"Top-down close-up of flat wet brown mud at night containing a single hollow footprint pressed by a dress shoe: a smooth pointed sole outline and a separate square heel dent. The shoe is gone. Only mud and puddle water, no objects."),
106:('hm',"Dawn in the workroom: the man sews at a sewing machine; beside him the older woman in her lilac blouse sleeps with her head resting on folded arms on the table.")}
os.makedirs('old',exist_ok=True)
for i,(c,p) in F.items():
    s=list(shots.S[i]); s[1],s[2]=c,p; shots.S[i]=tuple(s)
    if os.path.exists(f'sc/{i:03d}.png') and True: shutil.move(f'sc/{i:03d}.png',f'old/{i:03d}b.png')
exec(open('scenes.py').read().replace('100+i','1500+i').replace('from shots import S','S=shots.S'))
