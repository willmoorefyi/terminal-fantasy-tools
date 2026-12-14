"""CD-N review: build candidate `cells` specs with the worktree's npc_field_cut / npc_field_edit; x2 sheets."""
import sys, json
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/.claude/worktrees/cd/assets-src')
from PIL import Image, ImageDraw
from gen import npc_field_cut as C, npc_field_edit as E
sys.path.insert(0, '/tmp/cd/npc')
from cdspec import CANDS
APP = '/Users/wlmmoor/personal/ff-game/.claude/worktrees/cd/assets-src/gen/approved'
def sheet_of(spec): return E.build(C, spec)[1]
def appr(c): return Image.open(f'{APP}/{c}/field.png').convert('RGBA')
def show(ims, labels, bg=(70, 100, 70)):
    w = sum(i.width + 8 for i in ims); o = Image.new('RGB', (w, max(i.height for i in ims) + 14), bg)
    d = ImageDraw.Draw(o); x = 0
    for im, l in zip(ims, labels):
        o.paste(im, (x, 14), im); d.text((x + 2, 1), l, fill='white'); x += im.width + 8
    return o
out = []
for name in (sys.argv[1:] or CANDS):
    sh = sheet_of(CANDS[name])
    out.append((name, sh))
    sh.save(f'/tmp/cd/npc/{name}_field.png')
ims = [appr('warrior'), appr('dragon_guard'), appr('dragon_elder'), appr('dragon_youth')] + [s for _n, s in out]
lab = ['warrior', 'guard', 'elder', 'youth'] + [n for n, _s in out]
big = show(ims, lab); big = big.resize((big.width * 2, big.height * 2), Image.NEAREST)
big.save('/tmp/cd/npc/review.png'); print(big.size)
import numpy as np
for n, s in out:
    a = np.asarray(s)[..., 3] > 0
    print(n, [int(np.ptp(np.where(a[r*96:(r+1)*96, c*48:(c+1)*48].any(1))[0]) + 1) for r in range(3) for c in range(3)])
