import numpy as np, json
from scipy.signal import find_peaks
from scipy.ndimage import uniform_filter1d
import lyrics
t, b = np.load("/tmp/claude-0/s/988578884311/scratchpad/work/vox_env.npy")
dt = t[1]-t[0]
bs = uniform_filter1d(b, int(0.05/dt))
lag = int(0.14/dt)
flux = np.maximum(0, bs - np.roll(bs, lag)); flux[:lag] = 0
pk, pr = find_peaks(flux, height=np.percentile(flux, 80), distance=int(0.12/dt))
pk_t = t[pk]; pk_h = flux[pk]
def snap(s, back=0.5, fwd=0.45):
    m = (pk_t >= s-back) & (pk_t <= s+fwd)
    if not m.any(): return s, 0
    cand_t = pk_t[m]; cand_h = pk_h[m]
    # score: strength discounted by distance
    score = cand_h / (1 + 1.6*np.abs(cand_t - s))
    j = np.argmax(score)
    return float(cand_t[j]), float(cand_h[j])
OVERRIDE = {0: 22.65}   # first sung note: vocal onset is ~0.8s after whisper's segment start
out = []
for i, l in enumerate(lyrics.L):
    s2, h = snap(l["s"])
    if i in OVERRIDE: s2 = OVERRIDE[i]
    out.append(dict(l, s_w=l["s"], s=s2, flux=h))
# enforce order & minimum spacing
for i in range(1, len(out)):
    if out[i]["s"] < out[i-1]["s"] + 0.6:
        out[i]["s"] = max(out[i]["s_w"], out[i-1]["s"] + 0.6)
for i in range(len(out)):
    nxt = out[i+1]["s"] if i+1 < len(out) else 360.0
    out[i]["e"] = min(out[i]["e"], nxt - 0.05) if out[i]["e"] > out[i]["s"] + 0.8 else nxt - 0.05
json.dump(out, open("timing.json", "w"), ensure_ascii=False, indent=1)
if __name__ == "__main__":
    for o in out:
        print(f'{o["s_w"]:7.2f} -> {o["s"]:7.2f} ({o["s"]-o["s_w"]:+.2f}) end {o["e"]:7.2f} fl={o["flux"]:.2f} {o["text"]}')
