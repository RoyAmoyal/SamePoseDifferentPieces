"""Split the qualitative figures into a short default view and the remaining categories.

static/images/qual_{pairwise,canonical}.png (paper figures, one row per category) ->
    qual_*_main.png  : the categories in SHOWN, shown by default on the page
    qual_*_more.png  : all other categories, revealed by "Show all 11 categories"
Rows are cut at the white gaps between them. Run: python3 tools/crop_qual.py
"""
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "static", "images")
CATEGORIES = ["Airplane", "Bus", "Car", "Chair", "Guitar", "Laptop", "Motorcycle",
              "Pistol", "Rifle", "Sofa", "Watercraft"]
SHOWN = ["Airplane", "Car", "Chair", "Motorcycle"]


def row_bounds(im):
    """(top, bottom) of each category row, split at the middle of the white gaps."""
    ink = (np.asarray(im.convert("L")) < 245).sum(1)
    gaps, start = [], None
    for y, v in enumerate(ink):
        if v == 0 and start is None:
            start = y
        elif v != 0 and start is not None:
            if y - start >= 3:
                gaps.append((start, y - 1))
            start = None
    if start is not None:
        gaps.append((start, len(ink) - 1))
    cuts = [0] + [(a + b) // 2 for a, b in gaps[1:-1]] + [im.height]
    assert len(cuts) == len(CATEGORIES) + 1, "expected %d rows, found %d" % (len(CATEGORIES), len(cuts) - 1)
    return list(zip(cuts[:-1], cuts[1:]))


def stack(im, rows):
    out = Image.new(im.mode, (im.width, sum(b - t for t, b in rows)), "white")
    y = 0
    for t, b in rows:
        out.paste(im.crop((0, t, im.width, b)), (0, y))
        y += b - t
    return out


for name in ("qual_pairwise", "qual_canonical"):
    im = Image.open(os.path.join(IMG, name + ".png"))
    rows = dict(zip(CATEGORIES, row_bounds(im)))
    for suffix, cats in (("main", SHOWN), ("more", [c for c in CATEGORIES if c not in SHOWN])):
        path = os.path.join(IMG, "%s_%s.png" % (name, suffix))
        stack(im, [rows[c] for c in cats]).save(path, optimize=True)
        print("wrote", path)
