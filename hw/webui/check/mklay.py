import sys, json
import numpy as np
from PIL import Image
sys.path.insert(0, sys.argv[1] + "/assets-src")
from gen import monster_sheet_cut as C
f, keys, kind, out = sys.argv[2], sys.argv[3].split(","), sys.argv[4], sys.argv[5]
rgb = C.render_rgb(Image.open(f)); fg = C.figure_mask(rgb); H, W = fg.shape
lab, n = C.label8(fg); sz = np.bincount(lab.ravel()); sz[0] = 0
big = sorted([i for i in range(1, n + 1) if sz[i] > 0.15 * sz.max()], key=lambda i: np.nonzero(lab == i)[1].mean())
cx = [np.nonzero(lab == i)[1].mean() for i in big]
cuts = [0] + [int((a + b) / 2) for a, b in zip(cx[:-1], cx[1:])] + [W]
hs = [np.ptp(np.nonzero(lab == i)[0]) for i in big]
k = float(np.median(hs)) / 74.0
lay = {"keys": keys, "boxes": {kk: [cuts[j], 0, cuts[j + 1], H] for j, kk in enumerate(keys)},
       "grips": {kk: kind for kk in keys}, "scale": round(k, 3), "foot": 76, "canvas": [W, H]}
json.dump(lay, open(out, "w"), indent=1); print(out, lay["scale"], lay["boxes"])
