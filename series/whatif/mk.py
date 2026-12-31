import json
S='2D cartoon animation film still, thick clean dark outlines, soft cel shading, detailed painted background, cinematic lighting, 16:9. The same young man as in the reference image (dark teal messy hair, mustard jacket, white t-shirt, grey trousers, red sneakers). '
P=[('s1','He sits alone at a small wooden table at night in a tiny rented room, holding a paper with a huge red stamp, worried face, one warm lamp, rain on the window.'),
   ('s2','He runs through a crowded rainy night market street carrying a heavy sack on his shoulder, determined face, neon signs glowing, low camera angle.'),
   ('s3','Close-up of his face, shocked wide eyes, sweat drop, a smiling older moneylender in a black suit reflected behind him, dramatic red light.'),
   ('s4','Wide shot at sunrise, he stands on a hill overlooking a seaside town, seen from behind and slightly to the side, hopeful, golden light.')]
json.dump([{'out':n+'.png','prompt':S+t,'ref':'hero.png'} for n,t in P],open('j2.json','w'))
