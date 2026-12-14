"""Build the ChatGPT sheet packs for every Bedrock world-map landmark icon (landmarks_lm, _lm4, _lm5: 30 icons).

    python3 -I build_ow_packs.py <repo> <native_dir> <world_ref_1.png> <world_ref_2.png> <out_dir>

Each pack: current_<pack>.png (today's icons in the requested layout, numbered, with their tile grid and the entrance
tile marked), prompt.txt (session style), prompt_new_chat.txt (stand-alone), layout.json (the importer's contract).
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO, NATIVE, REF1, REF2, OUT = (Path(a) for a in sys.argv[1:6])
T, UP, GAP, LABEL = 48, 3, 36, 30
BG = (255, 0, 255)

# icon -> (cells w, h), entrance tiles [[col, row]] (the player walks in there), description
ICONS: dict[str, tuple[tuple[int, int], list[list[int]], str]] = {
    "windmill": ((2, 3), [], "a stone tower windmill with four big wooden lattice sails and a small door, on a "
                 "little patch of grass at its foot"),
    "western_keep": ((2, 3), [[1, 2]], "the Western Keep: a dark, half-ruined square stone keep with crenellated "
                     "turrets on a rocky crag base, a short stair climbing to its door at the bottom right"),
    "tower": ((2, 3), [], "a tall round grey stone watchtower with a pointed slate-blue roof and a wooden door"),
    "lighthouse": ((2, 3), [], "a white and red striped stone lighthouse with a lit lantern room at the top, on "
                   "a rock base"),
    "bell_tower": ((2, 3), [], "a whitewashed coral-stone bell tower with a teal tiled spire and a bronze bell in "
                   "its open belfry"),
    "mirage_tower": ((2, 3), [[1, 2]], "the Mirage Tower: a tall, ancient sandstone tower rising out of the "
                     "desert, weathered and leaning slightly, a dark doorway at the bottom right"),
    "waterfall": ((2, 3), [[0, 2]], "a waterfall pouring off a tall mossy cliff into a small pool, a hidden cave "
                  "behind the falling water at the bottom left"),
    "cave_mouth": ((2, 2), [[0, 1], [1, 1]], "a dark cave entrance in a mound of grey boulders and moss; the dark "
                   "opening CENTRED horizontally at the bottom, straddling the two bottom tiles (the game uses this "
                   "one icon at 13 caves and shifts it per cave)"),
    "shrine": ((2, 2), [], "a small white marble shrine of four columns and a roof on a stepped base, like a "
                "tiny Greek temple"),
    "sky_ring": ((2, 2), [], "a glowing blue teleport ring hovering over a square metal-and-stone pad "
                 "(ancient sky technology)"),
    "ice_floe": ((2, 2), [], "a flat floe of cracked pale blue sea ice"),
    "tent": ((2, 2), [[0, 1]], "a striped red and tan desert caravan tent with its flap open at the bottom left"),
    "dome": ((2, 2), [], "a low round white marble dome building with gold ribs and a small door (Lufenia's "
             "Roman-futuristic style)"),
    "standing_stones": ((2, 2), [], "a ring of grey standing stones on a round patch of grass"),
    "hermit_hut": ((2, 2), [], "a small round stone hermit's hut with a mossy thatched roof and a round door"),
    "volcano": ((3, 2), [[1, 1]], "a dark volcano with glowing lava running down its slopes and a cave entrance "
                "in the middle of its foot; NO smoke (the game draws its smoke)"),
    "buried_hull": ((3, 2), [], "the half-buried wooden hull of a wrecked airship sticking out of desert sand"),
    "dock_post": ((1, 1), [], "a single wooden mooring post with a coil of rope, standing in water"),
    "tuft": ((1, 1), [], "a small tuft of grass"),
    "brig": ((4, 3), [], "a two-masted wooden brig with white sails, seen from the side; draw the WHOLE hull "
             "including the part that would be under water (the game hides the bottom itself)"),
    "submarine": ((4, 2), [], "an old riveted dark grey-blue steel submarine with a conning tower, seen from the "
                  "side; the WHOLE hull including the part below the waterline"),
    "fishing_boat": ((3, 2), [], "a small teal and white wooden fishing boat with a little mast, seen from the "
                     "side; the WHOLE hull including the part below the waterline"),
    "town_pravoka": ((3, 3), [[1, 2]], "Pravoka, a pirate port city: tar-black timber and slate-roof houses with "
                     "striped red and cream awnings inside a stone harbour wall on a rock footing; its gate at "
                     "the bottom centre"),
    "town_elfheim": ((3, 3), [[1, 2], [0, 1], [2, 1]], "Elfheim, the elf city: moonstone-white houses and tall "
                     "slender towers with teal verdigris spires among trees, inside a low pale wall; its gate at "
                     "the bottom centre and an opening on each side in the middle row"),
    "town_crescent": ((3, 3), [[0, 1]], "Crescent Lake, a canal city like Venice: rose, ochre and sienna palazzi "
                      "with terracotta roofs and gothic windows round canals, in a low wall; its gate on the left "
                      "side of the middle row"),
    "citadel": ((3, 3), [[1, 2]], "the Citadel of Trials: a gleaming white castle of many slender towers on a "
                "rocky crag; its gate at the bottom centre"),
    "town_melmond": ((4, 3), [[3, 1]], "Melmond, a farming village under a vampire's siege: grim dark timber "
                     "houses with rotten grey shingle roofs, a windmill, inside a battered stone wall; its gate on "
                     "the RIGHT (east) side of the middle row"),
    "town_onrac": ((5, 3), [[2, 2]], "Onrac, a tidal pilgrim harbour town: whitewashed coral-stone houses with "
                   "teal roofs and a bell tower, on a stone quay; its gate at the bottom centre"),
    "town_gaia": ((3, 2), [[0, 1]], "Gaia, a highland wind town: grey fieldstone houses with green turf roofs, "
                  "prayer flags and a windmill, inside a low dry-stone wall; its gate at the left of the bottom "
                  "row"),
    "lufenia": ((4, 2), [[2, 1]], "Lufenia, an ancient sky-folk town of white marble domes with gold ribs and "
                "glowing cyan lines; its gate in the bottom row, third tile from the left"),
}

# pack -> (canvas (w, h), layout text, rows)
PACKS = {
    "ow_tall_a": ((1536, 1024), "one row of 4", [["windmill", "western_keep", "tower", "lighthouse"]]),
    "ow_tall_b": ((1536, 1024), "one row of 3", [["bell_tower", "mirage_tower", "waterfall"]]),
    "ow_square": ((1536, 1024), "a grid of 4 columns and 2 rows",
                  [["cave_mouth", "shrine", "sky_ring", "ice_floe"],
                   ["tent", "dome", "standing_stones", "hermit_hut"]]),
    "ow_wide": ((1536, 1024), "two rows: the two big icons on top, the two tiny ones below",
                [["volcano", "buried_hull"], ["dock_post", "tuft"]]),
    "ow_boats": ((1024, 1536), "one column of 3 (one boat per row, top to bottom)",
                 [["brig"], ["submarine"], ["fishing_boat"]]),
    "ow_towns_a": ((1024, 1024), "a grid of 2 columns and 2 rows",
                   [["town_pravoka", "town_elfheim"], ["town_crescent", "citadel"]]),
    "ow_towns_b": ((1536, 1024), "a grid of 2 columns and 2 rows",
                   [["town_melmond", "town_onrac"], ["town_gaia", "lufenia"]]),
}


def font(n: int):
    for f in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            continue
    return ImageFont.load_default()


def tile(pid: str) -> Image.Image:
    (w, h), doors, _ = ICONS[pid]
    im = Image.open(NATIVE / f"{pid}.png").convert("RGBA")
    im = im.resize((im.width * UP, im.height * UP), Image.Resampling.NEAREST)
    c = Image.new("RGBA", im.size, (0, 0, 0, 0))
    c.alpha_composite(im)
    d = ImageDraw.Draw(c)
    s = T * UP
    for col, row in doors:                               # the entrance tile: a yellow frame
        d.rectangle([col * s + 2, row * s + 2, (col + 1) * s - 3, (row + 1) * s - 3], outline=(255, 230, 0, 255),
                    width=4)
    for x in range(0, w + 1):                            # the tile grid, thin white
        d.line([(x * s, 0), (x * s, h * s)], fill=(255, 255, 255, 140), width=1)
    for y in range(0, h + 1):
        d.line([(0, y * s), (w * s, y * s)], fill=(255, 255, 255, 140), width=1)
    return c


def collage(rows: list[list[str]]) -> Image.Image:
    tiles = [[tile(p) for p in r] for r in rows]
    cw = max(t.width for r in tiles for t in r)
    ch = max(t.height for r in tiles for t in r)
    ncol = max(len(r) for r in rows)
    im = Image.new("RGB", (GAP + ncol * (cw + GAP), GAP + len(rows) * (ch + LABEL + GAP)), BG)
    d = ImageDraw.Draw(im)
    f = font(22)
    n = 0
    for ri, r in enumerate(tiles):
        for ci, t in enumerate(r):
            n += 1
            x = GAP + ci * (cw + GAP) + (cw - t.width) // 2
            y = GAP + ri * (ch + LABEL + GAP) + (ch - t.height)
            im.paste(t, (x, y), t)
            d.text((GAP + ci * (cw + GAP) + cw // 2, y + t.height + 6), str(n), fill=(255, 255, 255), font=f,
                   anchor="mt", stroke_width=3, stroke_fill=(0, 0, 0))
    return im


def size_text(w: int, h: int) -> str:
    shape = "square" if w == h else ("wider than tall" if w > h else "taller than wide")
    return f"{w} tiles wide x {h} tiles tall ({shape}, proportions {w}:{h})"


def door_text(pid: str) -> str:
    _, doors, _ = ICONS[pid]
    if not doors:
        return ""
    if pid == "cave_mouth":
        return (" ENTRANCE: the two yellow-framed bottom tiles in the reference: the opening sits centred across "
                "them, about one tile wide.")
    names = []
    (w, h), _, _ = ICONS[pid]
    for col, row in doors:
        hx = "left" if col == 0 else ("right" if col == w - 1 else ("centre" if w % 2 and col == w // 2 else
                                                                     f"tile {col + 1} from the left"))
        vy = "bottom" if row == h - 1 else ("top" if row == 0 else "middle")
        names.append(f"the {vy} row, {hx}")
    return (" ENTRANCE: the yellow-framed tile in the reference (" + "; ".join(names) + ") is where the player "
            "walks in: draw the gate / door / opening exactly there, clearly readable as the way in.")


STYLE = ("Style: 16-bit SNES JRPG WORLD-MAP icons, exactly the pixel-art look of the in-game world-map "
         "screenshots: a compact, readable miniature seen in three-quarter top-down view (from the front and a little "
         "above), light from the top left, a crisp dark outline, cel shading with a limited palette, bold simple "
         "shapes that read at a small size, true pixel detail (no blur, no soft airbrush gradients, no photo texture, "
         "no realistic rendering, no 3D render look). Each icon should fill its tile footprint well, its base resting "
         "on the bottom edge of its area.")
RULES = ("Sheet rules (important, an automatic cutter reads this sheet): one flat pure magenta #FF00FF background "
         "everywhere, no gradient, no texture, no vignette; each icon a separate island of art with wide empty "
         "magenta space round it, no two icons touching and nothing crossing into a neighbour's area; no square "
         "ground tile, no surrounding terrain, no sea, no cast shadow beyond the icon's own base, no text, no "
         "numbers, no labels, no grid lines, no yellow frames (those are only in my reference), no frame; do not "
         "use magenta or hot pink anywhere in the icons. Exactly {n} icons, no extra objects, no variations, no "
         "duplicates.")


def prompt(pack: str, session: bool) -> str:
    (w, h), lay, rows = PACKS[pack]
    flat = [p for r in rows for p in r]
    lines = [f"{i}. {ICONS[p][2]}. Footprint: {size_text(*ICONS[p][0])}.{door_text(p)}" for i, p in
             enumerate(flat, 1)]
    order = (f"Layout: {lay}, in reading order (left to right, then top to bottom), icons 1 to {len(flat)} as "
             "listed; each icon centred in its own area of the sheet. In my reference the thin white lines show each "
             "icon's tile grid: keep each new icon to the same footprint and proportions.")
    canvas = f"Canvas: {w} x {h} pixels ({'landscape' if w > h else 'portrait' if h > w else 'square'})."
    if session:
        head = (f"Here is a new reference image (current_{pack}.png): the current versions of {len(flat)} world-map "
                f"icons from my game, enlarged, numbered in the layout I want, with each icon's tile grid and its "
                f"entrance tile (yellow frame) marked. Combine this with the same previous references (the in-game "
                f"world-map screenshots) and render ONE new sprite sheet with a better, clearer, more charming 16-bit "
                f"version of each icon. Use the numbered image for what each icon is, its footprint and the layout "
                f"only; redraw every icon fresh, do not trace it.")
    else:
        head = (f"Attached are three reference images from my 16-bit pixel-art JRPG: world_map_1.png and "
                f"world_map_2.png (screenshots of the world map in the game: match this pixel-art style, view angle "
                f"and scale) and current_{pack}.png (the current versions of {len(flat)} world-map icons, enlarged, "
                f"numbered in the layout I want, with each icon's tile grid and its entrance tile (yellow frame) "
                f"marked). They currently look too realistic and painted; render ONE new sprite sheet with a better, "
                f"clearer, more charming 16-bit version of each icon. Use the numbered image for what each icon is, "
                f"its footprint and the layout only; redraw every icon fresh, do not trace it.")
    return "\n\n".join([head, "The icons:\n" + "\n".join(lines), order, canvas, STYLE, RULES.format(n=len(flat))]) + "\n"


OPENER = ("I'm redrawing the world-map icons of my 16-bit SNES-style pixel-art JRPG (landmarks, towns, boats), and "
          "I'll ask you for several sprite sheets in a row. Today's icons were made with another image model and look "
          "too realistic and painted next to the rest of the game. Attached are the shared references for all of "
          "them: world_map_1.png and world_map_2.png, two screenshots of the world map in the game (grass, coast, "
          "mountains, the current windmill, Western Keep and a town icon): match their pixel-art style, three-quarter "
          "top-down view, top-left light and scale. Please just acknowledge for now; the first sheet's request comes "
          "next.\n")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    s = OUT / "_shared"
    s.mkdir(exist_ok=True)
    shutil.copy(REF1, s / "world_map_1.png")
    shutil.copy(REF2, s / "world_map_2.png")
    (s / "opener_prompt.txt").write_text(OPENER)
    seen = []
    for pack, ((w, h), lay, rows) in PACKS.items():
        p = OUT / pack
        p.mkdir(exist_ok=True)
        collage(rows).save(p / f"current_{pack}.png")
        (p / "prompt.txt").write_text(prompt(pack, True))
        (p / "prompt_new_chat.txt").write_text(prompt(pack, False))
        flat = [x for r in rows for x in r]
        seen += flat
        (p / "layout.json").write_text(json.dumps(
            {"pack": pack, "canvas": [w, h], "rows": len(rows),
             "order": [{"id": x, "cells": list(ICONS[x][0]), "entrances": ICONS[x][1]} for x in flat]},
            indent=1) + "\n")
    assert sorted(seen) == sorted(ICONS), set(ICONS) ^ set(seen)


if __name__ == "__main__":
    main()
