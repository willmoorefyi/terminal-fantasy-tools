import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(sys.argv[1]) / "assets-src"))
from gen import monster_sheet_cut as C
from gen import hero_grip_rod as R
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
for f, kind in [a.split(":") for a in sys.argv[3:]]:
    im = Image.open(f); rgb = C.render_rgb(im); fg = C.figure_mask(rgb)
    lab, n = C.label8(fg); sizes = np.bincount(lab.ravel()); sizes[0] = 0
    big = [i for i in range(1, n + 1) if sizes[i] > 0.15 * sizes.max()]
    boxes = []
    for i in big:
        ys, xs = np.nonzero(lab == i); boxes.append([xs.min(), ys.min(), xs.max() + 1, ys.max() + 1])
    # merge boxes overlapping in x (a rod split from its figure), sort reading order
    order = sorted(range(len(boxes)), key=lambda j: (round(boxes[j][1] / (rgb.shape[0] / 2)), boxes[j][0]))
    boxes = [boxes[j] for j in order]
    vis = Image.fromarray(rgb).convert("RGB"); dr = ImageDraw.Draw(vis)
    print(f"== {Path(f).name} ({rgb.shape[1]}x{rgb.shape[0]}) {len(boxes)} figures, kind {kind}")
    for j, b in enumerate(boxes):
        pad = 40; bb = [max(0, b[0] - pad), max(0, b[1] - pad), min(rgb.shape[1], b[2] + pad), min(rgb.shape[0], b[3] + pad)]
        k = (b[3] - b[1]) / 72.0
        try:
            gr_, cy_ = R.masks(rgb); own = (lab == big[order[j]]) & ~(gr_ | cy_)
            g = R.find(rgb, fg, bb, kind, k, f"F{j+1}", own=own)
            gs = [(round(q["x"]), round(q["y"]), q["angle"], q["hand"]) for q in g["grips"]]
            print(f"  F{j+1} k {k:.2f}: grips {gs} len {g['length']} over {g['over_body']} res {g['residual']} {g['log']}")
            for q in g["grips"]:
                import math
                x, y, a = q["x"], q["y"], math.radians(q["angle"])
                dr.ellipse([x - 10, y - 10, x + 10, y + 10], outline=(255, 255, 255), width=4)
                dr.line([x, y, x - math.cos(a) * 120, y - math.sin(a) * 120], fill=(255, 0, 0), width=5)
        except Exception as e:
            print(f"  F{j+1} k {k:.2f}: FAIL {e}")
        dr.rectangle(bb, outline=(255, 255, 0), width=3)
    vis.save(out / (Path(f).parent.parent.name + "_" + Path(f).stem + ".png"))
