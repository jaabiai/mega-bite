import re,json
L=[]
for row in open('/home/user/mega-bite/series/episode-02.md'):
    m=re.match(r'\*\*(.+?):\*\*\s*(.*)',row.strip())
    if m: L.append([len(L),0,m[1],re.sub(r'\*\(.*?\)\*','',m[2]).strip()])
json.dump(L,open('lines2.json','w'),ensure_ascii=False,indent=0)
for l in L: print(l[0],l[2],l[3][:40],end=' / ')
