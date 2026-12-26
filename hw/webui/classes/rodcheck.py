"""rodcheck.py drawing rod out: share of changed px outside a 20 px band round the rod and the old weapon.
A copy on another canvas is scaled to the drawing by nearest first. No game code is imported (rodcheck2.py and figs.py
read the cutter from the main checkout, TF_GAME_REPO, default ~/personal/terminal-fantasy). The new-class route's copy check is
../newclass/checks.py bare."""
import sys
import numpy as np
from PIL import Image
A, B = Image.open(sys.argv[1]).convert("RGB"), Image.open(sys.argv[2]).convert("RGB")
if A.size != B.size: print(f"copy {B.size} scaled by nearest to the drawing {A.size}"); B = B.resize(A.size, Image.NEAREST)
a = np.asarray(A).astype(int); b = np.asarray(B).astype(int)
g = (b[..., 1] > 200) & (b[..., 0] < 90) & (b[..., 2] < 120) | (b[..., 0] < 90) & (b[..., 1] > 200) & (b[..., 2] > 200)
d = np.abs(a - b).max(2) > 60
band = g.copy()
for _ in range(20):
    band = band | np.roll(band, 1, 0) | np.roll(band, -1, 0) | np.roll(band, 1, 1) | np.roll(band, -1, 1)
# the old weapon: changed px connected to the band are part of it
out = d & ~band
e = out.copy()
for ax in (0, 1):
    for sh in (1, -1): e = e & np.roll(out, sh, ax)
out = e; fg = (np.abs(a - [255, 0, 255]).max(2) > 60)
share = out.sum() / max(1, fg.sum())
vis = np.full(a.shape, 255, np.uint8); vis[fg] = 200; vis[d] = [255, 0, 0]; vis[g] = [0, 200, 0]; vis[out] = [0, 0, 0]
Image.fromarray(vis).save(sys.argv[3])
print(f"rod px {g.sum()}, changed outside band {out.sum()} = {share:.1%} of figure px ({'OK' if share < 0.02 else 'CHECK'})")
