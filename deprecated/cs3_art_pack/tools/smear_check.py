"""Texture edge smear check (an addition to cs2_texture_pack/tools/check_render.py, whose wrap ratio reads a smeared
edge as a perfect seam). For each texture piece of a job's layout.json, cut at native size with the majority rule,
then count, in the outer 8 native columns / rows on each side, the lines nearly equal to their inner neighbour
(mean channel difference under 6): stretched pixels. A line inside the tile is the baseline.

  python3 -I smear_check.py <job_dir> <render.png>
"""
import json
import sys

import numpy as np
from PIL import Image


def cut(im, g, size, k, sx, sy):
    x, y, w, h = g
    x, y, kx, ky = x * sx, y * sy, k * sx, k * sy
    out = np.zeros((size[1], size[0], 3), int)
    for j in range(size[1]):
        for i in range(size[0]):
            blk = im[int(y + j * ky):max(int(y + (j + 1) * ky), int(y + j * ky) + 1),
                     int(x + i * kx):max(int(x + (i + 1) * kx), int(x + i * kx) + 1)].reshape(-1, 3)
            v, c = np.unique(blk, axis=0, return_counts=True)
            out[j, i] = v[c.argmax()]
    return out


def flat_share(a, axis, idx):
    lines = 0
    for i in idx:
        nb = i + 1 if i < a.shape[axis] // 2 else i - 1
        d = np.abs(np.take(a, i, axis) - np.take(a, nb, axis)).mean()
        lines += d < 6
    return lines / len(idx)


def main(job, render):
    L = json.load(open(f"{job}/layout.json"))
    im = np.asarray(Image.open(render).convert("RGB")).astype(int)
    sx, sy = im.shape[1] / L["render_size"][0], im.shape[0] / L["render_size"][1]
    bad = []
    for p in L["pieces"]:
        if p["role"] != "texture":
            continue
        a = cut(im, p["guide"], p["size"], L["guide_px_per_native_px"], sx, sy)
        res = []
        for ax, tile in (("x", 1), ("y", 0)):
            if ax not in p["tiling"]:
                continue
            n = a.shape[tile]
            edge = flat_share(a, tile, list(range(8)) + list(range(n - 8, n)))
            mid = flat_share(a, tile, list(range(n // 2 - 8, n // 2 + 8)))
            res.append((ax, edge, mid))
        worst = max((e - m for _, e, m in res), default=0)
        v = "SMEAR" if worst > 0.25 else "ok"
        if v != "ok":
            bad.append(p["piece"])
        print(f"{p['n']} {p['piece']:9s} {v:5s} " + "  ".join(f"{ax}: edge {e:.2f} mid {m:.2f}" for ax, e, m in res))
    print("RESULT:", "SMEAR " + ", ".join(bad) if bad else "ok")


if __name__ == "__main__":
    main(*sys.argv[1:])
