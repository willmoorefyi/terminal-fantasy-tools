"""Cornelia redo, variant C (user design 2026-12-08): a new keep and end tower drawn OVERSIZED with transparent sides,
placed by the game ON TOP of the existing wing (kit2's), so their flared turrets overlap the wing's ends."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the tools repo root: python3 -I leaves it off sys.path
import tfconfig  # noqa: E402  (TF_GAME_REPO, TF_WIP_DIR)
T = 48
CAS = tfconfig.packs("castles")   # the castle job folders, each with its fetched render in result/
p = CAS / "cornelia-overlay"; p.mkdir(parents=True, exist_ok=True)
raw = Image.open(next((CAS / "cornelia-kit2/result").glob("*.png"))).convert("RGB")
raw.save(p / "previous_render.png")
Image.open(CAS / "components/assembled_original.png").save(p / "previous_assembled.png")
Image.open(tfconfig.GAME_REPO / "assets-src/gen/user_art/setpieces/cornelia-houses-a.png").save(p / "style_anchor.png")
CW, CH, BOT = 1152, 720, 695
TOWER = (24, 5, 12)    # art box x, cells wide (3 footprint + 1 overhang each side), cells tall
KEEP = (312, 17, 14)   # 15 footprint + 1 overhang each side
def boxes(d, x, w, h, fill, light):
    top = BOT + 1 - h * T
    d.rectangle([x, top, x + w * T - 1, BOT], fill=light)                 # the overhang zone (may be drawn on)
    d.rectangle([x + T, top, x + (w - 1) * T - 1, BOT], fill=fill)        # the footprint
g = Image.new("RGB", (CW, CH), (255, 0, 255)); d = ImageDraw.Draw(g)
boxes(d, TOWER[0], TOWER[1], TOWER[2], (200, 90, 90), (240, 180, 180))
boxes(d, KEEP[0], KEEP[1], KEEP[2], (90, 160, 220), (180, 215, 245))
kx0 = KEEP[0] + T
d.rectangle([kx0 + 7 * T, BOT + 1 - T, kx0 + 8 * T - 1, BOT], fill=(255, 230, 0))     # the gate tile
ridge = BOT + 1 - 9 * T                                                                # the wing's ridge line
for x0, x1 in ((TOWER[0], TOWER[0] + TOWER[1] * T), (KEEP[0], KEEP[0] + KEEP[1] * T)):
    for x in range(x0, x1, 12):
        d.line([x, ridge, x + 6, ridge], fill=(0, 140, 0), width=3)
g.save(p / "layout_guide.png")
# how the game assembles them: the existing wing, with the new pieces' boxes over its ends
wing = raw.crop((192, 264, 672, 696)); A = Image.new("RGB", (TOWER[1] * T + 10 * T - 2 * T + KEEP[1] * T, CH), (255, 0, 255))
ax_t, ax_w, ax_k = 0, 3 * T + T, 3 * T + T + 10 * T - T        # tower art at 0 (footprint from 48), wing from 192
A.paste(wing, (ax_w, BOT + 1 - 9 * T)); da = ImageDraw.Draw(A)
def old(x0, y0, w, h, at):                       # the previous piece, in its footprint (magenta kept transparent)
    c = raw.crop((x0, y0, x0 + w * T, y0 + h * T)).convert("RGBA"); px = c.load()
    for j in range(c.height):
        for i in range(c.width):
            q = px[i, j]
            if q[0] > 180 and q[2] > 180 and q[1] < 90: px[i, j] = (0, 0, 0, 0)
    A.paste(c, (at, BOT + 1 - h * T), c)
old(24, 120, 3, 12, ax_t + T); old(696, 24, 15, 14, ax_k + T)
def frame(x, w, h, col):
    top = BOT + 1 - h * T
    da.rectangle([x, top, x + w * T - 1, BOT], outline=col, width=3)
    da.rectangle([x + T, top, x + (w - 1) * T - 1, BOT], outline=col, width=1)
frame(ax_t, TOWER[1], TOWER[2], (230, 40, 40)); frame(ax_k, KEEP[1], KEEP[2], (40, 120, 230))
A.save(p / "assembly_guide.png")
(p / "prompt.txt").write_text(f"""Attached are previous_render.png (the Cornelia Castle parts you drew for me: an end tower, a wing and the central keep), previous_assembled.png (those parts placed side by side in my game: west tower, west wing, keep, east wing, east tower), layout_guide.png (the exact canvas for this job), assembly_guide.png (how the game will now assemble the castle: the approved wing, with the previous tower and keep in their footprints; the thick red and blue frames are the new pieces' art boxes, the thin lines inside them their footprints, so the strips between are where the new towers overlap the wing) and style_anchor.png (Cornelia's houses: the palette and style).

The WING in previous_render.png is approved and stays exactly as it is: do NOT draw it again. The problem is where the wing meets the keep and the end tower: real towers flare out at their battlements and caps, so a tower squeezed into a straight column next to the wing looks wrong.

The fix: draw a new KEEP and a new END TOWER, each a little OVERSIZED, with transparent (magenta) sides. The game draws them ON TOP of the wing, overlapping its ends, so their round towers stand in front of the wing roof as they would on a real castle seen from this angle (the wing's cut-off end simply disappears behind them).

Keep the same design as previous_render.png (the same materials, colours, windows, dormers, banners, lanterns, gate, spire, flag, conical caps, finials and pixel-art style). Change only the towers as described:

1. END TOWER (red in layout_guide.png): its art box is 240 x 576 px (5 tiles x 12 tiles). The dark red middle (144 px, 3 tiles) is its footprint: from the ground up the round tower body fills exactly that width. The light red strip on each side (48 px) is for overhang only: the crenellated battlement ring is corbelled out wider than the body and the red conical cap's eave flares out wider still, both reaching into the light strips (up to about 24-36 px past the body on each side). Everything in the light strips that is not the battlement ring or the cap stays magenta. The ring sits just above the dashed green line (the wing's roof ridge), so the cap and battlements stand clear above the wing roof.
2. KEEP (blue): its art box is 816 x 672 px (17 tiles x 14 tiles). The darker blue middle (720 px, 15 tiles) is its footprint: the keep itself, as before. Its two front corner turrets are now full round turrets centred ON the footprint's left and right edges, so each turret is half inside the footprint and half in the light blue strip (48 px) beside it, standing in front of the wing's end. Each turret: a round stone body about 64-72 px wide from the ground up, a corbelled crenellated ring that flares out a little wider, then a red conical cap with a gold finial whose eave flares wider again (within the light strip). The ring sits above the dashed green line (the wing's ridge), so the whole wing roof meets the turret's body, never its cap or battlements. In the light strips, everything that is not the turret stays magenta: the wing must show through there. Strictly left-right symmetric about the middle column. The gate: the yellow tile (bottom row, 8th tile of the footprint), one tile wide, opening onto the bottom edge.
3. Shared lines, as before: the stone plinth is the bottom 24 px; the crenellated front parapet's top edge is exactly 144 px above the bottom edge.

Layout: ONE canvas of exactly {CW} x {CH} pixels, exactly as layout_guide.png: the tower's art box at columns {TOWER[0]}-{TOWER[0] + TOWER[1] * T - 1}, the keep's at columns {KEEP[0]}-{KEEP[0] + KEEP[1] * T - 1}, both bottom edges on row {BOT}, each drawn at exactly its pixel size (no scaling), magenta everywhere else.

Style: as previous_render.png and style_anchor.png: 16-bit SNES JRPG town-map buildings, three-quarter top-down view, light from the top left, a crisp dark outline, cel shading with a limited palette, true single-pixel detail (no blur, no anti-aliasing, no soft gradients). One flat pure magenta #FF00FF background everywhere outside the two pieces (including their side strips wherever no tower is drawn), no ground, no grass, no wing, no cast shadow, no text, no labels, no grid lines, no coloured frames, no dashed lines; each piece one connected piece; no magenta or hot pink in the castle.
""")
(p / "layout.json").write_text(json.dumps({"canvas": [CW, CH], "pieces": [
    {"id": "cor_castle_tower", "cells": [TOWER[1], TOWER[2]], "at": [TOWER[0], BOT + 1 - TOWER[2] * T], "overhang": [1, 1]},
    {"id": "cor_castle_keep", "cells": [KEEP[1], KEEP[2]], "at": [KEEP[0], BOT + 1 - KEEP[2] * T], "overhang": [1, 1]}]}, indent=1) + "\n")
print("ok", p)
