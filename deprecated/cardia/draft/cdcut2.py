import sys
sys.path.insert(0, "/tmp/cd-p/_tools"); sys.path.insert(0, "/Users/wlmmoor/personal/ff-game/assets-src")
from pathlib import Path
import numpy as np
from PIL import Image
import cut as K
from gen.pixelize import flood_bg
R = Path.home() / "temp/ff-game/cardia/raw"; O = Path.home() / "temp/ff-game/cardia/cut"
def whiten(im, tol, passes=3):
    a = np.asarray(im.convert("RGB")).copy()
    for _ in range(passes):           # each pass floods the current border colour (two-tone backgrounds)
        bg = flood_bg(a, tol); a[bg] = 255
    return Image.fromarray(a)
for n, r, cells, tol in [("drg_pillar", "cd_pillar2", (1, 2), 30), ("drg_hoard", "cd_hoard", (2, 2), 46)]:
    src = whiten(Image.open(R / f"{r}.png"), tol)
    im = K.sprite(src, cells, cut={"tol": tol})
    im.save(O / f"{n}.png"); K.x2(im).save(O / f"{n}_x2.png"); print(n, im.size)
