"""Cornelia redo, step 1: the keep alone (15 x 14), symmetric, flat side walls where the wings butt on."""
import json, sys
from pathlib import Path
from PIL import Image
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2]]
exec(Path(__file__).with_name("build_castle_jobs.py").read_text().split("def elfheim")[0])
p = OUT / "cornelia-keep"; p.mkdir(parents=True, exist_ok=True)
crop("cornelia", 23, 5, 37, 18, [(23, 5, 15, 14, (0, 200, 255)), (23, 10, 15, 9, (80, 255, 80))], door=(30, 18)).save(p / "current_keep.png")
Image.open(UA / "cornelia-houses-a.png").save(p / "style_anchor.png")
Image.open(sys.argv[2] + "/elfheim-castle/result/" + next(Path(sys.argv[2] + "/elfheim-castle/result").glob("*.png")).name).save(p / "format_reference.png")
(p / "prompt.txt").write_text(f"""Attached are current_keep.png (the current keep of Cornelia Castle in my 16-bit pixel-art JRPG: a screenshot from the game with the tile grid, its footprint framed in blue and its gate tile in yellow; the green frame marks the rows where the castle's two wings will butt against its left and right sides), style_anchor.png (Cornelia's houses you already redesigned for me; THIS is the palette, materials and style to match) and format_reference.png (another town's castle you drew for me: match ONLY its format, scale, level of detail and grandeur; NOT its elven style or colours).

The current keep is a plain placeholder built from shared tiles: DESIGN IT FRESH as the great central keep of Cornelia Castle, the king's seat and the grandest building of the realm, in Cornelia's warm classic medieval royal style (pale cream ashlar limestone, a darker fieldstone plinth, steep red clay tile roofs and red conical turret caps, gold finials, crenellated parapets, tall leaded windows, royal blue banners with a gold crown, an oak double gate with iron straps under a carved stone arch, short stone steps). A high central tower with a red spire and a royal flag over the gate, two round turrets with red conical caps at the front corners, a crenellated front parapet.

STRICTLY LEFT-RIGHT SYMMETRIC about its middle column (tile 8): the left half and the right half are mirror images, detail for detail. A standalone building: nothing continues past its left or right edge.
Footprint: 15 tiles wide x 14 tiles tall (720 x 672 px). The top 4 rows are only the central tower and its spire (tiles 5 to 11 from the left); the keep's top corners beside the tower stay magenta. The keep's main mass fills the footprint's full width from row 5 down; its far left and far right columns are plain flat vertical stone walls (the corner turrets stand just inside them), because the wings will join there. GATE: the yellow-framed tile, the bottom row, tile 8 from the left: the gate exactly there, one tile wide, opening onto the bottom edge.

Layout: ONE canvas of exactly 768 x 720 pixels: the keep drawn at exactly 720 x 672 px (no scaling), a 24 px empty magenta margin on every side, so its bottom edge is on the canvas's row 695 and its left edge on column 24.

{STYLE}
""")
(p / "layout.json").write_text(json.dumps({"canvas": [768, 720], "pieces": [{"id": "cor_castle_keep", "cells": [15, 14], "at": [24, 24], "door": 7}]}, indent=1) + "\n")
print("ok")
