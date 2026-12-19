"""mklayout.py <hw worktree> <class> <job> <rod sheet> <rows> KEY:kind ... : a hero_hw layout json for a rod-copy sheet.
Boxes from the figures' bounding boxes (reading order: `rows` rows), loose pieces (a dropped weapon) joined to the
nearest figure; `heights` from the class's approved hw sheet (walk_c/d and run_c/d take a/b's), `k_groups` per row.
Writes gen/user_art/<class>/hwc/layouts/<job>.json and prints the boxes."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
root, cls, job, sheet, rows = sys.argv[1:6]; rows = int(rows)
sys.path.insert(0, str(Path(root) / "assets-src"))
from gen import monster_sheet_cut as C
keys = [a.split(":")[0] for a in sys.argv[6:]]; kinds = dict(a.split(":") for a in sys.argv[6:])
rgb = C.render_rgb(Image.open(sheet)); fg = C.figure_mask(rgb); H, W = fg.shape
lab, n = C.label8(fg); sz = np.bincount(lab.ravel(), minlength=n + 1); sz[0] = 0
big = [i for i in range(1, n + 1) if sz[i] > 0.15 * sz.max()]
assert len(big) == len(keys), f"{len(big)} figures, {len(keys)} keys"
bx = {}
for i in big:
    ys, xs = np.nonzero(lab == i); bx[i] = [xs.min(), ys.min(), xs.max() + 1, ys.max() + 1]
cen = {i: ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for i, b in bx.items()}
for p in range(1, n + 1):
    if p in bx or sz[p] < 40: continue
    ys, xs = np.nonzero(lab == p); c = (xs.mean(), ys.mean())
    i = min(big, key=lambda j: max(bx[j][0] - c[0], 0, c[0] - bx[j][2]) + max(bx[j][1] - c[1], 0, c[1] - bx[j][3]))
    bx[i] = [min(bx[i][0], xs.min()), min(bx[i][1], ys.min()), max(bx[i][2], xs.max() + 1), max(bx[i][3], ys.max() + 1)]
order = sorted(big, key=lambda i: cen[i][1]); per = len(big) // rows
order = [i for r in range(rows) for i in sorted(order[r * per:(r + 1) * per], key=lambda i: cen[i][0])]
pad = 6
boxes = {k: [int(max(0, bx[i][0] - pad)), int(max(0, bx[i][1] - pad)), int(min(W, bx[i][2] + pad)), int(min(H, bx[i][3] + pad))] for k, i in zip(keys, order)}
old = json.loads((Path(root) / "assets-src/gen/approved" / cls / "hw/battle.json").read_text())["native_heights"]
alias = {"walk_c": "walk_a", "walk_d": "walk_b", "run_c": "run_a", "run_d": "run_b"}
gr, cy = __import__("gen.hero_grip_rod", fromlist=["x"]).masks(rgb); body = fg & ~(gr | cy)
hs = {k: int(np.ptp(np.nonzero(body[boxes[k][1]:boxes[k][3], boxes[k][0]:boxes[k][2]].any(1))[0]) + 1) for k in keys}
lay = {"canvas": [W, H], "keys": keys, "boxes": boxes, "grips": kinds}
if job == "a1":
    lay["scale"] = round(hs["READY"] / old["ready"], 3)
else:
    lay["heights"] = {k: old[alias.get(k.lower(), k.lower())] for k in keys}
    lay["k_groups"] = [keys[r * per:(r + 1) * per] for r in range(rows)] if rows > 1 else [keys]
    lay["scale"] = round(float(np.median([hs[k] / lay["heights"][k] for k in keys])), 3)
out = Path(root) / "assets-src/gen/user_art" / cls / "hwc/layouts" / f"{job}.json"; out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(lay, indent=1) + "\n")
print(job, W, H, "scale", lay["scale"], {k: (hs[k], round(hs[k] / lay["scale"], 1)) for k in keys})
