"""skeleton.py <class> [--sheet S]   preview the pose model of a class before any art is made.

Per sequence (the stock ones: stand, walk, cast, victory, action, status; and each move, READY first) it writes
  $TF_WIP_DIR/review/ra/skeleton/<class>_<sequence>.png   the strip of the stick figures, labelled, x4
  $TF_WIP_DIR/review/ra/skeleton/<class>_<sequence>.gif   the same figures as a loop
on magenta 255,0,255. --sheet A | W | C | D | E | F | G: only the sequences with a key on that sheet.

The figure faces LEFT. Orange = the arm nearer the viewer, blue = the arm farther from the viewer; brown = the near
leg, teal = the far leg; the main rod is green with a cyan tip, a dual class's second rod yellow with a blue tip (the
card's second-rod colours). The far limbs are drawn first, so the near ones lie over them. `draw` is also what
guide.py and checks.py use.
"""
from __future__ import annotations

import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import skel as K  # noqa: E402

CELL = 80
STATUS = ["HURT", "KNEEL", "DOWN"]


def draw(im: Image.Image, sk: dict, ox: float, oy: float, s: float, dims: dict, second=None, label: str | None = None, width: float | None = None) -> None:
    """One skeleton on `im`: native (0, 0) at (ox, oy), s px per native px."""
    d = ImageDraw.Draw(im); j = sk["j"]; w = max(1, round(width or 0.9 * s))
    P = lambda p: (ox + p[0] * s, oy + p[1] * s)   # noqa: E731

    def limb(names, col):
        d.line([P(j[n]) for n in names], fill=col, width=w, joint="curve")
        for n in names[1:]:
            x, y = P(j[n]); r = w * 0.75
            d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=K.COL["joint"])

    def rod(line, shaft, tip):
        if not line:
            return
        (bx, by), (tx, ty) = line; L = max(1e-6, ((tx - bx) ** 2 + (ty - by) ** 2) ** 0.5); t = 1 - 3 / L
        d.line([P((bx, by)), P((tx, ty))], fill=shaft, width=max(2, round(0.75 * s)))
        d.line([P((bx + (tx - bx) * t, by + (ty - by) * t)), P((tx, ty))], fill=tip, width=max(2, round(0.75 * s)))
    sec = second or {"shaft": C.SECOND[0], "tip": C.SECOND[1]}
    far_main = sk["arm"] == "far"
    r1, r2 = K.rod_line(sk, dims), K.rod_line(sk, dims, True)
    rod(r1 if far_main else r2, *((C.GREEN, C.CYAN) if far_main else (sec["shaft"], sec["tip"])))       # the far hand's rod, under the body
    limb(["hip_f", "knee_f", "foot_f"], K.COL["leg_f"]); limb(["sh_f", "el_f", "hand_f"], K.COL["arm_f"])
    d.line([P(j["neck"]), P(((j["hip_n"][0] + j["hip_f"][0]) / 2, (j["hip_n"][1] + j["hip_f"][1]) / 2))], fill=K.COL["body"], width=w)
    d.line([P(j["sh_f"]), P(j["sh_n"])], fill=K.COL["body"], width=w); d.line([P(j["hip_f"]), P(j["hip_n"])], fill=K.COL["body"], width=w)
    d.line([P(j["neck"]), P(j["head"])], fill=K.COL["body"], width=w)
    x, y = P(j["head"]); r = sk["head_r"] * s
    d.ellipse([x - r, y - r, x + r, y + r], outline=K.COL["body"], width=w)
    d.line([(x - r, y), (x - r - 1.5 * s, y)], fill=K.COL["body"], width=w)                         # the nose: the hero faces left
    limb(["hip_n", "knee_n", "foot_n"], K.COL["leg_n"]); limb(["sh_n", "el_n", "hand_n"], K.COL["arm_n"])
    rod(r2 if far_main else r1, *((sec["shaft"], sec["tip"]) if far_main else (C.GREEN, C.CYAN)))
    if label:
        d.text((ox + 2, oy + 2), label, fill=(255, 255, 255))


def frame(card: dict, cls: str, key: str, s: int, dims: dict, label: bool = True) -> Image.Image:
    c = card["classes"][cls]; im = Image.new("RGB", (CELL * s, CELL * s + (12 if label else 0)), C.MAG)
    sk = K.pose(card, cls, key)
    draw(im, sk, 0, 12 if label else 0, s, dims, C.second(c))
    if label:
        d = ImageDraw.Draw(im); d.rectangle([0, 0, im.width, 11], fill=(30, 30, 30))
        d.text((3, 0), f"{key}  {sk['arm']} arm" + ("" if sk["src"] != "stock" else "  (stock)"), fill=(255, 255, 255))
    return im


def preview(cls: str, sheet: str | None = None, s: int = 4) -> list[str]:
    card, base = C.load_card(cls); c = card["classes"][cls]
    err, note = K.validate(card, cls)
    for n in note:
        print("  NOTE", n)
    if err:
        raise SystemExit("\n".join(["REFUSED " + e for e in err]))
    out = C.tfconfig.wip("review", "ra", "skeleton", mkdir=True); dims = C.rod_dims()
    seqs = {k: v for k, v in K.sequences(c).items() if not C.move_of(c, v[0])}; seqs["status"] = STATUS
    for m in C.moves(c):
        seqs[m["id"]] = ["READY"] + C.move_keys(m)
    on = C.key_sheet(C.sheet_plan(c)); made = []
    for name, keys in seqs.items():
        if sheet and not any(on.get(k) == sheet for k in keys):
            continue
        fr = [frame(card, cls, k, s, dims) for k in keys]
        strip = Image.new("RGB", (sum(f.width for f in fr), fr[0].height), C.MAG)
        for i, f in enumerate(fr):
            strip.paste(f, (i * f.width, 0))
        strip.save(out / f"{cls}_{name}.png")
        loop = fr if name in ("walk",) else fr + fr[:1]
        loop[0].save(out / f"{cls}_{name}.gif", save_all=True, append_images=loop[1:], duration=160 if name == "walk" else 260, loop=0)
        made.append(str(out / f"{cls}_{name}.png"))
    print(f"{cls}: {len(made)} sequences in {out} ({', '.join(seqs if not sheet else [os.path.basename(m)[len(cls) + 1:-4] for m in made])}), main arm {K.main_arm(c)}")
    return made


def sheet(card: dict, cls: str, lay: dict, png, js) -> None:
    """The stick-figure diagram of a guide's sheet: every skeleton at its figure's place and scale (the cell at the
    slot's OX, OY, x S) on a dark panel, one frame and one label per figure; and the skeletons as json for checks.py."""
    import json
    c = card["classes"][cls]; dims = C.rod_dims(); s = float(lay.get("scale", C.S))
    im = Image.new("RGB", tuple(lay["canvas"]), (36, 36, 44)); d = ImageDraw.Draw(im); data = {}
    for key in lay["keys"]:
        x, y = lay["newclass"]["slots"][key]; sk = K.pose(card, cls, key)
        d.rectangle(lay["boxes"][key], outline=(110, 110, 120), width=2)
        feet = lay["newclass"]["feet"].get(key)
        if feet is not None:                              # on the guide figure's own ground line
            sk = K.moved(sk, 0, (feet - y - C.OY) / s - K.bottom(sk)) if not sk["j"]["foot_n"][1] < K.bottom(sk) - 6 or sk["j"]["head"][1] > 50 else sk
            d.line([(lay["boxes"][key][0], feet), (lay["boxes"][key][2], feet)], fill=(80, 80, 90), width=1)
        draw(im, sk, x + C.OX, y + C.OY, s, dims, C.second(c), width=1.6 * s)
        d.text((lay["boxes"][key][0] + 8, lay["boxes"][key][1] + 6), f"DIAGRAM  {key.replace('_', ' ')}", fill=(200, 200, 210))
        data[key] = sk
    im.save(png)
    js.write_text(json.dumps({"class": cls, "sheet": lay["sheet"], "name": lay.get("name", lay["sheet"]), "skeletons": data}, indent=1) + "\n")


if __name__ == "__main__":
    a = sys.argv[1:]; sh = None
    if "--sheet" in a:
        i = a.index("--sheet"); sh = a[i + 1]; del a[i:i + 2]
    if len(a) != 1:
        raise SystemExit(__doc__)
    preview(a[0], sh)
