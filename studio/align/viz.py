import sys, json, numpy as np, librosa, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "..")
from lyrics import L
A = "/tmp/claude-0/s/988578884311/scratchpad/align/"
words = json.load(open(sys.argv[1])); t0, t1 = float(sys.argv[2]), float(sys.argv[3]); out = sys.argv[4]
old = json.load(open("../timing.json"))
y, sr = librosa.load((sys.argv[5] if len(sys.argv)>5 else "/tmp/claude-0/s/988578884311/scratchpad/work/song.wav"), sr=16000, offset=t0, duration=t1 - t0)
S = np.abs(librosa.stft(y, n_fft=1024, hop_length=160)) ** 2
M = librosa.feature.melspectrogram(S=S, sr=sr, n_mels=96, fmin=80, fmax=4000)
M = librosa.power_to_db(M, ref=np.max, top_db=55)
fig, ax = plt.subplots(figsize=(22, 6.2), dpi=70)
ax.imshow(M, origin="lower", aspect="auto", extent=[t0, t1, 0, 1], cmap="magma")
seen = set()
for w in words:
    if t0 <= w["s"] <= t1:
        ax.axvline(w["s"], color="#7CFC00", lw=0.7, alpha=.8)
        ax.text(w["s"], 0.02 + 0.07 * (w["word"] % 3), w["rom"], color="white", fontsize=7, rotation=0, ha="left")
        if w["word"] == 0 and w["line"] not in seen:
            seen.add(w["line"]); ax.axvline(w["s"], color="red", lw=2)
            ax.text(w["s"], 0.93, f'{w["line"]}', color="red", fontsize=10, ha="left", weight="bold")
for i, o in enumerate(old):
    if t0 <= o["s"] <= t1:
        ax.axvline(o["s"], color="#00BFFF", lw=1.6, ls="--"); ax.text(o["s"], 0.86, f"o{i}", color="#00BFFF", fontsize=9)
ax.set_yticks([]); ax.set_xticks(np.arange(np.ceil(t0), t1, 1)); ax.tick_params(labelsize=8)
plt.tight_layout(); plt.savefig(out); print("ok")
