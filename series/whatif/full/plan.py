# reads spec.txt into plan.json
import re,json
V,C,L,P,G,S={},{},{},{},{},[]
for raw in open('spec.txt').read().split('\n'):
    ln=raw.strip()
    if not ln or ln.startswith('#'): continue
    if ln.startswith('V '): n,s,d=ln[2:].split('|'); V[n]=[int(s),d]
    elif ln.startswith('C '): n,r,d=ln[2:].split('|'); C[n]=[r,d]
    elif ln.startswith('L '): n,d=ln[2:].split('|'); L[n]=d
    elif ln.startswith('P '): n,c,l,e=ln[2:].split('|'); P[n]=[c,l,e]
    elif ln.startswith('G '): n,b,e=ln[2:].split('|'); G[n]=[b,e]
    elif ln.startswith('S '):
        n,rain,music,ml,en=ln[2:].split('|'); S.append({'n':int(n),'rain':rain.endswith('1'),'music':music.split('=')[1],'ml':ml,'en':en,'items':[]})
    elif ln.startswith('I '): n,sec,sfx,p=ln[2:].split('|'); S[-1]['items'].append({'t':'ins','name':n,'sec':float(sec),'sfx':sfx,'prompt':p})
    elif ln.startswith('~ '):
        f=ln[2:].split('|'); f+=['']*(5-len(f)); S[-1]['items'].append({'t':'hold','pose':f[0],'sec':float(f[1]),'sfx':f[2],'ml':f[3],'en':f[4]})
    else:
        head,rest=ln.split(': ',1); en,ml,how=[x.strip() for x in rest.split('||')]
        fr,_,to=head.partition('>'); phone=en.startswith('phone: '); en=en[7:] if phone else en
        pose=to or fr; char=(P.get(pose) or P[G[pose][0]])[0]
        S[-1]['items'].append({'t':'line','pose':pose,'from':fr if to else '','char':char,'en':en,'ml':ml,'how':how,'phone':phone})
for s in S:
    for k,it in enumerate(s['items']):
        it['id']=f"{s['n']:02d}_{k:02d}"
        for key in ('pose','from'):
            if it.get(key): assert it[key] in P or it[key] in G,(s['n'],it[key])
        if it['t']=='line': assert it['char'] in V,it
json.dump({'V':V,'C':C,'L':L,'P':P,'G':G,'S':S},open('plan.json','w'),ensure_ascii=False)
lines=[i for s in S for i in s['items'] if i['t']=='line']
print('scenes',len(S),'lines',len(lines),'words',sum(len(i['en'].split()) for i in lines),'poses',len(P)+len(G),'inserts',sum(i['t']=='ins' for s in S for i in s['items']))
