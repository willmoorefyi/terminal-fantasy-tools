"""icheck.py <render.png> <layout.json> [--guide guide.png]: the measured checks of a card-only item sheet's render
(pass IA; docs/ITEM_ART_PLAN.md 3.6 in the game repo), run before `item_portrait.py record`. Prints one line per
cell and exits non-zero when any cell fails. The guide defaults to guide.png beside the layout.

Each picture is cut exactly as the game will cut it (the game's assets-src/gen/portrait_cut.py, through TF_GAME_REPO).
  every cell   the cut is not clipped: the drawing stays inside its box grown by the cut's 12 px (so it cannot
               reach a neighbour's box); no name strip is inside a cut; no part-transparent pink px after the cut;
               at most 1 % of the cut's px within 30 (RGB distance) of the placeholder green
  item sheet   at least 2,000 px of drawing; its height or its width is 70 % to 130 % of the placeholder's
  weapon sheet its length is within 15 % of the placeholder's; at least 35 % of the box's drawn px differ from the
               guide by more than 40 (RGB distance): under that the placeholder was copied, not replaced
Not measured (look at the contact sheet): that each picture is the item its name says, that no two are confusable at
shop size, that the style is style D, that the names were kept.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))      # python3 -I leaves the script's folder off sys.path
import icommon as C  # noqa: E402

sys.path.insert(0, str(C.GAME / "assets-src"))
from gen import portrait_cut as P  # noqa: E402

MIN_PX, SPAN, LENGTH, GREEN_NEAR, GREEN_SHARE, CHANGED_BY, CHANGED_SHARE = 2000, (0.70, 1.30), 0.15, 30.0, 0.10, 40.0, 0.35


def check_cell(rgb: np.ndarray, guide: np.ndarray, lay: dict, iid: str, rs: float) -> tuple[list[str], str]:
    """(the faults of one cell, its measures)."""
    box = [v * rs for v in lay["boxes"][iid]]
    ph = [v * rs for v in lay["placeholders"][iid]]
    sub, keep = P.crop(rgb, box, False)
    if not keep.any():
        return ["no drawing in the box"], ""
    fails = []
    ys, xs = np.nonzero(keep)
    w, h = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
    # `sub` is the grown box with a 1 px border: a drawing on rows / columns 1 or -2 runs on past the cut
    if ys.min() <= 1 or xs.min() <= 1 or ys.max() >= keep.shape[0] - 2 or xs.max() >= keep.shape[1] - 2:
        fails.append("leaves its box (the cut would clip it, or it reaches a neighbour)")
    ox, oy = max(0, int(round(box[0])) - P.GROW) - 1, max(0, int(round(box[1])) - P.GROW) - 1
    for other, r in lay["name_rects"].items():
        x0, y0, x1, y1 = (int(round(v * rs)) for v in r)
        part = keep[max(0, y0 - oy):max(0, y1 - oy), max(0, x0 - ox):max(0, x1 - ox)]
        if part.any():
            fails.append(f"the name strip of {other} is inside the cut")
    img = P.soft_rgba(sub, keep).astype(int)
    r, g, b, al = (img[..., i] for i in range(4))
    pink = int(((al > 0) & (al < 255) & (r > 150) & (b > 150) & (g < 120)).sum())
    if pink:
        fails.append(f"{pink} part-transparent pink px after the cut")
    near = np.sqrt(((img[..., :3] - np.array(lay["placeholder"])) ** 2).sum(-1)) <= GREEN_NEAR
    green = float((near & (al > 0)).sum()) / max(1, int((al > 0).sum()))
    if green > GREEN_SHARE:
        fails.append(f"{green:.0%} of the cut is the placeholder green (not replaced)")
    pw, phh = ph[2] - ph[0], ph[3] - ph[1]
    note = f"{w} x {h} px (placeholder {pw:.0f} x {phh:.0f}), {int(keep.sum())} px"
    if lay["kind"] == "item":
        if keep.sum() < MIN_PX:
            fails.append(f"only {int(keep.sum())} px of drawing (at least {MIN_PX})")
        if not (SPAN[0] <= h / phh <= SPAN[1] or SPAN[0] <= w / pw <= SPAN[1]):
            fails.append(f"size: height {h / phh:.0%} and width {w / pw:.0%} of the placeholder's (one must be 70 % to 130 %)")
    else:
        if abs(w / pw - 1) > LENGTH:
            fails.append(f"length {w / pw:.0%} of the placeholder's (within 15 %)")
        bx0, by0, bx1, by1 = (int(round(v)) for v in box)
        mine, theirs = rgb[by0:by1, bx0:bx1].astype(float), guide[by0:by1, bx0:bx1].astype(float)
        drawn = np.sqrt(((mine - P.MAGENTA) ** 2).sum(-1)) > P.A0
        changed = float((np.sqrt(((mine - theirs) ** 2).sum(-1))[drawn] > CHANGED_BY).mean()) if drawn.any() else 0.0
        note += f", {changed:.0%} changed"
        if changed < CHANGED_SHARE:
            fails.append(f"only {changed:.0%} of the drawing differs from the guide (a copy of the placeholder)")
    return fails, note


def main(argv: list[str]) -> int:
    guide_arg = C.arg(argv, "--guide")
    if len(argv) != 2:
        print(__doc__)
        return 2
    render, layout = Path(argv[0]), Path(argv[1])
    lay = json.loads(layout.read_text())
    im = Image.open(render).convert("RGB")
    rs = im.width / lay["canvas"][0]
    if abs(im.height / lay["canvas"][1] - rs) > 0.01:
        print(f"FAIL {render.name}: {im.width} x {im.height} is not the guide's shape {lay['canvas']}")
        return 1
    rgb = np.asarray(im)
    guide = np.asarray(Image.open(guide_arg or layout.parent / "guide.png").convert("RGB").resize(im.size, Image.NEAREST))
    bad = 0
    for iid in lay["boxes"]:
        try:
            fails, note = check_cell(rgb, guide, lay, iid, rs)
        except SystemExit as e:                       # the game's cut refused the cell
            fails, note = [str(e)], ""
        bad += bool(fails)
        print(f"{'FAIL' if fails else 'ok  '} {iid}: {'; '.join(fails) if fails else note}")
    print(f"{lay['sheet']}: {len(lay['boxes']) - bad} of {len(lay['boxes'])} cells pass" + ("" if bad else " (now look at the contact sheet)"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
