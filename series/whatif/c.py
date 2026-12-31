import json
S='2D cartoon character design, thick clean dark outlines, soft cel shading, adult proportions, full body, front view, standing, plain light cream background, no text. '
P={'hero':'A man of 32, adult, strong jaw, short beard stubble, messy dark teal hair, tired kind eyes, mustard yellow work jacket with a small stitched patch on one elbow, white t-shirt, grey trousers, red sneakers.',
'nina':'A woman of 30, warm brown skin, black hair in a loose bun, sharp intelligent eyes, deep green cardigan over a cream top, blue jeans, flat shoes.',
'mia':'A little girl of 6, warm light brown skin, two small black pigtails, big curious eyes, yellow dress with white socks, child proportions.',
'mother':'A woman of 60, grey hair in a bun, round glasses, gentle firm face, lavender blouse, long dark blue skirt, a measuring tape around her neck.',
'leo':'A man of 32, slick blond hair, wide charming grin, slim, teal bomber jacket, black jeans, white sneakers.',
'vale':'A man of 70, soft white hair, gentle too-wide smile, cold pale eyes, immaculate black three piece suit, shiny black shoes, holding a small porcelain teacup.',
'rosa':'A woman of 72, short and round, white hair tied with a red scarf, deeply lined cheerful face, brown apron over a blue shirt, holding a bowl of noodles.'}
json.dump([{'out':'c_'+n+'.png','w':576,'h':768,'prompt':S+t} for n,t in P.items()],open('j3.json','w'))
