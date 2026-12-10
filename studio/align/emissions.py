"""Run the MMS (wav2vec2-300m, multilingual) CTC model on the song and save frame-level log-probs.
Usage: python3 emissions.py <audio.wav> <model.onnx> <out.npy>"""
import sys, numpy as np, librosa, onnxruntime as ort
wav, model, out = sys.argv[1:4]
x, _ = librosa.load(wav, sr=16000, mono=True)
sess = ort.InferenceSession(model, providers=["CPUExecutionProvider"], sess_options=ort.SessionOptions())
STRIDE = 320
WIN, CTX = 30 * 16000, 2 * 16000
chunks = []
pos = 0
n = len(x)
while pos < n:
    a = max(0, pos - CTX); b = min(n, pos + WIN + CTX)
    seg = x[a:b].astype(np.float32)
    seg = (seg - seg.mean()) / np.sqrt(seg.var() + 1e-7)
    lg = sess.run(None, {"input_values": seg[None]})[0][0]          # (T,31)
    lg = lg - np.log(np.exp(lg - lg.max(1, keepdims=True)).sum(1, keepdims=True)) - lg.max(1, keepdims=True)
    f0 = (pos - a) // STRIDE
    nf = int(np.ceil(min(WIN, n - pos) / STRIDE))
    chunks.append(lg[f0:f0 + nf])
    print(pos / 16000, lg.shape, flush=True)
    pos += WIN
E = np.concatenate(chunks, 0)
np.save(out, E)
print("emissions", E.shape, "frame=20ms ->", E.shape[0] * 0.02, "s")
