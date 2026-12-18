"""Family eval harness: compose ONE hero battle frame the way the game does, for ANY weapon family.

Library (imported by units.py, packets.py, parity.py); `python3 -I -B compose.py --worktree W --unit CLS:WEAPON:FRAME[:ANIM]
--out FILE [--zoom N] [--tick N]` writes one frame for a quick look.

Generalised from tools/compose.py (the sword harness, left untouched). What changed and why:

  - EVERY LAYER COMES FROM THE TWIN. The sword tool rebuilt the layer flags (fist patch / over mask) from the twin's
    data and drifted once (ruling R19: 172 of 319 judged frames had no fist mask). Here a real frame's layers are the
    ones `gen/hero_hw_poses.HoldAtlas._layers` itself returns inside the frame's animation: the body cell, the image
    drawn over a `front` weapon (the fist band's patch, the over band's mask, or nothing), the layer and the weapon
    picture at its drawn top-left. That covers the recorded grip, the weapon hand rules, the idle / kneel hold (planted
    staff, the knight's planted haft), the midpoint grip (staff), the carry grip (hammer), the ground rule, the blade
    hold table and the nunchaku's named pictures, and whatever a later package adds to `_layers` (group tables, `plant`
    rows) without an edit here. Only the COMPOSITING (HeroWeaponView.order / show) is written out, so that a control
    placement goes through the same code path as a real frame:
        back : weapon, then body
        front: body, then weapon, then the cover (patch or mask) when the game draws one
    parity.py proves the composite equals HoldAtlas.frame px for px.
  - Two runtime behaviours the review twin leaves out are composed here from the atlas data (HeroWeaponView.placeAt /
    placeAngled), and checked by parity.py against the twin called with other inputs:
        a `drop` grip (the knocked-out frame): the weapon at the grip, never rested by the ground rule, never the
        midpoint or carry grip, no fist patch (heroSheet.sliceHeroSheet gives a drop grip none);
        the nunchaku's second whirl picture (`tick` >= 3: gripPlacement.namedFrame alternates whirl_a / whirl_b).
  - `Placed` carries the weapon PICTURE and where the hand is on it (`grip`, `slide`), not only an angle index, so a
    control can be built for a mid-gripped pole, a planted staff or a named picture (see `override`).

Known limit (as the sword tool): the runtime positions the weapon at (grip - weaponGrip) * 2 texture px unrounded, the
Python twins round to whole native px; this module follows the twins.

Nothing is written into the worktree: run with `python3 -I -B` (no __pycache__).
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path

sys.dont_write_bytecode = True      # belt and braces beside -B: importing the worktree's `gen` must leave no .pyc

import numpy as np
from PIL import Image

CELL = 80
# Native px of transparent margin round the 80 x 80 cell. 72 = the v4 review renderer's canvas: a 62 px great axe
# dropped at the cell's edge still fits. EVEN on purpose: the twins place with Python's round(PAD + x) (half to even),
# so only an even PAD rounds an x ending in .5 as their own canvas (hero_hw_review.PAD = 40) does.
PAD = 72
ANGLES = 32
STEP = 360 / ANGLES
MAGENTA = (255, 0, 255, 255)
AT_GRIP = 2.5       # px: a hand within this of the art's grip point (ground-rule slide 2 + rounding) holds it there
WHIRL_STEP = 3      # gripPlacement.WHIRL_STEP: render frames per whirl picture


def angdiff(a: float, b: float) -> float:
    d = abs(a - b) % 360
    return min(d, 360 - d)


@dataclass
class Placed:
    """One weapon placement on one hero frame, in cell native px (0, 0 = the cell's top-left)."""
    image: Image.Image = field(repr=False)      # the weapon picture as drawn (an atlas frame, or a control's transform)
    left: int = 0               # its top-left
    top: int = 0
    z: str = "back"             # "front" | "back"
    cover: str | None = None    # what the game draws over a front weapon: "fist" (fist band patch) | "over" (the blade
                                # hold's fist mask) | None
    cover_im: Image.Image | None = field(default=None, repr=False)
    index: int | None = None    # angle index 0..31 (the far end points at index * 11.25 deg; 0 left, 90 up); None: named
    named: str | None = None    # the nunchaku's named picture
    grip: tuple[float, float] = (0.0, 0.0)   # where the HAND is on the weapon's axis
    slide: float = 0.0          # px from the art's own grip point to the hand, along the axis toward the far end
                                # (0: held at the art's grip; ~21 a staff at its middle; ~27 the hammer carry)
    local: tuple[float, float] = (0.0, 0.0)  # the art's own grip point inside `image` (px, image coordinates)
    drop: bool = False          # the knocked-out frame's `drop` grip (weapon on the ground)
    moved: bool = False         # a hold / mid grip / the ground rule moved it off the recorded grip
    planted: bool = False       # drawn upright with its foot exactly on the ground line and the hand up the pole
    hand: str | None = None     # the animation's weapon hand: "lead" (screen-left) | "rear" | None
    anim: str | None = None     # the animation the grip was resolved in
    how: str = "game"           # "game" | a control's transform

    @property
    def angle(self) -> float | None:
        return None if self.index is None else self.index * STEP

    def box(self) -> tuple[int, int, int, int] | None:
        """(x0, y0, x1, y1 exclusive; cell px) of the picture's opaque px."""
        b = self.image.getchannel("A").getbbox()
        return None if b is None else (self.left + b[0], self.top + b[1], self.left + b[2], self.top + b[3])

    def sig(self) -> tuple:
        """What decides the picture of the frame's weapon (ready in the walk vs ready in the idle)."""
        return (self.index, self.named, self.left, self.top, self.z, self.cover)

    def to_json(self) -> dict:
        return {"index": self.index, "angle": self.angle, "named": self.named, "left": self.left, "top": self.top,
                "z": self.z, "cover": self.cover, "grip": [round(self.grip[0], 2), round(self.grip[1], 2)],
                "slide": round(self.slide, 2), "drop": self.drop, "moved": self.moved, "planted": self.planted,
                "hand": self.hand, "anim": self.anim, "how": self.how}


class Composer:
    def __init__(self, worktree: str | Path) -> None:
        self.wt = Path(worktree).resolve()
        src = str(self.wt / "assets-src")
        if src not in sys.path:
            sys.path.insert(0, src)
        from gen import hero_hw_hold as HD
        from gen import hero_hw_poses as HP
        from gen import hero_hw_review as HR
        from gen import weapon_cut as WC
        # `gen` is cached per process: a second Composer for another worktree would silently read the first one's
        # files. Fail loudly instead (one process = one worktree).
        if Path(HR.ROOT).resolve() != self.wt:
            raise SystemExit(f"gen.* is already imported from {HR.ROOT}, not {self.wt}: one worktree per process")
        # The twins read PAD from their own module globals when they place a weapon on their canvas. Give both the
        # same wide canvas as this module (in this process only; the v4 review renderer does the same), so a long
        # weapon is never cut at the twin's 40 px margin and parity.py compares the whole picture.
        HR.PAD = HP.PAD = PAD
        self.HD, self.HP, self.HR, self.WC = HD, HP, HR, WC
        self.at = HP.HoldAtlas()
        self._cells: dict[tuple[str, str], tuple[Image.Image, Image.Image]] = {}

    # ------------------------------------------------------------------ data
    def entry(self, cls: str) -> dict:
        return self.at.entry(cls)

    def poses(self, cls: str) -> list[str]:
        return list(self.entry(cls)["poses"])

    def foot_row(self, cls: str) -> int:
        return self.HD.foot_row(self.at.a, self.entry(cls))

    def weapon_entry(self, weapon: str) -> dict:
        return self.at.w["weapons"][weapon]

    def is_named(self, weapon: str) -> bool:
        return "named" in self.weapon_entry(weapon)

    def weapon_frames(self, weapon: str) -> list:
        """The 32 angle frames [x, y, w, h, gx, gy] (a named-frame weapon has them too, but the game never draws them)."""
        return self.weapon_entry(weapon)["frames"]

    def frame_image(self, f: list) -> Image.Image:
        x, y, w, h = (int(v) for v in f[:4])
        return self.at.wpage.crop((x, y, x + w, y + h))

    def cells(self, cls: str, name: str) -> tuple[Image.Image, Image.Image]:
        """(body cell, fist band cell), 80 x 80 RGBA, straight off the atlas page."""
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

    def hand_of(self, cls: str, anim: str | None) -> str | None:
        spec = ((self.at.hands or {}).get("classes", {}).get(cls) or {}).get(anim or "idle") or {}
        return spec.get("weaponHand")

    def _twin_layers(self, cls: str, name: str, weapon: str, anim: str | None):
        """HoldAtlas._layers inside animation `anim` (what HoldAtlas.frame does before it composites)."""
        was, self.at.anim = self.at.anim, anim
        try:
            return self.at._layers(cls, name, weapon)
        finally:
            self.at.anim = was

    def _hand_point(self, cls: str, name: str, weapon: str, a: str | None, g: dict) -> tuple[float, float]:
        """The point of the hand that holds the weapon: the grip the game resolved, unless an idle / kneel hold names
        its own fist (the thief's front fist on the kneel) or shifts it (`dx`). Only the control search and key.json
        read this; the picture never does."""
        x, y = float(g["x"]), float(g["y"])
        try:
            h = self.HD.hold_for(self.at.hold, self.at.families, cls, name, weapon, a) if self.at.on else None
        except Exception:               # a later twin may hold differently: the resolved grip is still a hand
            h = None
        if h:
            fx, fy = h.get("fist", (x, y))
            x, y = fx + h.get("dx", 0.0), fy
        return x, y

    # ------------------------------------------------------------- placement
    def placement(self, cls: str, name: str, weapon: str, anim: str | None = None, tick: int = 0) -> Placed | None:
        """Where the game draws `weapon` on frame `name` played inside animation `anim`; None when it draws none.
        `tick`: render frames into the frame (only the nunchaku's whirl reads it)."""
        g0, _patch, a = self.at.grip(cls, name, anim, weapon)     # blade hold row, else weaponHands, else recorded
        if not g0 or not weapon:
            return None
        entry = self.weapon_entry(weapon)
        hand = self.hand_of(cls, a)
        ground = self.foot_row(cls) + 1
        if g0.get("drop"):
            # HeroWeaponView.placeAt: a drop grip is placed like any grip (a named picture by name, else its angle),
            # never rested on the ground, never at the mid / carry grip, and it has no fist patch.
            if "named" in entry:
                nm = self.WC.named_frame(name, tick)
                f, i = entry["named"][nm], None
            else:
                i = int(g0["a"]) % ANGLES if "a" in g0 else math.floor(g0["angle"] / STEP + 0.5) % ANGLES
                f, nm = entry["frames"][i], None
            left, top = round(PAD + g0["x"] - f[4]) - PAD, round(PAD + g0["y"] - f[5]) - PAD
            return Placed(self.frame_image(f), left, top, g0["z"], None, None, i, nm, (g0["x"], g0["y"]), 0.0,
                          (f[4], f[5]), True, False, False, hand, a)
        body, cover_im, g, w = self._twin_layers(cls, name, weapon, anim)
        if w is None or g is None:
            return None
        wim, (cx, cy) = w
        left, top, z = cx - PAD, cy - PAD, g["z"]
        # the twin's frame() draws its `fist` layer over a front weapon; it hands back an empty image when the game
        # draws none (moved grip, hidden hand, a back hold), so "is anything drawn" is read off the image itself
        cover = None
        if z == "front" and cover_im.getchannel("A").getbbox():
            hold = self.entry(cls).get("bladeHold")
            is_over = bool(hold) and hasattr(self.at, "_over") and \
                np.array_equal(np.asarray(cover_im), np.asarray(self.at._over(cls, name)))
            cover = "over" if is_over else "fist"
        else:
            cover_im = None
        if "named" in entry:
            nm = self.WC.named_frame(name, tick)
            f = entry["named"][nm]
            if nm != self.WC.named_frame(name, 0):
                # the other whirl picture: same grip, layer and cover, placed by name (gripPlacement.placeNamed)
                wim = self.frame_image(f)
                left, top = round(PAD + g["x"] - f[4]) - PAD, round(PAD + g["y"] - f[5]) - PAD
            return Placed(wim, left, top, z, cover, cover_im, None, nm, (g["x"], g["y"]), 0.0, (f[4], f[5]),
                          False, False, False, hand, a)
        p = self.at.placement(cls, name, weapon, anim)            # (index, unrounded top-left, z, own fist, moved)
        moved = bool(p and p[4])
        i = p[0] if moved else int(g["a"])                        # as _layers: the moved frame, else the grip's angle
        f = entry["frames"][i]
        ref = self.frame_image(f)
        if ref.size != wim.size or not np.array_equal(np.asarray(ref), np.asarray(wim)):
            raise SystemExit(f"{cls} {name} {weapon}: the twin drew another weapon frame than index {i}: "
                             "compose.py no longer understands hero_hw_poses (update it before trusting a packet)")
        # the art's own grip point as drawn (unrounded when the twin gives it), then the hand's place on the axis
        ax, ay = (p[1][0] + f[4], p[1][1] + f[5]) if p else (left + f[4], top + f[5])
        hx, hy = self._hand_point(cls, name, weapon, a, g0)
        r = math.radians(i * STEP)
        s = (hx - ax) * -math.cos(r) + (hy - ay) * -math.sin(r)   # along the far-end direction (-cos, -sin)
        if abs(s) <= AT_GRIP:
            s, grip = 0.0, (ax, ay)                               # held at the art's grip (every hilt weapon)
        else:
            grip = (ax - s * math.cos(r), ay - s * math.sin(r))
        b = wim.getchannel("A").getbbox()
        planted = bool(b and top + b[3] == ground and angdiff(i * STEP, 90) <= STEP and abs(s) > AT_GRIP)
        return Placed(wim, left, top, z, cover, cover_im, i, None, grip, s, (f[4], f[5]), False, moved, planted,
                      hand, a)

    def override(self, weapon: str, base: Placed, *, index: int | None = None, grip: tuple[float, float] | None = None,
                 slide: float | None = None, z: str | None = None, cover: bool = True,
                 shift: tuple[int, int] = (0, 0), image: Image.Image | None = None,
                 local: tuple[float, float] | None = None, how: str = "override") -> Placed:
        """A placement that is NOT the game's (control frames), derived from the real one `base`:
          index  another angle (angled weapons), the hand staying where it is on the weapon;
          grip   the hand point moved (cell px);  slide  the hand moved along the weapon (px toward the far end);
          z      another layer;  cover False: nothing drawn over the weapon;
          shift  the whole picture moved (dx, dy);
          image, local  another picture with its own grip point (a named picture mirrored or turned)."""
        gx, gy = grip if grip is not None else base.grip
        if image is not None:                                   # a transformed named picture
            lx, ly = local if local is not None else base.local
            q = replace(base, image=image, local=(lx, ly), grip=(gx, gy), slide=0.0,
                        left=round(PAD + gx - lx) - PAD, top=round(PAD + gy - ly) - PAD)
        elif index is None and grip is None and slide is None:  # nothing re-placed (a shift, a layer change): the
            q = replace(base)                                   # game's own top-left, never a re-rounded one
        elif base.index is None:                                # a named picture, moved only
            lx, ly = base.local
            q = replace(base, grip=(gx, gy), left=round(PAD + gx - lx) - PAD, top=round(PAD + gy - ly) - PAD)
        else:
            i = (base.index if index is None else index) % ANGLES
            s = base.slide if slide is None else slide
            f = self.weapon_frames(weapon)[i]
            r = math.radians(i * STEP)
            # the hand's point inside frame i: the art's grip moved `s` px toward the far end (hero_hw_mid.mid_frames)
            lx, ly = f[4] - s * math.cos(r), f[5] - s * math.sin(r)
            q = replace(base, image=self.frame_image(f), index=i, slide=s, grip=(gx, gy), local=(f[4], f[5]),
                        left=round(PAD + gx - lx) - PAD, top=round(PAD + gy - ly) - PAD)
        q.left += shift[0]
        q.top += shift[1]
        q.z = z or base.z
        keep = cover and base.cover_im is not None and q.z == "front"
        q.cover, q.cover_im = (base.cover, base.cover_im) if keep else (None, None)
        q.drop, q.moved, q.planted, q.how = False, False, False, how
        return q

    # ------------------------------------------------------------- compositing
    def render(self, cls: str, name: str, weapon: str | None = None, anim: str | None = None,
               placed: Placed | None = None, tick: int = 0) -> Image.Image:
        """The frame on a transparent (CELL + 2 PAD) square canvas, native px. weapon None: the hero alone.
        `placed` (from `override`) replaces the game's placement."""
        body, _fist = self.cells(cls, name)
        p = placed if placed is not None else (self.placement(cls, name, weapon, anim, tick) if weapon else None)
        im = Image.new("RGBA", (CELL + 2 * PAD, CELL + 2 * PAD), (0, 0, 0, 0))
        if p is not None and p.z == "back":
            im.alpha_composite(p.image, (PAD + p.left, PAD + p.top))
        im.alpha_composite(body, (PAD, PAD))
        if p is not None and p.z == "front":
            im.alpha_composite(p.image, (PAD + p.left, PAD + p.top))
            if p.cover_im is not None:
                im.alpha_composite(p.cover_im, (PAD, PAD))
        return im

    def masks(self, cls: str, name: str, p: Placed) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """(weapon px, weapon px that stay visible, body px) as bool arrays on the render canvas."""
        body, _fist = self.cells(cls, name)
        n = CELL + 2 * PAD
        bm = np.zeros((n, n), bool)
        bm[PAD:PAD + CELL, PAD:PAD + CELL] = np.asarray(body.getchannel("A")) > 0
        wm = np.zeros((n, n), bool)
        wa = np.asarray(p.image.getchannel("A")) > 0
        y0, x0 = PAD + p.top, PAD + p.left
        ys, xs = np.nonzero(wa)                         # clip to the canvas: px off it are neither drawn nor counted
        ok = (ys + y0 >= 0) & (ys + y0 < n) & (xs + x0 >= 0) & (xs + x0 < n)
        wm[ys[ok] + y0, xs[ok] + x0] = True
        if p.z == "back":
            vis = wm & ~bm
        else:
            vis = wm.copy()
            if p.cover_im is not None:
                fm = np.zeros((n, n), bool)
                fm[PAD:PAD + CELL, PAD:PAD + CELL] = np.asarray(p.cover_im.getchannel("A")) > 0
                vis &= ~fm
        return wm, vis, bm

    def visible_share(self, cls: str, name: str, p: Placed) -> float:
        wm, vis, _ = self.masks(cls, name, p)
        return float(vis.sum()) / max(1, int(wm.sum()))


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
    ap.add_argument("--tick", type=int, default=0)
    a = ap.parse_args(argv)
    cls, weapon, frame, *rest = a.unit.split(":")
    c = Composer(a.worktree)
    anim = rest[0] if rest else None
    p = c.placement(cls, frame, weapon, anim, a.tick)
    im = flatten(c.render(cls, frame, weapon, anim, tick=a.tick))
    im.resize((im.width * a.zoom, im.height * a.zoom), Image.Resampling.NEAREST).save(a.out)
    print(a.out, p.to_json() if p else "no weapon drawn")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
