"""Cornelia redo, variant B: the castle kit on one canvas, each mass a separate piece with designed join faces."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw
exec(Path(__file__).with_name("build_castle_jobs.py").read_text().split("def elfheim")[0])
job = sys.argv[3] if len(sys.argv) > 3 else "cornelia-kit"
p = OUT / job; p.mkdir(parents=True, exist_ok=True)
crop("cornelia", 10, 5, 37, 18, [(10, 7, 3, 12, (255, 80, 80)), (13, 10, 10, 9, (80, 255, 80)),
                                 (23, 5, 15, 14, (0, 200, 255))], door=(30, 18)).save(p / "current_castle.png")
Image.open(UA / "cornelia-houses-a.png").save(p / "style_anchor.png")
Image.open(next((OUT / "elfheim-castle/result").glob("*.png"))).save(p / "format_reference.png")
# the layout guide: the canvas with each piece's footprint as a filled grey box, gaps magenta
CW, CH = 1440, 720
PIECES = [("cor_castle_tower", 3, 12, 24, (200, 90, 90)), ("cor_castle_wing", 10, 9, 192, (90, 200, 90)),
          ("cor_castle_keep", 15, 14, 696, (90, 160, 220))]
g = Image.new("RGB", (CW, CH), (255, 0, 255)); d = ImageDraw.Draw(g)
for _, w, h, x, col in PIECES:
    d.rectangle([x, CH - 24 - h * T, x + w * T - 1, CH - 25], fill=col)
d.rectangle([696, 24, 696 + 4 * T - 1, 24 + 4 * T - 1], fill=(255, 0, 255))
d.rectangle([696 + 11 * T, 24, 696 + 15 * T - 1, 24 + 4 * T - 1], fill=(255, 0, 255))
d.rectangle([696 + 7 * T, CH - 24 - T, 696 + 8 * T - 1, CH - 25], fill=(255, 230, 0))
g.save(p / "layout_guide.png")
(p / "prompt.txt").write_text(f"""Attached are current_castle.png (the west half of Cornelia Castle in my 16-bit pixel-art JRPG: a screenshot from the game with the tile grid; its three parts framed in colour: the west end tower red, the west wing green, the central keep blue; the gate tile yellow), layout_guide.png (the exact canvas you will draw on: each part's footprint as a filled box, red = tower, green = wing, blue = keep, the gate tile yellow; the magenta between them stays empty), style_anchor.png (Cornelia's houses you already redesigned for me; THIS is the palette, materials and style to match) and format_reference.png (another town's castle you drew for me: match ONLY its format, scale, level of detail and grandeur; NOT its elven style or colours).

The current castle is a plain placeholder built from shared tiles: DESIGN IT FRESH as Cornelia Castle, the king's seat and the grandest building of the realm, in Cornelia's warm classic medieval royal style (pale cream ashlar limestone, a darker fieldstone plinth, steep red clay tile roofs and red conical caps, gold finials, crenellated parapets, tall leaded windows, royal blue banners with a gold crown, an oak double gate with iron straps under a carved stone arch).

The game assembles the castle from these parts like building blocks, left to right: west tower, west wing, keep, east wing, east tower (the east wing and tower are the west ones mirrored). So draw each part as its OWN SEPARATE, COMPLETE piece, filling its box in layout_guide.png exactly, with magenta between the pieces, and make them join cleanly:
- Every part is a simple, clearly separate architectural block with straight vertical side edges: no roof, eave, banner, flag, turret or ornament sticks out past its box's left or right edge, and nothing runs on as if it continued.
- The wing's two ends are plain flat vertical stone end walls, top to bottom: there it butts against the tower and the keep. The keep's far left and far right columns are plain flat vertical stone walls from its main roof down (the wing butts on there). The tower is a complete tower on its own.
- Shared lines so the joins line up: on every part, the stone plinth is the bottom 24 px, and the crenellated front parapet's top edge is exactly 144 px (3 tiles) above the bottom edge, running straight across the full width of the wing and of the keep.
- The keep is STRICTLY LEFT-RIGHT SYMMETRIC about its middle column, detail for detail.

The parts:
1. WEST END TOWER (red, left): a tall round corner tower, a crenellated ring and a tall red conical cap with a gold finial, arrow slits. Footprint: 3 tiles wide x 12 tiles tall (144 x 576 px), canvas columns 24-167.
2. WEST WING (green, middle): a long hall wing: a steep red tiled roof with a straight horizontal ridge and dormers, a cream stone wall with tall windows, the crenellated parapet in front with banners. Footprint: 10 tiles wide x 9 tiles tall (480 x 432 px), canvas columns 192-671.
3. KEEP (blue, right): the great central keep, the tallest and grandest: a high central tower with a red spire and a royal flag over the gate, two round turrets with red conical caps at its front corners, tall windows, the royal gate. Footprint: 15 tiles wide x 14 tiles tall (720 x 672 px), canvas columns 696-1415. Its top 4 rows are only the central tower and spire (tiles 5 to 11 from the left); the top corners beside it stay magenta. GATE: the yellow tile, the bottom row, tile 8 from the left: the gate exactly there, one tile wide, opening onto the bottom edge.

Layout: ONE canvas of exactly {CW} x {CH} pixels, exactly as layout_guide.png: each part drawn at exactly its footprint's pixel size (no scaling), all bottom edges on the canvas's row {CH - 25}.

{STYLE.replace("the castle one connected piece", "each part one connected piece")}
""")
(p / "layout.json").write_text(json.dumps({"canvas": [CW, CH], "pieces": [
    {"id": n, "cells": [w, h], "at": [x, CH - 24 - h * T]} for n, w, h, x, _ in PIECES]}, indent=1) + "\n")
print("ok")
