"""Build the ChatGPT prop-sheet packs for Onrac's and Gaia's town-dress props (pass TD -> user renders).

    python3 -I build_prop_packs.py <repo> <native_dir> <onrac_crop.png> <gaia_crop.png> <out_dir>

Each pack: current_props.png (today's Bedrock props in the requested layout, numbered), prompt.txt (session style),
prompt_new_chat.txt (stand-alone), layout.json (the importer's contract: reading order -> prop id, footprint).
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO, NATIVE, ONR_CROP, GAI_CROP, OUT = (Path(a) for a in sys.argv[1:6])
T = 48
UP = 4                      # reference upscale, nearest
GAP = 40
LABEL = 28
BG = (255, 0, 255)

ONR = ("Onrac", "a cold northern fishing harbour and pilgrim port", "whitewash, pale coral pink, sea-glass teal, "
       "weathered dark driftwood brown, tarred black and tidal sand")
GAI = ("Gaia", "a highland wind town of weather-watchers", "grey fieldstone, mossy turf green, shutter blue, polished "
       "brass, heather purple, and red, yellow, green, blue and white cloth")

D = {  # prop id -> description for ChatGPT (from gen/town_dress_spec.py, the approved tag's subject, plus feedback)
    "onr_codrack": "a wooden drying frame of two posts and two cross poles hung with rows of split dried cod fish, "
                   "grey-brown driftwood timber",
    "onr_netframe": "a wide wooden net-drying frame: two upright weathered driftwood posts joined at the top by one "
                    "straight crossbar with a row of round orange cork floats, and a brown fishing net hanging from "
                    "the bar as a CLEAN, REGULAR diamond mesh you can see through (neatly draped, NOT a tangled "
                    "heap), a small folded bundle of net at the foot of one post",
    "onr_crabpots": "a stack of three wicker and rope lobster pots and crab traps, dark tarred frames",
    "onr_ropecoil": "a thick coil of dark tarred ship rope lying flat in a neat spiral",
    "onr_anchor": "a big old iron ship anchor lying on its side, rusty and crusted with white barnacles",
    "onr_buoys": "a short thick wooden stump with a rope hung with three big round fishing buoys painted bright "
                 "red, white and sea-glass teal; the buoys large and round, the stump short and low",
    "onr_figurehead": "a carved and painted wooden ship's figurehead of a mermaid queen in a teal shell bodice with "
                      "a long curling green fish tail and flowing hair, upright on a short whitewashed coral-stone "
                      "plinth; a tall narrow statue",
    "onr_whalebone": "one single archway of two bleached white whale rib bones whose tips are lashed together with "
                     "rope at the top, forming one closed pointed arch on two stone footings; one connected object",
    "onr_fishstall": "a fish market stall: a wooden counter under a teal and white striped canvas awning, silver "
                     "fish laid on crushed ice, a hanging scale",
    "onr_shrine": "a chunky square whitewashed coral-stone sea chapel shrine: a pointed sea-green tiled roof with a "
                  "bronze bell under it, a large carved scallop shell over an arched niche with candles, stone steps "
                  "at its foot and a hanging lantern",
    "onr_tarpot": "a black iron tar kettle steaming on a small stone hearth, a ladle in it",
    "onr_bollard": "a short black iron harbour mooring bollard with a rope looped around it",
    "onr_rowboat": "a small wooden rowing boat lying upside down on two trestles, its hull painted teal and white; "
                   "wide and low",
    "onr_fishbasket": "a round wicker basket full of shiny silver herring",
    "onr_kelpbarrel": "an open wooden barrel full of dried dark green kelp spilling over the rim",
    "onr_oars": "a tall narrow wooden rack holding three long oars and a boat hook standing upright",
    "gai_cairn": "a stacked cairn of grey fieldstones with a small red cloth flag on a stick at the top",
    "gai_chimes": "a small standing wooden post with a short arm at the top and a cluster of brass wind-chime tubes "
                  "hanging close under the arm; post and chimes one connected object; tall and narrow",
    "gai_vane": "a big bold brass rooster weather vane over an arrow and a cross with the letters N, E, S and W, on "
                "a short stubby wooden post on a small fieldstone base; the rooster and arrow big and bold, the post "
                "no taller than the vane itself",
    "gai_windsock": "a tall wooden pole with a red and white striped windsock flying sideways at its top",
    "gai_heather": "a low square planter of grey fieldstone filled with purple heather",
    "gai_drystone": "a short straight piece of dry-stone wall of stacked grey fieldstones with a mossy green turf "
                    "cap; wide and low",
    "gai_skep": "two dome-shaped woven straw beehive skeps sitting on a small wooden bench",
    "gai_wool": "a big woven wicker basket heaped with fluffy oatmeal-brown and grey sheep fleece",
    "gai_spinwheel": "an old wooden spinning wheel with a spool of cream wool yarn",
    "gai_ropecoil": "a big thick coil of pale twisted rope wound in a neat, clearly visible spiral, resting on a low "
                    "round stand of grey weathered planks",
    "gai_millstone": "a big round flat grey grinding stone with a square hole in its centre, standing upright on its "
                     "edge, a plump burlap flour sack leaning against it",
    "gai_barometer": "a fieldstone pedestal topped with a round brass storm-barometer dial with a glass face; tall "
                     "and narrow",
    "gai_trough": "a long wooden water trough for sheep with a bundle of hay beside it; wide and low",
    "gai_flagline": "two short wooden posts with a sagging string of small prayer flags in red, yellow, green, blue "
                    "and white between them; wide and low",
    "gai_herbs": "a small raised herb bed edged with fieldstone, green herbs, and a little wooden rack of drying "
                 "herb bundles",
}

# pack -> (town, canvas (w, h), layout description, rows of prop ids in reading order)
PACKS = {
    "onrac_small": (ONR, (1536, 1024), "a grid of 4 columns and 2 rows",
                    [["onr_crabpots", "onr_ropecoil", "onr_anchor", "onr_buoys"],
                     ["onr_tarpot", "onr_bollard", "onr_fishbasket", "onr_kelpbarrel"]]),
    "onrac_large": (ONR, (1024, 1024), "a grid of 2 columns and 2 rows",
                    [["onr_netframe", "onr_whalebone"], ["onr_fishstall", "onr_shrine"]]),
    "onrac_mixed": (ONR, (1536, 1024), "one row of 4: wide, tall, tall, wide",
                    [["onr_codrack", "onr_figurehead", "onr_oars", "onr_rowboat"]]),
    "gaia_small": (GAI, (1536, 1024), "a grid of 4 columns and 2 rows",
                   [["gai_cairn", "gai_heather", "gai_skep", "gai_wool"],
                    ["gai_spinwheel", "gai_ropecoil", "gai_millstone", "gai_herbs"]]),
    "gaia_tall": (GAI, (1536, 1024), "one row of 4",
                  [["gai_chimes", "gai_vane", "gai_windsock", "gai_barometer"]]),
    "gaia_wide": (GAI, (1024, 1536), "one column of 3 (one prop per row, top to bottom)",
                  [["gai_drystone"], ["gai_trough"], ["gai_flagline"]]),
}


def cells(pid: str) -> tuple[int, int]:
    j = json.loads((REPO / "assets-src/gen/approved/town/props_td.json").read_text())
    return tuple(j["props"][pid]["cells"])


def shape(w: int, h: int) -> str:
    return {(1, 1): "about as wide as it is tall (1 x 1 tiles)", (2, 1): "WIDE and LOW: twice as wide as tall "
            "(2 x 1 tiles)", (1, 2): "TALL and NARROW: twice as tall as wide (1 x 2 tiles)",
            (2, 2): "a big square prop (2 x 2 tiles)"}[(w, h)]


def font(n: int):
    for f in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            continue
    return ImageFont.load_default()


def collage(rows: list[list[str]]) -> Image.Image:
    tiles = [[Image.open(NATIVE / f"{p}.png").convert("RGBA") for p in r] for r in rows]
    tiles = [[t.resize((t.width * UP, t.height * UP), Image.NEAREST) for t in r] for r in tiles]
    cw = max(t.width for r in tiles for t in r)
    ch = max(t.height for r in tiles for t in r)
    ncol = max(len(r) for r in rows)
    W = GAP + ncol * (cw + GAP)
    H = GAP + len(rows) * (ch + LABEL + GAP)
    im = Image.new("RGB", (W, H), BG)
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


STYLE = ("Style: a 16-bit SNES JRPG town-map prop, exactly the pixel-art look of the in-game screenshot: "
         "three-quarter top-down view (seen from the front and a little above, like the houses and trees there), "
         "light from the top left, a crisp dark outline round each prop, cel shading with a limited palette, rich "
         "but slightly muted colours, true pixel detail (no blur, no soft airbrush gradients, no photo texture, no "
         "3D render look).")
RULES = ("Sheet rules (important, an automatic cutter reads this sheet): one flat pure magenta #FF00FF background "
         "everywhere, no gradient, no texture, no vignette; each prop a separate island of art with wide empty "
         "magenta space round it, no two props touching or overlapping and nothing crossing into a neighbour's "
         "area; no ground, no grass, no floor tile, no cast shadow, no text, no numbers, no labels, no grid lines, "
         "no frame; do not use magenta or hot pink anywhere in the props themselves. Exactly {n} props, no extra "
         "objects, no variations, no duplicates.")


def prompt(pack: str, session: bool) -> str:
    (town, flav, pal), (w, h), lay, rows = PACKS[pack]
    flat = [p for r in rows for p in r]
    lines = []
    for i, p in enumerate(flat, 1):
        cw, chh = cells(p)
        lines.append(f"{i}. {D[p]}. Shape: {shape(cw, chh)}.")
    order = (f"Layout: {lay}, in reading order (left to right, then top to bottom), props 1 to {len(flat)} as "
             "listed; each prop centred in its own area of the sheet, its base (where it would stand on the ground) "
             "at the bottom of its area.")
    body = "\n".join(lines)
    canvas = f"Canvas: {w} x {h} pixels ({'landscape' if w > h else 'portrait' if h > w else 'square'})."
    if session:
        head = (f"Here is a new reference image (current_props_{pack}.png): the current versions of {len(flat)} "
                f"{town} town props from my game, enlarged, numbered in the layout I want. Combine this with the same "
                f"previous references ({town}'s town concept board and the in-game {town} screenshot) and render "
                f"ONE new sprite sheet with a better, clearer, more detailed and more charming version of each of "
                f"these props. Use the numbered image for what each prop is and for the layout only; redraw every "
                f"prop fresh, do not trace it.")
    else:
        head = (f"Attached are three reference images from my 16-bit pixel-art JRPG: {town.lower()}_concept_board.png "
                f"(the approved look of {town}, {flav}), {town.lower()}_in_game.png (a screenshot of the town in the "
                f"game: match this pixel-art style, view angle and scale) and current_props_{pack}.png (the current "
                f"versions of {len(flat)} {town} props, enlarged and numbered in the layout I want). Render ONE new "
                f"sprite sheet with a better, clearer, more detailed and more charming version of each of these "
                f"props, in {town}'s palette ({pal}). Use the numbered image for what each prop is and for the layout "
                f"only; redraw every prop fresh, do not trace it.")
    return "\n\n".join([head, "The props:\n" + body, order, canvas, STYLE, RULES.format(n=len(flat))]) + "\n"


def opener(town) -> str:
    name, flav, pal = town
    return (f"I'm making town props for my 16-bit SNES-style pixel-art JRPG, and I'll ask you for several sprite "
            f"sheets in a row. Attached are the shared references for all of them: {name.lower()}_concept_board.png "
            f"(the approved look of {name}, {flav}; palette: {pal}) and {name.lower()}_in_game.png (a screenshot of "
            f"the town in the game: match its pixel-art style, three-quarter top-down view, top-left light and scale). "
            f"Please just acknowledge for now; the first sheet's request comes next.\n")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    art = REPO / "docs/art/town_themes"
    for key, (town, crop, board) in {"onrac": (ONR, ONR_CROP, art / "onrac/concept_onr_board.png"),
                                     "gaia": (GAI, GAI_CROP, art / "gaia/concept_gai_board.png")}.items():
        s = OUT / f"_shared_{key}"
        s.mkdir(exist_ok=True)
        shutil.copy(board, s / f"{key}_concept_board.png")
        shutil.copy(crop, s / f"{key}_in_game.png")
        (s / "opener_prompt.txt").write_text(opener(town))
    for pack, (town, (w, h), lay, rows) in PACKS.items():
        p = OUT / pack
        p.mkdir(exist_ok=True)
        collage(rows).save(p / f"current_props_{pack}.png")
        (p / "prompt.txt").write_text(prompt(pack, True))
        (p / "prompt_new_chat.txt").write_text(prompt(pack, False))
        flat = [x for r in rows for x in r]
        (p / "layout.json").write_text(json.dumps({"pack": pack, "town": town[0], "canvas": [w, h],
                                                   "order": [{"id": x, "cells": list(cells(x))} for x in flat],
                                                   "save_render_as": str(p / "render.png")}, indent=1) + "\n")


if __name__ == "__main__":
    main()
