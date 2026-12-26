"""wlayout.py <sheet> <ref shape> <LABEL[=ref[*scale]],...> <out dir>: a weapon shape sheet's guide image and layout.json.

The guide is the 1536 x 1024 magenta canvas of the w1..w4 sheets: one row per weapon, the family's reference shape
(cropped from its tracked sheet render, cyan grip dot included) in each row's box, the label right of the box. The
label may name its own reference shape and a scale (SILVER AXE=axe*1.5: the axe drawn 1.5x, for a shape cut at
scale 1). A reference `disc:<n>` is a plain ring n art px across with the grip dot on its right rim, for a family
with no drawn shape yet; `box:<w>x<h>:<gx>,<gy>` a plain block with the dot at (gx, gy). The layout is the format `weapon_cut.py record` reads (weapon_shapes.yaml `sheets.<id>.layout`).
"""
import json, os, sys
from pathlib import Path
import yaml
from PIL import Image, ImageDraw, ImageFont

GAME = Path(os.environ.get("TF_GAME_REPO", Path.home() / "personal/terminal-fantasy"))
GEN = GAME / "assets-src/gen"
TOP, X0, BOX_W = 30, 40, 560


def main(sheet, ref, labels, out):
    d = yaml.safe_load((GEN / "weapon_shapes.yaml").read_text())
    def ref_of(name):
        k = 1.0
        if "*" in name:
            name, k = name.split("*")[0], float(name.split("*")[1])
        if name.startswith("disc:"):                 # a family with no drawn shape yet (pass RG, the chakram): a plain
            n, g = int(name[5:]), 8                  # ring n art px across, the cyan grip dot on its right rim
            crop = Image.new("RGB", (n * g, n * g), (255, 0, 255))
            dd = ImageDraw.Draw(crop)
            dd.ellipse([0, 0, n * g - 1, n * g - 1], fill=(0, 0, 0))
            dd.ellipse([g, g, (n - 1) * g - 1, (n - 1) * g - 1], fill=(150, 150, 160))
            dd.ellipse([3 * g, 3 * g, (n - 3) * g - 1, (n - 3) * g - 1], fill=(0, 0, 0))
            dd.ellipse([4 * g, 4 * g, (n - 4) * g - 1, (n - 4) * g - 1], fill=(255, 0, 255))
            dd.rectangle([(n - 3) * g, (n // 2 - 1) * g, (n - 1) * g - 1, (n // 2 + 1) * g - 1], fill=(0, 255, 255))
            return crop, n, g
        if name.startswith("box:"):                  # box:<w>x<h>:<gx>,<gy>: a plain block w x h art px, the grip dot's
            size, at = name[4:].split(":")           # top-left art px at (gx, gy) (the bow, the crossbow, the guns)
            (w, h), (gx, gy), g = (int(v) for v in size.split("x")), (int(v) for v in at.split(",")), 8
            crop = Image.new("RGB", (w * g, h * g), (0, 0, 0))
            dd = ImageDraw.Draw(crop)
            dd.rectangle([g, g, (w - 1) * g - 1, (h - 1) * g - 1], fill=(150, 150, 160))
            dd.rectangle([gx * g, gy * g, (gx + 2) * g - 1, (gy + 2) * g - 1], fill=(0, 255, 255))
            return crop, w, g
        r = d["shapes"][name]
        lay = d["sheets"][r["sheet"]]["layout"]
        crop = Image.open(GEN / d["sheets"][r["sheet"]]["file"]).convert("RGB").crop(lay["boxes"][r["box"]])
        if k != 1.0:
            crop = crop.resize((round(crop.width * k), round(crop.height * k)), Image.NEAREST)
        return crop, round(dict((n, v) for n, v in lay["items"])[r["box"]] * k), lay["guide_px_per_art_px"]
    im = Image.new("RGB", (1536, 1024), (255, 0, 255))
    dr = ImageDraw.Draw(im)
    font = ImageFont.load_default(28)
    boxes, items = {}, []
    ROW = min(190, 960 // len(labels))          # 6 rows: 160 px each; fewer rows are taller (wide axe heads)
    BOX_H = ROW - 10
    for i, name in enumerate(labels):
        name, _, own = name.partition("=")
        crop, length, gpx = ref_of(own or ref)
        y = TOP + i * ROW
        boxes[name] = [X0, y, X0 + BOX_W, y + BOX_H]
        im.paste(crop, (X0 + 20, y + (BOX_H - crop.height) // 2))
        dr.text((X0 + BOX_W + 60, y + BOX_H // 2 - 14), f"{i + 1}. {name}", fill=(0, 0, 0), font=font)
        items.append([name, length])
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    im.save(out / f"{sheet}_guide.png")
    (out / f"{sheet}_layout.json").write_text(json.dumps(
        {"sheet": sheet, "canvas": [1536, 1024], "guide_px_per_art_px": gpx,
         "items": items, "boxes": boxes}, indent=1) + "\n")
    print(out / f"{sheet}_guide.png")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3].split(";" if ";" in sys.argv[3] else ","), sys.argv[4])
