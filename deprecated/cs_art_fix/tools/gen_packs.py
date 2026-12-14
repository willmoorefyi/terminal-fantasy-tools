"""Scratch generator for ~/temp/ff-game/cs_art_fix (art only; not part of the repo).

  python3 -I ~/temp/ff-game/cs_art_fix/tools/gen_packs.py    # writes packs/<job>/ (guide, references, prompt.txt,
                                                               # layout.json, README.md) for every job

Sprite-sheet jobs follow the CS-2 art pack (cs2_art_pack/guides/layout.json: {title, size, cell_px, boxes}); the
texture jobs follow the CS-2 texture pack (cs2_texture_pack/packs/*/layout.json, read by gen/cs2_tex_cut.py --add).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HOME = Path.home()
sys.path.insert(0, str(HOME / "temp/ff-game/cs2_texture_pack/tools"))
import gen_pack as GP  # noqa: E402

OUT = HOME / "temp/ff-game/cs_art_fix"
REFS = OUT / "refs"
WT = HOME / "personal/ff-game/.claude/worktrees/cs-2-fix2/assets-src/gen"
CS1 = HOME / "temp/ff-game/cs1_art_pack/renders"
CS2R = HOME / "temp/ff-game/cs2_art_pack/renders"
CS2G = json.loads((HOME / "temp/ff-game/cs2_art_pack/guides/layout.json").read_text())
TEXR = HOME / "temp/ff-game/cs2_texture_pack/renders"
MAG = (255, 0, 255)
font, tag, dashed, arrow = GP.font, GP.tag, GP.dashed, GP.arrow

STYLE = ("Pixel art game assets, SNES 16-bit JRPG style (like Final Fantasy VI), top-down 3/4 field view. 15-bit "
         "colour, flat colour ramps of 3 to 6 steps, no gradients, no blur, no anti-aliasing, hard 1-px dark outlines, "
         "light from the top left. Draw TRUE HAND-MADE PIXEL ART: deliberate hand-placed pixels, a small limited "
         "palette per piece, clean readable shapes and clusters, as a SNES sprite artist would draw it. It must NOT "
         "look like a pixelated photo, a downscaled 3D render or a filtered painting: no noise, no dithering mush, no "
         "soft shading, no photographic texture.")
SHEET = ("Make ONE image, landscape 1536 x 1024, laid out exactly like the attached layout guide: piece N drawn inside "
         "box N, filling its box and matching its shape. Each box is a whole number of game cells (one cell = 48 game "
         "pixels); the thin dashed lines inside a box show the cells. Every piece stands alone on a flat magenta "
         "(#FF00FF) background with clear magenta round it; never use magenta (or pink close to it) inside a piece, "
         "and do not leave magenta showing through gaps inside a piece. Do NOT draw the guide's boxes, dashed lines, "
         "numbers, labels or yellow frames, and no text or letters anywhere.")


def crop_cs2(sheet: str, piece: str) -> Image.Image:
    x, y, w, h = next(b["box"] for b in CS2G[sheet]["boxes"] if b["piece"] == piece)
    return Image.open(CS2R / f"{sheet}.png").convert("RGB").crop((x, y, x + w, y + h))


def board(items: list[tuple[Image.Image, str]], title: str, size=(1536, 1024), bg=(36, 36, 44),
          max_h: int = 760) -> Image.Image:
    """Images side by side (nearest-neighbour scaled to one height budget), each with a caption."""
    out = Image.new("RGB", size, bg)
    d = ImageDraw.Draw(out)
    d.text((24, 16), title, font=font(24, True), fill=(255, 255, 255))
    pad = 28
    avail = size[0] - pad * (len(items) + 1)
    sc = min(avail / sum(i.width for i, _ in items), max_h / max(i.height for i, _ in items))
    x = pad
    for im, cap in items:
        w, h = max(1, int(im.width * sc)), max(1, int(im.height * sc))
        out.paste(im.resize((w, h), Image.NEAREST), (x, 80))
        yy = 80 + h + 8
        for line in cap.split("\n"):
            d.text((x, yy), line, font=font(16, True), fill=(255, 230, 150))
            yy += 20
        x += w + pad
    return out


def grid_rows(rows: list[list[tuple[Image.Image, str]]], title: str) -> Image.Image:
    """Two or more rows of boards stacked on one 1536 x 1024 page."""
    out = Image.new("RGB", (1536, 1024), (36, 36, 44))
    ImageDraw.Draw(out).text((24, 16), title, font=font(24, True), fill=(255, 255, 255))
    hh = (1024 - 70) // len(rows)
    for k, row in enumerate(rows):
        b = board(row, "", size=(1536, hh + 40), max_h=hh - 125)
        out.paste(b.crop((0, 60, 1536, hh + 40)), (0, 60 + k * hh))
    return out


# ═════════════════════════ sprite-sheet jobs ═════════════════════════
def sheet_guide(boxes: list[dict], cell_px: int) -> Image.Image:
    im = Image.new("RGB", (1536, 1024), MAG)
    d = ImageDraw.Draw(im)
    for b in boxes:
        x, y, w, h = b["box"]
        for cx in range(1, b["cells"][0]):
            dashed(d, x + cx * cell_px, y, x + cx * cell_px, y + h, (235, 200, 235), dash=10, w=1)
        for cy in range(1, b["cells"][1]):
            dashed(d, x, y + cy * cell_px, x + w, y + cy * cell_px, (235, 200, 235), dash=10, w=1)
        for (cx, cy) in b.get("door", []):
            d.rectangle([x + cx * cell_px + 3, y + cy * cell_px + 3, x + (cx + 1) * cell_px - 4,
                         y + (cy + 1) * cell_px - 4], outline=(255, 255, 0), width=3)
        if b.get("behind_rows"):
            dashed(d, x, y + b["behind_rows"] * cell_px, x + w, y + b["behind_rows"] * cell_px, (255, 255, 0), w=2)
        d.rectangle([x, y, x + w - 1, y + h - 1], outline=(230, 230, 230), width=2)
        tag(d, x + 4, y + 4, str(b["n"]), font(18, True))
        for i, line in enumerate(b.get("label", "").split("\n")):
            if line:
                d.text((x + 2, y + h + 6 + 18 * i), line, font=font(15, True), fill=(255, 255, 255))
    return im


def sprite_job(job: str, title: str, cell_px: int, boxes: list[dict], intro: str, pieces_text: list[str],
               refs: list[tuple[str, Image.Image]], tail: list[str] | None = None) -> None:
    folder = OUT / "packs" / job
    folder.mkdir(parents=True, exist_ok=True)
    for f in folder.iterdir():
        f.unlink()
    sheet_guide(boxes, cell_px).save(folder / "1_layout_guide.png")
    for name, im in refs:
        im.save(folder / name)
    L = [STYLE, "", intro, "", SHEET, "", "Attached images:",
         "1. 1_layout_guide.png: the numbered boxes on magenta (do not draw the boxes, lines or numbers)."]
    for i, (name, _im) in enumerate(refs, 2):
        L.append(f"{i}. {name}: " + {"2": "what each piece replaces today and the problem with it (a reference "
                                      "only: redraw, never copy its pixels).",
                                      "3": "the style to match (palette, outline weight and pixel scale)."}
                 .get(name[0], "a further reference."))
    L += ["", "The pieces:"] + pieces_text
    L += tail or []
    (folder / "prompt.txt").write_text("\n".join(L) + "\n")
    doc = {"job": job, "title": title, "size": [1536, 1024], "cell_px": cell_px, "tile": 48,
           "boxes": [{k: v for k, v in b.items() if k != "label"} for b in boxes]}
    (folder / "layout.json").write_text(json.dumps(doc, indent=1) + "\n")
    (folder / "README.md").write_text(
        f"# {job}: {title}\n\nSubmitted through `gdrive_jobs.py submit {job} {folder}`. The render is cut with this "
        "folder's `layout.json` (the CS-2 sheet format: numbered boxes on a 1536 x 1024 magenta sheet, `cells` the "
        "piece's footprint in 48 px cells; `door` the walk-in cell of an icon; `pair_of` an ON frame's OFF).\n")


def job_props() -> None:
    c = 240
    boxes = [{"n": 1, "piece": "grave_goods", "cells": [1, 1], "box": [96, 120, c, c],
              "label": "1 grave goods\n1x1 floor prop"},
             {"n": 2, "piece": "birch_tree", "cells": [1, 2], "box": [480, 120, c, 2 * c], "behind_rows": 1,
              "label": "2 birch tree, 1x2 standing\n(above the yellow line: walk-behind)"},
             {"n": 3, "piece": "den_pit", "cells": [1, 1], "box": [864, 120, c, c],
              "label": "3 den pit (burrow hole)\n1x1 floor hole"}]
    cur = board([(crop_cs2("s5_elven_props", "grave_goods"), "grave_goods now:\nmessy, the harp's gaps\nshow pink"),
                 (crop_cs2("s5_elven_props", "birch_tree"), "birch_tree now: a thin\npale stick, no shadow"),
                 (Image.open(REFS / "cur_a1-howling-hollow.png").convert("RGB").crop((5 * 48, 3 * 48, 12 * 48, 8 * 48)),
                  "the den's pit now: it borrows\nthe Gloam's stone shaft\n(wrong place)")],
                "2: the pieces as they are now (redraw them; do not copy)")
    sty = board([(crop_cs2("s5_elven_props", "elven_sarcophagus"), "barrow props\n(grave goods' set)"),
                 (crop_cs2("s3_moonwell_pairs", "moonstones_dormant"), "Moonwell grove stones\n(the birch's set)"),
                 (Image.open(TEXR / "08_den.png").convert("RGB").crop((20, 20, 1180, 560)),
                  "Howling Hollow textures\n(the den pit's set)")],
                "3: style to match: the place each piece stands in")
    sprite_job(
        "cs-art-props", "three floor props redrawn (barrow, grove, den)", c, boxes,
        "Three small props for an FF1 homage RPG, each drawn again because the current one reads badly at game "
        "size. Each box is shown 5x: one game cell (48 x 48 game px) is 240 x 240 px in the guide, so draw at that "
        "scale with every art pixel a clean 5 x 5 block (or 4 x 4), never finer detail.",
        ["1. grave_goods (1 x 1 cell, a floor prop in the Elfheim Royal Barrow, an elven royal tomb): a small silver "
         "elven harp standing upright and two slender moonstone urns, together on one folded deep-blue burial cloth "
         "seen from above at 3/4. Few, big, clear shapes: the harp a bold silver frame with 4 or 5 strings, the urns "
         "simple tall shapes with a lit left side; one cloth under everything. Draw the harp in front of the cloth so "
         "every gap between its strings shows the cloth, never the background. Fill about 80 % of the cell, centred, "
         "sitting on the bottom of the cell. It must read at once at 1x as \"a harp and two urns\".",
         "2. birch_tree (1 x 2 cells: 48 x 96 game px; a tree in the Moonwell grove, a birch wood round a ring of moon "
         "stones): a full, healthy white birch, not a stick. A trunk 10 to 14 game px wide, bright white bark with "
         "bold black bark marks, shaded grey-blue on its right side, a slight lean and one or two short branches. A "
         "rounded crown of small pale-green leaf clusters filling the whole top cell edge to edge (the crown is about "
         "40-46 px wide, darker green on its lower right, light on its upper left). At the foot a dark oval ground "
         "shadow and a tuft of grass, so the tree stands on the ground. The top cell (above the yellow line) is drawn "
         "over the characters walking behind it: keep the crown there; the trunk and its base in the bottom cell.",
         "3. den_pit (1 x 1 cell, a floor hole in the Howling Hollow, a wolf den in a forest hollow): a ragged round "
         "burrow hole dug in trodden dirt, black inside and going straight down, about 34-38 game px across. A rim of "
         "loose churned earth and pebbles, two or three thick roots crossing the lip and hanging down into the dark, "
         "claw scratches in the dirt by it and one small gnawed bone. The far (top) inner wall shows a little earth "
         "in shadow; the hole itself is deep black. It must read at once as \"a hole you fall into\", made by beasts, "
         "not a stone well or a mine shaft. Earthy browns, dark greens and bone white, as the den textures."],
        [("2_current.png", cur), ("3_style_reference.png", sty)])


def job_moonstones() -> None:
    c = 192
    boxes = [{"n": 1, "piece": "moonstones_dormant", "cells": [5, 2], "box": [288, 64, 5 * c, 2 * c],
              "label": "1 moonstones dormant (OFF): five stones, one per cell column"},
             {"n": 2, "piece": "moonstones_awake", "cells": [5, 2], "box": [288, 576, 5 * c, 2 * c], "pair_of": 1,
              "label": "2 moonstones awake (ON): the same five stones, lit"}]
    cur = board([(crop_cs2("s3_moonwell_pairs", "moonstones_dormant"), "now: dormant (OFF)"),
                 (crop_cs2("s3_moonwell_pairs", "moonstones_awake"), "now: awake (ON) - the lit state is far\n"
                  "too subtle: it must be clearly visible")],
                "2: the stones as they are now (keep their design; make the ON state much brighter)")
    sty = board([(crop_cs2("s3_moonwell_pairs", "moonstep_lit"), "the lit moon step\n(same glow colour)"),
                 (crop_cs2("s5_elven_props", "moon_tablet"), "the moon tablet\n(the five phases)"),
                 (crop_cs2("s3_moonwell_pairs", "sunstone"), "the sun stone\n(same stone body)")],
                "3: style to match: the Moonwell grove's props")
    sprite_job(
        "cs-art-moonstones", "the five moon stones, dormant and awake (OFF / ON)", c, boxes,
        "Two state frames of one prop for an FF1 homage RPG: five weathered grey-white standing stones in a birch "
        "grove, each carved with one phase of the moon. When the player steps on the stones in moon order, each "
        "stone wakes and its carving lights up. Each box is shown 4x: one game cell (48 x 48 game px) is 192 x 192 "
        "px in the guide, so draw with every art pixel a clean 4 x 4 block.",
        ["1. moonstones_dormant (OFF; 5 x 2 cells, 240 x 96 game px): five standing stones, one standing centred in "
         "each of the five cell columns (each stone inside its own column, never crossing a dashed column line), "
         "feet on the bottom of the box, each 1 x 2 cells at most. Keep the current design (attached): weathered "
         "grey-white stone, lichen and moss on the north (top-left) sides, grass tufts at the feet, different heights. "
         "Each has one moon carved in a disc near its top, left to right: new (an empty ring), crescent, half, "
         "gibbous, full (a filled disc). Unlit, the carvings are shallow, slightly darker grey hollows.",
         "2. moonstones_awake (ON; the same 5 x 2 cells): EXACTLY the same five stones, pixel for pixel the same "
         "shape, size, position and colours as box 1, so the two frames line up perfectly when laid on top of each "
         "other. Change ONLY each carving and a small zone round it: the carved moon now blazes with moonlight, a "
         "bright white core (almost pure white) inside the lit part of the phase, a strong cyan (about #58E0F8) ring "
         "2-3 px wide round the disc and inside the carved lines, and a pale cyan halo of 2 flat steps spilling about "
         "6-8 game px onto the stone round the disc, plus 3 or 4 single bright sparkle pixels in that halo. Also a "
         "thin pale-cyan rim light along the top edge of each stone (1 px). Flat colour steps only, no blur, no soft "
         "airbrush glow. It must be obvious at a glance which stones are awake: lit versus unlit should read as "
         "on versus off even at 1x."],
        [("2_current.png", cur), ("3_style_reference.png", sty)],
        ["", "Draw box 1 first, then copy it into box 2 and change only the carvings and their glow."])


def chute_mock() -> Image.Image:
    """How the chute pieces lie on Gloam B1 (a diagram)."""
    im = Image.new("RGB", (1536, 1024), (24, 24, 30))
    d = ImageDraw.Draw(im)
    d.text((32, 20), "How the chute pieces join on the map (Gloam B1): a diagram, not art", font=font(24, True),
           fill=(255, 255, 255))
    d.text((32, 56), "One square = one game cell. The chute slides one way: from the gallery (left, top) east, down "
           "the crag's wall, then west to its lip over the passage.", font=font(15), fill=(220, 220, 220))
    C, ox, oy = 52, 60, 110
    cells = {}
    for x in range(1, 16):
        cells[(x, 0)] = "H"
    cells[(1, 0)] = "4"
    cells[(16, 0)] = "3"
    for y in range(1, 14):
        cells[(16, y)] = "V"
    cells[(16, 14)] = "5"
    for x in range(2, 16):
        cells[(x, 14)] = "H"
    cells[(1, 14)] = "6"
    num = {"H": "1", "V": "2", "3": "3", "4": "4", "5": "5", "6": "6"}
    for y in range(-1, 16):
        for x in range(-1, 18):
            px, py = ox + (x + 1) * C, oy + (y + 1) * C
            k = cells.get((x, y))
            if (x, y) in ((0, 0),):
                col = (120, 110, 140)          # the gallery floor
            elif (x, y) == (0, 14):
                col = (120, 110, 140)          # the passage floor
            elif k:
                col = (200, 190, 215)
            else:
                col = (52, 44, 64)
            d.rectangle([px, py, px + C - 1, py + C - 1], fill=col, outline=(0, 0, 0))
            if k:
                d.text((px + 18, py + 14), num[k], font=font(18, True), fill=(0, 0, 0))
    d.text((ox + C - 4, oy + C + 56), "gallery", font=font(14, True), fill=(255, 255, 255))
    d.text((ox + C - 4, oy + 15 * C + 56), "passage", font=font(14, True), fill=(255, 255, 255))
    for (x0, y0, x1, y1) in ((3, 0.5, 12, 0.5), (16.5, 3, 16.5, 12), (13, 14.5, 4, 14.5)):
        ax0, ay0, ax1, ay1 = ox + (x0 + 1) * C, oy + (y0 + 1) * C, ox + (x1 + 1) * C, oy + (y1 + 1) * C
        d.line([(ax0, ay0), (ax1, ay1)], fill=(255, 80, 80), width=4)
        ang = math.atan2(ay1 - ay0, ax1 - ax0)
        d.polygon([(ax1, ay1), (ax1 - 18 * math.cos(ang - 0.45), ay1 - 18 * math.sin(ang - 0.45)),
                   (ax1 - 18 * math.cos(ang + 0.45), ay1 - 18 * math.sin(ang + 0.45))], fill=(255, 80, 80))
    lx = 1080
    for i, t in enumerate(["Legend", "1 straight, left-right", "2 straight, top-bottom",
                           "3 corner: from the west, turns south", "4 head: the gallery's edge, chute starts east",
                           "5 corner: from the north, turns west", "6 lip: the polished drop onto the passage",
                           "", "Red arrows: the way a sliding sack or", "hero goes (never back up).",
                           "Dark squares: rock walls (the game", "draws them). Mid squares: plain floor."]):
        d.text((lx, 120 + 26 * i), t, font=font(17, i == 0), fill=(255, 230, 150))
    return im


def job_chute() -> None:
    c = 192
    names = [("chute_h", "1 straight\nleft-right", ["x"]), ("chute_v", "2 straight\ntop-bottom", ["y"]),
             ("chute_corner_ws", "3 corner\nwest -> south", []), ("chute_head", "4 head\n(gallery edge)", []),
             ("chute_corner_nw", "5 corner\nnorth -> west", []), ("chute_lip", "6 lip\n(one-way drop)", [])]
    boxes = []
    for i, (n, lab, tiles) in enumerate(names):
        x = 96 + (i % 3) * 480
        y = 112 + (i // 3) * 432
        boxes.append({"n": i + 1, "piece": n, "cells": [1, 1], "box": [x, y, c, c], "tiles": "".join(tiles),
                      "label": lab})
    guide = sheet_guide(boxes, c)
    d = ImageDraw.Draw(guide)
    w = (255, 255, 255)
    for b in boxes:
        x, y, bw, bh = b["box"]
        if "x" in b["tiles"]:
            arrow(d, x + 8, y - 16, x + bw - 8, y - 16, w)
        if "y" in b["tiles"]:
            arrow(d, x + bw + 16, y + 8, x + bw + 16, y + bh - 8, w)
    cav = Image.open(TEXR / "06_cavern.png").convert("RGB")
    cur = board([(Image.open(REFS / "cur_elf-gloam-b1.png").convert("RGB"),
                  "the Gloam B1 now: the chute is the\nplain pale strip along the top, down\nthe right side and "
                  "along the bottom\n(it has no art of its own)")],
                "2: the chute today", max_h=820)
    sty = board([(cav.crop((20, 20, 1180, 560)), "the Gloam cavern texture set (match its rock,\n"
                  "its guano trail and its palette)"),
                 (crop_cs2("s7_gloam_props", "shaft_small"), "Gloam props"),
                 (crop_cs2("s7_gloam_props", "prison_chute"), "the keep's iron\nprison chute")],
                "3: style to match: the Gloam Caverns")
    folder = OUT / "packs" / "cs-art-chute"
    sprite_job(
        "cs-art-chute", "the Gloam gaolers' chute: the worn channel and its polished one-way lip", c, boxes,
        "Six floor tiles for an FF1 homage RPG's bat caves (the Gloam Caverns: dark violet-grey rock, pale guano). "
        "High above the cave floor runs the gaolers' chute: a channel in the rock floor worn glassy-smooth by "
        "the sacks the keep's gaolers slid down it, one cell wide, running along the cave wall and ending in a "
        "polished lip that drops onto the passage below. Nobody can climb back up it. Each box is ONE game cell "
        "(48 x 48 game px) shown 4x (192 x 192), so draw with every art pixel a clean 4 x 4 block. These are "
        "full ground tiles seen from straight above: fill each box completely, edge to edge, with no magenta inside "
        "it.",
        ["Every tile: the channel is a smooth, polished trough of paler, glossy violet-grey stone with long "
         "lengthwise streaks and scuffs, slightly darker in its centre line, about 28 game px wide and centred in "
         "the cell; on both sides of it a raised rim of rough dark violet rock with a few guano flecks, about 10 px "
         "each side. Where the channel leaves a cell it touches the cell's edge at the centre, at the full width, so "
         "the tiles join into one continuous channel (see 4_assembled_diagram.png).",
         "1. chute_h: the channel running straight left to right. Seamless left-right: its left and right edges join "
         "with no seam when repeated.",
         "2. chute_v: the same channel running straight top to bottom. Seamless top-bottom.",
         "3. chute_corner_ws: the channel comes in from the left (west) edge and bends smoothly down to leave by the "
         "bottom (south) edge; rough rock rim on the outer (top-right) side of the bend.",
         "4. chute_head: the start of the chute at the gallery: the left (west) edge is the gallery's plain cave "
         "floor (no channel), and a short worn slope begins about a quarter of the way in and runs off as the "
         "channel through the right (east) edge. A few old scrape marks lead into it.",
         "5. chute_corner_nw: the channel comes down from the top (north) edge and bends smoothly to leave by the "
         "left (west) edge; rough rim on the outer (bottom-right) side of the bend.",
         "6. chute_lip: the channel comes in from the right (east) edge and ends at a polished, rounded stone lip "
         "about a third of the way from the left: a bright glossy edge with a 1-2 px white highlight, and below it "
         "(the left third of the tile) a short dark drop shadow falling onto the plain passage floor, which runs out "
         "through the left (west) edge. It must read as a slick one-way drop, too smooth and steep to climb."],
        [("2_current.png", cur), ("3_style_reference.png", sty), ("4_assembled_diagram.png", chute_mock())],
        ["", "Keep all six in one palette and one light (top left), so they read as one chute."])
    guide.save(folder / "1_layout_guide.png")
    p = (folder / "prompt.txt").read_text().replace(
        "4. 4_assembled_diagram.png: a further reference.",
        "4. 4_assembled_diagram.png: a diagram of how the six tiles join on the map (only a diagram: do not copy it). "
        "The white arrows in the layout guide mark the seamless direction of the two straight tiles.")
    (folder / "prompt.txt").write_text(p)


def job_icons() -> None:
    c = 192
    boxes = [{"n": 1, "piece": "beacon_tower", "cells": [1, 2], "box": [64, 72, c, 2 * c], "door": [[0, 1]],
              "label": "1 beacon tower\n(unlit, OFF) 1x2"},
             {"n": 2, "piece": "beacon_tower_lit", "cells": [1, 2], "box": [320, 72, c, 2 * c], "door": [[0, 1]],
              "pair_of": 1, "label": "2 beacon tower\n(lit, ON) 1x2"},
             {"n": 3, "piece": "gloam_mouth", "cells": [2, 2], "box": [576, 72, 2 * c, 2 * c], "door": [[0, 1]],
              "label": "3 Gloam mouth, 2x2\n(over mountain rock)"},
             {"n": 4, "piece": "webwood_thicket", "cells": [2, 2], "box": [1056, 72, 2 * c, 2 * c],
              "door": [[1, 1]], "label": "4 Webwood thicket, 2x2\n(in a forest)"},
             {"n": 5, "piece": "crypt_stair", "cells": [1, 1], "box": [64, 600, c, c], "door": [[0, 0]],
              "label": "5 crypt stair, 1x1\n(on grass)"}]
    owa = WT / "user_art/landmarks"
    tall = Image.open(owa / "ow_tall_a.png").convert("RGB")
    sq = Image.open(owa / "ow_square.png").convert("RGB")
    towns = Image.open(owa / "ow_towns_a.png").convert("RGB")
    cur = grid_rows([[(Image.open(REFS / "ow_beacon.png").convert("RGB"), "now: the beacon tower (bottom left) is\n"
                       "bigger than all of Pravoka and the\nlighthouse: it must be a small tower"),
                      (Image.open(REFS / "ow_gloam.png").convert("RGB"), "now: the Gloam mouth (right of the\npool) "
                       "is a hard rectangle of violet\nrock pasted on the brown mountains")],
                     [(Image.open(REFS / "ow_crypt.png").convert("RGB"), "now: the crypt stair (middle,\nby the "
                       "altar) reads as a boulder"),
                      (Image.open(REFS / "ow_webwood.png").convert("RGB"), "now: the Webwood thicket (by the\nbush) "
                       "is lost in its forest")]],
                    "2: the four icons on the world map now, and what is wrong (do not copy; redraw)")
    sty = grid_rows([[(tall.crop((420, 460, 1500, 890)), "the user's new world icons: Western Keep,\nwatchtower, "
                       "lighthouse (match this style)"),
                      (towns.crop((0, 0, 1024, 512)), "towns (Pravoka is top left)")],
                     [(sq.crop((40, 180, 1110, 480)), "cave mouth, shrine (same style)"),
                      (Image.open(REFS / "ow_gloam.png").convert("RGB").crop((0, 0, 1008, 460)),
                       "the world map's own mountains\nand grass (the ground they stand on)")]],
                    "3: style to match: the new world-map landmark icons")
    sprite_job(
        "cs-art-icons", "four world-map icons fixed (beacon tower OFF/ON, Gloam mouth, Webwood thicket, crypt stair)",
        c, boxes,
        "World-map landmark icons for an FF1 homage RPG, redrawn so they sit well beside the user's new world icons "
        "(attached: bold chunky shapes, a heavy black outline, bright clean colours, simple readable forms, very "
        "little fine detail). One world cell is 48 x 48 game px; here every cell is shown 4x (192 x 192 px), so draw "
        "with every art pixel a clean 4 x 4 block. The yellow frame in each box marks the cell the player walks "
        "into (the door, stair or cave opening must be in that cell); do not draw the frame.",
        ["1. beacon_tower (1 x 2 cells: 48 x 96 game px, OFF): Pravoka's small old signal tower on the shore. It "
         "stands near the town and its tall red-and-white lighthouse, so it must read as SMALL: a squat square tower "
         "of dark tarred grey stone, about 34-40 game px wide and filling the two cells' height with its brazier, "
         "clearly shorter and plainer than the lighthouse. Flat crenellated roof, a black iron brazier cage on it "
         "(cold, empty), one slit window, a small arched wooden door at the foot in the bottom cell (the yellow "
         "frame), a few rocks at its base. Same chunky style as the attached watchtower and lighthouse.",
         "2. beacon_tower_lit (ON; the same 1 x 2 cells): EXACTLY the same tower as box 1, pixel for pixel, so the "
         "two frames line up perfectly. Change only the brazier: a big bright orange-yellow fire in the cage with "
         "flat flame shapes rising a little above it, and a warm orange light on the cage bars and the roof edge. "
         "Nothing else changes.",
         "3. gloam_mouth (2 x 2 cells: 96 x 96 game px): a cave entrance in a crag of the world map's mountains. A "
         "narrow tall dark cleft in a rugged outcrop, opening on the bottom-left cell (the yellow frame), a dribble "
         "of pale guano down its lip and two tiny bats over it. Use the SAME colours and style as the world map's "
         "mountains it stands among (warm grey-brown rock, dark peaks, the attached map crop), not violet. Its "
         "outline must be irregular and natural, rocks of different sizes stepping down at the sides, so it blends "
         "into the mountains round it: no straight top edge, no straight sides and no rectangular block shape. "
         "Leave magenta where there is no rock so the map's mountains show through at the corners.",
         "4. webwood_thicket (2 x 2 cells: 96 x 96 game px): the way into a cursed wood that stands at the edge of "
         "a normal dark-green forest. It must stand out from that forest at once: a knot of twisted grey-black dead "
         "trees taller than the forest clumps round them, their crowns wrapped in thick, BRIGHT grey-white sheets "
         "of spider web (the brightest thing in the icon), web threads hanging down, and a dark tunnel mouth between "
         "the trunks on the bottom-right cell (the yellow frame), framed by a pale web curtain. A little sickly "
         "purple-grey in the shadows. Its silhouette is spiky and pale, nothing like a round green tree clump.",
         "5. crypt_stair (1 x 1 cell: 48 x 48 game px): the stair down into a hero's crypt in a grass clearing. It "
         "must read at once as \"steps going down\": a rectangular opening framed by a raised kerb of pale carved "
         "stone (lit on top and left, dark on the right and bottom), with four or five clearly drawn stone steps "
         "going down from the bottom edge toward the top, each step a light tread line with a dark riser, getting "
         "darker until the far end is black. A small carved stone post or arch head at the top edge. No round "
         "shapes, nothing that looks like a rock. A few grass tufts round the kerb's outer corners."],
        [("2_current.png", cur), ("3_style_reference.png", sty)],
        ["", "Draw box 1 first, then copy it into box 2 and change only the fire."])


# ═════════════════════════ texture jobs (the CS-2 texture pack format) ═════════════════════════
def tex_guide(pieces: list[tuple], title: str) -> Image.Image:
    """gen_pack.guide without the retired 1-row cut (L23: every face is two rows now)."""
    im = GP.guide(pieces, title)
    for num, name, (x, y, w, h), tiling, role in pieces:
        if name == "face":
            gx, gy, gw = GP.g(x), GP.g(y), GP.g(w)
            d = ImageDraw.Draw(im)
            fill = (160, 160, 172)
            d.line([(gx + 2, gy + GP.g(56)), (gx + gw - 3, gy + GP.g(56))], fill=fill, width=3)   # erase yellow
            d.rectangle([gx + gw + 6, gy + GP.g(50), gx + gw + 110, gy + GP.g(62)], fill=MAG)      # its tag
    return im


TEX = [
    {"n": "09", "id": "crypt", "job": "cs-art-tex-crypt", "title": "Erdrick's Crypt (a hero's tomb under a grass "
     "clearing east of Cornelia: two levels of burial halls)", "maps": "a1-erdrick-crypt-b1, -b2", "g2_char": "_",
     "palette": "Cool blue-grey slate, dark teal-black joints, cold grey brick, a little bone white. Dark and cold",
     "keep": "KEEP THE CURRENT LOOK (the user likes it; see 4_current_look.png): the floor is the same cool "
             "blue-grey slate flagstones of mixed sizes with dark teal joints; the wall face the same dark grey "
             "brick courses; the ceiling near-black. Redraw it as one matched set, cleaner and evenly tiling, not a "
             "new style.",
     "ceiling": "the tops of the crypt's thick walls seen from directly above: near-black blue-grey packed rubble "
                "and broken slate, very dark, with faint lighter chips; clearly much darker than the floor",
     "face": "dark grey dressed-stone brick in even courses (as the current crypt wall), a few cracked bricks and "
             "pale saltpetre stains spread evenly, a slightly projecting coping course along the very top (the cap) "
             "and a darker worn plinth course at the foot. Match the stone of the crypt doors, the lever and the "
             "sarcophagus in the style reference, because they sit on or beside this face",
     "floor": "cool blue-grey slate flagstones of mixed rectangular sizes with dark teal-black joints and a few fine "
              "cracks, as in the current crypt (4_current_look.png)",
     "g2": "the aisle", "g2_desc": "a narrower aisle of small square dark-grey setts, worn smooth down the middle, a "
     "shade darker and more bluish than the flagstones",
     "rubble": "broken slate flags and chips, and one old bone",
     "refs": [("cs1", "sarcophagus"), ("cs1", "crypt_door_eye_closed"), ("cs1", "wall_lever_up"),
              ("cs1", "pressure_plate_raised")], "cur": "cur_a1-erdrick-crypt-b1.png"},
    {"n": "10", "id": "cellar", "job": "cs-art-tex-cellar", "title": "the hidden cellar under Rotting Row (a "
     "smugglers' and cultists' cellar under a ruined house in the port town Pravoka)", "maps": "a1-rotting-row-b1",
     "g2_char": "_",
     "palette": "Cool grey-blue stone like the crypt, but damper and a little warmer: grey-brown brick, dark earth, "
                "pale saltpetre, a few rust stains",
     "keep": "KEEP CLOSE TO THE CURRENT LOOK (the user likes it; see 4_current_look.png): stone flagstones like the "
             "crypt's and a dark brick wall face. Make it read as a damp cellar under a house, a cousin of the "
             "crypt, not a new style.",
     "ceiling": "the tops of the cellar's walls seen from directly above: near-black packed earth with old broken "
                "brick and a few rotten beam ends, very dark",
     "face": "damp grey-brown brick in even courses with white saltpetre bloom and dark damp streaks spread evenly, "
             "a heavy dark timber beam along the very top (the cap) and a darker wet foot course",
     "floor": "worn grey-blue stone flagstones like the crypt's, a little smaller and damper, with dark joints and a "
              "few damp patches; no puddles",
     "g2": "the trodden earth", "g2_desc": "packed dark earth trodden smooth, with a little scattered straw and grit",
     "rubble": "broken bricks, a smashed barrel stave and a hoop",
     "refs": [("cs1", "smuggler_crates"), ("cs1", "rum_keg"), ("cs1", "false_wall_cracked")],
     "cur": "cur_a1-rotting-row-b1.png"},
    {"n": "11", "id": "house", "job": "cs-art-tex-house", "title": "Rotting Row (a ruined, plague-struck timber "
     "house on Pravoka's cliff lane; its roof has fallen into the front hall)", "maps": "a1-rotting-row",
     "g2_char": "-", "floor_char": "_",
     "palette": "Pravoka's tarred-timber town: dark tarred brown-black timber, grey-brown weathered boards, dirty "
                "cream plaster, a little green mould. Gloomy, faded",
     "keep": "Match Pravoka's house style (the ruined house's own picture in the style reference): tarred dark "
             "timber and plaster. 4_current_look.png shows the room as it is now (plain wood and beige walls): keep "
             "its wood floor idea but make it a decaying house.",
     "ceiling": "the tops of the house's walls seen from directly above: dark tarred wall-plate beams and fallen "
                "broken roof slates and thatch, very dark, evenly spread",
     "face": "the house's inner wall: rough grey fieldstone in even courses (the same stone as the false-wall pieces "
             "in the style reference, which sit on this face) between dark tarred timber posts standing every 48 px, "
             "patches of cracked dirty-cream plaster still clinging to the stone, a little green mould; a dark tarred "
             "beam along the very top (the cap) and a dark skirting board at the foot",
     "floor": "old rotten floorboards running left to right, weathered grey-brown, some boards darker or split, "
              "nail heads, a few dark gaps between boards (dark, never magenta)",
     "g2": "the bare earth", "g2_desc": "packed earth where the boards have rotted away, with splinters and a few "
     "broken board ends lying in it (it lies beside the floorboards)",
     "rubble": "fallen roof slates, a broken beam end and plaster chunks",
     "refs": [("cs1", "ruined_house_pravoka"), ("cs1", "false_wall_cracked"), ("cs1", "false_wall_open")],
     "cur": "cur_a1-rotting-row.png"},
    {"n": "12", "id": "tower", "job": "cs-art-tex-tower", "title": "the beacon tower (Pravoka's old stone signal "
     "tower on the shore: storerooms, the keepers' quarters and the lamp room with its great brazier)",
     "maps": "a1-lighthouse-1f, -2f, -3f", "g2_char": "+",
     "palette": "Warm grey stone, yellow-green moss in the joints, dark tarred grey-brown wall stone, a little soot",
     "keep": "KEEP THE CURRENT LOOK (the user likes it; see 4_current_look.png): the floor is the same warm grey "
             "flagstones with yellow-green moss in the joints; the wall face the same dark grey-brown stone courses; "
             "the ceiling near-black. Redraw it as one matched set, cleaner and evenly tiling, not a new style.",
     "ceiling": "the tops of the tower's thick walls seen from directly above: near-black grey-brown stone and mortar, "
                "very dark, with faint lighter chips; clearly much darker than the floor",
     "face": "the tower's dark tarred grey-brown stone in even courses of squared blocks (the stone of the tower "
             "icon in the style reference), a coping course along the very top (the cap), a few soot stains and a "
             "darker plinth course at the foot",
     "floor": "warm grey stone flagstones of mixed rectangular sizes with yellow-green moss in the joints and fine "
              "cracks, as in the current tower (4_current_look.png)",
     "g2": "the brazier platform", "g2_desc": "the raised paving round the great brazier: large dressed square slabs "
     "a shade lighter than the floor, with soot smudges and no moss",
     "rubble": "fallen squared stones and a charred timber",
     "refs": [("cs1", "beacon_tower"), ("cs1", "beacon_lamp_unlit"), ("cs1", "smuggler_crates")],
     "cur": "cur_a1-lighthouse-1f.png"},
]


def tex_prompt(t: dict, pieces: list[tuple]) -> str:
    num = {p[1]: p[0] for p in pieces}
    L = [STYLE.replace("Pixel art game assets", "Pixel art game texture set").replace("hard 1-px dark outlines, ", ""),
         "",
         f"This is ONE matched texture set for one place in an FF1 homage RPG: {t['title']}. {t['palette']}. Draw "
         "every piece together on one sheet, in one palette and one lighting, so that in the game they sit side by "
         "side as one place.",
         "",
         t["keep"],
         "",
         "Attached images:",
         "1. 1_layout_guide.png: numbered boxes on magenta. Draw piece N inside box N, filling its box exactly, edge "
         "to edge. The white arrows outside a box say how it repeats in the game: a left-right arrow means its left "
         "and right edges must join with no seam; an up-down arrow means its top and bottom edges must join with no "
         "seam.",
         "2. 2_assembled_mockup.png: a flat plan of a small room built from these pieces, to show which piece lies "
         "next to which. It is only a diagram: do not copy its flat colours, numbers or lines.",
         "3. 3_style_reference.png: props already drawn for this place. Match their palette, outline weight and "
         "pixel scale.",
         "4. 4_current_look.png: the place as it looks in the game today, at game size (a reference for the look "
         "to keep; redraw, never copy its pixels).",
         "",
         "Make ONE image, landscape 1536 x 1024, laid out exactly like the guide. Do NOT draw the guide's boxes, "
         "lines, numbers, arrows or labels, and no text or letters anywhere. Everything outside the boxes is flat "
         "magenta (#FF00FF); never use magenta inside a piece.",
         "",
         "Do not draw any edges, borders, rims or transitions: the game adds those itself where two pieces meet. "
         "Each texture is an even, seamless surface with no single standout feature that would show as a repeat, "
         "and no darker or lighter band along its sides.",
         "",
         "The pieces:",
         f"- {num['ceiling']} ceiling: {t['ceiling']}. Seamless both ways.",
         f"- {num['face']} wall face, two cells tall, seen from the front, directly under the ceiling and touching "
         f"it: {t['face']}. Seamless left to right (it does not repeat up and down). Its top 8 px (the cap, above "
         "the upper white dashed line) is a lip or coping that continues the ceiling's bottom edge with no line. Its "
         "bottom 8 px (the foot, below the lower white dashed line) meets the floor. Between them every horizontal "
         "feature (course joints, ledges, bands) repeats every 48 px, or at 16 or 24 px, so a face standing one cell "
         "lower than its neighbour still lines up with it.",
         f"- {num['floor']} floor: {t['floor']}. Seamless both ways.",
         f"- {num['ground2']} ground 2, {t['g2']}: {t['g2_desc']}. Seamless both ways. It lies beside the floor, so "
         "keep it close to the floor in lighting and contrast.",
         f"- {num['rubble_a']}, {num['rubble_b']}, {num['rubble_c']} rubble: {t['rubble']}. Three small loose heaps "
         "standing alone on magenta (magenta all round them), laid over the floor in the game. Low and flat, "
         "outlined with a hard 1-px dark outline, no shadow beyond the outline.",
         "",
         "All pieces share one palette: the face is made of the same stone or wood as the ceiling, the floor and "
         "ground 2 have the same light. Keep the light from the top left in every piece.",
         "",
         "TILING RULES (most important; each texture is repeated edge to edge across whole rooms):",
         "- Every square texture box (ceiling, floor, ground 2) must tile seamlessly in BOTH directions: whatever "
         "leaves the right edge continues at the left edge, and whatever leaves the bottom edge continues at the top "
         "edge.",
         "- Any regular pattern (slabs, bricks, boards, beams) must wrap: a stone or board cut at the right edge "
         "continues at the left edge, and one cut at the bottom continues at the top, with the joints lining up. Do "
         "not draw a border, frame, darker edge or lighter edge on any texture.",
         "- The wall face box tiles left to right only: its left and right edges must join the same way.",
         "- Keep the detail evenly spread, with no single standout feature that would show as an obvious repeat."]
    return "\n".join(L) + "\n"


def tex_job(t: dict) -> None:
    pieces = GP.layout(False)
    folder = OUT / "packs" / t["job"]
    folder.mkdir(parents=True, exist_ok=True)
    for f in folder.iterdir():
        f.unlink()
    nums = {p[1]: p[0] for p in pieces}
    tex_guide(pieces, f"{t['n']} {t['id']}: layout guide").save(folder / "1_layout_guide.png")
    GP.mockup(False, nums, f"{t['n']} {t['id']}: how the pieces lie").save(folder / "2_assembled_mockup.png")
    GP.style_ref(t["refs"]).save(folder / "3_style_reference.png")
    cur = Image.open(REFS / t["cur"]).convert("RGB")
    board([(cur.resize((cur.width * 2, cur.height * 2), Image.NEAREST),
            "the place in the game today (2x); the walls are ceiling (dark) over a 2-row face")],
          f"4: {t['id']} today: the look to keep", max_h=880).save(folder / "4_current_look.png")
    (folder / "prompt.txt").write_text(tex_prompt(t, pieces))
    recs = [{"n": n_, "piece": name, "material": f"cs2t_{t['id']}_{name}", "native": [x, y, w, h],
             "guide": [GP.g(x), GP.g(y), GP.g(x + w) - GP.g(x), GP.g(y + h) - GP.g(y)], "size": [w, h],
             "tiling": tiling, "role": role,
             **({"cap": [0, 8], "foot": [88, 96], "repeat": 48, "one_row": [[0, 8], [56, 96]]} if name == "face" else {})}
            for n_, name, (x, y, w, h), tiling, role in pieces]
    doc = {"pack": f"{t['n']}_{t['id']}", "place": t["id"], "maps": t["maps"], "render_size": [1536, 1024],
           "guide_px_per_native_px": GP.S, "cell": 48, "water": False, "ground2_char": t["g2_char"],
           **({"floor_char": t["floor_char"]} if "floor_char" in t else {}),
           "edges": {"kerb": t["id"] in ("crypt", "tower"), "soft": t["id"] in ("cellar", "house")},
           "pieces": recs}
    (folder / "layout.json").write_text(json.dumps(doc, indent=1) + "\n")
    (folder / "README.md").write_text(
        f"# {t['job']}: the {t['id']} texture set ({len(pieces)} pieces)\n\nPlace type `{t['id']}`; maps: "
        f"{t['maps']}. Same format as `cs2_texture_pack/packs/*`: import with `gen/cs2_tex_cut.py --add "
        f"{folder} <render>` (set id `{doc['pack']}`).\n")


def main() -> None:
    job_props()
    job_moonstones()
    job_chute()
    job_icons()
    for t in TEX:
        tex_job(t)
    for p in sorted((OUT / "packs").iterdir()):
        print(p.name, sorted(f.name for f in p.iterdir()))


if __name__ == "__main__":
    main()
