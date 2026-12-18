"""Sword eval harness: prove compose.py draws what the existing renderers draw.

  python3 -I -B parity.py --worktree W --units units.json [--v4 .../hw-weapons-v4/tools/render.py] [--out report.json]

For every frame of every unit (aliases included) the hero + weapon composite of compose.Composer is compared, px for
px at 1x on magenta, with
  (a) the v4 scratch renderer's path: render.GameAtlas.native (hero_hw_poses.HoldAtlas + the drop grip drawn), and
  (b) for non-drop frames, the repo's own hero_hw_poses.HoldAtlas.frame(cls, name, weapon, anim).
The v4 module is imported read-only (it reads the worktree from sys.argv[1] at import, so argv is set for the import).
Prints the frames compared and the count of differing px per path; exit 1 when any px differs.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))   # this repo's root: tfconfig.py

import numpy as np
from PIL import Image

import compose as C
import tfconfig

# The v4 review renderer is scratch, not tracked: it lives in the work folder ($TF_WIP_DIR/hw/hw-weapons-v4/tools/).
V4 = str(tfconfig.wip("hw", "hw-weapons-v4", "tools", "render.py"))


def load_v4(path: str, worktree: str):
    argv, sys.argv = sys.argv, [path, worktree]           # render.py: WT = Path(sys.argv[1]) at import time
    try:
        spec = importlib.util.spec_from_file_location("v4_render", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.argv = argv
    return mod


def cell_window(im: Image.Image, pad: int, reach: int) -> np.ndarray:
    """The square from -reach to CELL + reach (cell px) of a canvas whose cell starts at `pad`."""
    return np.asarray(im.convert("RGBA").crop((pad - reach, pad - reach, pad + C.CELL + reach, pad + C.CELL + reach)))


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--worktree", required=True)
    ap.add_argument("--units", required=True)
    ap.add_argument("--v4", default=V4)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    units = json.loads(Path(a.units).read_text())["units"]
    comp = C.Composer(a.worktree)
    v4 = load_v4(a.v4, a.worktree)          # sets hero_hw_review.PAD = hero_hw_poses.PAD = 72 (its wider canvas)
    game = v4.GameAtlas()
    pad_v4 = v4.HR.PAD
    reach = min(C.PAD, pad_v4)
    rows, tot_a, tot_b, n_a, n_b, classes = [], 0, 0, 0, 0, set()
    for u in units:
        cls, weapon = u["class"], u["weapon"]
        todo = [(f["pose"], f["anim"]) for f in u["frames"]] + [(al["alias"], al["anim"]) for al in u["aliases"]]
        for name, anim in todo:
            mine = cell_window(C.flatten(comp.render(cls, name, weapon, anim)), C.PAD, reach)
            # (a) the v4 path, 4x -> native (its own exact downscale)
            ref = cell_window(game.native(cls, name, weapon, 0, anim), pad_v4, reach)
            da = int((mine != ref).any(-1).sum())
            # (b) the repo's HoldAtlas.frame; it never draws a drop grip, so the knocked-out frame is left to (a)
            db = None
            if not (comp.entry(cls)["grips"].get(name) or {}).get("drop"):
                im, _g = comp.at.frame(cls, name, weapon, anim)
                im = im.resize((im.width // comp.HR.S, im.height // comp.HR.S), Image.Resampling.NEAREST)
                db = int((mine != cell_window(im, pad_v4, reach)).any(-1).sum())
                tot_b += db
                n_b += 1
            tot_a += da
            n_a += 1
            classes.add(cls)
            if da or db:
                rows.append({"unit": u["unit"], "frame": name, "anim": anim, "diff_v4": da, "diff_holdatlas": db})
    print(f"parity: {n_a} frames over {len(classes)} classes ({len(units)} units) vs v4 render.GameAtlas.native: "
          f"{tot_a} differing px; {n_b} non-drop frames vs hero_hw_poses.HoldAtlas.frame: {tot_b} differing px")
    for r in rows:
        print("  DIFF", r)
    if a.out:
        Path(a.out).write_text(json.dumps({"frames_v4": n_a, "diff_px_v4": tot_a, "frames_holdatlas": n_b,
                                           "diff_px_holdatlas": tot_b, "classes": sorted(classes),
                                           "differing": rows}, indent=1))
    return 1 if (tot_a or tot_b) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
