"""Render one review still per shot (mid-shot) -> contact sheets. Usage: python3 review.py <idx_from> <idx_to> <outdir>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render, storyboard as SB
from PIL import Image
a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
os.makedirs(out, exist_ok=True)
SB.finalize()
for i in range(a, min(b, len(SB.S))):
    s = SB.S[i]; t = s["t"] + min(2.2, (s["t_end"] - s["t"]) * 0.6)
    comp = render.Compositor(t)
    fr = comp.frame(t, int(t * 24))
    im = Image.fromarray(fr).crop((0, 78, 1920, 882)).resize((640, 268), Image.LANCZOS)
    im.save(f"{out}/s{i:03d}.jpg", quality=85)
    for sh in comp.shots.values(): sh.close()
