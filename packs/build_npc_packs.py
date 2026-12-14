"""Build the ChatGPT packs for the 26 Bedrock NPC field sheets, two characters per image (13 packs).

    python3 -I build_npc_packs.py <repo> <queen_pack_dir> <out_dir>
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO, QUEEN, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
UP = 4

# id -> (band, height px, description, wanders?)
NPC = {
    "dwarf_miner": ("dwarf", 70, "a young dwarf miner: ginger beard, a bronze mining helmet, a teal work shirt with "
                    "braces, brown boots, a big orange pack on his back", True),
    "dwarf_smith": ("dwarf", 70, "Smyth the dwarf blacksmith: bald, a thick dark-brown beard, a leather apron over a "
                    "green shirt, bare strong arms", False),
    "dwarf_elder": ("dwarf", 69, "a dwarf elder: a long white beard and white hair, a deep blue robe with gold trim",
                    False),
    "dwarf_guard": ("dwarf", 69, "a dwarf guard: a bronze helm, a braided brown beard, a dark blue tunic and bronze "
                    "armour plates", False),
    "dwarf_woman": ("dwarf", 71, "a dwarf woman: long copper-red hair, a green dress with a brown apron", False),
    "dwarf_child": ("child", 54, "a dwarf child: copper-red hair, a green dress; small and round-faced", True),
    "dwarf_trader": ("dwarf", 69, "a dwarf trader: a green cap, a brown beard, a green tunic, a travelling pack on "
                     "his back", False),
    "dwarf_nerrick": ("dwarf", 68, "Nerrick the dwarf canal foreman: a wide-brimmed brown hat, a brown beard, a "
                      "leather vest over a shirt, work boots", False),
    "bahamut": ("tall", 91, "Bahamut, the Dragon King, in his upright dragon-man form: silver-white and gold scales, "
                "great golden horns, a long tail, regal and calm", False),
    "dragon_elder": ("tall", 93, "a dragon-kin elder: an upright green dragon-man in a long green robe, small horns, "
                     "a long tail", False),
    "dragon_guard": ("tall", 91, "a dragon-kin guard: an upright red dragon-man with horns, blue and red armour, a "
                     "long tail", False),
    "dragon_youth": ("tall", 91, "a young dragon-kin: an upright teal dragon-man with a crest, a light tunic, a long "
                     "tail", True),
    "dragon_matron": ("tall", 91, "a dragon-kin matron: an upright tawny-orange dragon-woman in a cream and orange "
                      "robe, horns, a long tail", False),
    "dragon_sage": ("tall", 94, "a dragon-kin sage: an upright pale silver-grey dragon-man in a long white and silver "
                    "robe, long horns, a long tail", False),
    "dragon_hatchling": ("small", 64, "a dragon hatchling: a small upright pink dragon child with little horns and a "
                         "short tail", True),
    "fairy": ("small", 62, "the spring fairy: a small girl with long pale-teal hair, a white dress and translucent "
              "wings; she floats lightly", False),
    "luf_citizen_m": ("adult", 92, "a Lufenian citizen (man): short brown hair, a teal tunic with a gold sash and a "
                      "short teal cape (the sky-folk of a marble Roman city)", True),
    "luf_citizen_f": ("adult", 92, "a Lufenian citizen (woman): long brown hair, a teal gown with gold trim", True),
    "luf_senator": ("adult", 92, "a Lufenian senator: an old man with a white beard in a white toga with a gold "
                    "border", False),
    "dr_unne": ("old", 88, "Dr. Unne the scholar: an old man with white hair, round glasses, a green waistcoat and "
                "jacket", False),
    "sage_star": ("adult", 92, "the star sage: a wizard with a long white beard, a tall pointed blue hat with stars and "
                  "a blue robe, a staff", False),
    "sage_earth": ("adult", 92, "the earth sage: an old woman in a deep green hooded cloak, grey hair", False),
    "sage_flame": ("adult", 92, "the flame sage: an old bald man with a white beard in an orange robe", False),
    "mermaid": ("adult", 89, "a mermaid of the sea shrine: long teal hair, a pink shell top, a long teal fish tail "
                "instead of legs (her 'steps' are the tail swaying)", False),
    "robot_ancient": ("adult", 89, "an ancient robot of the sky castle: a verdigris-green bronze robot, round head with "
                      "a glowing eye, weathered", False),
    "robot_sentry": ("adult", 92, "a sky-castle sentry robot: a silver-grey steel robot with red eyes and armour "
                     "plates", False),
}
PAIRS = [("dwarf_miner", "dwarf_smith"), ("dwarf_elder", "dwarf_guard"), ("dwarf_woman", "dwarf_child"),
         ("dwarf_trader", "dwarf_nerrick"), ("bahamut", "dragon_elder"), ("dragon_guard", "dragon_youth"),
         ("dragon_matron", "dragon_sage"), ("dragon_hatchling", "fairy"), ("luf_citizen_m", "luf_citizen_f"),
         ("luf_senator", "dr_unne"), ("sage_star", "sage_earth"), ("sage_flame", "mermaid"),
         ("robot_ancient", "robot_sentry")]
SIZE = {"adult": "about 88 px tall (like references A and B)", "old": "about 84 px tall (like reference C)",
        "tall": "about 90 px tall, the tallest (horns may reach the top of the cell)",
        "dwarf": "about 70 px tall: a stocky dwarf, about 3/4 of an adult's height, broad",
        "child": "about 54 px tall (like reference D)", "small": "about 63 px tall: small and light"}


def font(n: int):
    for f in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            continue
    return ImageFont.load_default()


def current(a: str, b: str) -> Image.Image:
    ims = [Image.open(REPO / f"assets-src/gen/approved/{c}/field.png").convert("RGBA").crop((0, 0, 144, 288))
           for c in (a, b)]
    for im in ims:          # the Bedrock sheets' side row faces RIGHT (a defect: the game reads it as facing left);
        for k in range(3):  # mirror each side frame so the reference shows the wanted LEFT-facing profile
            box = (k * 48, 192, (k + 1) * 48, 288)
            im.paste(im.crop(box).transpose(Image.Transpose.FLIP_LEFT_RIGHT), box)
    ims = [i.resize((i.width * UP, i.height * UP), Image.Resampling.NEAREST) for i in ims]
    gap = 120
    out = Image.new("RGB", (ims[0].width * 2 + gap * 3, ims[0].height + 90), (255, 0, 255))
    d = ImageDraw.Draw(out)
    for k, (im, label) in enumerate(zip(ims, ("1", "2"))):
        x = gap + k * (im.width + gap)
        out.paste(im, (x, 60), im)
        d.text((x + im.width // 2, 8), label, fill=(255, 255, 255), font=font(40), anchor="mt", stroke_width=4,
               stroke_fill=(0, 0, 0))
    return out


def prompt(a: str, b: str) -> str:
    def char(n: int, c: str) -> str:
        band, _, desc, wander = NPC[c]
        walk = (" This character walks around in the game, so the two step frames matter: clear, opposite steps."
                if wander else "")
        return f"Character {n}: {desc}. Height: {SIZE[band]}.{walk}"
    return f"""Attached are poses_reference.png (four existing overworld townsfolk from my 16-bit JRPG, references A to D: an adult man, an adult woman, an old man and a child, enlarged with big square pixels), walk_reference_boy.png (a correct walking sheet) and current_npcs.png (the CURRENT versions of two of my NPCs, numbered 1 and 2: they were made with another image model; keep who they are, their colours and their outfits, but redraw them better in my game's clean 16-bit style).

Each character is a 3 x 3 field sprite sheet: the rows, top to bottom, are DOWN (walking toward the viewer, front view, face visible), UP (walking away, seen from behind, no face) and LEFT (side profile facing LEFT); the columns, left to right, are stand, step with the left foot forward, step with the right foot forward. Use the references only for the layout, the size, the pose of every frame and the pixel-art style.

Render ONE image with TWO such sheets side by side: character 1's 3 x 3 sheet on the left, character 2's on the right, with a wide empty gap between the two sheets (at least a quarter of one sheet's width).

{char(1, a)}
{char(2, b)}

Layout of each sheet (keep it exactly): 3 x 3 cells of 48 x 96 pixels with NO lines drawn; one figure per cell, centred horizontally; the soles of the feet on row 93 of every cell; the same character in all nine cells (same proportions, colours, clothes and height; only the legs, arms, hem or tail and a small body bob change between the stand and the two steps). Step A and step B must be OPPOSITE steps (the other foot forward; arms swinging opposite to the legs).

Style: match the references exactly: 16-bit SNES JRPG overworld sprites, chibi-ish proportions with a large head, a crisp 1-pixel dark outline, a limited palette (at most 16 colours per character), cel shading lit from the top left, true single-pixel detail (no blur, no anti-aliasing, no soft edges). One flat pure magenta #FF00FF background everywhere (no gradient), no ground, no shadow, no text, no labels, no numbers, no grid lines, no frame; do not use magenta or hot pink in the characters (a pink dragon may be rose-pink, never #FF00FF).
"""


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for a, b in PAIRS:
        p = OUT / f"npc_{a}__{b}"
        p.mkdir(exist_ok=True)
        shutil.copy(QUEEN / "poses_reference.png", p / "poses_reference.png")
        shutil.copy(QUEEN / "walk_reference_boy.png", p / "walk_reference_boy.png")
        current(a, b).save(p / "current_npcs.png")
        (p / "prompt.txt").write_text(prompt(a, b))
        (p / "layout.json").write_text(json.dumps({"left": a, "right": b, "bands": {a: NPC[a][0], b: NPC[b][0]}},
                                                  indent=1) + "\n")
    seen = sorted(c for pr in PAIRS for c in pr)
    assert seen == sorted(NPC), set(NPC) ^ set(seen)


if __name__ == "__main__":
    main()
