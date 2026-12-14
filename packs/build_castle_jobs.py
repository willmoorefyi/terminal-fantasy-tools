"""Build the ChatGPT "design fresh" jobs for the bespoke castles (pass castles).
    python3 -I build_castle_jobs.py <repo> <out_dir>
Elfheim: its castle front (facade north_gate, 15 x 10) on one canvas. Cornelia: the west end tower, west wing and
the keep drawn as ONE connected composition (28 x 14 cells); the east wing and tower are its mirror."""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the tools repo root: python3 -I leaves it off sys.path
import tfconfig  # noqa: E402  (TF_GAME_REPO, TF_WIP_DIR)
REPO, OUT = Path(sys.argv[1]), Path(sys.argv[2])
T = 48
UA = REPO / "assets-src/gen/user_art/setpieces"

def crop(town, x0, y0, x1, y1, boxes, door=None):
    tmp = str(tfconfig.tmp(f"castle_{town}.png"))   # the preview is written and read back here
    subprocess.run([sys.executable, "-I", str(REPO / "assets-src/tools/build_map.py"), "--preview", town, str(x0), str(y0),
                    str(x1), str(y1), tmp], check=True, capture_output=True, cwd=REPO)
    im = Image.open(tmp).convert("RGB"); s = im.width // (x1 - x0 + 1)
    im = im.resize(((x1 - x0 + 1) * T, (y1 - y0 + 1) * T), Image.NEAREST) if s != T else im
    d = ImageDraw.Draw(im)
    for i in range(x1 - x0 + 2): d.line([(i * T, 0), (i * T, im.height)], fill=(255, 255, 255))
    for j in range(y1 - y0 + 2): d.line([(0, j * T), (im.width, j * T)], fill=(255, 255, 255))
    for (bx, by, bw, bh, col) in boxes:            # each mass's footprint, in map cells
        d.rectangle([(bx - x0) * T, (by - y0) * T, (bx - x0 + bw) * T - 1, (by - y0 + bh) * T - 1], outline=col, width=5)
    if door:
        c, r = door[0] - x0, door[1] - y0
        d.rectangle([c * T + 3, r * T + 3, (c + 1) * T - 4, (r + 1) * T - 4], outline=(255, 230, 0), width=5)
    return im

STYLE = """Style: match style_anchor.png exactly (the same scale, roof angle, outline, palette and level of detail, so the castle and the town look like one place): 16-bit SNES JRPG town-map buildings, three-quarter top-down view, light from the top left, a crisp dark outline, cel shading with a limited palette, true single-pixel detail (no blur, no anti-aliasing, no soft gradients, no painted or 3D look). One flat pure magenta #FF00FF background everywhere outside the castle, no ground, no grass, no water, no moat, no cast shadow, no text or letters, no labels, no numbers, no grid lines, no coloured frames, no frame; the castle one connected piece; do not use magenta or hot pink in the castle."""

def elfheim():
    p = OUT / "elfheim-castle"; p.mkdir(parents=True, exist_ok=True)
    crop("elfheim", 18, 3, 32, 12, [(18, 3, 15, 10, (0, 200, 255))], door=(25, 12)).save(p / "current_castle.png")
    Image.open(UA / "elfheim-houses-a.png").save(p / "style_anchor.png")
    Image.open(REPO / "docs/art/town_themes/elfheim/concept_elf_board.png").convert("RGB").save(p / "board_elfheim.png")
    (p / "prompt.txt").write_text(f"""Attached are current_castle.png (the current front of the royal castle of Elfheim in my 16-bit pixel-art JRPG: a screenshot from the game with the tile grid, its footprint framed in blue and its gate tile in yellow), style_anchor.png (Elfheim's houses you already redesigned for me; THIS is the style to match) and board_elfheim.png (Elfheim's concept board, for the feel only).

The current castle is a plain placeholder built from shared tiles: DESIGN IT FRESH as the elven king's castle, the grandest building of Elfheim, in Elfheim's elven moonstone style (pale moonstone walls with ivy at the corners, swept bell-curved verdigris copper roofs with leaf shingles, upturned eaves and silver finials, pointed leaf-arch stained-glass windows in violet and teal, lantern-flowers; the forest grown into the castle). A tall central hall with a slender spired tower above the gate, two flanking round turrets with conical verdigris caps, a crenellated moonstone curtain front, banners with a silver leaf emblem, a great round-topped moon gate of silver-banded pale wood with short steps. Use my reference only for the footprint and the gate tile.

Footprint: 15 tiles wide x 10 tiles tall (720 x 480 px). GATE: the yellow-framed tile, the bottom row, tile 8 from the left (the middle): the castle's gate exactly there, one tile wide, opening onto the bottom edge. The top row may be mostly roof peaks and spires; the whole castle stays inside the footprint.

Layout: ONE canvas of exactly 768 x 528 pixels: the castle drawn at exactly 720 x 480 px (no scaling), a 24 px empty magenta margin on every side, so its bottom edge is on the canvas's row 503 and its left edge on column 24.

{STYLE}
""")
    (p / "layout.json").write_text(json.dumps({"canvas": [768, 528], "pieces": [
        {"id": "elf_castle", "cells": [15, 10], "at": [24, 24], "door": 7}]}, indent=1) + "\n")

def cornelia():
    p = OUT / "cornelia-castle"; p.mkdir(parents=True, exist_ok=True)
    # x 10..37, y 5..18: the west end tower (10, 7, 3x12), the west wing (13, 10, 10x9), the keep (23, 5, 15x14)
    crop("cornelia", 10, 5, 37, 18, [(10, 7, 3, 12, (255, 80, 80)), (13, 10, 10, 9, (80, 255, 80)),
                                     (23, 5, 15, 14, (0, 200, 255))], door=(30, 18)).save(p / "current_castle.png")
    full = Image.open(UA / "cornelia-houses-a.png"); full.save(p / "style_anchor.png")
    Image.open(REPO / "docs/art/town_themes/cornelia/concept_cor_board.png").convert("RGB").save(p / "board_cornelia.png")
    (p / "prompt.txt").write_text(f"""Attached are current_castle.png (the west half of Cornelia Castle in my 16-bit pixel-art JRPG: a screenshot from the game with the tile grid; the castle's three masses framed in colour: the west end tower in red, the west wing in green, the central keep in blue; the keep's gate tile in yellow), style_anchor.png (Cornelia's houses you already redesigned for me; THIS is the style to match) and board_cornelia.png (Cornelia's concept board, for the feel only).

The current castle is a plain placeholder built from shared tiles: DESIGN IT FRESH as Cornelia Castle, the king's seat and the grandest building of the realm, in Cornelia's warm classic medieval royal style (pale cream ashlar limestone, a darker fieldstone plinth, steep red clay tile roofs and red conical tower caps, gold finials, crenellated parapets, tall leaded windows, royal blue banners with a gold crown, an oak gate with iron straps under a carved stone arch). Use my reference only for each mass's footprint and the gate tile. The game shows the east half as the mirror image of this west half, so the keep must be left-right symmetric about its middle column, and design the wing and tower to look right mirrored too.

Draw the three masses as ONE connected castle, left to right, all standing on the same bottom row:
1. the WEST END TOWER (red frame): a tall round or square corner tower with a conical red cap and a gold finial, arrow slits and a crenellated ring. Footprint: 3 tiles wide x 12 tiles tall (144 x 576 px), the canvas's columns 24-167.
2. the WEST WING (green frame): a long hall wing, a crenellated curtain wall in front with banners, a steep red roof with dormers behind, joining the tower on its left and the keep on its right. Footprint: 10 tiles wide x 9 tiles tall (480 x 432 px), columns 168-647.
3. the KEEP (blue frame): the great central keep, the tallest and grandest: a high central tower with a red spire and a flag over the gate, two smaller turrets at its front corners, tall windows, and the royal gate. Footprint: 15 tiles wide x 14 tiles tall (720 x 672 px), columns 648-1367. Its top 4 rows are only the central tower (tiles 5 to 11 from the left); the keep's top corners above its main roof stay magenta. GATE: the yellow-framed tile, the bottom row, tile 8 from the left (the middle): the gate exactly there, one tile wide, opening onto the bottom edge.
Each mass stays inside its own footprint: everything above the tower's and the wing's tops and in the keep's top corners is magenta. Where the masses meet, the walls join flush (no gap, no magenta between them).

Layout: ONE canvas of exactly 1392 x 720 pixels: the castle drawn at exactly 1344 x 672 px (no scaling), a 24 px empty magenta margin on every side, so its bottom edge is on the canvas's row 695 and its left edge on column 24.

{STYLE}
""")
    (p / "layout.json").write_text(json.dumps({"canvas": [1392, 720], "pieces": [
        {"id": "cor_castle_tower", "cells": [3, 12], "at": [24, 120]},
        {"id": "cor_castle_wing", "cells": [10, 9], "at": [168, 264]},
        {"id": "cor_castle_keep", "cells": [15, 14], "at": [648, 24], "door": 7,
         "open": [[i, j] for j in (1, 2, 3) for i in (*range(4), *range(11, 15))]}]}, indent=1) + "\n")

elfheim(); cornelia(); print("ok")
