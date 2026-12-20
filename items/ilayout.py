"""ilayout.py <sheet> [--items a,b,c] [--out DIR]: the guide image and layout.json of one card-only item sheet (pass IA).

Reads the game's assets-src/gen/item_art.yaml (TF_GAME_REPO): the items whose `sheet` is <sheet>, in file order
(`--items`: a redo sheet such as pi5b, holding only the redone items). Writes guide.png and layout.json to
$TF_WIP_DIR/packs/item-art/<sheet>/ (or --out). The canvas is 1536 x 1024, flat magenta. Every placeholder is flat
green #3CB043, so nothing of an old drawing can be copied and a placeholder left in a render is measurable.

  weapon sheet (every item a weapon): up to 6 rows. Each row's box holds the solid green silhouette of the weapon's
      present card picture at its present size and place (pose and length are kept); the numbered name is to the right.
  item sheet (anything else): a 3 x 3 grid of 512 x 341 cells, no borders drawn. Each cell has a 40 px name strip at
      its top and, at least 24 px below it, a box with a green hatched silhouette of the item's kind, 150 px tall.

layout.json: {sheet, kind, canvas, placeholder (RGB), boxes.<item id> (what `item_portrait.py record` reads),
names.<id> (the text on the guide), name_rects.<id>, placeholders.<id> (the silhouette's bounding box)}.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))      # python3 -I leaves the script's folder off sys.path
import icommon as C  # noqa: E402
import ishapes  # noqa: E402

X0, BOX_W, TOP = 40, 760, 30                         # weapon rows: a wide box, the name right of it
CELL_W, CELL_H, STRIP, BELOW, SIDE, FOOT = 512, 341, 40, 24, 36, 16
ITEM_H = 150                                         # an item placeholder's height: shown at 1x in the shop's 150 px area


def weapon_silhouette(wid: str) -> Image.Image:
    """The present card picture of `wid` at its present size (a px frame at its sheet's art-pixel size) as a mask,
    its 8 px grain smoothed away."""
    meta = json.loads((C.GAME / "assets/sprites/item-portraits.json").read_text())
    if wid not in meta["frames"]:                    # a new weapon (pass RG): a rough shape of its family's size
        return ishapes.weapon(C.items()[wid]["family"])
    f = meta["frames"][wid]
    page = Image.open(C.GAME / "assets/sprites" / meta["pages"][f["page"]]).convert("RGBA")
    alpha = page.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"])).getchannel("A")
    k = f.get("artPx", 1) if f.get("mode") == "px" else 1   # index version 3 has neither field: source size
    big = Image.new("L", (alpha.width * k + 12, alpha.height * k + 12), 0)
    big.paste(alpha.resize((alpha.width * k, alpha.height * k), Image.NEAREST), (6, 6))
    big = big.filter(ImageFilter.GaussianBlur(k / 2.5 if k > 1 else 1.0)).point(lambda v: 255 if v >= 128 else 0)
    return big.crop(big.getbbox())


def weapon_sheet(ids: list[str], im: Image.Image, lay: dict) -> None:
    if len(ids) > 6:
        raise SystemExit("a weapon sheet holds at most 6 rows")
    dr, font, table = ImageDraw.Draw(im), ImageFont.load_default(28), C.items()
    row = min(190, 960 // len(ids))
    box_h = row - BELOW                              # 24 px between two rows' boxes: the cut grows each box by 12
    for i, wid in enumerate(ids):
        mask = weapon_silhouette(wid)
        # drawn as large as the row allows, so the card shows it near 1x (not enlarged 2x from a small drawing)
        s = min((BOX_W - 40) / mask.width, (box_h - 20) / mask.height)   # 20 px of slack: guards come back taller
        mask = mask.resize((max(1, int(mask.width * s)), max(1, int(mask.height * s))), Image.LANCZOS).point(lambda v: 255 if v >= 128 else 0)
        y = TOP + i * row
        px, py = X0 + 20, y + (box_h - mask.height) // 2
        im.paste(C.GREEN, (px, py), mask)
        name = f"{i + 1}. {C.label(table[wid])}"
        tx, ty = X0 + BOX_W + 60, y + box_h // 2 - 14
        dr.text((tx, ty), name, fill=(0, 0, 0), font=font)
        lay["boxes"][wid] = [X0, y, X0 + BOX_W, y + box_h]
        lay["names"][wid] = name
        lay["name_rects"][wid] = [int(v) for v in dr.textbbox((tx, ty), name, font=font)]
        lay["placeholders"][wid] = [px, py, px + mask.width, py + mask.height]


def item_sheet(ids: list[str], im: Image.Image, lay: dict) -> None:
    if len(ids) > 9:
        raise SystemExit("an item sheet holds at most 9 cells")
    dr, font, table = ImageDraw.Draw(im), ImageFont.load_default(28), C.items()
    for i, iid in enumerate(ids):
        cx, cy = (i % 3) * CELL_W, (i // 3) * CELL_H
        name = C.label(table[iid])
        tw = dr.textlength(name, font=font)
        tx, ty = cx + (CELL_W - tw) // 2, cy + 6
        dr.text((tx, ty), name, fill=(0, 0, 0), font=font)
        rect = [int(v) for v in dr.textbbox((tx, ty), name, font=font)]
        if rect[3] > cy + STRIP:
            raise SystemExit(f"{iid}: its name leaves the {STRIP} px strip")
        box = [cx + SIDE, cy + STRIP + BELOW, cx + CELL_W - SIDE, cy + CELL_H - FOOT]
        mask = ishapes.hatched(ishapes.kind(table[iid]), ITEM_H)
        px, py = (box[0] + box[2] - mask.width) // 2, (box[1] + box[3] - mask.height) // 2
        im.paste(C.GREEN, (px, py), mask)
        lay["boxes"][iid] = box
        lay["names"][iid] = name
        lay["name_rects"][iid] = rect
        lay["placeholders"][iid] = [px, py, px + mask.width, py + mask.height]


def main(argv: list[str]) -> int:
    only, out = C.arg(argv, "--items"), C.arg(argv, "--out")
    if len(argv) != 1:
        print(__doc__)
        return 2
    sheet = argv[0]
    ids = C.sheet_ids(sheet, only)
    kind = C.kind_of(sheet, ids)
    im = Image.new("RGB", C.CANVAS, C.MAGENTA)
    lay = {"sheet": sheet, "kind": kind, "canvas": list(C.CANVAS), "placeholder": list(C.GREEN),
           "boxes": {}, "names": {}, "name_rects": {}, "placeholders": {}}
    (weapon_sheet if kind == "weapon" else item_sheet)(ids, im, lay)
    d = C.pack_dir(sheet, out)
    im.save(d / "guide.png")
    (d / "layout.json").write_text(json.dumps(lay, indent=1) + "\n")
    print(d / "guide.png")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
