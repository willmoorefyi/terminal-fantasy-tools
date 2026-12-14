"""Build the rail-geometry fix2 jobs (cs3-deepmine-rails-fix2, cs3-deepmine-pairs-fix2): the fix1 render to keep, the
guide, and 3_rail_geometry.png with the exact rail centre lines (12 and 36 native px from a cell's edge, symmetric
about its centre; quarter-circle curves of radius 12 and 36 about a cell corner)."""
import json, shutil
from pathlib import Path
from PIL import Image, ImageDraw
H = Path.home() / "temp/ff-game/cs3_art_pack"
J = H / "jobs"


def geo(job, spec, out):
    L = json.load(open(J / job / "layout.json")); im = Image.open(J / job / "1_layout_guide.png").convert("RGB")
    d = ImageDraw.Draw(im)
    for p in L["pieces"]:
        if p["piece"] not in spec:
            continue
        x, y, w, h = p["box"]; k = w / 48
        for kind in spec[p["piece"]]:
            col = (255, 255, 0) if (kind == "sw" and "ns" in spec[p["piece"]]) else (255, 255, 255)
            if kind == "ns":
                for r in (12, 36): d.line([(x + r * k, y), (x + r * k, y + h)], fill=col, width=4)
            elif kind == "ew":
                for r in (12, 36): d.line([(x, y + r * k), (x + w, y + r * k)], fill=col, width=4)
            else:
                cx = x + w if kind[1] == "e" else x; cy = y + h if kind[0] == "s" else y
                start = {"se": 180, "sw": 270, "ne": 90, "nw": 0}[kind]
                for r in (12, 36):
                    R = r * k; d.arc([cx - R, cy - R, cx + R, cy + R], start, start + 90, fill=col, width=4)
    im.save(out)


JOBSPEC = [
    ("cs3-deepmine-rails",
     {"rail_ns": ["ns"], "rail_ew": ["ew"], "rail_curve_se": ["se"], "rail_curve_sw": ["sw"], "rail_curve_ne": ["ne"],
      "rail_curve_nw": ["nw"]},
     {"4": "the east-west track, drawn exactly like the north-south track of piece 5 (the same thick oak sleepers and "
           "rails), turned a quarter: its two rails lie on the two white lines of box 4 in 3_rail_geometry.png. Do not "
           "change piece 5.",
      "6": "a curved track whose two rails follow the two white quarter-circles of box 6 in 3_rail_geometry.png (east "
           "edge to south edge). Thick oak sleepers like piece 5's laid across both rails, each only a little longer "
           "than the gap between them (not a fan reaching the corner); both rails drawn. Flat magenta outside the track.",
      "7": "as piece 6, along the white quarter-circles of box 7 (west edge to south edge).",
      "8": "as piece 6, along the white quarter-circles of box 8 (north edge to east edge).",
      "9": "as piece 6, along the white quarter-circles of box 9 (north edge to west edge)."}),
    ("cs3-deepmine-pairs", {"points_right": ["ns", "sw"], "points_left": ["ns", "sw"]},
     {"9": "a rail junction: the straight north-south track lies on the two white vertical lines of box 9 in "
           "3_rail_geometry.png, and a branch curves off to the WEST edge along the two yellow quarter-circles. Rails and "
           "thick oak sleepers like the plain track. Where the branch leaves the straight track, two short movable blade "
           "rails, here lying against the straight rails (set for the straight line). The floor between the sleepers as "
           "in your render.",
      "10": "exactly piece 9, pixel for pixel, except the two blade rails, which now lie along the curved branch (set for "
            "the WEST line)."}),
]

for job, spec, fixes in JOBSPEC:
    src = sorted((H / "renders" / f"{job}-fix1").glob(f"{job}-fix1-*.png"))[0]
    out = J / f"{job}-fix2"; out.mkdir(exist_ok=True)
    shutil.copy(src, out / "1_your_render.png"); shutil.copy(J / job / "1_layout_guide.png", out / "2_layout_guide.png")
    shutil.copy(J / job / "layout.json", out / "layout.json")
    geo(job, spec, out / "3_rail_geometry.png")
    names = {str(p["n"]): p["piece"] for p in json.load(open(J / job / "layout.json"))["pieces"]}
    lines = ["Attached: 1_your_render.png (your sheet for my game, mostly approved), 2_layout_guide.png (its numbered "
             "boxes) and 3_rail_geometry.png (the same boxes with the exact rail lines drawn in white and yellow). Redraw "
             "ONLY the pieces below, each in its own box, and keep every other piece EXACTLY as it is in "
             "1_your_render.png, pixel for pixel, in the same place.", "",
             "Each rail must lie exactly on its drawn line (the line is the rail's centre): that is how my game joins "
             "every track piece to its neighbours. Do not draw the lines themselves.", "",
             "Same style: true hand-made SNES 16-bit pixel art, flat colour ramps, hard 1-px dark outlines, light from the "
             "top left, no blur, no anti-aliasing. Flat magenta (#FF00FF) background; no magenta inside a piece. No "
             "boxes, numbers, lines or text in the image.", "",
             "Output ONE image, landscape 1536 x 1024, the whole sheet with the fixed pieces in place.", "",
             "Pieces to redraw:"]
    lines += [f"{n}. {names[n].replace('_', ' ')}: {t}" for n, t in sorted(fixes.items(), key=lambda kv: int(kv[0]))]
    (out / "prompt.txt").write_text("\n".join(lines) + "\n")
    (out / "README.md").write_text(f"# {job}-fix2\n\nRedraw of pieces {', '.join(sorted(fixes, key=int))} against the "
                                   "drawn rail geometry (the last fix round).\n")
    json.dump(fixes, open(H / "tools/fixes" / f"{job}-fix2.json", "w"), indent=1)
    print(out)
