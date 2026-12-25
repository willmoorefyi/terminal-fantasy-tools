"""pairdiff.py sheet: mean colour difference of each figure pair (the 2x2 cells, aligned by bbox bottom-centre)."""
import sys
sys.path.insert(0, "/Users/wlmmoor/personal/terminal-fantasy/.claude/worktrees/hw/assets-src")
import numpy as np
from PIL import Image
from gen import monster_sheet_cut as C
rgb = C.render_rgb(Image.open(sys.argv[1])).astype(int); fg = C.figure_mask(rgb.astype(np.uint8))
lab, n = C.label8(fg); sz = np.bincount(lab.ravel()); sz[0] = 0
big = [i for i in range(1, n + 1) if sz[i] > 0.15 * sz.max()]
cr = []
for i in big:
    ys, xs = np.nonzero(lab == i); cx = (xs.min() + xs.max()) // 2; by = ys.max()
    c = np.zeros((480, 560, 3), int); m = np.zeros((480, 560), bool)
    for y, x in zip(ys, xs):
        yy, xx = y - by + 470, x - cx + 280
        if 0 <= yy < 480 and 0 <= xx < 560: c[yy, xx] = rgb[y, x]; m[yy, xx] = True
    cr.append((ys.min() // (rgb.shape[0] // 2), xs.min(), c, m))
cr.sort(key=lambda t: (t[0], t[1]))
def d(a, b):
    u = a[3] | b[3]; return np.abs(a[2] - b[2]).max(2)[u].mean()
legs = lambda a: (a[0], a[1], a[2][300:], a[3][300:])
for i in range(len(cr)):
    print(" ".join(f"{d(cr[i], cr[j]):6.1f}/{d(legs(cr[i]), legs(cr[j])):5.1f}" for j in range(len(cr))))
