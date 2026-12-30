import json,base64,subprocess,time,os,re,shutil,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
L={l[0]:l for l in json.load(open('lines.json'))}
NAT=' Speak Malayalam like a real person in everyday conversation: natural brisk pace, not slow, not like reading aloud.'
HOOK='സുധേ, ശ്രദ്ധിച്ചു കേൾക്ക്. മുങ്ങിയ സ്കൂളിന്റെ ഗോപുരത്തിൽ ഞാൻ കാണരുതാത്ത ഒന്ന് കണ്ടു. അവർ എന്റെ പുറകിലുണ്ട്. ഞാൻ വിളിച്ച കാര്യം ആരോടും പറയരുത്. നമ്മുടെ മോനെ ഡാമിന്റെ അടുത്തേക്ക് വിടരുത്...'
# key, name, text, existing take or None, [(voice, direction)]
C=[
('01-narrator','ആഖ്യാതാവ്',L[111][3]+' '+L[112][3],None,[]),
]
def c(key,name,text,old,new): return (key,name,text,old,new)
N='thriller narrator, warm deep male voice, gripping, storytelling to a friend'
C=[
c('01-narrator','ആഖ്യാതാവ്',L[1][3],1,[('Charon',N),('Orus',N)]),
c('02-appu','അപ്പു',L[11][3],11,[('Puck','a 15 year old Kerala boy, hurt and frustrated, talking to his mother'),('Achird','a 15 year old Kerala boy, hurt and frustrated, talking to his mother')]),
c('03-sudha','സുധ',L[39][3],39,[('Kore','a Kerala mother around forty, tearful, tender'),('Aoede','a Kerala mother around forty, tearful, tender')]),
c('04-kuttan','കുട്ടൻ (നായ)',L[44][3],44,[('Puck','a cheeky cartoon dog, sulky and dramatic, quick witted, comic'),('Zubenelgenubi','a cheeky cartoon dog, sulky and dramatic, quick witted, comic')]),
c('05-amminiyamma','അമ്മിണിയമ്മ',L[69][3],None,[('Gacrux','a healthy energetic sixty year old Kerala village woman, loud, upset, talks fast'),('Vindemiatrix','a lively Kerala village grandmother, strong voice, upset, talks fast'),('Pulcherrima','a feisty Kerala village grandmother, strong voice, wailing and complaining, talks fast')]),
c('06-neethu','നീതു',L[17][3],17,[('Laomedeia','a bubbly 15 year old Kerala girl vlogger, very excited intro'),('Zephyr','a bubbly 15 year old Kerala girl vlogger, very excited intro')]),
c('07-maniyan','മണിയൻ',L[70][3],70,[('Puck','a comic small time village thief, shifty, loud fake sympathy'),('Zubenelgenubi','a comic small time village thief, shifty, loud fake sympathy')]),
c('08-mash','രാഘവൻ മാഷ്',L[31][3],31,[('Rasalgethi','an elderly Kerala school teacher, calm, quietly serious'),('Schedar','an elderly Kerala school teacher, calm, quietly serious')]),
c('09-rani','റാണി (പൂച്ച)',L[65][3],None,[('Despina','a sly clever cat, light quick silky female voice, playful and mysterious, lively'),('Zephyr','a sly clever cat, light bright female voice, teasing and mysterious, quick'),('Leda','a small sly cat, high light voice, mischievous and knowing, quick')]),
c('10-stranger','അജ്ഞാതൻ (ഫോണിൽ)',HOOK,None,[('Iapetus','a man in his thirties on a phone in a storm, breathless, afraid, urgent, whispering loudly; every word clear'),('Orus','a man in his thirties on a phone in a storm, breathless, afraid, urgent; every word clear'),('Alnilam','a man in his thirties on a phone in a storm, breathless, afraid, urgent; every word clear')]),
c('11-dog1','ദൂരെയുള്ള നായ 1',L[101][3],101,[('Algenib','a dog howling the words from far away, eerie')]),
c('12-dog2','നായ 2',L[102][3],102,[('Enceladus','a frightened dog whispering, eerie')]),
c('13-phone','ഫോണിലെ ശബ്ദം',L[109][3],109,[('Orus','a faint broken distant voice on a bad phone line, weak and urgent')]),
]
def find(o):
    if isinstance(o,dict):
        if o.get('data') and str(o.get('mime_type',o.get('type',''))).startswith('audio'): return o
        o=list(o.values())
    if isinstance(o,list):
        for x in o:
            h=find(x)
            if h: return h
stop=[]
def one(job):
    out,text,voice,style=job
    if os.path.exists(out) or stop: return
    body={'model':'gemini-3.8-flash-tts','input':[{'type':'user_input','content':[{'type':'text','text':re.sub(r'\.\.\.',' <short pause> ',text).strip(),'annotations':[{'type':'speech_metadata','style':style+'.'+NAT if 'howl' not in style else style}]}]}],
          'response_format':{'type':'audio'},'generation_config':{'speech_config':[{'voice':voice}]}}
    for a in range(4):
        try:
            p=find(json.load(urllib.request.urlopen(urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/interactions',json.dumps(body).encode(),{'Content-Type':'application/json'}),timeout=150)))
            if not p: continue
            src=['-f','s16le','-ar','24000','-ac','1'] if 'l16' in p.get('mime_type','').lower() else []
            subprocess.run(['ffmpeg','-v','error','-y',*src,'-i','-','-ar','24000','-ac','1',out],input=base64.b64decode(p['data']),check=True)
            print('OK',out,flush=True); return
        except urllib.error.HTTPError as e:
            err=f'HTTP {e.code} {e.read().decode()[:200]}'
            if e.code==402 or 'per day' in err: stop.append(err); break
            time.sleep(35 if e.code==429 else 15)
        except Exception as e: err=str(e); time.sleep(10)
    print('FAIL',out,err,flush=True)
jobs=[]
for key,name,text,old,new in C:
    n=0
    if old is not None: n=1; shutil.copy(f'voice/{old:03d}.wav',f'vs/wav/{key}_1.wav')
    for v,s in new:
        n+=1; jobs.append((f'vs/wav/{key}_{n}.wav',text,v,s))
print(len(jobs),'new takes')
with ThreadPoolExecutor(3) as ex: list(ex.map(one,jobs))
json.dump([[k,n,t,o,[v for v,_ in nw]] for k,n,t,o,nw in C],open('vs/index.json','w'),ensure_ascii=False)
print('stop',stop[:1])
