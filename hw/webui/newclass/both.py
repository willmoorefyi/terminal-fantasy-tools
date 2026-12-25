"""One request for a sheet's rod drawing AND its bare copy (RA-I-404, an option for a four-figure sheet; README.md, "One image for both").

  prompt.py <class> <sheet> --both [--as <name>]    PROMPT_<name>_both.md, guide_<name>_both.png, js/<name>_both.js
  both.py <class> <name> [--from <file>] [--force]  the splitter: out/<name>_both.png -> out/<name>.png, out/<name>-bare.png
  both.py selftest                                  the splitter on a drawn image
  both.py register <class> <job> [<rod drawing> <bare copy>]
                                                    the game importer's "body from the bare copy" lines of an imported job
                                                    (TF_GAME_REPO), as it is or with the two renders replaced: how well a
                                                    pair of halves registers, in the importer's own numbers; nothing is written

The request asks for ONE image twice as wide as the sheet: on its LEFT half the rod drawing as PROMPT_<name>.md
describes it, on its RIGHT half the same sheet with every rod removed (the bare copy's words). Image 2 is the guide
twice, side by side, the right copy with its rods painted out: it gives the image's shape and each half's places.

The splitter cuts the render in the magenta gap nearest its middle, moves the bare half by the ONE shift that lays its
figures on the rod half's (the profiles of the figures' columns and rows; printed), and files both halves on a canvas
of the layout's shape (magenta added, nothing scaled, nothing cropped), so checks.py and the importer read them like
the renders of two requests. An accepted file is not overwritten without --force.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

GAP = 0.10        # the cut is looked for this far (a share of the width) either side of the middle
REACH = 0.08      # the bare half's shift is searched this far (a share of a half's width and of the height)


# ---------------------------------------------------------------- the request
def guide2(pk, name: str) -> str:
    """guide_<name>_both.png: the guide twice, the right copy with its rods painted out (magenta); its file name."""
    g = C.rgb_of(pk / f"guide_{name}.png"); right = g.copy()
    a, b = C.rod_masks(g); right[C.grow(a | b, 1)] = C.MAG
    Image.fromarray(np.concatenate([g, right], 1)).save(pk / f"guide_{name}_both.png")
    return f"guide_{name}_both.png"


def swap(t: str, old: str, new: str) -> str:
    if old not in t:
        raise SystemExit(f"--both: the drawing's prompt has no '{old[:60]}...': both.py is behind prompt.py")
    return t.replace(old, new, 1)


def text(draw: str, bare: str, lay: dict, name: str, wh: str) -> str:
    """The drawing's prompt turned into the request for both halves. `bare`: copies.bare of the sheet, its source
    'the LEFT half, drawn again on the RIGHT half of the same image,'."""
    n = len(lay["keys"]); N, N2 = C_COUNT(n), C_COUNT(2 * n)
    t = swap(draw, f"Draw ONE image: {wh} of my", f"Draw ONE WIDE image that holds the same sheet TWICE, side by side (THE TWO HALVES, below): {wh} of my")
    t = swap(t, f"`guide_{name}.png`", f"`guide_{name}_both.png`")
    t = swap(t, "\n\nTHE CHARACTER, WHICH MUST NOT CHANGE\n",
             "\n\nImage 2 is TWO copies of one sheet side by side, and it has the shape of the image to draw. Its LEFT half is the sheet that every rule below describes; "
             "wherever this prompt says \"image 2\" it means that LEFT half. Its RIGHT half repeats the same figures in the same places with the rods taken out, "
             "ONLY to show where the second copy of each figure stands: the blank cuts a rod left in those figures are NOT to be copied."
             "\n\nTHE CHARACTER, WHICH MUST NOT CHANGE\n")
    t = swap(t, "\n\nTHE ROD\n",
             f"\n\nThat is the layout of EACH half. The whole image is twice as wide as one sheet and the same height: the LEFT half is the sheet with the rods, the RIGHT half the same sheet without them. "
             f"Each figure of the right half stands at the same place in its half, at the same size, as the same figure of the left half. A band of plain magenta as wide as a figure's arm separates the halves: "
             f"no figure, hand or rod crosses the middle of the image, and no line is drawn there.\n\nTHE ROD (the LEFT half only)\n")
    t = swap(t, "ANATOMY CHECK (do this for every figure before you finish)",
             f"THE TWO HALVES\n\nFirst draw the LEFT half: the {N} figures described above, with their rods. Then the RIGHT half:\n\n{bare.rstrip()}\n\n"
             f"The two halves are one drawing made twice: the right half is NOT a new drawing of the same poses. Put a left-half figure over its right-half figure and every pixel is the same, "
             f"except the rod, the fist that held it and what the rod hid.\n\nANATOMY CHECK (do this for every figure before you finish)")
    t = swap(t, "- The rod is where this prompt says", "- In the LEFT half, the rod is where this prompt says")
    t = swap(t, "- Every figure is a different drawing; none is a copy of another.",
             f"- Within a half every figure is a different drawing; none is a copy of another figure of that half.\n"
             f"- Count the figures: {N} in the left half, the same {N} in the right half, {N2} in the image. The right half has NO rod and no pure green or cyan anywhere.")
    return swap(t, "only the figures and their rods on plain magenta.", "only the figures and the left half's rods on plain magenta, and nothing between the two halves.")


def C_COUNT(n: int) -> str:
    from words import COUNT
    return COUNT.get(n, str(n))


# ---------------------------------------------------------------- the splitter
def cut_at(fg: np.ndarray) -> int:
    """The column to cut at: the middle of the widest run of figure-free columns within GAP of the image's middle."""
    w = fg.shape[1]; free = ~fg.any(0); lo, hi = int(w * (0.5 - GAP)), int(w * (0.5 + GAP)); best = None; x = lo
    while x < hi:
        if free[x]:
            x1 = x
            while x1 < hi and free[x1]:
                x1 += 1
            if best is None or x1 - x > best[1] - best[0]:
                best = (x, x1)
            x = x1
        x += 1
    if best is None:
        raise SystemExit(f"no magenta gap within {GAP:.0%} of the middle: the two halves touch, the render cannot be split")
    return (best[0] + best[1]) // 2


def best_shift(a: np.ndarray, b: np.ndarray, reach: int) -> int:
    """d: profile b laid on profile a when moved by d (b[i] -> a[i + d]); the overlap's largest product sum."""
    n = max(len(a), len(b)); pa = np.zeros(n + 2 * reach); pb = np.zeros(n); pa[reach:reach + len(a)] = a; pb[:len(b)] = b
    scores = [float((pa[reach + d:reach + d + n] * pb).sum()) for d in range(-reach, reach + 1)]
    top = max(scores); ds = [d for d, s in zip(range(-reach, reach + 1), scores) if s == top]
    return min(ds, key=abs)


def body(rgb: np.ndarray, k: float) -> np.ndarray:
    a, b = C.rod_masks(rgb)
    return C.fg_mask(rgb) & ~C.grow(a | b, max(1, int(round(k))))


def paste(rgb: np.ndarray, size: tuple[int, int], dx: int, dy: int) -> tuple[np.ndarray, int]:
    """`rgb` on a magenta canvas of `size` (w, h) at (dx, dy); the figure px that fell off the canvas."""
    out = np.zeros((size[1], size[0], 3), np.uint8); out[:] = C.MAG; h, w = rgb.shape[:2]
    x0, y0, x1, y1 = max(0, dx), max(0, dy), min(size[0], dx + w), min(size[1], dy + h)
    out[y0:y1, x0:x1] = rgb[y0 - dy:y1 - dy, x0 - dx:x1 - dx]
    kept = np.zeros((h, w), bool); kept[y0 - dy:y1 - dy, x0 - dx:x1 - dx] = True
    return out, int((C.fg_mask(rgb) & ~kept).sum())


def split(render, lay: dict) -> tuple[np.ndarray, np.ndarray, dict]:
    """(the rod half, the bare half, the report) of a both render, each on a canvas of the layout's shape."""
    rgb = render if isinstance(render, np.ndarray) else C.rgb_of(render); h, w = rgb.shape[:2]
    cut = cut_at(C.fg_mask(rgb)); left, right = rgb[:, :cut], rgb[:, cut:]
    cw, ch = lay["canvas"]; half = max(left.shape[1], right.shape[1])
    W, H = (half, int(round(half * ch / cw))) if half * ch >= h * cw else (int(round(h * cw / ch)), h)     # the layout's shape, nothing cropped
    k = float(lay.get("scale", 4.0)) * W / cw                                                              # render px per native px
    bl, br = body(left, 2 * k), body(right, 2 * k)
    # the rod half is centred; the bare half is centred the same way, then moved by the shift of the figures' profiles
    lx, ly = (W - left.shape[1]) // 2, (H - h) // 2
    rx = (W - right.shape[1]) // 2
    sx = best_shift(bl.sum(0).astype(float), br.sum(0).astype(float), int(REACH * W))
    sy = best_shift(bl.sum(1).astype(float), br.sum(1).astype(float), int(REACH * H))
    a, off_a = paste(left, (W, H), lx, ly)
    b, off_b = paste(right, (W, H), lx + sx, ly + sy)
    ra, rb = C.rod_masks(b)
    rep = {"render": [w, h], "cut": cut, "halves": [left.shape[1], right.shape[1]], "canvas": [W, H], "k": round(k, 3),
           "shift": [sx, sy], "shift_native": [round(sx / k, 2), round(sy / k, 2)], "off_centre": [lx + sx - rx, sy],
           "off_canvas": [off_a, off_b], "bare_marker_px": int((ra | rb).sum())}
    return a, b, rep


def selftest() -> int:
    """A drawn both image (two blocks a half, a rod through each on the left; the right half 23 px right and 11 px
    down of its place, the render narrower than two sheets): the split finds the cut and that shift, and the bare
    half's blocks land on the rod half's."""
    lay = {"canvas": [1024, 1024], "scale": 4.0}; im = np.zeros((1024, 1536, 3), np.uint8); im[:] = C.MAG; ok = True
    blocks = [(90, 200, 250, 470), (430, 560, 620, 830)]
    for half, (ox, oy) in enumerate(((0, 0), (768 + 23, 11))):
        for x0, y0, x1, y1 in blocks:
            im[y0 + oy:y1 + oy, x0 + ox:x1 + ox] = (40, 60, 90); im[y0 + oy + 20:y0 + oy + 60, x0 + ox + 30:x0 + ox + 90] = (200, 180, 150)
            if not half:
                im[y0 + 100:y0 + 104, x0 - 40:x1 + 30] = C.GREEN; im[y0 + 100:y0 + 104, x0 - 40:x0 - 37] = C.CYAN
    a, b, rep = split(im, lay)
    for good, what in ((700 < rep["cut"] < 800, f"cut at x = {rep['cut']}"), (abs(rep["off_centre"][0] + 23) <= 1 and rep["off_centre"][1] == -11, f"shift {rep['off_centre']} (drawn 23, 11 off)"),
                       (a.shape == b.shape == (1024, 1024, 3), f"halves {a.shape[1]} x {a.shape[0]}"), (rep["bare_marker_px"] == 0 and not any(rep["off_canvas"]), "no marker colour in the bare half, nothing off the canvas"),
                       (not ((C.fg_mask(a) ^ C.fg_mask(b)) & ~C.grow(np.logical_or(*C.rod_masks(a)), 2)).any(), "outside the rod, the bare half's blocks lie on the rod half's")):
        print(f"{'PASS' if good else 'FAIL'} {what}"); ok &= good
    try:
        cut_at(np.ones((10, 100), bool)); print("FAIL touching halves are split"); ok = False
    except SystemExit:
        print("PASS halves that touch are refused")
    return 0 if ok else 1


def register(cls: str, job: str, rod: str | None, bare: str | None) -> int:
    """The game importer's own reading (gen/hero_hw.cut, nothing written) of one imported job of a class, with the
    job's rod drawing and bare copy replaced by `rod` and `bare` (none: the job as it is in the game): its "body from
    the bare copy" lines, one a key, and the job's errors. The job's group copies are left out of the swapped run."""
    import copy
    import hashlib
    sys.path.insert(0, str(C.GAME / "assets-src"))
    from gen import hero_hw as H
    rec = copy.deepcopy(H.recipes()[cls]); row = next((r for r in rec["renders"] if r.get("job") == job), None)
    if row is None or not isinstance(row.get("bare"), dict):
        raise SystemExit(f"{cls}: no job {job} with one bare copy in the game's hero_hw.yaml")
    if rod:
        sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()      # noqa: E731
        row.update(file=os.path.abspath(rod), sha256=sha(rod)); row["bare"].update(file=os.path.abspath(bare), sha256=sha(bare))
        for k in ("rods", "copies", "key_copies", "rod_angles", "marker_tol"):
            row.pop(k, None)
    keys = [k.lower() for k in row["layout"]["keys"]]
    _figs, info = H.cut(cls, rec=rec)
    lines = [x for x in info.get("log", []) if "body from the bare copy" in x and x.split(":")[0].split("/")[-1] in keys]
    errs = [e for e in info.get("errors", []) if any(f"/{k}" in e for k in keys)]
    print(f"{cls} job {job}: " + (f"{rod} + {bare}" if rod else "the game's renders"))
    for x in lines + [f"ERROR {e}" for e in errs]:
        print("  " + x)
    return 0 if len(lines) == len(keys) and not errs and not any("FLAG" in x for x in lines) else 1


def main(argv: list[str]) -> int:
    import json
    if argv == ["selftest"]:
        return selftest()
    if argv[:1] == ["register"] and len(argv) in (3, 5):
        return register(argv[1], argv[2], *(argv[3:] or [None, None]))
    import guide as G
    pos, opt, flags = G.args(argv)
    src = None
    if "--from" in argv:
        i = argv.index("--from"); src = argv[i + 1]; pos = [p for p in pos if p != src]
    if len(pos) != 2:
        raise SystemExit(__doc__)
    cls, name = pos; pk = C.pack(cls)
    lay = json.loads((pk / f"layout_{name}.json").read_text())
    outs = [pk / "out" / f"{name}.png", pk / "out" / f"{name}-bare.png"]
    if any(o.exists() for o in outs) and "--force" not in flags:
        raise SystemExit(f"{' or '.join(o.name for o in outs if o.exists())} is there already (an accepted render keeps its files): --force, or another name (prompt.py --as)")
    a, b, rep = split(src or pk / "out" / f"{name}_both.png", lay)
    Image.fromarray(a).save(outs[0]); Image.fromarray(b).save(outs[1])
    print(f"{cls} {name}: render {rep['render'][0]} x {rep['render'][1]}, cut at x = {rep['cut']} (halves {rep['halves'][0]} and {rep['halves'][1]} px wide); each half on {rep['canvas'][0]} x {rep['canvas'][1]} "
          f"(the layout's shape; {rep['k']:.2f} render px a native px)")
    oc = rep["off_centre"]
    print(f"  the bare half's figures laid on the rod half's (the figures' column and row profiles): against each half centred on its canvas the bare half is moved "
          f"{oc[0]:+d}, {oc[1]:+d} px ({oc[0] / rep['k']:+.2f}, {oc[1] / rep['k']:+.2f} native), which is how far the render drew its right half off its left")
    ok = not any(rep["off_canvas"]) and rep["bare_marker_px"] <= 2 * rep["k"] ** 2
    if any(rep["off_canvas"]):
        print(f"  FAIL figure px off the canvas: rod half {rep['off_canvas'][0]}, bare half {rep['off_canvas'][1]}")
    if rep["bare_marker_px"] > 2 * rep["k"] ** 2:
        print(f"  FAIL the bare half holds {rep['bare_marker_px']} px of marker colour (a rod was left in it)")
    print(f"  filed {outs[0]} and {outs[1]}; next: checks.py layout, rods, bare and skeleton on them, as for two requests")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
