"""Cornelia Castle (cornelia-kit2), the keep / wing joins (user idea 2026-12-08, rev 2).
The keep's edge turret (axis x 718: the finial tip; shaft outline at 742) stands at the keep box's edge, and the wing
roof runs up to it. On its inner side the keep's lower roof (rows 324-354) meets the cone's eave; here that skirt is
mirrored about the turret's axis onto the outer side, over the wing roof, ending in a drawn hip edge, and the
shaft's two clipped outline columns are restored. Nothing right of the shaft (the keep's shadowed wall) is copied,
and no battlement is mirrored (the turret's own is whole). The east wing is the west one flipped
(setpiece_user.MIRROR), so one patch fixes both joins. The render's magenta streak on the wing roof is filled.
usage: patch_cornelia_turrets.py SRC OUT"""
import sys
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB"); o = im.copy(); s, d = im.load(), o.load()
KEEP_X, WING_R = 696, 672        # the keep's left edge, the wing piece's right edge (exclusive), in the render
GAP = KEEP_X - WING_R            # a render x left of the keep -> the wing piece's column
AX2 = 2 * 718                    # mirror: x' = AX2 - x
SK0, SK1 = 324, 354              # the skirt: from the lower roof's top line to the eave line (inclusive)
lum = lambda p: sum(p) / 3

def put(x, y, p):
    if x >= KEEP_X:
        d[x, y] = p
    elif x - GAP < WING_R and y >= 264:
        d[x - GAP, y] = p

def cone_right(y):
    """The cone's right outline on row y: the last dark pixel of the cone's own outline, found from the axis."""
    x = 726
    while x < 746 and lum(s[x, y]) >= 45:
        x += 1
    return x
OUTLINE = s[742, 480]
for y in range(SK0, SK1 + 1):
    c = cone_right(y) if y < 352 else 742
    c0 = cone_right(SK0)
    end = c0 + round((y - SK0) * (768 - c0) / (SK1 - SK0))  # the hip: from the cone at the top line to x 768 at the eave
    if end <= c:
        continue
    for x in range(c + 1, end + 1):
        put(AX2 - x, y, s[x, y])
    put(AX2 - end - 1, y, OUTLINE)                          # the hip's outline
for y in range(352, 412):                                   # the shaft's clipped outline columns (694, 695)
    for x in (741, 742):
        put(AX2 - x, y, s[x, y])
mg = lambda q: q[0] > 180 and q[2] > 180 and q[1] < 90
for y in (270, 271):                                        # the render's magenta streak on the wing roof
    for x in range(192, WING_R):
        if mg(d[x, y]):
            d[x, y] = s[x, 269] if y == 270 else s[x, 272]
o.save(out)
print("wrote", out)
