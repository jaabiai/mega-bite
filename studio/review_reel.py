"""One still per reel shot (picture window only) -> contact sheet.  python3 review_reel.py <reel> <outdir> [frac]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_reel as RR
from PIL import Image, ImageDraw
n, out = int(sys.argv[1]), sys.argv[2]; frac = float(sys.argv[3]) if len(sys.argv) > 3 else 0.55
os.makedirs(out, exist_ok=True)
spec = RR.load_reel(n); RR.SB.finalize()
tiles = []
for k, s in enumerate(RR.SB.S):
    t = s["t"] + min(2.4, (s["t_end"] - s["t"]) * frac)
    r = t - spec["a"]
    comp = RR.ReelComp(spec, t)
    fr = comp.frame(int(round(r * RR.FPS)))
    im = Image.fromarray(fr).crop((0, RR.PIC_Y0, RR.W, RR.PIC_Y0 + RR.PIC_H)).resize((432, 434), Image.LANCZOS)
    ImageDraw.Draw(im).text((8, 6), f"{k} {s['clip']} t={r:.1f}", fill=(255, 255, 0))
    tiles.append(im)
    for sh in comp.shots.values(): sh.close()
cols = 4; rows = (len(tiles) + cols - 1) // cols
sheet = Image.new("RGB", (cols * 436, rows * 438), (20, 20, 20))
for i, im in enumerate(tiles): sheet.paste(im, ((i % cols) * 436, (i // cols) * 438))
sheet.save(f"{out}/reel{n}_sheet.jpg", quality=88); print("ok", len(tiles))
