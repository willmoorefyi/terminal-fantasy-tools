"""LM4 review sheets: python3 -I run_sheet.py [items]  (00_lm4.png only with no args)"""
import sys, os; sys.path.insert(0, '/tmp/lm4')
import mk4
D = os.path.expanduser('~/temp/ff-game/lm4')
R = dict(rim=4)
P = dict(fill=0.95)
B = dict(rim=4, pocket=9)
def u(n, s, v='a'): return f'{n}_ultra_{v}_{s}'
# item: (size, note, [(tag, cut, pix, nobg, post)])  first = pick
SPEC = {
 'town_melmond': ((4, 3), "proposed 4x3 (x 38-41, y 111-113): ICON grows 1 column west; door (41,112) stays, gate (42,112) east", [
    (u('town_melmond', 1), R, dict(fill=0.97, apron=0.12), False, None),
    (u('town_melmond', 3), R, dict(fill=0.97, apron=0.12), False, None),
    (u('town_melmond', 2), B, dict(fill=0.97, apron=0.12), False, None)]),
 'town_onrac': ((5, 3), "proposed 5x3 (x 26-30, y 36-38): ICON grows 1 column each side; door (28,38) bottom centre, gate (28,39)", [
    (u('town_onrac', 2), R, dict(fill=0.97), False, None),
    (u('town_onrac', 1), R, dict(fill=0.97), False, None),
    (u('town_onrac', 3), B, dict(fill=0.97), False, None)]),
 'brig': ((4, 3), "Pravoka's brig, proposed 4x3 at (34,35) under the pier (now buried_hull 3x2 at (35,35))", 'BRIG'),
 'fishing_boat': ((3, 2), "Onrac's fishing boat, 3x2 at (14,37) as now", [
    (u('fishing_boat', 3), R, P, False, None), (u('fishing_boat', 2), R, P, False, None), (u('fishing_boat', 1), R, P, False, None)]),
 'submarine': ((4, 2), "Onrac's submarine, proposed 4x2 at (39,26) in the 6-wide basin (now 3x2)", 'SUB'),
 'bell_tower': ((2, 3), "Onrac's bell tower, 2x3 at (27,17) as now (drop style stone)", [
    (u('bell_tower', 2), R, {}, False, None), (u('bell_tower', 3), R, {}, False, None), (u('bell_tower', 1), R, {}, False, None)]),
 'lighthouse': ((2, 3), "Pravoka's lighthouse, 2x3 (overworld (138,98) and town (41,10)); now the generic tower", [
    (u('lighthouse', 3), R, dict(apron=0.1), False, None), (u('lighthouse', 1), R, dict(apron=0.1), False, None),
    (u('lighthouse', 2), R, dict(apron=0.1), False, None)]),
 'mirage_tower': ((2, 3), "the Mirage Tower, 2x3 at (131,34), door (132,36); now the generic tower", [
    (u('mirage_tower', 1), R, dict(apron=0.1), False, None), (u('mirage_tower', 3), R, dict(apron=0.1), False, None),
    (u('mirage_tower', 2), R, dict(apron=0.1), False, None)]),
 'standing_stones': ((2, 2), "the Circle of Sages islet (159,123), 2x2; now the Greek shrine", [
    (u('standing_stones', 1), R, dict(apron=0.2), False, None), (u('standing_stones', 3), R, dict(apron=0.2), False, None),
    (u('standing_stones', 2), R, dict(apron=0.2), False, None)]),
 'lufenia': ((4, 2), "Lufenia's world icon, 4x2 at (150,44) replacing the two dome decos; door (152,45)", [
    (u('lufenia', 3), R, dict(fill=0.97, apron=0.1), False, None), (u('lufenia', 1), R, dict(fill=0.97, apron=0.1), False, None),
    (u('lufenia', 2), R, dict(fill=0.97, apron=0.1), False, None)]),
 'hermit_hut': ((2, 2), "the hermit's hut (118,38), 2x2; now the caravan tent", [
    (u('hermit_hut', 3), R, dict(apron=0.15), False, None), (u('hermit_hut', 1), R, dict(apron=0.15), False, None),
    (u('hermit_hut', 2), R, dict(apron=0.15), False, None)]),
}
PICKS = {}
def cands(n):
    size, note, c = SPEC[n]
    if isinstance(c, str): c = PICKS[c]
    return note, [mk4.make(n, t, size, cut=cu, pix=px, nobg=nb, post=po) for t, cu, px, nb, po in c]
if __name__ == '__main__':
    import extra  # noqa: F401  (fills PICKS and the late items)
    names = sys.argv[1:]
    blocks = []
    for n in (names or list(SPEC)):
        note, cs = cands(n); b = mk4.block(n, cs, note)
        print(n, mk4.stack([b], f'{D}/{n}.png'), flush=True); blocks.append(b)
    if not names:
        print('00', mk4.stack(blocks, f'{D}/00_lm4.png', maxw=3600))
