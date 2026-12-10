"""Slow 'eye closes and the light goes out' clip from Mixkit 17702 (brown eye close-up, one blink).
usage: python3 make_eyeclose.py MIXKIT_17702_720.mp4 OUT.mp4
The real blink (3 frames, 71->73) is stretched with cross-blends, then the closed lid is held while the picture darkens."""
import sys, os, subprocess, glob, tempfile, numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
d = tempfile.mkdtemp()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", "select='between(n,20,73)'", "-vsync", "0", f"{d}/s_%03d.png"], check=True)
fr = [np.asarray(Image.open(f).convert("RGB")).astype(np.float32) for f in sorted(glob.glob(f"{d}/s_*.png"))]
seq = [fr[i] for i in range(0, 51)]                      # open eye, real time
a, b, c = fr[51], fr[52], fr[53]                         # lid coming down -> closed
for k in range(7): seq.append(a * (1 - k / 7) + b * (k / 7))
for k in range(7): seq.append(b * (1 - k / 7) + c * (k / 7))
H = 24 * 8
for k in range(H):                                       # closed lid, light fading out
    f = k / (H - 1); seq.append(c * (1.0 - 0.82 * f ** 0.8))
os.makedirs(f"{d}/o")
for i, f in enumerate(seq): Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).save(f"{d}/o/o_{i:04d}.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", f"{d}/o/o_%04d.png", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", "-g", "48", out], check=True)
