"""'Today it became a picture': the laughing face as a monochrome photograph in a black frame on a dark wall.
usage: python3 make_framed.py PHOTO.jpg OUT.jpg   (portrait photo, ~3:4)"""
import sys, numpy as np, cv2
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(7); W, H = 3840, 2160
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.sqrt(((xx - W * 0.42) / W) ** 2 + ((yy - H * 0.30) / H) ** 2)
wall = np.array([46, 38, 32], np.float32) * np.clip(1.15 - 1.9 * d, 0.18, 1.0)[..., None]
wall += (cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 40) * 55 + cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 3) * 10)[..., None] * 0.35
wall = np.clip(wall, 0, 255)
ph = cv2.imread(src)[:, :, ::-1].astype(np.float32)
g = np.clip((ph @ np.array([0.30, 0.59, 0.11], np.float32) - 110) * 1.15 + 118, 0, 255)
pw, phh = 1040, 1387; g = cv2.resize(g, (pw, phh), interpolation=cv2.INTER_AREA)
tone = np.stack([g * 1.03, g * 0.98, g * 0.90], -1)
mat, fr = 70, 46; tw, th = pw + 2 * mat, phh + 2 * mat; FW, FH = tw + 2 * fr, th + 2 * fr
x0, y0 = W // 2 - FW // 2, int(H * 0.50) - FH // 2
sh = np.zeros((H, W), np.float32); sh[y0 + 18:y0 + FH + 18, x0 + 22:x0 + FW + 22] = 1
wall *= (1 - 0.65 * cv2.GaussianBlur(sh, (0, 0), 34)[..., None])
wall[y0:y0 + FH, x0:x0 + FW] = [20, 16, 14]; wall[y0:y0 + 3, x0:x0 + FW] += 18; wall[y0:y0 + FH, x0:x0 + 3] += 14
wall[y0 + fr:y0 + fr + th, x0 + fr:x0 + fr + tw] = [226, 219, 203]
wall[y0 + fr + mat - 4:y0 + fr + mat, x0 + fr + mat - 4:x0 + fr + mat + pw + 4] = [60, 54, 46]
wall[y0 + fr + mat:y0 + fr + mat + phh, x0 + fr + mat:x0 + fr + mat + pw] = tone
sheen = np.zeros((H, W), np.float32); px, py = x0 + fr + mat, y0 + fr + mat
cv2.fillPoly(sheen, [np.array([[px + int(pw * .05), py], [px + int(pw * .55), py], [px + int(pw * .15), py + phh], [px - int(pw * .2), py + phh]], np.int32)], 1.0)
wall += (cv2.GaussianBlur(sheen, (0, 0), 50) * 0.10)[..., None] * 255 * np.array([1, 1, .95])
v = np.clip(1.0 - 0.55 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 0.9, 0.25, 1)[..., None]
Image.fromarray(np.clip(wall * v + rng.normal(0, 2.2, (H, W, 1)), 0, 255).astype(np.uint8)).save(out, quality=93)
