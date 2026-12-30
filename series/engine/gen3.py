import json,re,shutil,os,sys,subprocess,time,base64,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
L=json.load(open('lines.json')); MODEL='gemini-3.8-flash-tts'
g=open('gen.py').read()
exec(g[g.index('V = {'):g.index('def find')])      # personas and per-line directions
exec(g[g.index('def find'):g.index('stop = []')])
NEW={'ആഖ്യാതാവ്':'Charon','അപ്പു':'Puck','സുധ':'Kore','കുട്ടൻ':'Puck','അമ്മിണിയമ്മ':'Gacrux','മണിയൻ':'Puck','രാഘവൻ മാഷ്':'Rasalgethi','റാണി':'Leda','അജ്ഞാതൻ':'Alnilam','നായ 1':'Algenib','നായ 2':'Achird','ഫോണിലെ ശബ്ദം':'Iapetus'}
PERSONA={'നായ 1':'a talking cartoon dog calling a warning at night, eerie and dramatic, every word clear','നായ 2':'a frightened talking cartoon dog, trembling, urgent, every word clear','ഫോണിലെ ശബ്ദം':'a weak, urgent adult man calling from far away, mysterious, every word clear','അമ്മിണിയമ്മ':'a healthy energetic sixty year old Kerala village woman, talks fast','റാണി':'a small sly cat, high light voice, mischievous and knowing, quick'}
S.update({3:'ominous at the end',65:'mysterious, lively',88:'uneasy'})
SAMPLE={1:'01-narrator_2',11:'02-appu_2',39:'03-sudha_2',44:'04-kuttan_2',69:'05-amminiyamma_1',70:'07-maniyan_2',31:'08-mash_2',65:'09-rani_3',0:'10-stranger_3'}
NAT=' Speak Malayalam like a real person in everyday conversation: natural brisk pace, not slow, not like reading aloud.'
for i,s in SAMPLE.items(): shutil.copy(f'vs/wav/{s}.wav',f'voice_new/{i:03d}.wav')
stop=[]
def one(i):
    out=f'voice_new/{i:03d}.wav'
    if os.path.exists(out) or stop: return
    who,text=L[i][2],L[i][3]
    style=PERSONA.get(who,V[who][1])+('; '+S[i] if i in S else '')+'.'+NAT
    body={'model':MODEL,'input':[{'type':'user_input','content':[{'type':'text','text':re.sub(r'\.\.\.',' <short pause> ',text).strip(),'annotations':[{'type':'speech_metadata','style':style}]}]}],
          'response_format':{'type':'audio'},'generation_config':{'speech_config':[{'voice':NEW[who]}]}}
    for a in range(4):
        try:
            p=find(json.load(urllib.request.urlopen(urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/interactions',json.dumps(body).encode(),{'Content-Type':'application/json'}),timeout=150)))
            if not p: continue
            src=['-f','s16le','-ar','24000','-ac','1'] if 'l16' in p.get('mime_type','').lower() else []
            subprocess.run(['ffmpeg','-v','error','-y',*src,'-i','-','-ar','24000','-ac','1',out],input=base64.b64decode(p['data']),check=True); return
        except urllib.error.HTTPError as e:
            err=f'HTTP {e.code} {e.read().decode()[:200]}'
            if e.code==402 or 'per day' in err: stop.append(err); break
            time.sleep(35 if e.code==429 else 15)
        except Exception as e: err=str(e); time.sleep(10)
    print('FAIL',i,err,flush=True)
if __name__=='__main__':
    want=sys.argv[1:]
    ids=[l[0] for l in L if l[2] in want and l[0]!=48]
    with ThreadPoolExecutor(3) as ex: list(ex.map(one,ids))
    missing=[i for i in ids if not os.path.exists(f'voice_new/{i:03d}.wav')]
    print(len(ids),'wanted, missing',missing,'stop',stop[:1])
