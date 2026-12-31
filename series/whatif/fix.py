# new prompts for faulty shots; redraws them into sc/, keeping the old ones in old/
import os,shutil,shots
KIT='inside the small warm family kitchen, indoors'
F={6:('h',"Rainy NIGHT, dark blue sky, heavy rain, wet bridge lit by street lamps: low angle of the man's red sneakers and legs, a black duffel bag hanging in his hand."),
26:('hv',"Indoors in a dim study: the old man sits calmly with a gentle smile and pours tea from a teapot into a cup; across the table the man sits pale and shocked."),
34:('h',"The man bends forward under one big heavy rice sack resting on his back, both hands holding the sack, at a dock in harsh sun, exhausted."),
45:('h',"Dark night room: the man sits small on the floor, lit by a huge glowing phone screen full of spinning golden coins that towers over him."),
60:('m',"Sepia-toned memory from long ago: the older woman, here younger with dark hair, teaches a sulking eight year old BOY to sew at a wooden table. Only two people: the mother and the child."),
61:('h',"Daytime at a small noodle stall: close view of the man looking thoughtfully at his own two hands, five fingers each."),
62:('r',"At the noodle stall counter: the old woman with arms folded raises one eyebrow, looking straight at the viewer."),
71:('v',"Portrait of the old man under a black umbrella, pale fair skin, face clearly visible and softly lit, a gentle chilling smile, grey rainy background."),
78:('n',"Close-up "+KIT+" at night: the woman's frozen expressionless face, a single tear, lamp light."),
82:('hn',"Early golden morning "+KIT+": the woman places a steaming cup on the table in front of the exhausted man who sits."),
85:('h',"Close-up "+KIT+" in morning light: the man sitting at the table looks up with hopeful wet eyes."),
89:('',"A sunny harbour with festival flags and boats: a tall African woman with short hair in an orange dress shakes hands with an older grey-haired man in a blue festival vest holding a clipboard."),
100:('h',"Inside a flooded dark storeroom with shelves of folded yellow raincoats: the man holds up one dripping muddy yellow rain cape, devastated."),
101:('',"Close-up on the ground at night: one single clear print of the SOLE of a man's elegant leather dress shoe with a heel pressed into wet mud under a window. No feet, no toes, no people."),
103:('h',"Inside a flooded dark storeroom: the man sits on the wet floor among soaked folded yellow raincoats, empty stare."),
106:('h',"Dawn in the house workroom: the man sews at a sewing machine; beside him one elderly grey-haired woman with glasses sleeps with her head resting on her folded arms on the table. Exactly two people."),
112:('h',"Split picture: left half the man's troubled face in rain at night; right half one single little girl with black pigtails in a yellow dress sleeping alone in bed."),
113:('hv',"Surreal dark art: the man stands small in a dark room; behind him towers one giant shadow of the old man holding a teacup, smiling."),
117:('v',"Close-up portrait of the old man, fair skin, face well lit, smile completely gone, mouth a straight hard line, cold eyes, dark background."),
124:('v',"The old man, clean shaven, sits at his desk slowly counting a stack of green banknotes with both hands."),
131:('v',"Seen through a half open door: the old man holds a white teapot and pours tea into a cup for a nervous young stranger in a grey sweater who sits at the table."),
138:('h',"The man smiles gently at a drenched young woman sitting at a small table with a warm bowl of noodles and chopsticks in front of her.")}
os.makedirs('old',exist_ok=True)
for i,(c,p) in F.items():
    s=list(shots.S[i]); s[1],s[2]=c,p; shots.S[i]=tuple(s)
    if os.path.exists(f'sc/{i:03d}.png') and not os.path.exists(f'old/{i:03d}.png'): shutil.move(f'sc/{i:03d}.png',f'old/{i:03d}.png')
exec(open('scenes.py').read().replace('100+i','900+i').replace('from shots import S','S=shots.S'))
g=list(F)
from PIL import ImageDraw
sh=Image.new('RGB',(1600,225*6))
for n,i in enumerate(g):
    x,y=n%4*400,n//4*225; sh.paste(Image.open(f'sc/{i:03d}.png').resize((400,225)),(x,y)); d=ImageDraw.Draw(sh); d.rectangle([x,y,x+28,y+13],fill='black'); d.text((x+3,y+1),f'{i:03d}',fill='white')
sh.save('fixsheet.jpg',quality=85)
