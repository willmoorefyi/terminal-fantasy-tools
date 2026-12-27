"""Build the art director's packs for the cutscene prop atlas (cutscene engine part 3; the game repo's
assets-src/gen/cutscene_props.yaml and docs/agents/field-engine.md "Cutscene engine part 3").

    TF_GAME_REPO=<worktree> python3 -I packs/build_cutscene_prop_packs.py [--style in_game.png]

Two packs under $TF_WIP_DIR/packs/cutscene-props/:
  emotes/   the six emote bubbles (one sheet, 3 x 2)
  fx/       cs_glint (3 frames), cs_mote (4 frames), cs_dust_puff (4 frames), one row each
Each holds PROMPT.md (the message), guide.png (the canvas on magenta: every cell's box with the game's code-drawn
stand-in inside, as a rough of size and subject), layout.json (the importer's contract: the boxes of every picture's
frames in canvas px, and each picture's native cell; read by the game's assets-src/gen/cutscene_props_cut.py) and,
with --style, in_game.png (a capture of the field, for the style and the scale of the figures).
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import yaml
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tfconfig  # noqa: E402

GEN = tfconfig.GAME_REPO / "assets-src" / "gen"
CANVAS = (1536, 1024)
MAGENTA = (255, 0, 255)
RULES = """Rules for the whole sheet:

- Pixel art in the style of the best late 16-bit console role-playing games: big, chunky, clearly readable pixels (draw as if each cell were only about {px} pixels across, then shown enlarged), a dark outline of one "pixel" round every shape, two or three flat shades per colour, light from the top left. No gradients, no soft glow, no blur, no anti-aliasing against the background.
- The background is flat pure magenta (RGB 255, 0, 255) everywhere outside the drawings, with no shadows, no floor, no texture. Do not use magenta or pink-purple inside a drawing.
- Keep each drawing inside its box of the guide, centred as the guide shows, with a clear margin of magenta round it; drawings must not touch each other.
- Do not draw the guide's white box outlines, and no text, letters, numbers, labels or captions anywhere (the punctuation marks inside the first three bubbles are the only exception).
- Canvas {w} x {h}, landscape, the same layout as the guide.
"""

PACKS = {
    "emotes": {
        "pictures": ["emote"],
        "grid": {"emote": (3, 2, 16)},                    # columns, rows, px per native px
        "prompt": """Draw one sprite sheet of six small emotion bubbles for a fantasy role-playing game in the style of the 16-bit console era. In the game one of them pops up for a second over a character's head to show a reaction.

Attached: `guide.png`, the layout: six boxes in two rows of three on magenta, each holding our rough stand-in drawing. Redraw each one better, in the same place and at about the same size. {style}

Each of the six is the same speech bubble: a rounded white bubble with a dark outline, a slightly grey lower edge, and a small pointed tail at the bottom, pointing down and a little to the left. All six bubbles are identical in shape, size and position in their boxes; only the icon inside changes. The icon is centred in the bubble, large and bold enough to read at a glance when the bubble is very small.

Top row, left to right:

1. A bold red exclamation mark (surprise, alarm).
2. A bold blue question mark (puzzlement).
3. Three dark round dots in a row, an ellipsis (silence, thinking).

Bottom row, left to right:

4. A red heart with a small pink highlight at its top left (affection).
5. One blue drop of sweat, pointed at the top and round at the bottom, with a light blue highlight (worry, embarrassment).
6. A dark musical note: a pair of joined eighth notes (humming, joy).

""",
    },
    "fx": {
        "pictures": ["cs_glint", "cs_mote", "cs_dust_puff"],
        "grid": {"cs_glint": (3, 0, 12), "cs_mote": (4, 1, 20), "cs_dust_puff": (4, 2, 11)},   # frames, row, px per native px
        "prompt": """Draw one sprite sheet of three tiny animated effects for a fantasy role-playing game in the style of the 16-bit console era. Each row is one effect, its frames left to right in time order.

Attached: `guide.png`, the layout: three rows of boxes on magenta, each holding our rough stand-in drawing. Redraw each frame better, in the same place and at about the same size. {style}

Row 1, a glint (three frames): a sparkle of light on metal or crystal, a four-pointed star with thin straight rays up, down, left and right, white at the centre and warm yellow toward the tips. Frame 1: a small star just appearing. Frame 2: the star at full size, its four rays long, with four short diagonal rays between them and a bright white diamond centre. Frame 3: fading, the rays shorter and thinner, no diagonals. The centre stays in the middle of the box in all three.

Row 2, a mote (four frames): one small round speck of light, like a firefly or a drifting ember, drawn ONLY in pure white and light neutral grey (the game colours it later, so use no other colour and no dark outline here). It pulses: frame 1 a tiny dot, frame 2 medium, frame 3 at its largest (still only about half the box wide) with a grey rim one "pixel" thick, frame 4 medium again. Perfectly round, centred in its box.

Row 3, a puff of dust (four frames): dust kicked up from the ground where something lands, in sandy tan with a lighter top-left and a darker underside, with a dark brown outline. Frame 1: a small low clump of two or three round dust balls at the bottom centre of the box. Frame 2: the cloud at its biggest, four or five round billows spreading sideways along the bottom. Frame 3: the cloud has broken into three separate smaller puffs that drift up and outward. Frame 4: only a few small wisps left, high and far apart, almost gone. The ground line is the bottom of the box.

""",
    },
}


def boxes_for(pack: str, row: dict, grid: tuple[int, int, int]) -> list[list[int]]:
    cw, ch = row["cell"]
    if pack == "emotes":
        cols, rows, up = grid
        out = []
        for i in range(row["frames"]):
            cx = CANVAS[0] * (2 * (i % cols) + 1) // (2 * cols)
            cy = CANVAS[1] * (2 * (i // cols) + 1) // (2 * rows)
            out.append([cx - cw * up // 2, cy - ch * up // 2, cx + cw * up // 2, cy + ch * up // 2])
        return out
    n, r, up = grid
    cy = CANVAS[1] * (2 * r + 1) // 6
    return [[CANVAS[0] * (2 * i + 1) // (2 * n) - cw * up // 2, cy - ch * up // 2,
             CANVAS[0] * (2 * i + 1) // (2 * n) + cw * up // 2, cy + ch * up // 2] for i in range(n)]


def build(style: Path | None) -> list[Path]:
    spec = yaml.safe_load((GEN / "cutscene_props.yaml").read_text())["props"]
    out = []
    for name, pack in PACKS.items():
        folder = tfconfig.packs("cutscene-props", mkdir=True) / name
        folder.mkdir(parents=True, exist_ok=True)
        guide = Image.new("RGB", CANVAS, MAGENTA)
        draw = ImageDraw.Draw(guide)
        layout = {"canvas": list(CANVAS), "pictures": {}}
        smallest = 999
        for pic in pack["pictures"]:
            row = spec[pic]
            cw, ch = row["cell"]
            smallest = min(smallest, cw)
            strip = Image.open(GEN / "cutscene_props" / "placeholder" / f"{pic}.png").convert("RGBA")
            boxes = boxes_for(name, row, pack["grid"][pic])
            for i, (x0, y0, x1, y1) in enumerate(boxes):
                cell = strip.crop((i * cw, 0, (i + 1) * cw, ch)).resize((x1 - x0, y1 - y0), Image.NEAREST)
                guide.paste(cell, (x0, y0), cell)
                draw.rectangle((x0 - 6, y0 - 6, x1 + 5, y1 + 5), outline=(255, 255, 255), width=2)
            layout["pictures"][pic] = {"cell": [cw, ch], "boxes": boxes, **({"white": True} if row.get("white") else {}),
                                       **({"names": row["names"]} if row.get("names") else {})}
        guide.save(folder / "guide.png")
        (folder / "layout.json").write_text(json.dumps(layout, indent=1) + "\n")
        style_line = ""
        if style:
            shutil.copyfile(style, folder / "in_game.png")
            style_line = ("Also attached: `in_game.png`, a capture of the game with our stand-ins in place (small, over the heads and on "
                          "the ground), to show the style of the game's figures and how small these drawings are on screen. Match the "
                          "game's pixel-art style; do not copy the scene.")
        text = pack["prompt"].replace("{style}", style_line) + RULES.format(px=smallest, w=CANVAS[0], h=CANVAS[1])
        (folder / "PROMPT.md").write_text(text)
        out.append(folder)
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    style_arg = Path(args[args.index("--style") + 1]) if "--style" in args else None
    for p in build(style_arg):
        print(p)
