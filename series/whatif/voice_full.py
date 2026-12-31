import sys,re,os,time,json,subprocess,numpy as np,soundfile as sf,torch
sys.path.insert(0,'../img'); from shots import S
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
# fixed voice per character: (description, seed)
W={'N':("A deep, warm male narrator around forty, telling a thriller story.",11),
 'hero':("A thirty two year old man with a slightly rough, tired American voice.",41),
 'nina':("A thirty year old woman with a clear, soft, mid-pitched American voice.",21),
 'mum':("A sixty year old woman with a low, firm, motherly voice.",31),
 'vale':("A seventy year old man with a soft, gentle, polite voice.",11),
 'rosa':("A seventy two year old woman with a husky, warm voice, wise like a grandmother.",11),
 'leo':("A thirty year old man with a bright, higher-pitched, smooth American voice.",51),
 'rider':("A young man in his early twenties with a plain, friendly, working-class voice.",61),
 'law':("A man in his late twenties with a crisp, precise, educated voice.",71),
 'girl':("A nineteen year old girl with a small, thin, young voice.",81)}
def R(a,b,t): return {i:t for i in range(a,b+1)}
# narrator mood by shot
N={**R(0,3,"Slow, tense, suspenseful, like the opening of a thriller."),**R(4,7,"Low, quiet, ominous, unhurried."),
 **R(8,13,"Warm, bright, relaxed, a happy memory, medium pace."),**R(14,16,"Lively, hopeful, excited, a little faster."),
 **R(17,23,"Calm but with growing unease, slow, careful."),**R(24,27,"Shocked, then heavy and ominous, slow."),
 **R(28,31,"Hushed, secretive, quiet."),**R(32,36,"Urgent, strained, tired, building pressure."),**R(37,39,"Soft, warm, with a sting of guilt."),
 **R(40,42,"Fast, excited, rising energy, breathless thrill."),**R(43,45,"Crushed, slow, hollow, each word heavy."),**R(46,48,"Ashamed, tense, weary."),
 **R(49,55,"Gentle, warm, calm, medium pace."),**R(56,61,"Curious, tender, quiet, reflective."),**R(62,63,"Brightening, hopeful, with a spark."),
 **R(64,68,"Energetic, upbeat, brisk, determined."),**R(69,72,"Chilling, very quiet, slow, fearful."),**R(73,74,"Quiet and uneasy, unhurried, with dread."),
 **R(75,81,"Hushed, pained, slow."),**R(82,86,"Gentle, soft, a first sign of hope."),**R(87,93,"Fast, excited, energetic, triumphant momentum."),
 **R(94,97,"Tender, emotional, soft, bittersweet, slow."),**R(98,103,"Alarmed, dark, despairing, tense."),**R(104,107,"Low and tired, then slowly rising determination."),
 **R(108,114,"Very tense, slow, intimate, a moral struggle."),**R(115,117,"Calm, firm, quietly powerful."),**R(118,119,"Defeated, quiet, slow."),
 **R(120,123,"Moved, swelling with emotion and wonder, building up."),**R(124,131,"Confident, satisfied, measured."),
 **R(132,134,"Happy, light, peaceful, warm."),**R(135,140,"Gentle, full-circle, warm, slow and meaningful.")}
N.update({57:"Flat, quiet.",77:"Starts fast and breathless, rising emotion, then each of the last words separate and heavy."})
# dialogue: speakers and how each quoted part is said
Q={16:[('leo',"Excited, confident, fast, over-enthusiastic salesman energy.")],19:[('vale',"Tender, slow, falsely fatherly.")],
 23:[('vale',"Light, casual, reassuring, with a smile.")],27:[('vale',"Very slow and pleasant, a quiet threat underneath.")],
 38:[('nina',"Cheerful, loving, playful."),('nina',"Cheerful, loving, playful.")],51:[('hero',"Embarrassed, weak, mumbling."),('rosa',"Short, gruff but kind, matter of fact.")],
 53:[('hero',"Curious, tired, slightly amused."),('hero',"Curious, tired, slightly amused.")],54:[('rosa',"Cheerful, wise, teasing.")],56:[('rosa',"Slow, serious, gentle, meaningful question.")],
 57:[('hero',"Flat, defeated, very quiet.")],59:[('rosa',"Surprised and curious, sharp."),('hero',"Shy, quiet, hesitant.")],
 62:[('rosa',"Serious, then pointed."),('rosa',"Pointed, lively, challenging, with warmth.")],69:[('vale',"Very soft, slow, smiling, menacing.")],
 71:[('vale',"Soft, polite, slow, chilling."),('vale',"Soft, polite, slow, chilling.")],75:[('nina',"Very calm and controlled, quiet, holding in anger."),('nina',"Cold and slow, each word heavy.")],
 79:[('nina',"Deeply hurt, voice trembling, close to tears, very quiet."),('nina',"Crying, voice breaking, barely able to say it.")],
 84:[('mum',"Short, strong, determined, no nonsense.")],85:[('hero',"Surprised, choked with emotion, small hopeful voice.")],
 86:[('nina',"Energetic and firm, brisk, with a little warmth and a half smile.")],
 109:[('vale',"Soft, false pity, very slow."),('vale',"Soft, false pity, very slow.")],
 116:[('hero',"Steady, firm, calm courage."),('hero',"Steady, firm, emphatic on the last words.")],
 120:[('rider',"Loud, clear, earnest, friendly."),('rider',"Warm, practical, friendly.")],125:[('vale',"Smug, silky, slow, pleased with himself.")],
 128:[('law',"Cool, polite, sharp, deliberate.")],138:[('girl',"Ashamed, tiny, shaky voice."),('hero',"Kind, gentle, smiling, knowing.")],
 140:[('hero',"Soft, warm, slow, full of understanding.")]}
m=None
for i,(t,*_) in enumerate(S):
    f=f'vo/{i:03d}.wav'
    if os.path.exists(f): continue
    if m is None: m=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign',device_map='cpu',dtype=torch.bfloat16)
    parts=[p for p in re.split(r'("[^"]*")',t) if p.strip(' .')]; out=[]; q=0; s=time.time()
    for p in parts:
        if p.startswith('"') and i in Q: who,how=Q[i][q]; q+=1
        else: who,how='N',N[i]
        text=p.strip(' "'); desc,seed=W[who]; n=len(text.split()); cap=n*0.7+3
        for tryn in range(3):   # redo runaway takes
            torch.manual_seed(seed+100*tryn)
            a,sr=m.generate_voice_design(text=text,language='English',instruct=desc+' '+how,max_new_tokens=int(cap*12)+12)
            a=a[0]
            if len(a)/sr<cap: break
        a=a*(0.09/max(np.sqrt((a**2).mean()),1e-4))**0.6
        out+=[a,np.zeros(int(sr*.25))]
    assert q==len(Q.get(i,[])),(i,q)
    sf.write(f+'.tmp.wav',np.concatenate(out),sr); os.rename(f+'.tmp.wav',f)
    print(i,round(sum(map(len,out))/sr,1),'s took',round(time.time()-s),flush=True)
    if i==27: subprocess.run(['../v/bin/python','prev.py'])
D=[round(sf.info(f'vo/{i:03d}.wav').duration,2) for i in range(len(S))]; json.dump(D,open('dur.json','w'))
parts=[]
for i in range(len(S)):
    a,sr=sf.read(f'vo/{i:03d}.wav'); parts+=[a,np.zeros(int(sr*(1.0 if i in (7,27,45,68,72,78,81,86,97,103,107,117,123,131,134) else .25)))]
sf.write('full.wav',np.concatenate(parts),sr)
subprocess.run('ffmpeg -v error -y -i full.wav -af loudnorm=I=-16:LRA=14 -b:a 128k story-voice.mp3',shell=True)
print('done',round(sum(map(len,parts))/sr/60,1),'min')
