"""CTC forced alignment of the real lyric text onto the sung audio (numpy Viterbi).
Emissions: MMS wav2vec2 romanised-character CTC model (20 ms frames). Malayalam is romanised with uroman,
Arabic lines use a hand transliteration so that the vowels (which Arabic script omits) exist."""
import sys, json, re, numpy as np
sys.path.insert(0, "..")
from lyrics import L
import uroman

VOCAB = {'<blank>': 0, '<pad>': 1, '</s>': 2, '<unk>': 3, 'a': 4, 'i': 5, 'e': 6, 'n': 7, 'o': 8, 'u': 9, 't': 10,
         's': 11, 'r': 12, 'm': 13, 'k': 14, 'l': 15, 'd': 16, 'g': 17, 'h': 18, 'y': 19, 'b': 20, 'p': 21,
         'w': 22, 'c': 23, 'v': 24, 'j': 25, 'z': 26, 'f': 27, "'": 28, 'q': 29, 'x': 30}
AR = {"يا": "ya", "رب": "rabb", "إنا": "inna", "ضعفاء": "dua'afaa", "فارحم": "farham", "قلوبنا": "quluubana",
      "الله": "allaah", "لا": "laa", "تتركنا": "tatrukna", "في": "fii", "ظلمة": "zulmati", "القبور": "alquburr"}
_u = uroman.Uroman()
FRAME = 0.02

def romanise(word, kind):
    w = re.sub(r"[.…“”\"?!,،]", "", word)
    if kind == "ar":
        r = AR.get(w, _u.romanize_string(w))
    else:
        r = _u.romanize_string(w)
    r = r.lower()
    r = re.sub(r"[^a-z']", "", r)
    return r

def build(lines):
    toks, meta = [], []          # token ids, (line, word, charpos)
    words = []                   # per-word record
    for li, ln in enumerate(lines):
        for wi, w in enumerate(ln["text"].split()):
            r = romanise(w, ln["kind"])
            if not r: continue
            words.append(dict(line=li, word=wi, text=w, rom=r, t0=len(toks), t1=len(toks) + len(r)))
            for ci, ch in enumerate(r):
                toks.append(VOCAB[ch]); meta.append((li, wi, ci))
    return np.array(toks), meta, words

def viterbi(E, toks, lo=None, hi=None):
    """CTC Viterbi. E: (T,V) log-probs. lo/hi: per-token allowed frame range (inclusive) or None."""
    T = E.shape[0]; N = len(toks); S = 2 * N + 1
    lab = np.zeros(S, int); lab[1::2] = toks
    em = E[:, lab]                                  # (T,S)
    NEG = -1e9
    if lo is not None:
        t = np.arange(T)[:, None]
        slo = np.zeros(S, int); shi = np.full(S, T)
        for k in range(N):
            slo[2 * k + 1] = lo[k]; shi[2 * k + 1] = hi[k]
        for k in range(N + 1):
            if k == 0: slo[0], shi[0] = 0, hi[0]
            elif k == N: slo[2 * N], shi[2 * N] = lo[N - 1], T
            else: slo[2 * k], shi[2 * k] = min(lo[k - 1], lo[k]), max(hi[k - 1], hi[k])
        mask = (t >= slo[None]) & (t <= shi[None])
        em = np.where(mask, em, NEG)
    dp = np.full(S, NEG); dp[0] = em[0, 0]; dp[1] = em[0, 1]
    bp = np.zeros((T, S), np.int8)
    skip_ok = np.zeros(S, bool)
    skip_ok[3::2] = lab[3::2] != lab[1:-2:2]       # token s may come from s-2 if labels differ
    for t in range(1, T):
        a = dp
        b = np.concatenate(([NEG], dp[:-1]))
        c = np.concatenate(([NEG, NEG], dp[:-2])); c = np.where(skip_ok, c, NEG)
        best = np.maximum(np.maximum(a, b), c)
        arg = np.where(best == a, 0, np.where(best == b, 1, 2)).astype(np.int8)
        bp[t] = arg
        dp = best + em[t]
    s = S - 1 if dp[S - 1] > dp[S - 2] else S - 2
    path = np.zeros(T, int)
    for t in range(T - 1, -1, -1):
        path[t] = s
        s -= int(bp[t, s])
    return path, dp.max()

def token_frames(path, N):
    first = np.full(N, -1); last = np.full(N, -1)
    for t, s in enumerate(path):
        if s % 2 == 1:
            k = s // 2
            if first[k] < 0: first[k] = t
            last[k] = t
    return first, last

if __name__ == "__main__":
    E = np.load(sys.argv[1])
    out = sys.argv[2]
    mode = sys.argv[3] if len(sys.argv) > 3 else "free"
    toks, meta, words = build(L)
    print("tokens", len(toks), "frames", E.shape[0])
    lo = hi = None
    if mode == "band":
        old = json.load(open("../timing.json"))
        lo = np.zeros(len(toks), int); hi = np.zeros(len(toks), int)
        for k, (li, wi, ci) in enumerate(meta):
            lo[k] = max(0, int((old[li]["s"] - 3.0) / FRAME)); hi[k] = min(E.shape[0] - 1, int((old[li]["e"] + 3.0) / FRAME))
    path, score = viterbi(E, toks, lo, hi)
    first, last = token_frames(path, len(toks))
    res = []
    for w in words:
        f = first[w["t0"]:w["t1"]]; l = last[w["t0"]:w["t1"]]
        res.append(dict(line=w["line"], word=w["word"], text=w["text"], rom=w["rom"],
                        s=float(f[0] * FRAME), e=float((l[-1] + 1) * FRAME),
                        chars=[float(x * FRAME) for x in f], conf=float(np.mean(np.exp(E[f, [VOCAB[c] for c in w["rom"]]])))))
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=0)
    print("score", score)
