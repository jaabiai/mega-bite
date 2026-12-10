"""Vocal stem extraction with the MDX-Net 'Kim_Vocal_2' ONNX model (used only to ANALYSE timing - never in the video).
Usage: python3 separate.py song.wav model.onnx out_vocals.wav"""
import sys, numpy as np, librosa, soundfile as sf, onnxruntime as ort
wav, model, out = sys.argv[1:4]
NFFT, HOP, DF, DT = 7680, 1024, 3072, 256
x, sr = librosa.load(wav, sr=44100, mono=False)              # (2, n)
if x.ndim == 1: x = np.stack([x, x])
n = x.shape[1]
sess = ort.InferenceSession(model, providers=["CPUExecutionProvider"])
chunk = HOP * (DT - 1)                                        # 261120 samples
step = chunk // 2
win = np.hanning(chunk * 1 + 2)[1:-1] if False else np.sin(np.linspace(0, np.pi, chunk, endpoint=False) + 1e-3) ** 2
pad = np.pad(x, ((0, 0), (chunk, chunk + step)))
acc = np.zeros((2, pad.shape[1])); wsum = np.zeros(pad.shape[1])
pos = 0
while pos + chunk <= pad.shape[1]:
    seg = pad[:, pos:pos + chunk]
    spec = np.stack([librosa.stft(seg[c], n_fft=NFFT, hop_length=HOP, center=True) for c in range(2)])   # (2,3841,256)
    inp = np.zeros((1, 4, DF, DT), np.float32)
    for c in range(2):
        inp[0, 2 * c] = spec[c, :DF, :DT].real; inp[0, 2 * c + 1] = spec[c, :DF, :DT].imag
    o = sess.run(None, {"input": inp})[0][0]
    res = np.zeros((2, NFFT // 2 + 1, DT), complex)
    for c in range(2):
        res[c, :DF] = o[2 * c] + 1j * o[2 * c + 1]
    y = np.stack([librosa.istft(res[c], hop_length=HOP, n_fft=NFFT, center=True, length=chunk) for c in range(2)])
    acc[:, pos:pos + chunk] += y * win; wsum[pos:pos + chunk] += win
    pos += step
    if (pos // step) % 10 == 0: print(round(pos / sr, 1), "s", flush=True)
v = acc / np.maximum(wsum, 1e-6)
v = v[:, chunk:chunk + n]
sf.write(out, v.T.astype(np.float32), sr)
print("done", v.shape, "peak", np.abs(v).max())
