import os, sys
import glob, json, subprocess, sys, numpy as np, torch, torchaudio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import B, TAKES
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

U = os.environ.get('VOICES', 'voices') + '/'
M = 'gvs/wav2vec2-large-xlsr-malayalam'
proc = Wav2Vec2Processor.from_pretrained(M)
model = Wav2Vec2ForCTC.from_pretrained(M).eval()
vocab = proc.tokenizer.get_vocab()
blank = proc.tokenizer.pad_token_id
sep = vocab.get('|')


def audio(f, sr=16000):
    return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-']), np.float32).copy()


result = {}
for blk, takes in TAKES.items():
    for ti, tag in enumerate(takes):
        f = sorted(glob.glob(U + f'*29__2026_-_{tag}*.wav'))[0]
        a = audio(f)
        x = (a - a.mean()) / (a.std() + 1e-7)
        with torch.inference_mode():
            logp = model(torch.from_numpy(x)[None]).logits.log_softmax(-1)
        ratio = len(a) / 16000 / logp.shape[1]
        tokens, owner, chars = [], [], []
        for li, line in enumerate(B[blk]):
            for ch in line.replace(' ', '|'):
                if ch in vocab and vocab[ch] != blank:
                    tokens.append(vocab[ch]); owner.append(li); chars.append(ch)
            tokens.append(sep); owner.append(li); chars.append('|')
        ali, sc = torchaudio.functional.forced_align(logp, torch.tensor([tokens]), blank=blank)
        spans = torchaudio.functional.merge_tokens(ali[0], sc[0].exp(), blank=blank)
        assert len(spans) == len(tokens)
        lines = []
        for li in range(len(B[blk])):
            idx = [i for i in range(len(tokens)) if owner[i] == li and chars[i] != '|']
            lines.append({'start': spans[idx[0]].start * ratio, 'end': spans[idx[-1]].end * ratio,
                          'score': float(np.mean([spans[i].score for i in idx])),
                          'chars': [(chars[i], spans[i].start * ratio) for i in idx]})
        result[f'{blk}{ti}'] = {'file': f, 'dur': len(a) / 16000, 'lines': lines}
        print(blk, ti, round(len(a) / 16000, 1), ' '.join(f"{l['start']:.1f}-{l['end']:.1f}:{l['score']:.2f}" for l in lines), flush=True)
json.dump(result, open('align.json', 'w'), ensure_ascii=False)
