"""Family eval harness: prove compose.py draws what the game's Python twin draws, for every family and class.

  python3 -I -B parity.py --worktree W --units units.json [--out report.json] [--teeth]

For every frame of every unit (aliases and the nunchaku's second whirl picture included) the hero + weapon composite
of compose.Composer is compared, px for px at 1x on magenta over the whole canvas, with
  (a) the repo's own `hero_hw_poses.HoldAtlas.frame(cls, name, weapon, anim)` for every frame it draws a weapon on
      or draws none (every frame but a `drop` grip and the second whirl picture);
  (b) for the knocked-out frame (`drop` grip) and the second whirl picture, the two runtime behaviours the review
      twin leaves out, the SAME twin called with other inputs (as the v4 review renderer did): the grip without its
      `drop` flag and `exempt` set (HeroWeaponView draws a drop grip with no ground rule, mid grip or carry), and
      weapon_cut.named_frame asked for the tick.
compose.py composes (b) from the atlas data itself, so (b) is an independent check, not a tautology; (a) checks the
layers, the layer order and the animation handling end to end.
Prints the frames compared and the differing px per family; exit 1 when any px differs. `--teeth` also proves
the check can fail: it re-renders every frame with one layer left out or swapped (the cover dropped: round 1's bug;
the weapon on the other layer; the weapon 1 px off) and counts the frames the comparison then flags. packets.py runs `check` on
the units it is about to build and refuses to build when it fails (ruling R19).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from PIL import Image

import compose as C


def reference(comp: C.Composer):
    """The twin with the two runtime behaviours switched on by its inputs (module doc, (b))."""
    HP, WC = comp.HP, comp.WC

    class RefAtlas(HP.HoldAtlas):
        tick = 0

        def _layers(self, cls, name, weapon):
            e = self.entry(cls)
            g = e["grips"].get(name)
            orig = WC.named_frame
            if self.tick:
                WC.named_frame = lambda n, tick=0: orig(n, self.tick)
            if g and g.get("drop"):
                e["grips"][name] = {**g, "drop": False}     # the runtime draws a drop grip like any other ...
                self.exempt = True                          # ... with no ground rule, mid grip or carry grip
            try:
                return super()._layers(cls, name, weapon)
            finally:
                self.exempt = False
                WC.named_frame = orig
                if g is not None:
                    e["grips"][name] = g
    return RefAtlas()


def native(at, cls: str, name: str, weapon: str, anim: str | None) -> np.ndarray:
    """HoldAtlas.frame (4x on magenta) brought back to native px: every 4 x 4 block is one px, so NEAREST is exact."""
    im, _g = at.frame(cls, name, weapon, anim)
    s = im.width // (C.CELL + 2 * C.PAD)
    return np.asarray(im.resize((im.width // s, im.height // s), Image.Resampling.NEAREST).convert("RGBA"))


def check(comp: C.Composer, units: list[dict]) -> dict:
    """Compare every frame of `units`; {families: {family: {...}}, differing: [...], frames, diff_px}."""
    ref = reference(comp)
    fams: dict[str, dict] = {}
    rows = []
    for u in units:
        cls, weapon = u["class"], u["weapon"]
        f = fams.setdefault(u["family"], {"units": 0, "classes": set(), "frames": 0, "frames_twin": 0,
                                          "frames_drop_or_tick": 0, "no_weapon": 0, "diff_px": 0})
        f["units"] += 1
        f["classes"].add(cls)
        todo = [(x["id"], x["pose"], x["anim"], x.get("tick", 0)) for x in u["frames"]] + \
               [(al["alias"], al["alias"], al["anim"], 0) for al in u["aliases"]]
        for fid, pose, anim, tick in todo:
            p = comp.placement(cls, pose, weapon, anim, tick)
            mine = np.asarray(C.flatten(comp.render(cls, pose, weapon, anim, placed=p, tick=tick)))
            special = bool(tick) or bool(p and p.drop)
            if special:
                ref.tick = tick
                try:
                    theirs = native(ref, cls, pose, weapon, anim)
                finally:
                    ref.tick = 0
            else:
                theirs = native(comp.at, cls, pose, weapon, anim)
            d = int((mine != theirs).any(-1).sum())
            f["frames"] += 1
            f["frames_drop_or_tick" if special else "frames_twin"] += 1
            f["no_weapon"] += p is None
            f["diff_px"] += d
            if d:
                rows.append({"unit": u["unit"], "frame": fid, "anim": anim, "diff_px": d,
                             "against": "twin with drop / tick inputs" if special else "HoldAtlas.frame"})
    for f in fams.values():
        f["classes"] = sorted(f["classes"])
    return {"families": fams, "differing": rows, "frames": sum(f["frames"] for f in fams.values()),
            "diff_px": sum(f["diff_px"] for f in fams.values())}


def teeth(comp: C.Composer, units: list[dict]) -> dict:
    """How many frames the comparison flags when compose.py is made wrong on purpose. A frame is only counted where
    the fault changes what is drawn at all (a cover that does not overlap the weapon changes nothing)."""
    from dataclasses import replace
    faults = {"cover dropped": lambda p: replace(p, cover=None, cover_im=None) if p.cover_im is not None else None,
              "layer swapped": lambda p: replace(p, z="back" if p.z == "front" else "front"),
              "1 px off": lambda p: replace(p, left=p.left + 1)}
    out = {k: {"tried": 0, "flagged": 0} for k in faults}
    for u in units:
        cls, weapon = u["class"], u["weapon"]
        for x in u["frames"]:
            p = comp.placement(cls, x["pose"], weapon, x["anim"], x.get("tick", 0))
            if p is None or p.drop or x.get("tick"):
                continue
            theirs = native(comp.at, cls, x["pose"], weapon, x["anim"])
            for k, make in faults.items():
                q = make(p)
                if q is None:
                    continue
                mine = np.asarray(C.flatten(comp.render(cls, x["pose"], weapon, x["anim"], placed=q)))
                out[k]["tried"] += 1
                out[k]["flagged"] += bool((mine != theirs).any())
    return out


def report(res: dict) -> None:
    for fam, f in res["families"].items():
        print(f"parity {fam}: {f['units']} units, {len(f['classes'])} classes, {f['frames']} frames "
              f"({f['frames_twin']} vs HoldAtlas.frame, {f['frames_drop_or_tick']} drop / whirl-b vs the twin's other "
              f"inputs; {f['no_weapon']} draw no weapon): {f['diff_px']} differing px")
    print(f"parity total: {res['frames']} frames, {res['diff_px']} differing px")
    for r in res["differing"]:
        print("  DIFF", r)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--worktree", required=True)
    ap.add_argument("--units", required=True)
    ap.add_argument("--out")
    ap.add_argument("--teeth", action="store_true", help="also prove the comparison catches a wrong renderer")
    a = ap.parse_args(argv)
    spec = json.loads(Path(a.units).read_text())
    comp = C.Composer(a.worktree)
    res = check(comp, spec["units"])
    report(res)
    if a.teeth:
        res["teeth"] = teeth(comp, spec["units"])
        for k, v in res["teeth"].items():
            print(f"teeth, {k}: {v['flagged']} of {v['tried']} frames flagged")
        if not all(v["flagged"] for v in res["teeth"].values() if v["tried"]):
            print("teeth: a deliberate fault went unnoticed: the parity check proves nothing")
            return 1
    if a.out:
        import subprocess
        head = subprocess.run(["git", "-C", str(comp.wt), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        Path(a.out).write_text(json.dumps({"worktree": str(comp.wt), "head": head, **res}, indent=1) + "\n")
    return 1 if res["diff_px"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
