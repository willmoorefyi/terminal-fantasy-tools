import copy, sys, time
sys.path.insert(0, "/tmp/cd-p/_tools")
from pathlib import Path
import numpy as np, yaml
from PIL import Image, ImageDraw
import mock as M
BM = M.BM; T = 48
CUT = Path.home() / "temp/ff-game/cardia/cut"; OUT = Path.home() / "temp/ff-game/cardia"
src = yaml.safe_load(Path("/tmp/cd-p/maps/cardia-deep.yaml").read_text())
SIZES = {"drg_throne": (3, 3), "drg_statue_big": (2, 2), "drg_pillar": (1, 2), "drg_statue": (1, 2), "drg_brazier": (1, 2),
         "drg_nest": (2, 2), "drg_perch": (1, 2)}
FALL = {"drg_pillar": ["pillar_top", "pillar_bottom"], "drg_statue": ["statue_top", "statue_bottom"],
        "drg_perch": ["statue_top", "statue_bottom"], "drg_brazier": [None, "brazier"]}
def placeholder(s):
    s = copy.deepcopy(s)
    for o in s["objects"]:
        p = o.get("parts")
        if p and isinstance(p[0][0], str) and p[0][0].startswith("drg_"):
            n = p[0][0].rsplit("_", 2)[0]
            if n in FALL:
                o["parts"] = [[c] for c in FALL[n]]
                if o["parts"][0] == [None]: o["parts"] = [["brazier"]]
            else:
                o["parts"] = [["gold_heap"] * len(p[0])] * len(p) if n != "drg_throne" else [[None, None, None], [None, "crown_cushion", None], [None, None, None]]
    return s
t = time.time()
pl = placeholder(src)
kit = BM.load_map_kit(pl)
c = BM.compile_map(pl, kit, check_interiors=True)
print("placeholder compile OK", round(time.time() - t, 1), "s")
# themed
th = copy.deepcopy(src)
th["materials"]["in_wall_face"] = {"from": "drg_wall"}
th["materials"]["floor_stone"] = {"from": "drg_floor"}
th["materials"]["grass"] = {"from": "slate", "shade": 0.45}
kit = BM.load_map_kit(th)
kit.materials["drg_wall"] = np.asarray(Image.open(CUT / "drg_wall_face_96.png").convert("RGB")); kit.approved.add("drg_wall")
kit.materials["drg_floor"] = np.asarray(Image.open(CUT / "drg_floor_96.png").convert("RGB")); kit.approved.add("drg_floor")
for n, (w, h) in SIZES.items():
    im = Image.open(CUT / f"{n}.png").convert("RGBA")
    for rr in range(h):
        for cc in range(w):
            kit.parts[f"{n}_{rr}_{cc}"] = im.crop((cc * T, rr * T, (cc + 1) * T, (rr + 1) * T)); kit.approved.add(f"{n}_{rr}_{cc}")
c = BM.compile_map(th, kit, check_interiors=True)
img = Image.fromarray(np.asarray(c.below)).convert("RGBA"); img.alpha_composite(Image.fromarray(np.asarray(c.above)).convert("RGBA"))
# NPCs: frame 0 of each field sheet's down row (native 48x96), feet on the cell
R = Path("/Users/wlmmoor/personal/ff-game/assets-src/gen/approved")
sheets = {s: Image.open(R / s / "field.png").convert("RGBA").crop((0, 0, 48, 96)) for s in ("dragon_guard", "dragon_elder", "dragon_youth")}
for n in src["npcs"]:
    sp = sheets.get(n["sprite"]) or (sheets["dragon_elder"] if n["sprite"] == "garland_npc" else None)
    if sp: img.alpha_composite(sp, (n["x"] * T, (n["y"] - 1) * T))
img.save("/tmp/cd-p/mock_full.png")
small = img.resize((img.width // 3, img.height // 3), Image.LANCZOS); small.save(OUT / "mock_cardia_deep_small.png")
print("themed compile OK", img.size)
