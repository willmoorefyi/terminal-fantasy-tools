"""rodcheck2.py drawing rod: per figure, scale the rod copy's figure to the drawing's bbox, then the share of changed px outside a band round the rod."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.expanduser(os.environ.get("FF_REPO") or os.environ.get("TF_GAME_REPO") or "~/personal/ff-game"), "assets-src"))   # the main checkout
import numpy as np
from PIL import Image
from PIL import ImageFilter
from gen import monster_sheet_cut as C
def figs(f):
    rgb = C.render_rgb(Image.open(f)); fg = C.figure_mask(rgb); lab, n = C.label8(fg)
    sz = np.bincount(lab.ravel()); sz[0] = 0; out = []
    for i in [i for i in range(1, n + 1) if sz[i] > 0.15 * sz.max()]:
        ys, xs = np.nonzero(lab == i); out.append(((ys.min() + ys.max()) / 2, xs.min(), rgb[ys.min():ys.max() + 1, xs.min():xs.max() + 1], (lab == i)[ys.min():ys.max() + 1, xs.min():xs.max() + 1]))
    out.sort(key=lambda t: (round(t[0] / 300), t[1])); return out
A, B = figs(sys.argv[1]), figs(sys.argv[2])
if len(A) != len(B): print("figure count differs", len(A), len(B)); sys.exit(1)
worst = 0
for k, (a, b) in enumerate(zip(A, B)):
    h, w = a[3].shape
    bi = np.asarray(Image.fromarray(b[2]).resize((w, h), Image.NEAREST)).astype(int); bm = np.asarray(Image.fromarray(b[3]).resize((w, h), Image.NEAREST))
    ai = a[2].astype(int)
    rod = (bi[..., 1] > 200) & (bi[..., 0] < 90) | ((bi[..., 1] > 200) & (bi[..., 2] > 200) & (bi[..., 0] < 90))
    r = max(6, h // 40) | 1; band = np.asarray(Image.fromarray((rod * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1))) > 0
    diff = (np.abs(ai - bi).max(2) > 60) | (a[3] != bm)
    diff = np.asarray(Image.fromarray(((diff & ~band) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))) > 0
    share = diff.sum() / max(1, a[3].sum()); worst = max(worst, share)
    print(f"F{k+1} scale {b[3].shape[0]/h:.3f} changed outside rod {100*share:.1f}%")
print("OK" if worst < 0.04 else "CHECK", f"worst {100*worst:.1f}%")
