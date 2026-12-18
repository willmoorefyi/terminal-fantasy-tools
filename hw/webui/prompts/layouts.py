import json, os, sys
from collections import deque
import numpy as np
from PIL import Image
W = os.path.expanduser("~/personal/terminal-fantasy-wip/packs/")
OUT = os.path.expanduser("~/personal/terminal-fantasy-wip/hw/gemini-bm/layouts/")
os.makedirs(OUT, exist_ok=True)
JOBS = [
 ("a1", "gemini-bm-v2/out/s1-rod.jpeg", (3, 3), ["READY","CAST","HURT","DOWN","VICTORY","KNEEL","READY_GAUGE","VICTORY_B","DEFEND"],
  {"DOWN": "drop", "DEFEND": "back"}),
 ("s2", "gemini-bm-v2/out/s2-rod.jpeg", (3, 3), ["WALK_A","WALK_B","OFFHAND","CHANT_B","ITEM","EVADE","RUN_A","RUN_B"], {}),
 ("s3", "gemini-bm-v2/out/s3-rod-2.jpeg", (3, 1), ["SLASH_WIND","SLASH_STRIKE","SLASH_FOLLOW"], {}),
 ("walk", "gemini-bm-walk/out/walk-3-rod.jpeg", (2, 2), ["WALK_C1","WALK_P1","WALK_C2","WALK_P2"], {}),
 ("run", "gemini-bm-walk/out/run-2-rod.jpeg", (2, 2), ["RUN_L1","RUN_F1","RUN_L2","RUN_F2"], {}),
]
def label(m):
    h, w = m.shape; lab = np.zeros((h, w), int); n = 0; sz = []
    for y in range(h):
        for x in range(w):
            if m[y, x] and not lab[y, x]:
                n += 1; q = deque([(y, x)]); lab[y, x] = n; c = 0
                while q:
                    cy, cx = q.popleft(); c += 1
                    for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                        yy, xx = cy+dy, cx+dx
                        if 0 <= yy < h and 0 <= xx < w and m[yy, xx] and not lab[yy, xx]:
                            lab[yy, xx] = n; q.append((yy, xx))
                sz.append(c)
    return lab, sz
for job, path, (cols, rows), keys, grips in JOBS:
    a = np.asarray(Image.open(W + path).convert("RGB")).astype(int); H, Wd = a.shape[:2]
    fg = ~((a[..., 0] > 190) & (a[..., 2] > 190) & (a[..., 1] < 100))
    f = 4; s = fg[:H//f*f, :Wd//f*f].reshape(H//f, f, Wd//f, f).max(axis=(1, 3))
    lab, sz = label(s)
    boxes = {}; ki = 0
    for j in range(rows):
        for i in range(cols):
            if ki >= len(keys): break
            y0, y1, x0, x1 = j*H//rows//f, (j+1)*H//rows//f, i*Wd//cols//f, (i+1)*Wd//cols//f
            cell = lab[y0:y1, x0:x1]; ids, cnt = np.unique(cell[cell > 0], return_counts=True)
            if not len(ids) or cnt.max() < 150: continue
            main = ids[np.argmax(cnt)]
            keep = [main] + [b for b, c in zip(ids, cnt) if b != main and c == sz[b-1] and c > 5]
            ys, xs = np.nonzero(np.isin(lab, keep))
            p = 6
            boxes[keys[ki]] = [max(0, int(xs.min()*f - p)), max(0, int(ys.min()*f - p)), min(Wd, int((xs.max()+1)*f + p)), min(H, int((ys.max()+1)*f + p))]
            ki += 1
    assert ki == len(keys), (job, ki)
    lay = {"class": "black_mage", "set": "staff", "job": job, "keys": keys, "boxes": boxes,
           "grips": {k: grips.get(k, "two_hand" if job == "s3" else "front") for k in keys},
           "scale": 3.45, "cell": [80, 80], "foot": 76, "canvas": [Wd, H], "ruler": 57}
    json.dump(lay, open(OUT + job + ".json", "w"), indent=1)
    print(job, Wd, H, {k: v for k, v in boxes.items()})
