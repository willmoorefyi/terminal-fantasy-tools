"""The tracked Cornelia Castle render (variant C, 2026-12-08): the cornelia-overlay render's end tower and keep
(oversized art boxes, overhang one cell each side) and the kit2 render's wing (its magenta streak on the roof's top
course filled from the course above / below), on one canvas at the boxes setpiece_user.BOXED reads."""
import sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the tools repo root: python3 -I leaves it off sys.path
import tfconfig  # noqa: E402  (TF_GAME_REPO, TF_WIP_DIR)
CAS = tfconfig.packs("castles")   # the castle job folders, each with its fetched render in result/
ov = Image.open(next((CAS / "cornelia-overlay2/result").glob("*.png"))).convert("RGB")
k2 = Image.open(next((CAS / "cornelia-kit2/result").glob("*.png"))).convert("RGB")
wing = k2.crop((192, 264, 672, 696)); w = wing.load(); s = k2.load()
mg = lambda q: q[0] > 180 and q[2] > 180 and q[1] < 90
for y in (270, 271):
    for x in range(480):
        if mg(w[x, y - 264]):
            w[x, y - 264] = s[192 + x, 269 if y == 270 else 272]
out = Image.new("RGB", (1680, 720), (255, 0, 255))
out.paste(ov.crop((0, 0, 1152, 720)), (0, 0))
out.paste(wing, (1176, 264))
out.save(sys.argv[1])
print("wrote", sys.argv[1])
