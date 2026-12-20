#!/usr/bin/env python3
"""Makes the small "lens" pictures used by the liquid-glass effect (src/lens-*.png).

Each picture tells the browser how far to push the background sideways near the edge of a glass shape,
the way a thick piece of glass bends what is behind it. Red = push left/right, green = push up/down,
128 = no push. Only Chrome-based browsers use them (see the "liquid glass" part of src/style.css).

Run:  python3 scripts/make-lens-maps.py      (needs numpy and Pillow)
"""
import os
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), '..', 'src')


def lens(name, w, h, radius, bezel, power=2.2):
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float64)
    px, py = xs + 0.5 - w / 2, ys + 0.5 - h / 2
    hx, hy = w / 2 - radius, h / 2 - radius
    qx, qy = np.abs(px) - hx, np.abs(py) - hy
    outside = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))
    inside = np.minimum(np.maximum(qx, qy), 0)
    sdf = outside + inside - radius  # negative inside the shape
    depth = -sdf  # distance from the edge, going inwards
    # unit vector pointing from the edge to the inside
    gy, gx = np.gradient(sdf)
    norm = np.hypot(gx, gy) + 1e-9
    nx, ny = -gx / norm, -gy / norm
    t = np.clip(depth / bezel, 0, 1)
    mag = np.where(depth > 0, (1 - t) ** power, 0.0)
    r = np.clip(128 + 127 * nx * mag, 0, 255)
    g = np.clip(128 + 127 * ny * mag, 0, 255)
    img = np.stack([r, g, np.full_like(r, 128), np.full_like(r, 255)], axis=-1).astype(np.uint8)
    Image.fromarray(img, 'RGBA').convert('RGB').save(os.path.join(OUT, name), optimize=True)
    print(name, w, h, os.path.getsize(os.path.join(OUT, name)), 'bytes')


lens('lens-pill.png', 288, 96, 48, 30)      # wide capsules: tabs, menu, chips, tags
lens('lens-round.png', 128, 128, 64, 36)      # round buttons: heart, cart, close
lens('lens-card.png', 240, 144, 30, 30)      # rounded panels: popup, cards
