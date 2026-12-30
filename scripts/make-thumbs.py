#!/usr/bin/env python3
"""
Makes a small copy (at most 480 px) of every product photo in public/images/products/thumbs/.
The cards in the shop grid use these small copies, so the home page loads fast; the product page, the popup and the cover
keep using the full photos. A new photo only gets a thumbnail when this script runs (the "Add Flipkart products" action
runs it); a card whose thumbnail is missing simply uses the full photo (build.js).

    pip install pillow
    python3 scripts/make-thumbs.py
Safe to run again: thumbnails that are newer than their photo are left alone.
"""
import glob
import os
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow is missing. Install it with: pip install pillow")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "public", "images", "products")
OUT = os.path.join(SRC, "thumbs")
MAX = 480
os.makedirs(OUT, exist_ok=True)

made = 0
for path in sorted(glob.glob(os.path.join(SRC, "*"))):
    base, ext = os.path.splitext(os.path.basename(path))
    if ext.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
        continue
    dest = os.path.join(OUT, base + ".webp")
    if os.path.exists(dest) and os.path.getmtime(dest) >= os.path.getmtime(path):
        continue
    im = Image.open(path)
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGB")
    if max(im.size) > MAX:
        im.thumbnail((MAX, MAX), Image.LANCZOS)
    im.save(dest, "webp", quality=78, method=6)
    made += 1
print(f"{made} thumbnail(s) written to public/images/products/thumbs/")
