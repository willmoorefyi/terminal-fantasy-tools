import sys
sys.path.insert(0, "/tmp/cd-p/_tools")
from pathlib import Path
from PIL import Image
import cut as K
R = Path.home() / "temp/ff-game/cardia/raw"; O = Path.home() / "temp/ff-game/cardia/cut"
raw = lambda r: Image.open(R / f"{r}.png")
out = {}
w = raw("cd_wall2"); W, H = w.size
out["drg_wall_face_96"] = K.seamless(w.crop((0, int(H * 0.10), W, H)), 96, 16)
f = raw("cd_floor"); out["drg_floor_96"] = K.seamless(f, 96, 16)
SPR = {"drg_statue": ("cd_statue", (1, 2)), "drg_statue_big": ("cd_statue", (2, 2)), "drg_pillar": ("cd_pillar2", (1, 2)),
       "drg_pillar_slim": ("cd_pillar", (1, 2)), "drg_arch": ("cd_arch", (4, 3)), "drg_throne": ("cd_throne", (3, 3)),
       "drg_hoard": ("cd_hoard", (2, 2)), "drg_nest": ("cd_nest", (2, 2)), "drg_brazier": ("cd_brazier", (1, 2)),
       "drg_perch": ("cd_perch", (1, 2))}
for n, (r, cells) in SPR.items():
    try:
        out[n] = K.sprite(raw(r), cells)
    except Exception as e:
        print(n, "FAILED", e)
for n, im in out.items():
    im.save(O / f"{n}.png"); K.x2(im).save(O / f"{n}_x2.png"); print(n, im.size)
