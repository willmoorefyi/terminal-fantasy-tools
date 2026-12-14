"""LM5 field-sprite cutter (scratch): render -> figure(s) -> native 48x96 cell(s), feet on row 93."""
import sys, json
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src')
import numpy as np
from PIL import Image
from gen import landmark_pix as LP
from gen.pixelize import components, flood_bg

def figures(raw, n=None, tol=28, rim=4, min_frac=0.15, nobg=None, **kw):
    """Split a render into figures by column gaps of the cleaned mask; returns [(rgb, mask)] left to right."""
    rgb, fg = LP.cutout(raw, nobg, tol=tol, rim=rim, **kw)
    cols = fg.any(0)
    runs, x = [], 0
    W = len(cols)
    while x < W:
        if cols[x]:
            s = x
            while x < W and cols[x]: x += 1
            runs.append([s, x])
        else: x += 1
    # merge runs separated by small gaps (wings, hair strands)
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < W * 0.02: merged[-1][1] = r[1]
        else: merged.append(r)
    big = max(fg[:, a:b].sum() for a, b in merged)
    merged = [r for r in merged if fg[:, r[0]:r[1]].sum() >= min_frac * big]
    out = []
    for a, b in merged:
        m = np.zeros_like(fg); m[:, a:b] = fg[:, a:b]
        out.append((rgb, m))
    return out

def cell(rgb, mask, fill=0.95, colors=16, hfill=None, flip=False, **kw):
    px, fig = LP.pix((1, 2), rgb, mask, fill=fill, colors=colors, hfill=hfill, bottom_pad=2, **kw)
    if flip: px = px.transpose(Image.FLIP_LEFT_RIGHT)
    return px, fig
