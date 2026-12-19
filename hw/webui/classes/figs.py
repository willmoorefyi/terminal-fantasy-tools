"""figs.py <render> <out.png> [h]: each figure cropped by its bbox, scaled to height h (nearest), side by side on magenta."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.expanduser(os.environ.get("FF_REPO") or os.environ.get("TF_GAME_REPO") or "~/personal/ff-game"), "assets-src"))   # the main checkout
import numpy as np
from PIL import Image, ImageDraw
from gen import monster_sheet_cut as C
f, out = sys.argv[1], sys.argv[2]; H = int(sys.argv[3]) if len(sys.argv) > 3 else 420
rgb = C.render_rgb(Image.open(f)); fg = C.figure_mask(rgb)
lab, n = C.label8(fg); sz = np.bincount(lab.ravel()); sz[0] = 0
big = [i for i in range(1, n + 1) if sz[i] > 0.15 * sz.max()]
bx = []
for i in big:
    ys, xs = np.nonzero(lab == i); bx.append((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
# rows: cluster by vertical centre (a new row when a centre is below the previous row's lowest bottom)
bx.sort(key=lambda b: (b[1] + b[3]) / 2); row, rb, keyed = 0, None, []
for b in bx:
    if rb is not None and (b[1] + b[3]) / 2 > rb: row += 1; rb = None
    rb = b[3] if rb is None else max(rb, b[3]); keyed.append((row, b))
bx = [b for r, b in sorted(keyed, key=lambda t: (t[0], t[1][0]))]
im = Image.fromarray(rgb)
crops = []
for b in bx:
    c = im.crop((b[0] - 4, b[1] - 4, b[2] + 4, b[3] + 4)); s = H / c.height
    crops.append(c.resize((max(1, int(c.width * s)), H), Image.NEAREST))
W = sum(c.width + 20 for c in crops) + 20
can = Image.new("RGB", (W, H + 40), (255, 0, 255)); d = ImageDraw.Draw(can); x = 20
for j, (c, b) in enumerate(zip(crops, bx)):
    can.paste(c, (x, 30)); d.text((x, 8), f"F{j+1} h{b[3]-b[1]}", fill=(0, 0, 0)); x += c.width + 20
can.save(out); print(len(bx), "figures", [(b[2]-b[0], b[3]-b[1]) for b in bx])
