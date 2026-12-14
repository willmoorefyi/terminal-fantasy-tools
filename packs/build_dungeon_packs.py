"""Build the ChatGPT sheet packs for the 51 Bedrock dungeon props (approved/dungeon/props_ar, pass AR).

    python3 -I build_dungeon_packs.py <repo> <native_dir> <out_dir>
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

REPO, NATIVE, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
T, UP, GAP, LABEL = 48, 3, 36, 30
BG = (255, 0, 255)
WALL = "mounted on a dungeon wall face (drawn flat against the wall, seen from the front)"

D = {   # prop -> description, written from today's art
    "portcullis_closed": "a closed iron portcullis of vertical bars in a round-arched grey stone doorway, the arch "
                         "filling the whole 2x2 area, " + WALL,
    "portcullis_open": "the SAME stone doorway with its portcullis raised out of sight: an empty dark arched opening "
                       "in the same grey stone frame, " + WALL,
    "iron_door": "a heavy riveted iron double door in the same round-arched grey stone doorway, " + WALL,
    "bar_gate": "a barred wooden double door bound with iron in the same round-arched grey stone doorway, " + WALL,
    "bookshelf_ruined": "a broken old wooden bookshelf with tattered books, a candle stub and a skull on its shelves",
    "clam_altar": "a giant deep-blue clam shell open on a dark stone pedestal, a pearl glowing inside it",
    "standing_torch": "a tall wooden standing torch with a burning flame on top",
    "brazier_tall": "a tall slender iron brazier on a pole with a burning fire in its bowl",
    "candelabra": "a tall brass candelabra with three lit candles",
    "fire_idol": "a small red horned demon idol with glowing eyes on a dark stone plinth, flames in its horns",
    "light_pylon": "an ancient metal pillar with a glowing cyan light tube down its middle (sky-castle technology)",
    "drake_brazier": "a black iron brazier on clawed dragon legs with a burning fire",
    "wall_torch": "a burning torch in an iron sconce on a grey stone wall block, " + WALL,
    "cauldron_brew": "a black iron cauldron on three legs bubbling with green brew",
    "cauldron_fire": "a small black iron fire pot on three legs with a burning fire",
    "fiend_brazier": "a black iron cauldron with horned rim burning with purple flames",
    "sun_brazier": "a golden sun-temple brazier bowl with a bright yellow fire",
    "bog_lantern": "a crooked mossy wooden lantern post with a dim swamp light",
    "lava_vent": "a small black volcanic rock cone with glowing lava inside",
    "magma_mound": "a low black rock mound split by a glowing orange lava flow, wide and low",
    "mushrooms_glow": "a cluster of glowing green cave mushrooms on a mossy rock",
    "console": "an ancient sky-castle machine console with a glowing cyan screen",
    "cage_hanging": "an iron cage hanging on a long chain from the ceiling, a skull inside",
    "wall_chains": "rusty iron shackles and chains hanging on the wall, " + WALL,
    "crystal_tall": "a tall violet crystal spire growing from a rock",
    "stalagmite": "a tall brown rock stalagmite",
    "obsidian_spire": "a tall black obsidian spire with violet glints",
    "ice_pillar": "a tall pillar of pale blue ice with icicles",
    "ice_spire": "a tall pointed spike of blue ice",
    "frozen_knight": "a knight frozen solid inside a tall block of clear blue ice",
    "kelp": "tall green kelp fronds growing from a rock",
    "pipes": "two tall rusty bronze pipes standing side by side (sky-castle machinery)",
    "obelisk": "a tall pale sandstone obelisk carved with runes on a little gold rubble base",
    "ruin_column_rune": "a broken violet stone column with glowing purple rune cracks",
    "sealed_coffin": "an upright violet stone sarcophagus sealed with glowing runes",
    "stone_coffin": "an upright grey stone coffin with iron bands",
    "cage_floor": "a small iron cage on the floor with a skull inside",
    "cobweb": "a big white cobweb in a corner, " + WALL,
    "bone_pile": "a small heap of old bones and a skull",
    "skull": "a single yellowed skull",
    "skeleton_slumped": "a dark skeleton slumped on the floor",
    "barrels": "two wooden barrels standing side by side",
    "barrel_tipped": "a wooden barrel lying on its side",
    "crystal_cluster": "a cluster of violet crystals on a brown rock",
    "mine_cart_gold": "a small wooden mine cart full of gold",
    "mine_cart_ore": "a small wooden mine cart full of grey ore",
    "ice_shards": "two small spikes of blue ice",
    "ice_block": "a square block of clear blue ice",
    "coral_pink": "a branching pink and red coral",
    "robot_husk": "the round rusted bronze shell of a fallen ancient robot",
    "sand_urn": "a blue and gold painted clay urn",
}

PACKS = {   # pack -> rows (footprints come from the sheet)
    "ar_doors": [["portcullis_closed", "portcullis_open", "iron_door"], ["bar_gate", "bookshelf_ruined", "clam_altar"]],
    "ar_lit_tall": [["standing_torch", "brazier_tall", "candelabra", "fire_idol", "light_pylon", "drake_brazier"]],
    "ar_lit_small": [["wall_torch", "cauldron_brew", "cauldron_fire", "fiend_brazier", "sun_brazier"],
                     ["bog_lantern", "lava_vent", "mushrooms_glow", "console", "magma_mound"]],
    "ar_tall_a": [["cage_hanging", "wall_chains", "crystal_tall", "stalagmite"],
                  ["obsidian_spire", "ice_pillar", "ice_spire", "frozen_knight"]],
    "ar_tall_b": [["kelp", "pipes", "obelisk", "ruin_column_rune", "sealed_coffin", "stone_coffin"]],
    "ar_small_a": [["cage_floor", "cobweb", "bone_pile", "skull", "skeleton_slumped"],
                   ["barrels", "barrel_tipped", "crystal_cluster", "mine_cart_gold", "mine_cart_ore"]],
    "ar_small_b": [["ice_shards", "ice_block", "coral_pink", "robot_husk", "sand_urn"]],
}
CROPS = [("marsh-cave-b2", "wall_torch"), ("cavern-earth-b1", "mine_cart_ore")]   # in-game references (dungeon look)


def font(n: int):
    for f in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            continue
    return ImageFont.load_default()


def sizes() -> dict[str, tuple[int, int]]:
    d = json.loads((REPO / "assets-src/gen/approved/dungeon/props_ar.json").read_text())
    return {k: tuple(v["cells"]) for k, v in d["props"].items()}


def tile(pid: str, size) -> Image.Image:
    w, h = size
    im = Image.open(NATIVE / f"{pid}.png").convert("RGBA")
    big = im.resize((im.width * UP, im.height * UP), Image.Resampling.NEAREST)
    d = ImageDraw.Draw(big)
    s = T * UP
    for x in range(w + 1):
        d.line([(x * s, 0), (x * s, h * s)], fill=(255, 255, 255, 140))
    for y in range(h + 1):
        d.line([(0, y * s), (w * s, y * s)], fill=(255, 255, 255, 140))
    return big


def collage(rows, sz) -> Image.Image:
    tiles = [[tile(p, sz[p]) for p in r] for r in rows]
    rowh = [max(t.height for t in r) for r in tiles]
    widths = [sum(t.width for t in r) + GAP * (len(r) + 1) for r in tiles]
    im = Image.new("RGB", (max(widths), sum(rowh) + len(rows) * (LABEL + GAP) + GAP), BG)
    d = ImageDraw.Draw(im)
    f, n, y = font(22), 0, GAP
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


def crop(mid: str, prop: str, out: Path) -> None:
    sys.path.insert(0, str(REPO / "assets-src/tools/layouts"))
    import props_ar_maps as M
    x, y = next((r[1], r[2]) for r in M.DRESS[mid] if r[0] == prop)
    src = yaml.safe_load((REPO / f"assets-src/maps/{mid}.yaml").read_text())
    rows = src["ground"].rstrip("\n").split("\n")
    W, H = len(rows[0]), len(rows)
    x0, y0 = max(0, min(x - 8, W - 18)), max(0, min(y - 4, H - 10))
    subprocess.run([sys.executable, "-I", str(REPO / "assets-src/tools/build_map.py"), "--preview", mid, str(x0),
                    str(y0), str(min(W, x0 + 18)), str(min(H, y0 + 10)), str(out)], check=True, capture_output=True,
                   cwd=REPO)


STYLE = ("Style: 16-bit SNES JRPG dungeon props, exactly the pixel-art look of the in-game screenshots (and of the "
         "ChatGPT props, icons and set pieces you drew for my game before, if this chat has them): three-quarter "
         "top-down view, light from the top left, a crisp dark outline, cel shading with a limited palette, bold "
         "readable shapes, true pixel detail (no blur, no soft airbrush gradients, no photo texture, no realistic "
         "rendering, no 3D render look). Each prop fills its tile footprint well, its base on the bottom edge of its "
         "area; a lit prop keeps its flame or glow in the natural place (a torch's flame on top, a brazier's in its "
         "bowl).")
RULES = ("Sheet rules (important, an automatic cutter reads this sheet): one flat pure magenta #FF00FF background "
         "everywhere, no gradient, no texture, no vignette; each prop ONE separate island of art (a prop made of "
         "several things, like two barrels, drawn touching as one group) with wide empty magenta space round it, no "
         "two props touching and nothing crossing into a neighbour's area; no floor tile, no ground, no wall behind "
         "the floor props, no cast shadow, no glow halo spilling onto the background, no text, no numbers, no "
         "labels, no grid lines, no frame; do not use magenta or hot pink anywhere in the props. Exactly {n} props, "
         "no extra objects, no variations, no duplicates.")


def size_text(w: int, h: int) -> str:
    shape = "square" if w == h else ("wider than tall" if w > h else "taller than wide")
    return f"{w} tile{'s' if w > 1 else ''} wide x {h} tile{'s' if h > 1 else ''} tall ({shape})"


def prompt(pack: str, sz, crops: list[str]) -> str:
    rows = PACKS[pack]
    flat = [p for r in rows for p in r]
    refs = [f"current_{pack}.png (the current versions of these {len(flat)} props, enlarged, numbered in the layout "
            "I want, with each prop's tile grid)"] + [f"{c} (a screenshot of a dungeon in the game: match this style, "
                                                       "view and scale)" for c in crops]
    head = ("Here are new reference images for my 16-bit pixel-art JRPG: " + "; ".join(refs) + ". The current props "
            "were made with another image model and look too realistic and painted next to the rest of the game. "
            f"Render ONE new sprite sheet with a better, clearer, more charming 16-bit version of each of these "
            f"{len(flat)} dungeon props. Use the numbered image for what each prop is, its footprint and the layout "
            "only; redraw every prop fresh, do not trace it.")
    lines = [f"{i}. {D[p]}. Footprint: {size_text(*sz[p])}." for i, p in enumerate(flat, 1)]
    order = (f"Layout: {len(rows)} row{'s' if len(rows) > 1 else ''} ({', '.join(str(len(r)) for r in rows)} props), "
             f"in reading order (left to right, then top to bottom), props 1 to {len(flat)} as listed; each prop "
             "centred in its own area.")
    extra = ("\n\nThe four doorways (1 to 4) are one set: the same arched grey stone frame, the same size and "
             "position in their 2x2 areas; only what fills the opening differs." if pack == "ar_doors" else "")
    return "\n\n".join([head, "The props:\n" + "\n".join(lines) + extra, order,
                        "Canvas: 1536 x 1024 pixels (landscape).", STYLE, RULES.format(n=len(flat))]) + "\n"


def main() -> None:
    sz = sizes()
    OUT.mkdir(parents=True, exist_ok=True)
    shared = OUT / "_crops"
    shared.mkdir(exist_ok=True)
    names = []
    for mid, prop in CROPS:
        name = f"ingame_{mid}.png"
        crop(mid, prop, shared / name)
        names.append(name)
    seen = []
    for pack, rows in PACKS.items():
        p = OUT / pack
        p.mkdir(exist_ok=True)
        flat = [x for r in rows for x in r]
        seen += flat
        collage(rows, sz).save(p / f"current_{pack}.png")
        for n in names:
            (p / n).write_bytes((shared / n).read_bytes())
        (p / "prompt.txt").write_text(prompt(pack, sz, names))
        (p / "layout.json").write_text(json.dumps({"pack": pack, "canvas": [1536, 1024], "rows": len(rows),
                                                   "order": [{"id": x, "cells": list(sz[x])} for x in flat]},
                                                  indent=1) + "\n")
    assert sorted(seen) == sorted(sz) == sorted(D), (set(sz) ^ set(seen), set(D) ^ set(sz))


if __name__ == "__main__":
    main()
