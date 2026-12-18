import sys
import numpy as np
from PIL import Image
sys.path.insert(0, sys.argv[1] + "/assets-src")
from gen import monster_sheet_cut as C, hero_grip_rod as R, hero_grip as G
for f in sys.argv[2:]:
    rgb = C.render_rgb(Image.open(f)); fg = C.figure_mask(rgb)
    lab, n = C.label8(fg); sz = np.bincount(lab.ravel()); sz[0] = 0
    gr, cy = R.masks(rgb)
    for i in [i for i in range(1, n + 1) if sz[i] > 0.15 * sz.max()]:
        own = (lab == i) & ~(gr | cy)
        ys, xs = np.nonzero(own); k = (ys.max() - ys.min()) / 72
        rod = (gr | cy) & R._grow(own, int(1.5 * k) + 1)
        pcs = G._pieces(rod, 1.5 * k * k); rod = np.zeros_like(rod)
        for p in pcs: rod |= p
        if not rod.any(): print(f, xs.min(), "no rod"); continue
        y2, x2 = np.nonzero(rod); c, d, _ = G.fit(x2, y2); t = np.sort((x2 - c[0]) * d[0] + (y2 - c[1]) * d[1])
        g = [(round(a / k, 1), round((b - a) / k, 1)) for a, b in zip(t[:-1], t[1:]) if b - a > 1.5 * k]
        print(f.split('/')[-3][:14], f.split('/')[-1], "x", xs.min(), "span", round(t[0] / k, 1), round(t[-1] / k, 1), "gaps(at,len)", g)
