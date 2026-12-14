"""LM5 icon review rows: python3 -I icons.py"""
import sys, os; sys.path.insert(0, '/tmp/lm5')
import mk5
D = os.path.expanduser('~/temp/ff-game/lm5')
def u(n, s, v='a'): return f'{n}_ultra_{v}_{s}'
K = dict(rim=4, sea_y=0.6)
SPEC = {
 'western_keep': ((2, 3), "proposed 2x3 (x 59-60, y 122-124; now castle_icon 2x2 at (59,123)): grows 1 row north into the rock by the watchtower; door (60,124) bottom right, anchor elf_keep (60,125) and the road unchanged; the moat x 61 untouched", [
    (u('western_keep', 3), K, dict(apron=0.12), False, None),
    (u('western_keep', 2), K, dict(apron=0.12), False, None),
    (u('western_keep', 1), dict(rim=4, sea_y=0.55), dict(apron=0.12), False, None)]),
 'citadel': ((3, 3), "proposed 3x3 (x 74-76, y 25-27; now castle_icon 2x2 at (74,26)): grows 1 row north into the crag and 1 column east; door (75,27) bottom centre, anchor ord_citadel (75,28) unchanged; the east broken pillar moves 1 east to (77,26)", [
    (u('citadel', 2), dict(rim=4), dict(fill=0.97, apron=0.1), False, None),
    (u('citadel', 1), dict(rim=4), dict(fill=0.97, apron=0.1), False, None),
    (u('citadel', 3), dict(rim=4), dict(fill=0.97, apron=0.1), False, None)]),
}
if __name__ == '__main__':
    blocks = []
    for n, (size, note, c) in SPEC.items():
        cs = [mk5.make(n, t, size, cut=cu, pix=px, nobg=nb, post=po) for t, cu, px, nb, po in c]
        b = mk5.block(n, cs, note); print(n, mk5.stack([b], f'{D}/{n}.png'), flush=True); blocks.append(b)
    print('00', mk5.stack(blocks, f'{D}/00_lm5.png', maxw=3600))
