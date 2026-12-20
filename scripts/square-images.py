#!/usr/bin/env python3
"""
Makes every product photo a SQUARE picture, so all the cards in the shop have the same size and alignment and
no photo is ever cropped. A photo that is not square is placed whole in the middle of a square: the empty
space is filled with the photo's own background colour (when the photo has a plain background) or with a
blurred copy of the photo (when it has not).

    pip install pillow
    python3 scripts/square-images.py            # all photos in public/images/products
    python3 scripts/square-images.py a.jpg ...  # only these files

Safe to run again: square photos are left alone. The "Add Flipkart products" action runs it for new products.
"""
import glob
import os
import statistics
import sys

try:
    from PIL import Image, ImageFilter
except ImportError:
    sys.exit("Pillow is missing. Install it with: pip install pillow")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(ROOT, "public", "images", "products")
MAX_SIDE = 1000  # never bigger than this
EXTS = (".jpg", ".jpeg", ".png", ".webp")


def border_colour(im):
    """The photo's plain background colour, or None when the edges are not one flat colour.
    Only the edges that touch the empty space are looked at: left and right for a tall photo, top and bottom
    for a wide one (the product itself may touch the other two edges)."""
    w, h = im.size
    px = im.load()
    step_x, step_y = max(1, w // 60), max(1, h // 60)
    pts = []
    if h >= w:
        pts += [px[x, y] for y in range(0, h, step_y) for x in (0, w - 1)]
    if w >= h:
        pts += [px[x, y] for x in range(0, w, step_x) for y in (0, h - 1)]
    chans = list(zip(*pts))
    if max(statistics.pstdev(c) for c in chans) <= 8:
        return tuple(int(statistics.median(c)) for c in chans)
    # The product touches those edges: still plain if the four corners have the same colour (e.g. a white cut-out photo).
    n = max(2, min(w, h) // 40)
    corners = []
    for cx, cy in ((0, 0), (w - n, 0), (0, h - n), (w - n, h - n)):
        patch = [px[x, y] for x in range(cx, cx + n) for y in range(cy, cy + n)]
        corners.append(tuple(int(statistics.median(c)) for c in zip(*patch)))
    if all(abs(a - b) <= 10 for c in corners for a, b in zip(c, corners[0])):
        return tuple(int(statistics.mean(c)) for c in zip(*corners))
    return None


def squared(im):
    im = im.convert("RGB")
    w, h = im.size
    side = min(MAX_SIDE, max(w, h))
    scale = side / max(w, h)
    fg = im.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.LANCZOS)
    flat = border_colour(im)
    if flat:
        canvas = Image.new("RGB", (side, side), flat)
    else:
        cover = side / min(w, h)
        bg = im.resize((max(side, round(w * cover)), max(side, round(h * cover))), Image.LANCZOS)
        left, top = (bg.width - side) // 2, (bg.height - side) // 2
        bg = bg.crop((left, top, left + side, top + side)).filter(ImageFilter.GaussianBlur(side / 14))
        canvas = bg
    canvas.paste(fg, ((side - fg.width) // 2, (side - fg.height) // 2))
    return canvas


files = sys.argv[1:] or sorted(glob.glob(os.path.join(IMG_DIR, "*")))
done = 0
for path in files:
    if os.path.splitext(path)[1].lower() not in EXTS or not os.path.isfile(path):
        continue
    try:
        im = Image.open(path)
        im.load()
    except Exception as e:
        print(f"  ! {os.path.basename(path)}: {e}")
        continue
    w, h = im.size
    if abs(w - h) <= max(2, round(max(w, h) * 0.01)):
        continue  # already square
    out = squared(im)
    ext = os.path.splitext(path)[1].lower()
    if ext == ".png":
        out.save(path, "PNG", optimize=True)
    elif ext == ".webp":
        out.save(path, "WEBP", quality=88, method=6)
    else:
        out.save(path, "JPEG", quality=88, optimize=True, progressive=True)
    print(f"  {os.path.basename(path)}: {w}x{h} -> {out.width}x{out.height}")
    done += 1
print(f"Squared {done} photo(s).")
