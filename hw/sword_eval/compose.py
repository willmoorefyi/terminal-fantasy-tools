"""Sword eval harness: compose ONE hero battle frame the way the game does, from a worktree's built atlases.

Library (imported by units.py, packets.py, parity.py); `python3 -I -B compose.py --worktree W --unit CLS:WEAPON:FRAME[:ANIM]
--out FILE [--zoom N]` writes one frame for a quick look.

The placement is NOT re-implemented here. It comes from the worktree's own review twins of the runtime:
  gen/hero_hw_poses.HoldAtlas.placement  (hero_hw_hands.hand_grip = weaponHands.ts, hero_hw_hold = idleHold.ts,
                                          hero_hw_mid = midGrip.ts / carryGrip.ts, hero_hw_ground.rest = groundRule.ts)
Only the layering (HeroWeaponView.order / show) is written out here so that a placement OVERRIDE can be composed too:
  back : weapon, then body                       (the whole body covers the weapon)
  front: body, then weapon, then the fist patch  (the patch only when the runtime has one, see `Placed.fist`)
FIX (fix round 1, 2026-12-13): a sword or katana on a frame with a blade hold row (the sheet's `bladeHold`, pass HW-S)
is drawn as HeroWeaponView / hero_hw_poses.HoldAtlas._layers draw it: on a `front` hold with `over`, the frame's cell of
the OVER band (the fist's own px) goes over the weapon and the old fist band's patch is never drawn (`Placed.over`).
The first version drew the old patch (or nothing) there, so the round-1 judges saw every front hold with its hilt
over the fingers: 172 of the 319 judged frames differed from the game's composite.

Known limit (stated, not hidden): the runtime positions the weapon sprite at (grip - weaponGrip) * 2 texture px without
rounding, the Python twins round it to whole native px (`round(PAD + x)`), so a composite can sit up to half a native
px from the game's. This module follows the twins exactly (parity.py proves it), as every review sheet of the repo does.

Nothing is written into the worktree: run with `python3 -I -B` (no __pycache__).
"""
from __future__ import annotations

import sys
from dataclasses import dataclass, asdict
from pathlib import Path

sys.dont_write_bytecode = True      # belt and braces beside -B: importing the worktree's `gen` must leave no .pyc

import numpy as np
from PIL import Image

CELL = 80
# Native px of transparent margin round the 80 x 80 cell on the canvas `render` returns. EVEN on purpose: the twins
# place with Python's round(PAD + x) (half to even), so only an even PAD gives the same px as their own canvases
# (hero_hw_review.PAD = 40, the v4 renderer's 72) when x ends in .5.
PAD = 48
ANGLES = 32
STEP = 360 / ANGLES
MAGENTA = (255, 0, 255, 255)


@dataclass
class Placed:
    """One weapon placement on one hero frame, in cell native px (0, 0 = the cell's top-left)."""
    index: int                  # weapon atlas frame, 0..31; the blade points at index * 11.25 deg (0 left, 90 up)
    left: int                   # the weapon frame's top-left, rounded as the twins draw it
    top: int
    z: str                      # "front" | "back"
    fist: bool                  # the atlas fist patch is drawn over the weapon
    grip: tuple[float, float]   # where the weapon's grip point lands (unrounded)
    drop: bool = False          # the knocked-out frame's `drop` grip (weapon on the ground, no ground rule)
    moved: bool = False         # a hold / the ground rule moved it off the recorded grip
    hand: str | None = None     # the animation's weapon hand: "lead" (screen-left) | "rear" | None
    anim: str | None = None     # the animation the grip was resolved in
    over: bool = False          # HW-S: the over band's fist mask is drawn over the weapon (a `front` blade hold)

    @property
    def angle(self) -> float:
        return self.index * STEP

    def to_json(self) -> dict:
        d = asdict(self)
        d["angle"] = self.angle
        d["grip"] = [round(self.grip[0], 2), round(self.grip[1], 2)]
        return d


class Composer:
    def __init__(self, worktree: str | Path) -> None:
        self.wt = Path(worktree).resolve()
        src = str(self.wt / "assets-src")
        if src not in sys.path:
            sys.path.insert(0, src)
        from gen import hero_hw_hold as HD
        from gen import hero_hw_poses as HP
        from gen import hero_hw_review as HR
        # `gen` is cached per process: a second Composer for another worktree would silently read the first one's
        # files. Fail loudly instead (one process = one worktree).
        if Path(HR.ROOT).resolve() != self.wt:
            raise SystemExit(f"gen.* is already imported from {HR.ROOT}, not {self.wt}: one worktree per process")
        self.HD, self.HP, self.HR = HD, HP, HR
        self.at = HP.HoldAtlas()
        self._cells: dict[tuple[str, str], tuple[Image.Image, Image.Image]] = {}

    # ------------------------------------------------------------------ data
    def entry(self, cls: str) -> dict:
        return self.at.entry(cls)

    def poses(self, cls: str) -> list[str]:
        return list(self.entry(cls)["poses"])

    def foot_row(self, cls: str) -> int:
        return self.HD.foot_row(self.at.a, self.entry(cls))

    def weapon_frames(self, weapon: str) -> list:
        e = self.at.w["weapons"][weapon]
        if "named" in e:
            raise SystemExit(f"{weapon}: a named-frame weapon (nunchaku) is outside this sword harness")
        return e["frames"]

    def cells(self, cls: str, name: str) -> tuple[Image.Image, Image.Image]:
        """(body cell, fist cell), 80 x 80 RGBA, straight off the atlas page (hero_hw_review.Atlas._layers's rects)."""
        k = (cls, name)
        if k not in self._cells:
            e = self.entry(cls)
            page = self.at._page(e["page"])
            i = e["poses"].index(name)
            c, r = i % e["cols"], i // e["cols"]
            body = page.crop((c * CELL, (e["row"] + r) * CELL, (c + 1) * CELL, (e["row"] + r + 1) * CELL))
            fist = page.crop((c * CELL, (e["fistRow"] + r) * CELL, (c + 1) * CELL, (e["fistRow"] + r + 1) * CELL))
            self._cells[k] = (body, fist)
        return self._cells[k]

    def weapon_image(self, weapon: str, index: int) -> Image.Image:
        x, y, w, h = self.weapon_frames(weapon)[index][:4]
        return self.at.wpage.crop((x, y, x + w, y + h))

    def hand_of(self, cls: str, anim: str | None) -> str | None:
        spec = ((self.at.hands or {}).get("classes", {}).get(cls) or {}).get(anim or "idle") or {}
        return spec.get("weaponHand")

    # ------------------------------------------------------------- placement
    def placement(self, cls: str, name: str, weapon: str, anim: str | None = None) -> Placed | None:
        """Where the game draws `weapon` on frame `name` played inside animation `anim`; None when it draws none."""
        rec = self.entry(cls)["grips"].get(name)                # the atlas's recorded grip
        g, patch, a = self.at.grip(cls, name, anim)             # weaponHands: the animation's hand, layer, override
        if not g or not weapon:
            return None
        frames = self.weapon_frames(weapon)
        hand = self.hand_of(cls, a)
        if g.get("drop"):
            # HeroWeaponView.placeAngled: a drop grip is placed like any grip but never rested by the ground rule;
            # heroSheet.sliceHeroSheet gives a drop grip no fist patch. (HoldAtlas.placement returns None for it.)
            i = g["a"] if "a" in g else int(g["angle"] / STEP + 0.5) % ANGLES
            x, y = g["x"] - frames[i][4], g["y"] - frames[i][5]
            return Placed(i, round(PAD + x) - PAD, round(PAD + y) - PAD, g["z"], False, (g["x"], g["y"]), True,
                          False, hand, a)
        p = self.at.placement(cls, name, weapon, anim)
        if p is None:
            return None
        i, (x, y), z, own, moved = p
        # HeroWeaponView.show: the patch needs a recorded front, non-drop grip (sliceHeroSheet), a final front layer,
        # a hold that does not name its own fist, and a grip the animation did not move or infer (`patch`).
        fist = bool(patch and rec and not rec.get("drop") and rec.get("z") == "front" and not own and z == "front")
        # HW-S: a blade hold row replaces the recorded grip; the fist band's patch never belongs to it, and on a
        # `front` hold the over band's mask is drawn instead (bladeHold.ts bladeGrip, HoldAtlas._layers)
        row = self.at.blade(cls, name, weapon) if hasattr(self.at, "blade") else None
        over = bool(row and row.get("over") and row["z"] == "front")
        return Placed(i, round(PAD + x) - PAD, round(PAD + y) - PAD, z, fist and not row,
                      (x + frames[i][4], y + frames[i][5]), False, bool(moved), hand, a, over)

    def override(self, weapon: str, index: int, grip: tuple[float, float], z: str, fist: bool = False) -> Placed:
        """A placement that is NOT the game's (control frames): angle index, grip point (cell px), layer."""
        f = self.weapon_frames(weapon)[index % ANGLES]
        x, y = grip[0] - f[4], grip[1] - f[5]
        return Placed(index % ANGLES, round(PAD + x) - PAD, round(PAD + y) - PAD, z, fist, (grip[0], grip[1]))

    # ------------------------------------------------------------- compositing
    def render(self, cls: str, name: str, weapon: str | None = None, anim: str | None = None,
               placed: Placed | None = None) -> Image.Image:
        """The frame on a transparent (CELL + 2 PAD) square canvas, native px. weapon None: the hero alone.
        `placed` (from `override`, or an edited `placement`) replaces the game's placement."""
        body, fist = self.cells(cls, name)
        p = placed if placed is not None else (self.placement(cls, name, weapon, anim) if weapon else None)
        im = Image.new("RGBA", (CELL + 2 * PAD, CELL + 2 * PAD), (0, 0, 0, 0))
        wim = self.weapon_image(weapon, p.index) if (p and weapon) else None
        if wim is not None and p.z == "back":
            im.alpha_composite(wim, (PAD + p.left, PAD + p.top))
        im.alpha_composite(body, (PAD, PAD))
        if wim is not None and p.z == "front":
            im.alpha_composite(wim, (PAD + p.left, PAD + p.top))
            if p.over:
                im.alpha_composite(self.at._over(cls, name), (PAD, PAD))
            elif p.fist:
                im.alpha_composite(fist, (PAD, PAD))
        return im

    def masks(self, cls: str, name: str, weapon: str, p: Placed) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """(weapon px, weapon px that stay visible, body px) as bool arrays on the render canvas."""
        body, fist = self.cells(cls, name)
        n = CELL + 2 * PAD
        bm = np.zeros((n, n), bool)
        bm[PAD:PAD + CELL, PAD:PAD + CELL] = np.asarray(body.getchannel("A")) > 0
        wm = np.zeros((n, n), bool)
        wa = np.asarray(self.weapon_image(weapon, p.index).getchannel("A")) > 0
        y0, x0 = PAD + p.top, PAD + p.left
        # clip to the canvas: px that fall off it are neither drawn nor counted
        ys, xs = np.nonzero(wa)
        ok = (ys + y0 >= 0) & (ys + y0 < n) & (xs + x0 >= 0) & (xs + x0 < n)
        wm[ys[ok] + y0, xs[ok] + x0] = True
        if p.z == "back":
            vis = wm & ~bm
        else:
            vis = wm.copy()
            if p.over or p.fist:
                cover = self.at._over(cls, name) if p.over else fist
                fm = np.zeros((n, n), bool)
                fm[PAD:PAD + CELL, PAD:PAD + CELL] = np.asarray(cover.getchannel("A")) > 0
                vis &= ~fm
        return wm, vis, bm

    def visible_share(self, cls: str, name: str, weapon: str, p: Placed) -> float:
        wm, vis, _ = self.masks(cls, name, weapon, p)
        return float(vis.sum()) / max(1, int(wm.sum()))

    def content_box(self, cls: str, name: str, weapon: str | None, p: Placed | None) -> tuple[int, int, int, int] | None:
        """Box (x0, y0, x1, y1 exclusive; CELL px, may be negative) of the body's and the weapon's opaque px."""
        body, _ = self.cells(cls, name)
        boxes = []
        b = body.getchannel("A").getbbox()
        if b:
            boxes.append(b)
        if p and weapon:
            wb = self.weapon_image(weapon, p.index).getchannel("A").getbbox()
            if wb:
                boxes.append((wb[0] + p.left, wb[1] + p.top, wb[2] + p.left, wb[3] + p.top))
        if not boxes:
            return None
        return (min(q[0] for q in boxes), min(q[1] for q in boxes), max(q[2] for q in boxes), max(q[3] for q in boxes))


def flatten(im: Image.Image, bg=MAGENTA) -> Image.Image:
    out = Image.new("RGBA", im.size, bg)
    out.alpha_composite(im)
    return out


def main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--worktree", required=True)
    ap.add_argument("--unit", required=True, help="CLASS:WEAPON:FRAME[:ANIM]")
    ap.add_argument("--out", required=True)
    ap.add_argument("--zoom", type=int, default=8)
    a = ap.parse_args(argv)
    cls, weapon, frame, *rest = a.unit.split(":")
    c = Composer(a.worktree)
    p = c.placement(cls, frame, weapon, rest[0] if rest else None)
    im = flatten(c.render(cls, frame, weapon, rest[0] if rest else None))
    im.resize((im.width * a.zoom, im.height * a.zoom), Image.Resampling.NEAREST).save(a.out)
    print(a.out, p.to_json() if p else "no weapon drawn")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
