import json, base64, subprocess, time, os, re, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
MODEL = 'gemini-3.8-flash-tts'
L = json.load(open('lines.json'))
# speaker -> (voice, persona)
V = {
 'ആഖ്യാതാവ്': ('Algieba', 'thriller narrator, low warm voice, unhurried, clear natural Malayalam'),
 'അപ്പു': ('Fenrir', 'a lively 15 year old Kerala boy, natural colloquial Malayalam'),
 'സുധ': ('Sulafat', 'a loving Kerala mother around forty, natural colloquial Malayalam'),
 'കുട്ടൻ': ('Algenib', 'a cheeky sarcastic cartoon dog, gravelly playful voice'),
 'അമ്മിണിയമ്മ': ('Gacrux', 'an old Kerala village grandmother, slightly shaky aged voice'),
 'നീതു': ('Leda', 'a bubbly fast talking 15 year old Kerala girl vlogger'),
 'മണിയൻ': ('Sadachbia', 'a comic small time village thief, shifty and over friendly'),
 'രാഘവൻ മാഷ്': ('Charon', 'a calm elderly Kerala school teacher, measured, gentle but weighty'),
 'റാണി': ('Despina', 'a mysterious cat, slow soft knowing voice, almost a purr'),
 'അജ്ഞാതൻ': ('Iapetus', 'a man in his thirties, breathless and afraid, speaking into a phone in a storm'),
 'ഫോണിലെ ശബ്ദം': ('Iapetus', 'a faint broken distant voice on a bad phone line, weak and urgent'),
 'നായ 1': ('Enceladus', 'a dog howling the words from far away, eerie, drawn out'),
 'നായ 2': ('Umbriel', 'a frightened dog whispering, eerie, drawn out'),
}
# line number -> extra direction
S = {0:'panicked, gasping, urgent', 3:'slower, ominous at the end', 4:'calling loudly from the kitchen', 5:'absent minded, lying', 6:'sharp, catching him out', 7:'sheepish, small voice', 8:'amused, teasing',
 9:'casual question', 10:'hesitant, after a tense pause, flat', 11:'hurt and frustrated', 12:'cutting him off, firm but shaken', 13:'muttering, sulking', 14:'startled and irritated', 15:'affectionate, chuckling', 16:'complaining',
 17:'very excited vlog intro', 18:'annoyed', 19:'mock serious', 20:'teasing', 21:'proud, deadpan funny', 22:'cheerful shout', 23:'nervous, caught, fake cheerful', 24:'curious', 25:'dismissive joke',
 26:'kind, smiling', 27:'grateful, bright', 28:'mild teasing', 29:'quick excuse', 30:'warm laugh', 31:'suddenly quiet and serious', 32:'puzzled', 33:'low, heavy, final',
 34:'mocking', 35:'cold, pretending not to care', 36:'exasperated with himself', 37:'straining with effort, soothing, urgent', 38:'triumphant relief', 39:'tearful, tender, whispering', 40:'half asleep, slurred', 41:'quick, hiding something, soft',
 42:'poking, mischievous', 43:'half asleep, not noticing', 44:'sulky, dramatic', 45:'alarmed, confused', 46:'impatient, lively', 47:'screaming in shock', 49:'excited, insisting', 50:'worried', 51:'pleading', 52:'smug, mocking', 53:'firm, tired',
 54:'suspicious challenge', 55:'offended', 56:'smug', 57:'grudging, then counting slowly: one, two, three', 58:'whispering in awe', 59:'mock news anchor', 60:'earnest', 61:'sceptical dare', 62:'sniffing, then smug', 63:'repeating slowly, one item at a time', 64:'stunned, quiet', 65:'slow, mysterious', 66:'uneasy', 67:'dismissive but nervous', 68:'low serious warning',
 69:'wailing, upset', 70:'loud fake sympathy', 71:'gleeful tattling', 72:'whispering', 73:'sarcastic', 74:'innocent but pointed', 75:'stammering lie', 76:'dry, accusing', 77:'weak bluff', 78:'panting while running, amazed', 79:'casual, proud', 80:'indignant',
 81:'thrilled vlog voice', 82:'quiet, noticing', 83:'teasing, then reading the time slowly', 84:'quiet, chilling', 85:'urgent growl', 86:'confused', 87:'low, fearful', 88:'uneasy, slow', 89:'wary', 90:'frightened whisper', 91:'pleasant but firm', 92:'urgent', 93:'too calm, soft', 94:'scared whisper',
 95:'casual', 96:'shocked, voice trembling', 97:'puzzled', 98:'forced calm, hiding fear', 99:'casual, remembering', 100:'very serious, low, frightened', 103:'whispering urgently', 104:'terrified, hushed', 105:'demanding', 106:'barely audible dread', 107:'very quiet, chilling', 108:'trembling', 110:'breaking voice, tearful whisper'}
SKIP = {48}

def find(o):
    if isinstance(o, dict):
        if o.get('data') and str(o.get('mime_type', o.get('type', ''))).startswith('audio'):
            return o
        o = list(o.values())
    if isinstance(o, list):
        for x in o:
            h = find(x)
            if h:
                return h

stop = []
def one(line):
    i, scene, who, text = line
    out = f'voice/{i:03d}.wav'
    if i in SKIP or os.path.exists(out) or stop:
        return
    voice, persona = V[who]
    style = persona + ('; ' + S[i] if i in S else '')
    body = {'model': MODEL, 'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': re.sub(r'\.\.\.', ' <short pause> ', text).strip(),
            'annotations': [{'type': 'speech_metadata', 'style': style}]}]}],
            'response_format': {'type': 'audio'}, 'generation_config': {'speech_config': [{'voice': voice}]}}
    err = ''
    for attempt in range(6):
        req = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/interactions', json.dumps(body).encode(), {'Content-Type': 'application/json'})
        try:
            part = find(json.load(urllib.request.urlopen(req, timeout=150)))
            if not part:
                err = 'no audio'; continue
            pcm = 'l16' in part.get('mime_type', '').lower()
            src = ['-f', 's16le', '-ar', '24000', '-ac', '1'] if pcm else []
            subprocess.run(['ffmpeg', '-v', 'error', '-y', *src, '-i', '-', '-ar', '24000', '-ac', '1', out], input=base64.b64decode(part['data']), check=True)
            print('OK', i, flush=True)
            return
        except urllib.error.HTTPError as e:
            err = f'HTTP {e.code} {e.read().decode()[:300]}'
            if e.code == 402 or 'per day' in err:
                stop.append(err); break
            time.sleep(35 if e.code == 429 else 15)
        except Exception as e:
            err = f'{type(e).__name__} {e}'
            time.sleep(10)
    print('FAIL', i, err, flush=True)

with ThreadPoolExecutor(3) as ex:
    list(ex.map(one, L))
print('done', len([f for f in os.listdir('voice') if f.endswith('.wav')]), 'of', len(L) - len(SKIP), stop[:1])
