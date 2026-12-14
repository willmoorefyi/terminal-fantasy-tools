"""Build a fix job folder: jobs/<job>-fixN/ with the render to keep, the layout guide and a prompt that asks for only
the failing pieces to be redrawn.

  python3 -I make_fix.py <job> <round> <render.png> <fixes.json>
fixes.json: {"<piece number>": "what is wrong and what to draw", ...}
"""
import json
import shutil
import sys
from pathlib import Path

JOBS = Path.home() / "temp/ff-game/cs3_art_pack/jobs"


def main(job, rnd, render, fixes_file):
    fixes = json.load(open(fixes_file))
    L = json.load(open(JOBS / job / "layout.json"))
    names = {str(p["n"]): p["piece"] for p in L["pieces"]}
    out = JOBS / f"{job}-fix{rnd}"
    out.mkdir(parents=True, exist_ok=True)
    shutil.copy(render, out / "1_your_render.png")
    shutil.copy(JOBS / job / "1_layout_guide.png", out / "2_layout_guide.png")
    shutil.copy(JOBS / job / "layout.json", out / "layout.json")
    lines = [
        "Attached is 1_your_render.png, the sheet you drew for my game, and 2_layout_guide.png, its numbered box layout. "
        "Most of it is approved. Redraw ONLY the pieces listed below, each inside its own numbered box, and keep every "
        "other piece EXACTLY as it is in 1_your_render.png, pixel for pixel, in the same place.",
        "",
        "Same style as the rest of the sheet: true hand-made SNES 16-bit pixel art, flat colour ramps, hard 1-px dark "
        "outlines, light from the top left, no blur, no gradients, no anti-aliasing. Flat magenta (#FF00FF) background; "
        "never magenta inside a piece. No boxes, numbers or text in the image.",
        "",
        "Output ONE image, landscape 1536 x 1024, the whole sheet with the fixed pieces in place.",
        "",
        "Pieces to redraw:"]
    for n, why in sorted(fixes.items(), key=lambda kv: int(kv[0])):
        lines.append(f"{n}. {names[n].replace('_', ' ')}: {why}")
    (out / "prompt.txt").write_text("\n".join(lines) + "\n")
    (out / "README.md").write_text(f"# {job}-fix{rnd}\n\nRedraw of pieces {', '.join(sorted(fixes, key=int))} of `{job}`.\n")
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:])
