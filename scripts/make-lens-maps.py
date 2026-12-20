#!/usr/bin/env python3
"""Makes the small "lens" pictures used by the liquid-glass effect (src/lens-*.png).

Each picture tells the browser how far to push the background sideways near the edge of a glass shape,
the way a thick piece of glass bends what is behind it. Red = push left/right, green = push up/down,
128 = no push. Only Chrome-based browsers use them (see the "liquid glass" part of src/style.css).

lens-text.png is different: it is a "barrel" lens for the words inside a glass button. The middle of the word is
magnified a little and the two ends are squeezed, so the text looks wrapped around a drop of water. It works in
every browser, including Safari / iPhone (it is applied to the text itself, not to the picture behind the glass).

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


def barrel(name, w, h, a, b, rng=0.1):
    """Sideways-only barrel lens. a = how much the middle is magnified, b = how much the ends are squeezed.
    Red = how far to look left/right (the filter uses scale=".1", so rng must match), green stays neutral."""
    u = 2 * ((np.arange(w) + 0.5) / w - 0.5)                  # -1 (left end) .. +1 (right end)
    dx = (0.5 * (-a * u + b * u ** 3))[None, :].repeat(h, 0)  # fraction of the width
    r = np.clip(127.5 + 255 * dx / rng, 0, 255)
    g = np.full_like(r, 127.5)
    img = np.stack([r, g, np.full_like(r, 128)], axis=-1).round().astype(np.uint8)
    Image.fromarray(img, 'RGB').save(os.path.join(OUT, name), optimize=True)
    print(name, w, h, os.path.getsize(os.path.join(OUT, name)), 'bytes')


barrel('lens-text.png', 256, 8, 0.15, 0.15)  # words inside glass buttons
