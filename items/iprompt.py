"""iprompt.py <sheet> [--items a,b,c] [--out DIR]: the prompt of one card-only item sheet (pass IA), as PROMPT.md.

Plain markdown with no hard wraps, written beside the sheet's guide ($TF_WIP_DIR/packs/item-art/<sheet>/, or --out).
The whole file is the message: it is sent with guide.png attached (hw/webui/classes/mkfix.py --new "$(cat PROMPT.md)"
guide.png). Style D is described in words; the per-item briefs come from the game's assets-src/gen/item_art.yaml and
are listed under the names the guide shows.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))      # python3 -I leaves the script's folder off sys.path
import icommon as C  # noqa: E402

STYLE = ("Style: detailed 16-bit-era pixel art, as in the item and equipment menus of the best late 16-bit console role-playing games. "
         "Draw at about 4 screen pixels per art pixel, so each {thing} holds roughly twice the detail of a chunky 8-pixel sprite. "
         "Use richer shading and highlights than a flat sprite: a clear light source from the upper left, a darker shade on the lower right, small bright glints on metal, glass and gems. "
         "About 24 colours per {thing}. A dark outline round every {thing}. Crisp pixel edges: no blur, no soft airbrush gradients, no photo-realism.")
RULES = ("Background: flat magenta #FF00FF everywhere, exactly as in the guide. No shadows on the background, no glow, no sparkles or particles outside the {thing}, no frames, no boxes, no borders, no grid lines, no extra objects, no hands or characters. "
         "Leave no green anywhere: every green placeholder must be fully replaced. Do not use the placeholder green #3CB043 in any drawing: where a {thing} is green, use a clearly darker or more yellow green.")


def weapon_prompt(ids: list[str], rows: dict, table: dict) -> str:
    n = len(ids)
    lines = [
        f"The attached image is a layout guide for a sheet of {n} weapon pictures for the item menu of a 16-bit style fantasy role-playing game. It has a flat magenta (#FF00FF) background and {n} rows. In each row there is a flat green silhouette that marks where a weapon goes and how big it is, and the weapon's numbered name to its right.",
        "",
        f"Draw a new image with the same canvas size (1536 x 1024) and the same layout. Replace every green silhouette with the weapon named in that row, at the same size and in the same place: lying horizontal, its business end pointing left and its handle on the right, the same overall length from its left end to its right end as the silhouette, and about the same height. The silhouette is only a size and position guide: design each weapon fresh from its description below and do not copy the silhouette's blocky edge.",
        "",
        STYLE.format(thing="weapon"),
        "",
        "The weapons, by the names in the guide:",
        "",
    ]
    lines += [f"{i + 1}. {C.label(table[k])}: {rows[k]['brief']}." for i, k in enumerate(ids)]
    lines += [
        "",
        "Each weapon must be recognisable by its outline shape alone, not only by its colour, and no two weapons of the sheet may look alike.",
        "",
        RULES.format(thing="weapon") + " Keep the numbered names to the right of each row in plain black text, exactly as in the guide. Draw nothing else.",
    ]
    return "\n".join(lines) + "\n"


def item_prompt(ids: list[str], rows: dict, table: dict) -> str:
    n = len(ids)
    lines = [
        f"The attached image is a layout guide for a sheet of {n} item pictures for the item menu of a 16-bit style fantasy role-playing game. It has a flat magenta (#FF00FF) background and an invisible grid of 3 columns and 3 rows. Each used cell has the item's name in black at its top and, below the name, a green hatched placeholder shape that marks where the item goes and how big it is.",
        "",
        f"Draw a new image with the same canvas size (1536 x 1024) and the same layout. Replace every green placeholder with the item named above it, at the same size and in the same place: centred where the placeholder is and about as tall as the placeholder (a wide, flat item may instead be about as wide as the placeholder). Do not draw the items larger than their placeholders, and keep clear space between each item and the name above it. The placeholder is only a size and position guide: design each item fresh from its description below, and do not copy the placeholder's shape or its stripes.",
        "",
        STYLE.format(thing="item"),
        "",
        "Show each item as a single object seen from the front or in a slight three-quarter view, upright, as a shop would display it. Items of the same kind are drawn to the same scale and from the same view.",
        "",
        "The items, by the names in the guide:",
        "",
    ]
    lines += [f"- {C.label(table[k])}: {rows[k]['brief']}." for k in ids]
    lines += [
        "",
        "Each item must be recognisable by its outline shape alone, not only by its colour, and no two items of the sheet may look alike.",
        "",
        RULES.format(thing="item") + " Keep each name at the top of its cell in plain black text, exactly as in the guide. Leave unused cells empty magenta. Draw nothing else.",
    ]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    only, out = C.arg(argv, "--items"), C.arg(argv, "--out")
    if len(argv) != 1:
        print(__doc__)
        return 2
    sheet = argv[0]
    ids = C.sheet_ids(sheet, only)
    make = weapon_prompt if C.kind_of(sheet, ids) == "weapon" else item_prompt
    p = C.pack_dir(sheet, out) / "PROMPT.md"
    p.write_text(make(ids, C.art()["items"], C.items()))
    print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
