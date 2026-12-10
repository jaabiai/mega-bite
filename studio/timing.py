"""Build timing.json from the CTC forced alignment (align/*.json) + vocal-stem energy.
Run:  python3 timing.py <words_comb.json> <words_mix.json> <vocals.wav> <out timing.json>
Each lyric line gets: first/last character time, per-character times (romanised), words' char counts, sung end."""
import sys, json, numpy as np, librosa
from lyrics import L
comb = json.load(open(sys.argv[1])); mix = json.load(open(sys.argv[2]))
voc, out = sys.argv[3], sys.argv[4]
OVERRIDE_LINE_FROM_MIX = {24}                         # energy gap shows the vowel restarts at 150.7, not 149.66
MANUAL = {4: 48.30, 5: 52.30, 6: 56.25}               # vocalised "ആ" - no phonemes to align, onsets taken from vocal-stem attack
y, sr = librosa.load(voc, sr=16000)
rms = librosa.feature.rms(y=y, frame_length=640, hop_length=160)[0]
db = 20 * np.log10(rms + 1e-6)
def by_line(ws):
    d = {}
    for w in ws: d.setdefault(w["line"], []).append(w)
    return d
C, M = by_line(comb), by_line(mix)
res = []
for i, ln in enumerate(L):
    ws = (M if i in OVERRIDE_LINE_FROM_MIX else C)[i]
    chars = [c for w in ws for c in w["chars"]]
    wl = [len(w["chars"]) for w in ws]
    if i in MANUAL:
        chars = [MANUAL[i]]; wl = [1]
    res.append(dict(i=i, sec=ln["sec"], text=ln["text"], kind=ln["kind"], echo=ln["echo"], chars=chars, wl=wl))
for i, r in enumerate(res):
    nxt = res[i + 1]["chars"][0] if i + 1 < len(res) else 1e9
    r["s"] = r["chars"][0]; last = r["chars"][-1]
    # sung end = last frame above -34 dB (vocal stem) before the next line starts, searching up to 9 s after the last char
    a, b = int(last * 100), int(min(nxt - 0.05, last + 9.0) * 100)
    seg = db[a:b]
    idx = np.nonzero(seg > -34)[0]
    e = (a + (idx.max() if len(idx) else 20)) / 100.0
    r["e"] = float(max(e, last + 0.35))
    r["conf"] = None
json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
print(len(res), "lines")
for r in res[:10] + res[-4:]: print(r["i"], f'{r["s"]:.2f}-{r["e"]:.2f}', r["text"])
