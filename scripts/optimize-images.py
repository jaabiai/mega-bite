#!/usr/bin/env python3
"""
Makes the blog pictures small: PNG and big JPEG files become WebP (at most 1200 px wide), and the posts in
content/posts/*.md are changed to point to the new files. Run it after importing posts from Blogger:

    pip install pillow
    python3 scripts/optimize-images.py

Safe to run again: files that are already small WebP files are left alone. Animated GIFs are not touched.
"""
import glob
import os
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow is missing. Install it with: pip install pillow")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(ROOT, "public", "images", "blog")
POSTS = os.path.join(ROOT, "content", "posts")
MAX_W, MAX_H = 1200, 1800  # wide pictures are limited by the width, tall phone screenshots by the height
BIG_JPEG = 250 * 1024

renamed = {}
saved = 0
for path in sorted(glob.glob(os.path.join(IMG_DIR, "*"))):
    name = os.path.basename(path)
    base, ext = os.path.splitext(name)
    ext = ext.lower()
    size = os.path.getsize(path)
    if ext == ".png" or (ext in (".jpg", ".jpeg") and size > BIG_JPEG):
        pass
    else:
        continue
    try:
        im = Image.open(path)
        im.load()
    except Exception as e:  # not a picture: leave it
        print(f"  ! {name}: {e}")
        continue
    if getattr(im, "is_animated", False):
        continue
    im.thumbnail((MAX_W, MAX_H), Image.LANCZOS)
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA" if "transparency" in im.info or im.mode in ("LA", "PA") else "RGB")
    out = os.path.join(IMG_DIR, base + ".webp")
    im.save(out, "WEBP", quality=82, method=6)
    new_size = os.path.getsize(out)
    if new_size >= size and ext != ".png":
        os.remove(out)  # no gain for a JPEG: keep it
        continue
    os.remove(path)
    renamed[name] = base + ".webp"
    saved += size - new_size

changed = 0
if renamed:
    for md in glob.glob(os.path.join(POSTS, "*.md")):
        with open(md, encoding="utf-8") as f:
            text = f.read()
        new = text
        for old, nw in renamed.items():
            new = new.replace("/images/blog/" + old, "/images/blog/" + nw)
        if new != text:
            with open(md, "w", encoding="utf-8") as f:
                f.write(new)
            changed += 1

print(f"{len(renamed)} picture(s) converted to WebP, {saved / 1048576:.1f} MB saved, {changed} post(s) updated.")
