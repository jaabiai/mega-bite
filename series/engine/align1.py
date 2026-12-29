import json, os, subprocess, numpy as np, torch, torchaudio
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M = 'gvs/wav2vec2-large-xlsr-malayalam'
proc = Wav2Vec2Processor.from_pretrained(M)
model = Wav2Vec2ForCTC.from_pretrained(M).eval()
vocab = proc.tokenizer.get_vocab()
blank = proc.tokenizer.pad_token_id
L = json.load(open('lines.json'))
out = {}
for i, scene, who, text in L:
    f = f'voice/{i:03d}.wav'
    if not os.path.exists(f):
        continue
    a = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-']), np.float32).copy()
    x = (a - a.mean()) / (a.std() + 1e-7)
    with torch.inference_mode():
        logp = model(torch.from_numpy(x)[None]).logits.log_softmax(-1)
    ratio = len(a) / 16000 / logp.shape[1]
    chars = [c for c in text if c in vocab and vocab[c] not in (blank,) and c not in ' |']
    tok = [vocab[c] for c in chars]
    if not tok or len(tok) >= logp.shape[1]:
        continue
    ali, sc = torchaudio.functional.forced_align(logp, torch.tensor([tok]), blank=blank)
    spans = torchaudio.functional.merge_tokens(ali[0], sc[0].exp(), blank=blank)
    out[str(i)] = [(c, s.start * ratio) for c, s in zip(chars, spans)]
json.dump(out, open('align1.json', 'w'), ensure_ascii=False)
print(len(out), 'aligned')
