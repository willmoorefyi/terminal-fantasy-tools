import sys, json; sys.path.insert(0, 'assets-src')
import numpy as np
from PIL import Image
from collections import Counter
from gen import hero_hw as H
for cls in sys.argv[1:]:
    d = H.HERE / "approved" / cls / "hw"
    m = json.loads((d / "battle.json").read_text()); im = np.asarray(Image.open(d / "battle.png").convert("RGBA"))
    cols = m["layout"][0]; c = Counter()
    for i, n in enumerate(m["poses"]):
        g = m["grips"].get(n)
        if not g or g.get("drop") or g.get("z") != "front": continue
        cx, cy = i % cols, i // cols
        cell = im[cy*80:(cy+1)*80, cx*80:(cx+1)*80]
        x, y = int(g["at"][0]), int(g["at"][1])
        for yy in range(max(0,y-2), min(80,y+3)):
            for xx in range(max(0,x-2), min(80,x+3)):
                p = cell[yy, xx]
                if p[3] and tuple(p[:3]) != (6,4,10): c[tuple(int(v) for v in p[:3])] += 1
    print(cls, "auto", m.get("hand_colours")); print("  near grips", c.most_common(8))
