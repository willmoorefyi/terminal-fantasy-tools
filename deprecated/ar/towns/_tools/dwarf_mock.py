import sys, copy, json
sys.path.insert(0, "/tmp/ar-w")
import numpy as np
from PIL import Image
import cut as K, mock as M
from pathlib import Path
BM = M.BM; T = 48
D = Path.home() / "temp/ff-game/ar/towns/dwarf-hall"; (D / "cut").mkdir(exist_ok=True)
raw = lambda r: Image.open(D / "raw" / f"{r}.png")
wall = raw("dwf_wall"); w, h = wall.size
tex = K.seamless(wall.crop((0, int(h * 0.30), w, h)), 96, 16)        # the block courses under the rune band
band = K.seamless(wall.crop((0, int(h * 0.05), w, int(h * 0.42))), 96, 16)
tex.save(D / "cut" / "dwf_wall_face_96.png"); K.x2(tex).save(D / "cut" / "dwf_wall_face_x2.png")
band.save(D / "cut" / "dwf_rune_band_96.png")
statue = K.sprite(raw("dwf_statue"), (1, 2)); K.x2(statue).save(D / "cut" / "dwf_king_statue_x2.png")
figs = K.split(raw("dwf_props"), 4)
names = [("dwf_forge", (2, 2)), ("dwf_pillar", (1, 2)), ("dwf_pillar_slim", (1, 2)), ("dwf_anvil", (1, 1))]
cut = {}
for (n, s), f in zip(names, figs):
    im = K.sprite(f, s); cut[n] = im; im.save(D / "cut" / f"{n}.png"); K.x2(im).save(D / "cut" / f"{n}_x2.png")
big = K.sprite(raw("dwf_statue"), (2, 3)); K.x2(big).save(D / "cut" / "dwf_king_statue_2x3_x2.png")
c = lambda im, col, row: im.crop((col * T, row * T, (col + 1) * T, (row + 1) * T))
extra = {"statue_top": c(statue, 0, 0), "statue_bottom": c(statue, 0, 1),
         "pillar_top": c(cut["dwf_pillar"], 0, 0), "pillar_bottom": c(cut["dwf_pillar"], 0, 1)}
for r in range(2):
    for q in range(2):
        extra[f"fireplace_{r}_{q}"] = c(cut["dwf_forge"], q, r)
src = M.source("dwarf-hall"); s = copy.deepcopy(src)
s["materials"]["in_wall_face"] = {"from": "dwf_wall"}
kit = BM.load_map_kit(s); kit.materials["dwf_wall"] = np.asarray(tex); kit.approved.add("dwf_wall")
for n, im in extra.items():
    kit.parts[n] = im.convert("RGBA"); kit.approved.add(n)
# two more pillars and the kings along the hall (mock only)
s["objects"] += [{"type": "deco", "parts": [["pillar_top"], ["pillar_bottom"]], "x": x, "y": 17, "fit": True} for x in (16, 23)]
cc = BM.compile_map(s, kit, check_interiors=False)
b = Image.fromarray(cc.below).convert("RGBA"); b.alpha_composite(Image.fromarray(cc.above))
a = M.render(src)
M.side_by_side(a, b, (0, 0, 39, 29), D / "mock_dwarf-hall_small.png", labels=("today", "themed: dwf_granite"), scale=0.5)
M.side_by_side(a, b, (0, 0, 39, 29), D / "mock_dwarf-hall.png", labels=("today", "themed: dwf_granite"))
print("ok")
