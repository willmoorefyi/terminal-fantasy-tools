"""Build the ChatGPT sheet packs for the town-theme set pieces (group 1: 40 placed pieces of approved/town/theme_*).

    python3 -I build_setpiece_packs.py <repo> <out_dir>

Each pack folder: current_<pack>.png (today's pieces in the requested layout, numbered, tile grid drawn, a passage
opening marked), the towns' concept boards, one in-game crop per town, prompt.txt (attach every image in the folder),
layout.json (the importer's contract).
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

REPO, OUT = Path(sys.argv[1]), Path(sys.argv[2])
T, UP, GAP, LABEL = 48, 3, 36, 30
BG = (255, 0, 255)
APP = REPO / "assets-src/gen/approved/town"

TOWNS = {   # theme -> (name, flavour, concept board, the map its crop comes from)
    "cornelia": ("Cornelia", "a classic medieval royal village", "cornelia/concept_cor_board.png", "cornelia"),
    "crescent": ("Crescent Lake", "a canal city like Venice: rose, ochre and sienna palazzi",
                 "crescent/concept_cre_board.png", "crescent"),
    "elfheim": ("Elfheim", "the elf city: moonstone, verdigris, violet glass, the forest grown into the town",
                "elfheim/concept_elf_board.png", "elfheim"),
    "gaia": ("Gaia", "a highland wind town of weather-watchers: fieldstone, turf, brass, prayer flags",
             "gaia/concept_gai_board.png", "gaia"),
    "lufenia": ("Lufenia", "marble Rome after its own machine age: white marble, gold ribs, cyan light",
                "lufenia/concept_luf_board.png", "lufenia"),
    "onrac": ("Onrac", "a tidal pilgrim harbour: whitewash, coral, sea glass, teal lanterns",
              "onrac/concept_onr_board.png", "onrac"),
    "melmond": ("Melmond", "a farming village under a vampire's siege: ash timber, boarded windows, graves, braziers",
                "melmond/concept_mel_board.png", "melmond"),
    "pravoka": ("Pravoka", "a salt-stained pirate port: tar-black timber, slate, striped red and cream awnings",
                "pravoka/concept_pra_board.png", "pravoka"),
    "dwarf": ("the Cave of the Dwarves", "the dwarves' grand hall under the mountain: carved stone, bronze, forge fire",
              "dwarf-hall/concept_dwf_board.png", "dwarf-hall"),
    "dragon": ("Cardia Deep", "the dragon great village under the Cardia isles: black basalt, gold, ember light",
               "../cardia/concept_cd_hall2.png", "cardia-deep"),
}

D = {   # piece -> description (written from today's art: the names are older than some pieces)
    "cor_board": "a low wooden plank platform (a market stage) on short posts",
    "cor_haycart": "a wooden farm cart heaped with golden hay, two big spoked wheels, its shafts resting on the ground",
    "cor_well": "a round grey stone village well under a steep little shingled wooden roof",
    "cre_gondola": "a black Venetian gondola with red cushions moored between two striped mooring poles, one flying a "
                   "small blue flag",
    "cre_gondola2": "a black gondola seen end-on (tall and narrow), its curled prow up, tied to a striped pole",
    "cre_wellhead": "a tall grey stone gate-shrine with a carved wooden door and a gold lion statue on its top",
    "elf_tree": "a great elven tree: a twisting brown trunk with a white stone spiral stair winding round it, a wide "
                "green canopy hung with glowing gold lanterns, on a small grassy mound",
    "elf_moongate": "two white moonstone arches side by side, a round moon gate and a smaller spired gate with a "
                    "violet crystal tip, touching on one shared moonstone base (drawn as ONE connected group)",
    "elf_lamp": "a slender silver elven lamp post wound with ivy, a glowing pale-blue glass lantern on top",
    "elf_pool": "a small still pond of clear blue water with green lily pads round its edge",
    "gai_kite": "a tall Gaia kite tower: a timber-framed tower with a green turf roof and a chimney on a fieldstone "
                "base, two round doors, blue shutters and a pennant flying from its roof",
    "gai_flagpole": "a slender wooden flagpole with a small red pennant, a tiny fieldstone wayside shrine and a little "
                    "glass orb on a post at its foot, all touching on one shared base (ONE connected group)",
    "gai_shrine": "a storm glass: a big glowing blue glass dome on a grey stone pedestal, a brass weather vane on top",
    "luf_aqueduct": "a section of white marble colonnade with a cyan light pouring down one side like a waterfall",
    "luf_forum": "a round white marble fountain of glowing cyan water with a tall crystal-tipped marble pillar rising "
                 "from its centre",
    "luf_legionary": "a white marble statue of an armoured legionary with a gold crest, on a square plinth",
    "luf_pylon": "a slender white marble lamp pylon with a glowing cyan crystal lamp at its top",
    "luf_cupola": "a low copper-red dome with gold ribs (a garden pavilion roof), wide and low",
    "onr_lantern": "a teal stone lantern pillar with a glowing sea-glass lamp, a curling teal wave sculpture at its foot",
    "onr_netrack": "a tall wooden post with a crossbar hung with a teal lantern and a rolled fishing net, a pale rock "
                   "and shells at its foot",
    "onr_shells": "a little heap of big pale seashells",
    "mel_barricade": "a siege barricade: a fence of sharpened wooden stakes and a plank gate, a hay barrel, a cart "
                     "wheel, sandbags and a burning torch, all one connected piece, wide and low",
    "mel_brazier": "an iron fire grate on short legs with a burning fire",
    "mel_cross": "a dark iron grave cross on a small mound",
    "mel_stone": "a dark weathered rounded gravestone on a small mound",
    "pra_stall": "a harbour market stall with a red and white striped awning, spices on its counter, a hanging cloth "
                 "sign on a post and two little barrels beside it (ONE connected group)",
    "pra_cargo": "a pile of wooden cargo barrels and burlap sacks on the quay, wide and low",
    "dwf_forge": "a dwarven stone forge hearth with a roaring fire, logs stacked at its side, on a stone floor slab",
    "dwf_cart": "a dwarven iron mine cart with bronze bands heaped with gold ore, on a short piece of rail",
    "dwf_king": "a dark stone statue of an armoured dwarf king holding a great sword, on a stone plinth",
    "dwf_pillar": "a short thick dark stone pillar with a bronze band",
    "dwf_anvil": "a small iron anvil with a hammer on a wooden block",
    "drg_arch": "a huge black basalt archway with dragon-wing crests: two pillars with a lintel across the top; the "
                "two OUTER columns are its jambs (they stand against a wall), the two MIDDLE columns are the open "
                "walkway under the lintel (yellow-framed in my reference: people walk under there, so keep them open "
                "below the lintel)",
    "drg_throne": "a black basalt dragon throne with spread stone wings on a stepped dais, a red carpet up its steps",
    "drg_statue_big": "a big black basalt statue of a sitting winged dragon on a plinth",
    "drg_nest": "a dragon nest: a ring of grey stones with glowing embers and three speckled dragon eggs, a black "
                "serpent dragon curled round it",
    "drg_hoard": "a heap of gold coins scattered with a few blue gems, wide and low",
    "drg_perch": "a slender black basalt post topped with a tiny dragon figure",
    "drg_pillar": "a thick black basalt pillar with a gold band, a coiled dragon carved on its top",
    "drg_statue": "a small black basalt statue of a sitting winged dragon on a plinth",
}

PACKS = {   # pack -> (towns, canvas, rows of pieces)
    "sp_cornelia_crescent": (["cornelia", "crescent"], (1536, 1024),
                             [["cor_board", "cor_haycart", "cor_well"], ["cre_gondola", "cre_gondola2", "cre_wellhead"]]),
    "sp_elfheim_gaia": (["elfheim", "gaia"], (1536, 1024),
                        [["elf_tree", "elf_moongate", "elf_lamp", "elf_pool"], ["gai_kite", "gai_flagpole", "gai_shrine"]]),
    "sp_lufenia_onrac": (["lufenia", "onrac"], (1536, 1024),
                         [["luf_aqueduct", "luf_forum", "luf_legionary", "luf_pylon"],
                          ["luf_cupola", "onr_lantern", "onr_netrack", "onr_shells"]]),
    "sp_melmond_pravoka": (["melmond", "pravoka"], (1536, 1024),
                           [["mel_barricade", "mel_brazier", "mel_cross", "mel_stone"], ["pra_stall", "pra_cargo"]]),
    "sp_dwarf": (["dwarf"], (1536, 1024), [["dwf_forge", "dwf_cart", "dwf_king"], ["dwf_pillar", "dwf_anvil"]]),
    "sp_cardia": (["dragon"], (1536, 1024),
                  [["drg_arch", "drg_throne", "drg_statue_big"],
                   ["drg_nest", "drg_hoard", "drg_perch", "drg_pillar", "drg_statue"]]),
}
OPENING = {"drg_arch": [[1, 1], [2, 1], [1, 2], [2, 2]]}


def font(n: int):
    for f in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            continue
    return ImageFont.load_default()


def native() -> tuple[dict[str, Image.Image], dict[str, tuple[int, int]]]:
    """Each piece's native art from its theme sheet's cells (<piece>_<r>_<c>), and its footprint."""
    imgs, sizes = {}, {}
    for f in sorted(APP.glob("theme_*.json")):
        d = json.loads(f.read_text())
        sheet = Image.open(f.with_suffix(".png")).convert("RGBA")
        tile = d.get("tile", T)
        found: dict[str, dict] = {}
        for r, row in enumerate(d.get("cells", [])):
            for c, n in enumerate(row):
                m = re.match(r"(.*)_(\d+)_(\d+)$", n or "")
                if m and m.group(1) in D:
                    found.setdefault(m.group(1), {})[(int(m.group(2)), int(m.group(3)))] = (r, c)
        for pid, cells in found.items():
            h = max(k[0] for k in cells) + 1
            w = max(k[1] for k in cells) + 1
            im = Image.new("RGBA", (w * T, h * T))
            for (pr, pc), (r, c) in cells.items():
                im.alpha_composite(sheet.crop((c * tile, r * tile, (c + 1) * tile, (r + 1) * tile)), (pc * T, pr * T))
            imgs[pid], sizes[pid] = im, (w, h)
    return imgs, sizes


def tile(pid: str, im: Image.Image, size: tuple[int, int]) -> Image.Image:
    w, h = size
    big = im.resize((im.width * UP, im.height * UP), Image.Resampling.NEAREST)
    d = ImageDraw.Draw(big)
    s = T * UP
    for col, row in OPENING.get(pid, []):
        d.rectangle([col * s + 2, row * s + 2, (col + 1) * s - 3, (row + 1) * s - 3], outline=(255, 230, 0, 255), width=4)
    for x in range(w + 1):
        d.line([(x * s, 0), (x * s, h * s)], fill=(255, 255, 255, 140))
    for y in range(h + 1):
        d.line([(0, y * s), (w * s, y * s)], fill=(255, 255, 255, 140))
    return big


def collage(rows, imgs, sizes) -> Image.Image:
    tiles = [[tile(p, imgs[p], sizes[p]) for p in r] for r in rows]
    rowh = [max(t.height for t in r) for r in tiles]
    widths = [sum(t.width for t in r) + GAP * (len(r) + 1) for r in tiles]
    im = Image.new("RGB", (max(widths), sum(rowh) + len(rows) * (LABEL + GAP) + GAP), BG)
    d = ImageDraw.Draw(im)
    f = font(22)
    n, y = 0, GAP
    for r, h in zip(tiles, rowh):
        x = GAP
        for t in r:
            n += 1
            im.paste(t, (x, y + h - t.height), t)
            d.text((x + t.width // 2, y + h + 6), str(n), fill=(255, 255, 255), font=f, anchor="mt", stroke_width=3,
                   stroke_fill=(0, 0, 0))
            x += t.width + GAP
        y += h + LABEL + GAP
    return im


def crop(town: str, pieces: list[str], out: Path) -> None:
    """An in-game crop of the town map round its first placed piece of this pack."""
    mid = TOWNS[town][3]
    src = yaml.safe_load((REPO / f"assets-src/maps/{mid}.yaml").read_text())
    for o in src.get("objects") or []:
        ps = [p for r in (o.get("parts") or []) for p in r if p]
        if any(re.match(rf"({'|'.join(pieces)})_\d+_\d+$", p.split("@")[0]) for p in ps):
            x, y = o["x"], o["y"]
            W, H = len(src["ground"].split("\n")[0]), len(src["ground"].rstrip("\n").split("\n"))
            x0, y0 = max(0, min(x - 8, W - 18)), max(0, min(y - 4, H - 10))
            subprocess.run([sys.executable, "-I", str(REPO / "assets-src/tools/build_map.py"), "--preview", mid,
                            str(x0), str(y0), str(min(W, x0 + 18)), str(min(H, y0 + 10)), str(out)],
                           check=True, capture_output=True, cwd=REPO)
            return


STYLE = ("Style: 16-bit SNES JRPG town and dungeon map props, exactly the pixel-art look of the in-game screenshots "
         "(the same look as the ChatGPT props and world-map icons you drew for my game before, if this chat has "
         "them): three-quarter top-down view, light from the top left, a crisp dark outline, cel shading with a "
         "limited palette, bold readable shapes, true pixel detail (no blur, no soft airbrush gradients, no photo "
         "texture, no realistic rendering, no 3D render look). Each piece fills its tile footprint well, its base on "
         "the bottom edge of its area.")
RULES = ("Sheet rules (important, an automatic cutter reads this sheet): one flat pure magenta #FF00FF background "
         "everywhere, no gradient, no texture, no vignette; each piece a separate island of art with wide empty "
         "magenta space round it, no two pieces touching and nothing crossing into a neighbour's area; no floor "
         "tile, no ground, no grass, no cast shadow, no text, no numbers, no labels, no grid lines, no yellow frames "
         "(those are only in my reference), no frame; do not use magenta or hot pink anywhere in the pieces. Exactly "
         "{n} pieces, no extra objects, no variations, no duplicates.")


def size_text(w: int, h: int) -> str:
    shape = "square" if w == h else ("wider than tall" if w > h else "taller than wide")
    return f"{w} tiles wide x {h} tiles tall ({shape})"


def prompt(pack: str, sizes) -> str:
    towns, (w, h), rows = PACKS[pack]
    flat = [p for r in rows for p in r]
    names = " and ".join(TOWNS[t][0] for t in towns)
    refs = [f"current_{pack}.png (the current versions of these {len(flat)} pieces, enlarged, numbered in the layout "
            "I want, with each piece's tile grid)"]
    for t in towns:
        refs.append(f"board_{t}.png ({TOWNS[t][0]}'s approved concept board: {TOWNS[t][1]})")
        refs.append(f"ingame_{t}.png (a screenshot of {TOWNS[t][0]} in the game: match this style, view and scale)")
    head = (f"Here are new reference images for my 16-bit pixel-art JRPG: " + "; ".join(refs) + ". The current "
            f"pieces were made with another image model and look too realistic and painted next to the rest of the "
            f"game. Render ONE new sprite sheet with a better, clearer, more charming 16-bit version of each of these "
            f"{names} set pieces, in each town's own palette and building language. Use the numbered image for what "
            f"each piece is, its footprint and the layout only; redraw every piece fresh, do not trace it.")
    lines = [f"{i}. {D[p]}. Footprint: {size_text(*sizes[p])}." for i, p in enumerate(flat, 1)]
    order = (f"Layout: {len(rows)} rows ({', '.join(str(len(r)) for r in rows)} pieces), in reading order (left to "
             f"right, then top to bottom), pieces 1 to {len(flat)} as listed; each piece centred in its own area.")
    canvas = f"Canvas: {w} x {h} pixels ({'landscape' if w > h else 'portrait' if h > w else 'square'})."
    return "\n\n".join([head, "The pieces:\n" + "\n".join(lines), order, canvas, STYLE, RULES.format(n=len(flat))]) + "\n"


def main() -> None:
    imgs, sizes = native()
    OUT.mkdir(parents=True, exist_ok=True)
    seen = []
    for pack, (towns, (w, h), rows) in PACKS.items():
        p = OUT / pack
        p.mkdir(exist_ok=True)
        flat = [x for r in rows for x in r]
        seen += flat
        collage(rows, imgs, sizes).save(p / f"current_{pack}.png")
        for t in towns:
            Image.open(REPO / "docs/art/town_themes" / TOWNS[t][2]).convert("RGB").save(p / f"board_{t}.png")
            crop(t, flat, p / f"ingame_{t}.png")
        (p / "prompt.txt").write_text(prompt(pack, sizes))
        (p / "layout.json").write_text(json.dumps(
            {"pack": pack, "canvas": [w, h], "rows": len(rows),
             "order": [{"id": x, "cells": list(sizes[x]), "opening": OPENING.get(x, [])} for x in flat]},
            indent=1) + "\n")
        (OUT / "_native").mkdir(exist_ok=True)
        for x in flat:
            imgs[x].save(OUT / "_native" / f"{x}.png")
    assert sorted(seen) == sorted(D), set(D) ^ set(seen)


if __name__ == "__main__":
    main()
