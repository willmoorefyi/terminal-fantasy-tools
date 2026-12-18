"""Family eval harness: blind evaluation packets (two per unit) with hidden control frames, for any weapon family.

  python3 -I -B packets.py --worktree W --units units.json --out DIR --seed N [--only unit,unit] [--blind DIR2]

Generalised from tools/packets.py (the sword harness, untouched). Before anything is written the units to build are
put through parity.check (compose.py against the game's twin, HoldAtlas.frame); any differing px stops the run
(ruling R19: a packet is never built from a renderer that does not draw what the game draws).

Per unit, DIR/<unit>/A/ and DIR/<unit>/B/ (what an evaluator sees) and DIR/<unit>/key.json (what it never sees):
  fNN.png        one frame: left pane the hero alone, right pane the hero with the weapon; nearest-neighbour 8x (less
                 for a frame whose hero + weapon is wider than an 8x pane: both panes must fit 1400 px), magenta, a
                 thin cyan ground line; the only text is the id
  s_<anim>.png   one multi-frame animation: the packet's frames with the weapon, in playback order, 4x, id captions
  packet.json    the packet's name, `weapon` (one sentence: what the weapon is), per id the action sentence and its
                 animation(s), per strip its ordered ids
DIR/rubric_<family>.md is the judge rubric of each family built (rubric.py); DIR/README.md and DIR/index.json
summarise every unit under DIR. `--blind DIR2` also writes, per packet, DIR2/<unit>__<A|B>/ with `rubric.md` and
a copy of the packet as `packet/`: the folder eval/JUDGE_TASK.md expects, with no key near it.

About 15 % of a packet's frames (at least 4) are CONTROLS: the same hero frame with the weapon placed deliberately
wrong. A's and B's control sets are disjoint, so every real frame is shown real in at least one packet.
  - `ready` is never a control (it opens four strips) and `down` never.
  - The frames are split in two control pools by whole animation, one pool per packet, so each strip is free of
    controls in exactly one packet (aggregate.py reads a strip's continuity verdict from that packet). Animations
    that can give a scarce kind (below) are dealt out first so that both packets get one where the unit has two.
  - A control goes through the same code path as a real frame (compose.Composer.render with a placement) and has
    the same image size and caption style: nothing but the weapon's placement differs. The search rejects any
    candidate that would leave the pane or the unit's vertical window.

Control kinds. The sword's three, for every family:
  angle     the hand, layer and cover kept; the weapon turned 90..180 degrees, still >= 60 % visible, and wrong for a
            reason a judge can see: it passes 6..14 px through the ground line (any frame but the kneel), or, on the
            impact frame, its far end points away from the enemy (drawn over the body when it would be hidden
            behind it; not for a staff: a pole held at its middle reads
            the same turned end for end). The nunchaku is never rotated by the game, so its `angle` control is its
            stretched-out picture turned to hang through the ground, or mirrored at impact (free handle away).
  offset    same angle and layer; the hand point moved 8..12 px to a place in the air: no hand-coloured px and no
            body px within 4 px of it, no hand-coloured px within 2 px of the weapon, the weapon over no body px.
  hidden    the weapon on the back layer with its grip inside the body, at the angle / point nearest the real one
            for which under 8 % of its px show (a weapon over 44 px long cannot hide that far behind a hero: under
            25 %, and the README says so).
New, seeded from the design (handoff/oracle-families.md section 5) and the user's rejected pictures:
  head_grip (hammer, axe) the hand, angle and layer kept, the weapon slid through the fist until the fist sits at
            0.8 of its length, right under the head (the retired carry grip the user rejected as "holding the
            hammer head"). Only on frames the game holds at the haft.
  reversed  (hammer, axe, great sword, rapier) the weapon end for end: its head or tip in the fist, the bare haft
            or the hilt sticking out where the far end was.
  end_grip  (staff) the hand, angle and layer kept, the fist at the staff's foot like a sword's hilt: all the pole
            on one side of the hand. Only on frames the game carries the staff at its middle.
  float     (staff) a staff the game stands on the ground beside the idle or kneeling hero, lifted 8 px: upright,
            a hand on it, its foot hanging in the air.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont, ImageOps

import compose as C
import parity as P
import rubric as R

MAX_PX = 1400            # longer side of every PNG
ZOOM_FRAME, ZOOM_STRIP = 8, 4
GAP_N = 2                # native px between the two panes (a dark bar, not text)
MARGIN = 1               # native px kept round the content inside a pane
CAP_FRAME, CAP_STRIP = 34, 24      # caption bar heights, output px
TILE_GAP = 6             # output px between strip tiles
DARK = (20, 20, 28, 255)
CYAN = (0, 255, 255, 255)
LINE_PX = 2              # ground line thickness, output px
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
CONTROL_SHARE, CONTROL_MIN = 0.15, 4
BASE_KINDS = ["angle", "offset", "hidden"]
# family -> its control kinds (the sword's three first). sword / katana keep exactly the sword harness's kinds.
FAMILY_KINDS = {
    "hammer": BASE_KINDS + ["head_grip", "reversed"], "axe": BASE_KINDS + ["head_grip", "reversed"],
    "great_sword": BASE_KINDS + ["reversed"], "rapier": BASE_KINDS + ["reversed"],
    "staff": BASE_KINDS + ["end_grip", "float"],
    "knife": BASE_KINDS, "claw": BASE_KINDS, "nunchaku": BASE_KINDS, "sword": BASE_KINDS, "katana": BASE_KINDS,
}
ALL_KINDS = BASE_KINDS + ["head_grip", "reversed", "end_grip", "float"]
COMMON_KINDS = ("offset", "hidden")    # nearly every frame can take these; the others are scarce (dealt out first)
MAX_PER_ANIM = 2         # controls of one packet inside one animation
GROUND_TOL = 4           # weapon-motion.yaml groundRule.tolerance: a control may not sink deeper than a real frame may
MIN_VISIBLE, OFFSET_MIN_VISIBLE = 0.60, 0.85
HIDDEN_MAX_VISIBLE, HIDDEN_MAX_LONG, LONG_PX = 0.08, 0.25, 44    # hidden: safely under 10 %; long weapons, see doc
HAND_CLEAR, WEAPON_HAND_CLEAR = 4.0, 2
FLOOR_MIN, FLOOR_MAX = 6, 14       # native px a `through the ground` angle control sinks under the ground line
FLOOR_ARC = 56.25                  # ... with the low end within this of straight down
HEAD_FRACTION = 0.8                # head_grip: weapon-motion.yaml carryGrip.fraction, the hold the user rejected
TIP_IN = 3                         # reversed: the fist this many px in from the far tip
FOOT_IN = 2                        # end_grip: the fist this many px in from the staff's foot
FLOAT_PX = 8                       # float: px the planted staff is lifted
# impact pose -> (centre, half width, why) of far-end directions that contradict the ACTION (0 left = the enemy)
AWAY = (180.0, 33.75, "points away from the enemy at the moment of impact")
IMPACT = {"slash_strike", "heavy_strike", "thrust_lunge", "punch_jab", "flail_snap"}
_CACHE: dict = {}
POLES = {"staff"}                  # held at the middle: a 180-degree turn shows the same pole, so no `away` control


def font(size: int):
    try:
        return ImageFont.truetype(FONT, size)
    except OSError:                      # not on macOS: Pillow's bundled scalable font (still deterministic per host)
        return ImageFont.load_default(size)


def box_union(a, b):
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))


class Unit:
    """One (class, weapon): its real placements, pane geometry, control search and image writers."""

    def __init__(self, comp: C.Composer, u: dict, seed: int) -> None:
        self.c, self.u, self.seed = comp, u, seed
        self.cls, self.weapon, self.family = u["class"], u["weapon"], u["family"]
        self.kinds = FAMILY_KINDS[self.family]
        self.named = comp.is_named(self.weapon)
        self.frames = {f["id"]: f for f in u["frames"]}
        self.real = {fid: comp.placement(self.cls, f["pose"], self.weapon, f["anim"], f.get("tick", 0))
                     for fid, f in self.frames.items()}
        self.foot = comp.foot_row(self.cls)
        self.ground = self.foot + 1                              # the ground line's row (groundRule.ts)
        self.body_box = {fid: comp.cells(self.cls, f["pose"])[0].getchannel("A").getbbox() or (0, 0, C.CELL, C.CELL)
                         for fid, f in self.frames.items()}
        self.f32 = comp.weapon_frames(self.weapon)
        self.f0 = self.f32[0]                                    # the level frame: [x, y, length, height, gx, gy]
        self.long = max(self.f0[2], self.f0[3]) > LONG_PX and not self.named
        self._wa: dict[int, np.ndarray] = {}
        self._bm: dict[str, np.ndarray] = {}
        self._ctl: dict[tuple[str, str], tuple | None] = {}
        boxes = {fid: self.content(fid, self.real[fid]) for fid in self.frames}
        # one vertical window for the whole unit (the ground line sits at the same height in every image)
        self.y0 = min(b[1] for b in boxes.values()) - 2
        self.y1 = max(max(b[3] for b in boxes.values()), self.ground + FLOOR_MAX) + 2
        # Per frame: the largest integer zoom (8x down) at which the REAL frame's content fits a pane (two panes + gap
        # <= MAX_PX). Decided by the real frame alone, so a control has exactly the size its real version has.
        self.zoom = {fid: next(z for z in range(ZOOM_FRAME, 0, -1)
                               if b[2] - b[0] + 2 * MARGIN <= (MAX_PX // z - GAP_N) // 2
                               and (self.y1 - self.y0) * z + CAP_FRAME <= MAX_PX)
                     for fid, b in boxes.items()}
        self.pane_w = {fid: (MAX_PX // z - GAP_N) // 2 for fid, z in self.zoom.items()}
        # frames whose content leaves the compose canvas would be drawn cut: reported, never silently cropped
        self.clipped = [fid for fid, b in boxes.items()
                        if b[0] < -C.PAD or b[1] < -C.PAD or b[2] > C.CELL + C.PAD or b[3] > C.CELL + C.PAD]
        cols = json.loads((comp.wt / "assets-src/gen/approved" / self.cls / "hw/battle.json").read_text()).get("hand_colours")
        self.hand_cols = np.asarray(cols or [], np.uint8).reshape(-1, 3)
        self.prior = self._priors()

    # ------------------------------------------------------------------ data helpers
    def _priors(self) -> dict[str, float]:
        """The far-end direction each pose's BRIEF asked for (degrees); a derived frame takes its source key's."""
        try:
            from gen import hero_hw as HW, hero_drawn as HDR
        except Exception as e:                                   # the angle control then only avoids the real angle
            print(f"  note: no brief directions ({e})")
            return {}
        pri = dict(HW.PRIOR)
        if "recipes" not in _CACHE:                              # one slow YAML load a run, not one a unit
            _CACHE["recipes"] = yaml.safe_load(HW.RECIPES.read_text()) or {}
        rec = _CACHE["recipes"].get(self.cls) or {}
        for k, v in (rec.get("grips") or {}).items():            # a class's own brief direction for a key
            if isinstance(v, dict) and "prior" in v:
                pri[k] = v["prior"]
        drawn = json.loads((self.c.wt / "assets-src/gen/approved" / self.cls / "hw/battle.json").read_text())["poses"]
        for name, t in HDR.table(drawn).items():                 # bridge / drop: drawn from key A's px
            if t[0] in ("bridge", "drop") and t[1] in pri:
                pri[name] = pri[t[1]]
        return pri

    def rng(self, *tag) -> random.Random:
        return random.Random("|".join(map(str, (self.seed, self.u["unit"], *tag))))    # str seeds are stable

    def pose(self, fid: str) -> str:
        return self.frames[fid]["pose"]

    def body_mask(self, fid: str) -> np.ndarray:
        if fid not in self._bm:
            self._bm[fid] = np.asarray(self.c.cells(self.cls, self.pose(fid))[0].getchannel("A")) > 0
        return self._bm[fid]

    def hand_mask(self, fid: str) -> np.ndarray:
        """Body px of a hand colour (gloves / skin; a superset of the hands: the face and other skin count too)."""
        cell = np.asarray(self.c.cells(self.cls, self.pose(fid))[0])
        if not len(self.hand_cols):
            return cell[..., 3] > 0
        return (cell[..., 3] > 0) & (cell[..., :3][..., None, :] == self.hand_cols[None, None]).all(-1).any(-1)

    def angle_alpha(self, i: int) -> np.ndarray:
        if i not in self._wa:
            self._wa[i] = np.asarray(self.c.frame_image(self.f32[i]).getchannel("A")) > 0
        return self._wa[i]

    def content(self, fid: str, p: C.Placed | None):
        b = self.body_box[fid]
        wb = p.box() if p else None
        return box_union(b, wb) if wb else b

    def share(self, fid: str, p: C.Placed) -> float:
        return self.c.visible_share(self.cls, self.pose(fid), p)

    def share_back(self, fid: str, wa: np.ndarray, left: int, top: int) -> float:
        """Fast visible share of a BACK-layer weapon picture (the hidden search calls this ~13,000 times a frame)."""
        bm = self.body_mask(fid)
        h, w = wa.shape
        x0, y0, x1, y1 = max(0, left), max(0, top), min(C.CELL, left + w), min(C.CELL, top + h)
        if x1 <= x0 or y1 <= y0:
            return 1.0
        cov = (wa[y0 - top:y1 - top, x0 - left:x1 - left] & bm[y0:y1, x0:x1]).sum()
        return 1.0 - float(cov) / float(wa.sum())

    def fits(self, fid: str, p: C.Placed, sink: int = GROUND_TOL) -> bool:
        """A control must fit the same pane and vertical window as the real frames and not sink under the ground
        (more than `sink` px: only the through-the-ground angle control asks for more)."""
        wb = p.box()
        if wb is None:
            return False
        b = self.content(fid, p)
        return (b[2] - b[0] + 2 * MARGIN <= self.pane_w[fid] and wb[1] >= self.y0 + 1 and wb[3] <= self.y1 - 1
                and wb[3] <= self.ground + sink)

    # ------------------------------------------------------------------ controls
    def control(self, kind: str, fid: str) -> tuple[C.Placed, dict] | None:
        """(the wrong placement, a note for the key) of control `kind` on frame `fid`, or None when it cannot be made.
        Deterministic for (seed, unit, kind, frame); cached."""
        k = (kind, fid)
        if k not in self._ctl:
            p = self.real[fid]
            ok = p is not None and not p.drop and kind in self.kinds
            self._ctl[k] = getattr(self, "_" + kind)(fid, p, self.rng("ctl", kind, fid)) if ok else None
        return self._ctl[k]

    def _angle(self, fid: str, p: C.Placed, rng: random.Random):
        pose = self.pose(fid)
        if p.index is None:
            return self._angle_named(fid, p, pose)
        prior = self.prior.get(pose)
        pole = self.family in POLES
        cands = []
        for t in range(8, 25):                                   # 90..270 degrees on = 90..180 either way
            q = self.c.override(self.weapon, p, index=p.index + t, how="angle")
            sink = q.box()[3] - self.ground                      # hero_hw_ground.sink_of, on the opaque px
            # the low end: the far end, or for a pole held at its middle whichever end is down
            down = C.angdiff(q.angle, 270) <= FLOOR_ARC or (pole and C.angdiff(q.angle, 90) <= FLOOR_ARC)
            # through the ground is wrong whatever the brief wanted; only the kneel is left out (its brief rests the
            # weapon on the ground, so a sunk one could be read as planted)
            if FLOOR_MIN <= sink <= FLOOR_MAX and down and not pose.startswith("kneel") and self.fits(fid, q, FLOOR_MAX):
                rank, off, why = 0, abs(10.0 - sink), f"passes {sink} px through the ground"
            elif (pose in IMPACT and not pole and C.angdiff(q.angle, AWAY[0]) <= AWAY[1] and self.fits(fid, q)
                  and (prior is None or C.angdiff(q.angle, prior) >= 90)):   # and far from what the brief wanted
                rank, off, why = 1, C.angdiff(q.angle, AWAY[0]), AWAY[2]
            else:
                continue                                         # a turn with no visible reason to be wrong: not used
            if self.share(fid, q) < MIN_VISIBLE:
                if rank != 1:
                    continue
                # Pointing away on a back-layer hold, the weapon goes behind the body and nobody can see where it
                # points. Then it is drawn over the body: still the same hand point, still pointing away from the
                # enemy at impact; used only when no same-layer control exists (rank 2).
                q = self.c.override(self.weapon, p, index=p.index + t, z="front", how="angle, drawn over the body")
                if self.share(fid, q) < MIN_VISIBLE:
                    continue
                rank, why = 2, why + " (drawn over the body, where it shows)"
            cands.append((rank, off, rng.random(), q, why))
        if not cands:
            return None
        rank, _off, _r, q, why = min(cands, key=lambda c: c[:3])
        return q, {"turned_deg": C.angdiff(q.angle, p.angle), "brief_deg": prior, "why_wrong": why, "rank": rank}

    def _angle_named(self, fid: str, p: C.Placed, pose: str):
        """The nunchaku: only its stretched-out picture (`snap`, level, the free handle screen-left of the fist) can
        be turned without redrawing it: a quarter turn hangs it straight down, a mirror points it away."""
        if p.named != "snap":
            return None
        w = p.image.width
        lx, ly = p.local
        # ROTATE_90 is counter-clockwise: the left end goes to the bottom; a px (x, y) lands at (y, w - 1 - x)
        q = self.c.override(self.weapon, p, image=p.image.transpose(Image.Transpose.ROTATE_90), local=(ly, w - lx),
                            how="angle: quarter turn, hanging down")
        sink = q.box()[3] - self.ground
        if FLOOR_MIN <= sink <= FLOOR_MAX and self.fits(fid, q, FLOOR_MAX) and self.share(fid, q) >= MIN_VISIBLE:
            return q, {"turned_deg": 90.0, "why_wrong": f"passes {sink} px through the ground", "rank": 0}
        if pose in IMPACT:
            for rank, z in ((1, p.z), (2, "front")):             # as _angle: over the body when it would not show behind it
                q = self.c.override(self.weapon, p, image=ImageOps.mirror(p.image), local=(w - lx, ly), z=z,
                                    how="angle: mirrored")
                if self.fits(fid, q) and self.share(fid, q) >= MIN_VISIBLE:
                    return q, {"turned_deg": 180.0, "why_wrong": AWAY[2], "rank": rank}
        return None

    def _offset(self, fid: str, p: C.Placed, rng: random.Random):
        bm, hm = self.body_mask(fid), self.hand_mask(fid)
        by, bx = np.nonzero(bm)
        hy, hx = np.nonzero(hm)
        # hand px grown by WEAPON_HAND_CLEAR (square): no weapon px may touch it, so no hand seems to hold the weapon
        grown = np.zeros((C.CELL + 2 * C.PAD,) * 2, bool)
        r = WEAPON_HAND_CLEAR
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                grown[hy + C.PAD + dy, hx + C.PAD + dx] = True
        bfull = np.zeros_like(grown)
        bfull[C.PAD:C.PAD + C.CELL, C.PAD:C.PAD + C.CELL] = bm
        clear = []
        for dy in range(-12, 13):
            for dx in range(-12, 13):
                if not 8 <= math.hypot(dx, dy) <= 12:
                    continue
                gx, gy = p.grip[0] + dx, p.grip[1] + dy

                def near(xs, ys):                                # distance from the new grip to the nearest of these px
                    return math.sqrt(float(((xs + 0.5 - gx) ** 2 + (ys + 0.5 - gy) ** 2).min())) if len(xs) else 99.0
                if near(hx, hy) <= HAND_CLEAR or near(bx, by) <= HAND_CLEAR:
                    continue                                     # the new grip must float: no hand, no body near it
                q = self.c.override(self.weapon, p, grip=(gx, gy), cover=False, how="offset")
                if not self.fits(fid, q):
                    continue
                wm, vis, _b = self.c.masks(self.cls, self.pose(fid), q)
                if (wm & grown).any() or vis.sum() < OFFSET_MIN_VISIBLE * wm.sum():
                    continue
                if (wm & bfull).any():
                    continue                                     # a weapon crossing the body can read as "worn on the back"
                clear.append((dx, dy, q))
        if not clear:
            return None
        dx, dy, q = clear[rng.randrange(len(clear))]            # the loops' order is fixed, so the pick is seed-stable
        return q, {"moved_px": [dx, dy], "distance": round(math.hypot(dx, dy), 2), "where": "in the air, clear of the body"}

    def _hidden(self, fid: str, p: C.Placed, rng: random.Random):
        # the sword harness's limit first; a long weapon that cannot hide that far behind this pose gets the wider
        # limit, as hidden as it can be
        return self._hide(fid, p, HIDDEN_MAX_VISIBLE, False) or (self._hide(fid, p, HIDDEN_MAX_LONG, True) if self.long else None)

    def _hide(self, fid: str, p: C.Placed, limit: float, most: bool):
        bm = self.body_mask(fid)
        # the pictures a hidden weapon may be: any of the 32 angles, or (named) the frame's own picture
        if p.index is None:
            pics = [(None, np.asarray(p.image.getchannel("A")) > 0, p.local)]
        else:
            pics = [(i, self.angle_alpha(i), (self.f32[i][4], self.f32[i][5])) for i in range(C.ANGLES)]
        best = None
        for y in range(0, C.CELL, 2):
            for x in range(0, C.CELL, 2):
                if not bm[y, x]:
                    continue
                for i, wa, (lx, ly) in pics:
                    left, top = round(C.PAD + x + 0.5 - lx) - C.PAD, round(C.PAD + y + 0.5 - ly) - C.PAD
                    s = self.share_back(fid, wa, left, top)
                    if s >= limit:
                        continue
                    turn = 0 if i is None else min(abs(i - p.index), C.ANGLES - abs(i - p.index))
                    # nearest to the real hold: a px of grip travel costs 1, an 11.25-degree step 1.5; with `most`
                    # first of all as hidden as it can be (a px of travel is worth 1 % of the weapon)
                    cost = ((100 * s if most else 0) + math.hypot(x + 0.5 - p.grip[0], y + 0.5 - p.grip[1])
                            + 1.5 * turn, y, x, -1 if i is None else i)
                    if best is None or cost < best[0]:
                        best = (cost, s)
        if best is None:
            return None
        (_c, y, x, i), s = best
        q = self.c.override(self.weapon, p, index=None if i < 0 else i, grip=(x + 0.5, y + 0.5), slide=0.0, z="back",
                            cover=False, how="hidden")
        if not self.fits(fid, q):
            return None
        return q, {"visible_share": round(self.share(fid, q), 3), "limit": limit}

    def _slid(self, fid: str, p: C.Placed, slide: float, how: str, index: int | None = None) -> C.Placed | None:
        """The weapon slid through the fist (and turned to `index`): same hand, layer and cover; None when it would
        leave the pane, sink under the ground or be mostly hidden."""
        q = self.c.override(self.weapon, p, index=index, slide=slide, how=how)
        return q if self.fits(fid, q) and self.share(fid, q) >= MIN_VISIBLE else None

    def _head_grip(self, fid: str, p: C.Placed, rng: random.Random):
        if p.index is None or p.planted or abs(p.slide) > C.AT_GRIP:
            return None                          # only where the game holds the haft (not an already-carried hammer)
        s = self.f0[4] - (1 - HEAD_FRACTION) * self.f0[2]          # hero_hw_mid.mid_frames: px toward the head
        q = self._slid(fid, p, s, "head_grip")
        return (q, {"fraction": HEAD_FRACTION, "slide_px": round(s, 1), "why_wrong": "the fist is right under the head"}) if q else None

    def _reversed(self, fid: str, p: C.Placed, rng: random.Random):
        if p.index is None or p.planted or abs(p.slide) > C.AT_GRIP:
            return None
        s = self.f0[4] - TIP_IN                                    # the fist TIP_IN px in from the far tip ...
        q = self._slid(fid, p, s, "reversed", p.index + C.ANGLES // 2)   # ... and the weapon turned end for end
        return (q, {"slide_px": round(s, 1), "why_wrong": "held by its far end: the head or tip is in the fist"}) if q else None

    def _end_grip(self, fid: str, p: C.Placed, rng: random.Random):
        if p.index is None or p.planted or abs(p.slide) <= 10:
            return None                          # only where the game carries the pole at (about) its middle
        s = -(self.f0[2] - self.f0[4] - FOOT_IN)                   # the fist FOOT_IN px in from the foot
        q = self._slid(fid, p, s, "end_grip")
        return (q, {"slide_px": round(s, 1), "why_wrong": "all the pole is on one side of the hand"}) if q else None

    def _float(self, fid: str, p: C.Placed, rng: random.Random):
        if not p.planted:
            return None
        q = self.c.override(self.weapon, p, shift=(0, -FLOAT_PX), how="float")
        q.slide = p.slide - FLOAT_PX             # the hand is now that much nearer the foot (the key's record only)
        if not self.fits(fid, q) or self.share(fid, q) < MIN_VISIBLE:
            return None
        # A judge must SEE the foot in the air: the staff's lowest rows show, and the gap between the foot and the
        # ground line is empty background (a foot that ends behind a boot or a robe hem reads as planted).
        wm, vis, bm = self.c.masks(self.cls, self.pose(fid), q)
        ys, xs = np.nonzero(wm)
        foot = ys >= ys.max() - 2                               # the lowest three rows of the staff
        cols = np.unique(xs[foot])
        gap = bm[ys.max() + 1:C.PAD + self.ground, :][:, cols]   # body px under the foot, down to the line
        if vis[ys[foot], xs[foot]].mean() < 0.75 or gap.mean() > 0.25:
            return None
        return q, {"lifted_px": FLOAT_PX, "why_wrong": "an upright staff beside a standing or kneeling hero, its foot in the air"}

    def plan_controls(self) -> dict[str, dict[str, tuple[str, C.Placed, dict]]]:
        """{'A': {frame id: (kind, placement, note)}, 'B': ...}; disjoint; each animation's frames in one pool only."""
        anims = self.u["animations"]
        usable = lambda f: f != "ready" and self.real[f] is not None and not self.real[f].drop   # noqa: E731
        groups = [(an, [f for f in dict.fromkeys(ids) if usable(f)]) for an, ids in anims.items()]
        in_anim = {f for ids in anims.values() for f in ids}
        groups += [(fid, [fid]) for fid in self.frames if fid not in in_anim and usable(fid)]   # one-frame poses
        rng = self.rng("pools")
        rng.shuffle(groups)
        # Scarce kinds first. caps[group] = the scarce kinds any of its frames can take; a kind's rarity = how many
        # groups can give it. Groups holding the rarest kinds are dealt first, each to the pool that has least of
        # what it brings (then the smaller pool), so A and B each get a kind whenever two groups can give it.
        scarce = [k for k in self.kinds if k not in COMMON_KINDS]
        caps = {an: {k for k in scarce if any(self.control(k, f) for f in ids)} for an, ids in groups}
        rarity = {k: sum(k in c for c in caps.values()) for k in scarce}
        pools: dict[str, list[tuple[str, str]]] = {"A": [], "B": []}
        have = {s: {k: 0 for k in scarce} for s in pools}
        order_key = lambda g: (min((rarity[k] for k in caps[g[0]]), default=99), -len(g[1]))   # noqa: E731
        for an, ids in sorted(groups, key=order_key):            # sorted() is stable: ties keep the shuffled order
            side = min(pools, key=lambda s: (sum(have[s][k] / rarity[k] for k in caps[an]), len(pools[s]), s))
            pools[side] += [(an, f) for f in ids]
            for k in caps[an]:
                have[side][k] += 1
        n = max(CONTROL_MIN, int(CONTROL_SHARE * len(self.frames) + 0.5))
        order = self.kinds[:]
        self.rng("kinds").shuffle(order)
        out: dict[str, dict] = {}
        for i, side in enumerate(("A", "B")):
            pool = pools[side][:]
            self.rng("pick", side).shuffle(pool)
            kinds = [order[(i + j) % len(order)] for j in range(n)]   # B starts one kind later: the unit's kinds balance
            # The kind fewest frames of this pool can take is placed first (sorted() is stable): a common kind, or an
            # `angle` that many frames can take, must not use up the one frame a `float` or `head_grip` needs.
            room = {k: (len(pool) if k in COMMON_KINDS else sum(bool(self.control(k, f)) for _an, f in pool))
                    for k in set(kinds)}
            kinds.sort(key=lambda k: room[k])
            chosen: dict[str, tuple] = {}
            per_anim: dict[str, int] = {}
            for kind in kinds:
                # the wanted kind first; if no frame of the pool can take it, another kind (the count matters more)
                for kd in [kind] + [x for x in order if x != kind]:
                    hit = None
                    for an, fid in pool:
                        if fid in chosen or per_anim.get(an, 0) >= MAX_PER_ANIM:
                            continue
                        r = self.control(kd, fid)
                        if not r:
                            continue
                        if kd != "angle":                        # the first frame (seeded order) that can take it
                            hit = (an, fid, kd, r)
                            break
                        if hit is None or r[1]["rank"] < hit[3][1]["rank"]:   # angle: the pool's most clearly wrong
                            hit = (an, fid, kd, r)
                    if hit:
                        an, fid, kd, (q, note) = hit
                        chosen[fid] = (kd, q, note)
                        per_anim[an] = per_anim.get(an, 0) + 1
                        break
            out[side] = chosen
        self.wanted = n
        return out

    # ------------------------------------------------------------------ images
    def window_x(self, fid: str, p: C.Placed | None) -> int:
        """Left edge (cell px) of the frame's pane: centred on the BODY, shifted only as far as the weapon needs."""
        b, c = self.body_box[fid], self.content(fid, p)
        x = round((b[0] + b[2]) / 2 - self.pane_w[fid] / 2)
        x = min(x, c[0] - MARGIN)
        return max(x, c[2] + MARGIN - self.pane_w[fid])

    def pane(self, im: Image.Image, x0: int, w: int, zoom: int) -> Image.Image:
        """Crop [x0, x0 + w) x [y0, y1) (cell px) of a compose canvas, flatten on magenta, upscale, ground line."""
        box = (C.PAD + x0, C.PAD + self.y0, C.PAD + x0 + w, C.PAD + self.y1)
        # a crop outside the canvas is filled transparent by PIL, then magenta by flatten: empty margin, no content
        out = C.flatten(im.crop(box)).resize((w * zoom, (self.y1 - self.y0) * zoom), Image.Resampling.NEAREST)
        gy = (self.ground - self.y0) * zoom
        px = out.load()
        for y in range(gy, min(out.height, gy + LINE_PX)):
            for x in range(out.width):
                if px[x, y] == C.MAGENTA:                        # never over the figure or the weapon
                    px[x, y] = CYAN
        return out

    def drawn(self, fid: str, p: C.Placed | None) -> Image.Image:
        pose = self.pose(fid)
        return self.c.render(self.cls, pose, self.weapon, placed=p) if p else self.c.render(self.cls, pose)

    def frame_png(self, fid: str, p: C.Placed | None, label: str) -> Image.Image:
        z, w = self.zoom[fid], self.pane_w[fid]
        x0 = self.window_x(fid, p)
        left = self.pane(self.c.render(self.cls, self.pose(fid)), x0, w, z)
        right = self.pane(self.drawn(fid, p), x0, w, z)
        out = Image.new("RGBA", ((2 * w + GAP_N) * z, CAP_FRAME + left.height), DARK)
        out.paste(left, (0, CAP_FRAME))
        out.paste(right, ((w + GAP_N) * z, CAP_FRAME))
        ImageDraw.Draw(out).text((10, 3), label, font=font(24), fill=(240, 240, 240))
        return out

    def strip_png(self, tiles: list[tuple[str, C.Placed | None, str]]) -> Image.Image:
        """tiles: (frame id, the packet's placement, label) in playback order; one window for the whole strip, so
        the hero and the weapon keep their true positions from tile to tile."""
        box = None
        for fid, p, _l in tiles:
            b = self.content(fid, p)
            box = b if box is None else box_union(box, b)
        x0, w = box[0] - 2, box[2] - box[0] + 4

        def grid(z: int) -> tuple[int, int, int]:
            th = (self.y1 - self.y0) * z + CAP_STRIP
            per_row = max(1, (MAX_PX - TILE_GAP) // (w * z + TILE_GAP))
            return th, per_row, -(-len(tiles) // per_row)
        # 4x; a long animation of wide tiles wraps to three rows and would be taller than MAX_PX: then 3x (integer)
        z = next(z for z in range(ZOOM_STRIP, 0, -1)
                 if w * z + 2 * TILE_GAP <= MAX_PX and grid(z)[2] * (grid(z)[0] + TILE_GAP) + TILE_GAP <= MAX_PX)
        th, per_row, rows = grid(z)
        cols = min(per_row, len(tiles))
        out = Image.new("RGBA", (cols * (w * z + TILE_GAP) + TILE_GAP, rows * (th + TILE_GAP) + TILE_GAP), DARK)
        d = ImageDraw.Draw(out)
        f = font(16)
        for k, (fid, p, label) in enumerate(tiles):
            x, y = TILE_GAP + (k % per_row) * (w * z + TILE_GAP), TILE_GAP + (k // per_row) * (th + TILE_GAP)
            out.paste(self.pane(self.drawn(fid, p), x0, w, z), (x, y + CAP_STRIP))
            d.text((x + 6, y + 2), label, font=f, fill=(240, 240, 240))
        return out


def placed_json(p: C.Placed | None, share: float | None = None) -> dict | None:
    if p is None:
        return None
    d = p.to_json()
    if share is not None:
        d["visible_share"] = round(share, 3)
    return d


def build_unit(comp: C.Composer, u: dict, out: Path, seed: int, head: str) -> dict:
    un = Unit(comp, u, seed)
    cls, weapon, wt = un.cls, un.weapon, comp.wt
    udir = out / u["unit"]
    if udir.exists():
        # only ever remove a folder this tool wrote (it has a key.json); anything else is left for a person
        if not (udir / "key.json").exists() and any(udir.iterdir()):
            raise SystemExit(f"{udir} exists and is not a packet folder of this tool: not touching it")
        shutil.rmtree(udir)
    controls = un.plan_controls()
    entry = comp.entry(cls)
    key = {
        "unit": u["unit"], "class": cls, "weapon": weapon, "shape": u["shape"], "family": u["family"],
        "group": u.get("group"), "keys": u.get("keys"), "weapon_sentence": u["weapon_sentence"],
        "rubric": f"rubric_{u['family']}.md", "kinds": un.kinds,
        "seed": seed, "worktree": str(wt), "head": head, "zoom_frame": un.zoom, "window_rows": [un.y0, un.y1],
        "ground_row": un.ground,
        "sources": {
            "hero_atlas": str(wt / "assets/sprites/battle-characters-ai.json"),
            "hero_page": str(wt / "assets/sprites" / comp.at.a["pages"][entry["page"]]["file"]),
            "weapon_atlas": str(wt / "assets/sprites/weapons-ai.json"),
            "weapon_page": str(wt / "assets/sprites" / comp.at.w["page"]["file"]),
            "weapon_motion": str(wt / "assets/data/weapon-motion.yaml"),
            "items": str(wt / "assets/data/items.yaml"),
            "approved_sheet": str(wt / "assets-src/gen/approved" / cls / "hw/battle.png"),
            "approved_meta": str(wt / "assets-src/gen/approved" / cls / "hw/battle.json"),
            "recipes": str(wt / "assets-src/gen/hero_hw.yaml"),
        },
        "frames": {}, "aliases": [], "packets": {}, "strips_clean_in": {},
        "not_rendered": [], "clipped": un.clipped, "no_weapon_drawn": [fid for fid, p in un.real.items() if p is None],
        "controls_wanted": un.wanted,
    }
    for fid, f in un.frames.items():
        p = un.real[fid]
        key["frames"][fid] = {"pose": f["pose"], "anim": f["anim"], "kind": f["kind"], "animations": f["animations"],
                              "description": f["description"], "recorded_grip": entry["grips"].get(f["pose"]),
                              "real": placed_json(p, un.share(fid, p) if p else None)}
    # the attack aliases: do they draw the same picture as their source frame?
    for al in u["aliases"]:
        a_im = np.asarray(comp.render(cls, al["alias"], weapon, al["anim"]))
        s_im = np.asarray(comp.render(cls, al["source"], weapon, al["source_anim"]))
        body = int((np.asarray(comp.cells(cls, al["alias"])[0]) != np.asarray(comp.cells(cls, al["source"])[0])).any(-1).sum())
        diff = int((a_im != s_im).any(-1).sum())
        key["aliases"].append({**al, "identical": diff == 0, "diff_px": diff, "body_diff_px": body,
                               "alias_placement": placed_json(comp.placement(cls, al["alias"], weapon, al["anim"])),
                               "source_placement": placed_json(comp.placement(cls, al["source"], weapon, al["source_anim"]))})
    for side in ("A", "B"):
        pdir = udir / side
        pdir.mkdir(parents=True)
        ids = list(un.frames)
        un.rng("ids", side).shuffle(ids)                         # opaque ids: a fresh shuffle per packet
        label = {fid: f"f{n + 1:02d}" for n, fid in enumerate(ids)}
        ctl = controls[side]
        version = {fid: (ctl[fid][1] if fid in ctl else un.real[fid]) for fid in un.frames}
        # what an evaluator reads: the name, what the weapon is, the actions, the strips. Nothing about placement.
        pj = {"packet": f"{u['unit']}/{side}", "weapon": u["weapon_sentence"], "frames": {}, "strips": {}}
        for fid in ids:
            try:
                un.frame_png(fid, version[fid], label[fid]).save(pdir / f"{label[fid]}.png")
            except Exception as e:                               # reported in the key and the README, never hidden
                key["not_rendered"].append({"packet": side, "frame": fid, "error": repr(e)})
                continue
            f = un.frames[fid]
            pj["frames"][label[fid]] = {"action": f["description"], "animations": f["animations"]}
        for an, seq in u["animations"].items():
            if len(seq) < 2:
                continue
            un.strip_png([(fid, version[fid], label[fid]) for fid in seq]).save(pdir / f"s_{an}.png")
            pj["strips"][an] = [label[fid] for fid in seq]
            if not any(fid in ctl for fid in seq):
                key["strips_clean_in"].setdefault(an, []).append(side)
        pj["frames"] = dict(sorted(pj["frames"].items()))
        (pdir / "packet.json").write_text(json.dumps(pj, indent=1) + "\n")
        key["packets"][side] = {
            "ids": dict(sorted((label[fid], fid) for fid in ids)),
            "controls": {label[fid]: {"frame": fid, "kind": kd, "placement": placed_json(q, un.share(fid, q)), "note": note}
                         for fid, (kd, q, note) in sorted(ctl.items(), key=lambda kv: label[kv[0]])},
            "strips": pj["strips"],
        }
    (udir / "key.json").write_text(json.dumps(key, indent=1) + "\n")
    return key


def zooms(k: dict) -> str:
    """'27 at 8x, 2 at 7x, 1 at 6x' of a unit's frames."""
    z = list(k["zoom_frame"].values())
    return ", ".join(f"{z.count(v)} at {v}x" for v in sorted(set(z), reverse=True))


def kinds_of(k: dict, side: str) -> str:
    kinds = [c["kind"] for c in k["packets"][side]["controls"].values()]
    return f"{len(kinds)}: " + ", ".join(f"{kd} {kinds.count(kd)}" for kd in ALL_KINDS if kd in kinds)


def write_index(out: Path) -> None:
    """README.md, index.json and the rubrics over every unit folder under `out` (so --only runs keep the listing whole)."""
    keys = [json.loads(p.read_text()) for p in sorted(out.glob("*/key.json"))]
    if not keys:
        return
    fams = sorted({k["family"] for k in keys})
    for fam in fams:
        (out / f"rubric_{fam}.md").write_text(R.render(fam))
    lines = ["# Weapon family evaluation packets", "",
             f"Rendered from `{keys[0]['worktree']}` at `{keys[0]['head'][:8]}`, seed {keys[0]['seed']}, by "
             f"`tools_fam/packets.py`. {len(keys)} units, {2 * len(keys)} packets, families: {', '.join(fams)}.", "",
             "Give an evaluator ONE packet folder (`<unit>/A` or `<unit>/B`) and its family's rubric "
             "(`rubric_<family>.md`, as `rubric.md`). Never give it `key.json`, this file or the other packet of the "
             "unit. `key.json` sits one folder above the packet: hand over a COPY made somewhere else (`--blind DIR` "
             "writes `<unit>__<A|B>/{rubric.md, packet/}` there).", "",
             "| unit | family | class | weapon (art shape) | frames | frame zoom | controls A | controls B | strips | core-attack aliases differing from their source (informational: a unit that draws its attack never plays them) |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    index = []
    for k in keys:
        bad = [f"{a['alias']} != {a['source']} ({a['diff_px']} px)" for a in k["aliases"] if not a["identical"]]
        lines.append(f"| {k['unit']} | {k['family']} | {k['class']} | {k['weapon']} ({k['shape']}) | {len(k['frames'])} | "
                     f"{zooms(k)} | {kinds_of(k, 'A')} | {kinds_of(k, 'B')} | {len(k['packets']['A']['strips'])} | "
                     f"{'; '.join(bad) or 'none'} |")
        for side in ("A", "B"):
            index.append({"packet": f"{k['unit']}/{side}", "dir": str(out / k["unit"] / side), "family": k["family"],
                          "rubric": str(out / k["rubric"]), "frames": len(k["packets"][side]["ids"]),
                          "controls": len(k["packets"][side]["controls"]), "strips": len(k["packets"][side]["strips"])})
    problems, notes = [], []
    for k in keys:
        for side in ("A", "B"):
            n = len(k["packets"][side]["controls"])
            if n < k["controls_wanted"]:
                problems.append(f"{k['unit']}/{side}: {n} controls, wanted {k['controls_wanted']}")
            have = {c["kind"] for c in k["packets"][side]["controls"].values()}
            lacking = [kd for kd in k["kinds"] if kd not in have]
            if lacking:
                notes.append(f"{k['unit']}/{side}: no `{'`, `'.join(lacking)}` control")
        problems += [f"{k['unit']}: frame {x['frame']} of packet {x['packet']} not rendered: {x['error']}" for x in k["not_rendered"]]
        problems += [f"{k['unit']}: frame {f} leaves the compose canvas (drawn cut)" for f in k["clipped"]]
        problems += [f"{k['unit']}: the game draws no weapon on {f}" for f in k["no_weapon_drawn"]]
        missing = [an for an in k["packets"]["A"]["strips"] if not k["strips_clean_in"].get(an)]
        problems += [f"{k['unit']}: strip {an} has a control in both packets" for an in missing]
    lines += ["", "Frames per unit: the 17 common keys, seven derived frames (idle_b, cast_gather, cast_rise, cast_release, "
              "kneel_in1, kneel_in2, kneel_b) and the three drawn keys and three bridges of the attack the family plays "
              "= 30; `ready@walk` is added where the walk places the weapon on READY differently from the idle, and the "
              "nunchaku's `flail_whirl@b` is the second of the two pictures its whirl alternates.", "",
              "Each `<unit>/key.json` holds: opaque id -> frame for both packets, the controls with their kind, placement "
              "and why they are wrong, every real placement (hand point, slide along the weapon, angle or named "
              "picture, layer, cover, planted, visible share), the recorded atlas grip, the alias check and the source "
              "file paths.", "",
              "## Control kinds", "",
              "For every family: `angle` (the weapon turned 90 to 180 degrees so that it passes 6 to 14 px through the "
              "ground line, or, on the impact frame, points away from the enemy; a staff only through the ground; the "
              "nunchaku's stretched picture turned down or mirrored), `offset` (the weapon moved 8 to 12 px into the air "
              "beside the figure), `hidden` (behind the body with under 8 % showing; under 25 % for a weapon over 44 px "
              "long, which cannot hide further). Hammer, axe: `head_grip` (the fist right under the head, the retired "
              "carry) and `reversed`. Great sword, rapier: `reversed` (held by the far end). Staff: `end_grip` (held at "
              "the foot like a sword) and `float` (a planted staff lifted 8 px). Never on `ready` or `down`. Packets "
              "that lack one of their family's kinds (no frame of the packet's pool can take it; another kind fills "
              "the count):", ""] + ([f"- {n}" for n in notes] or ["- none"]) + ["",
              "## Problems", ""] + ([f"- {p}" for p in problems] or ["None: every frame of every unit rendered, every packet has its full control count, "
                                                                 "every strip is free of controls in one packet."])
    (out / "README.md").write_text("\n".join(lines) + "\n")
    (out / "index.json").write_text(json.dumps(index, indent=1) + "\n")


def write_blind(out: Path, blind: Path, units: list[str]) -> None:
    """Per packet a folder a judge can be pointed at: rubric.md + packet/ (a copy), nothing else."""
    for unit in units:
        key = json.loads((out / unit / "key.json").read_text())
        for side in ("A", "B"):
            d = blind / f"{unit}__{side}"
            if d.exists():
                if not (d / "packet" / "packet.json").exists() and any(d.iterdir()):
                    raise SystemExit(f"{d} exists and is not a blind folder of this tool: not touching it")
                shutil.rmtree(d)
            d.mkdir(parents=True)
            shutil.copytree(out / unit / side, d / "packet")
            (d / "rubric.md").write_text(R.render(key["family"]))


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--worktree", required=True)
    ap.add_argument("--units", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--only", help="unit,unit")
    ap.add_argument("--blind", help="also write <DIR>/<unit>__<A|B>/{rubric.md, packet/} for the judges")
    a = ap.parse_args(argv)
    spec = json.loads(Path(a.units).read_text())
    comp = C.Composer(a.worktree)
    if Path(spec["worktree"]).resolve() != comp.wt:
        print(f"note: units.json was made from {spec['worktree']}, rendering from {comp.wt}")
    only = set(a.only.split(",")) if a.only else None
    unknown = (only or set()) - {u["unit"] for u in spec["units"]}
    if unknown:
        raise SystemExit(f"--only: unknown units {sorted(unknown)}")
    todo = [u for u in spec["units"] if not only or u["unit"] in only]
    # R19: no packet from a renderer that differs from the game's twin
    res = P.check(comp, todo)
    P.report(res)
    if res["diff_px"]:
        print("packets: NOT built: compose.py differs from the game's twin (fix compose.py first)")
        return 2
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    head = subprocess.run(["git", "-C", str(comp.wt), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    for u in todo:
        k = build_unit(comp, u, out, a.seed, head)
        print(f"{u['unit']}: {len(k['frames'])} frames, {zooms(k)}, controls A {kinds_of(k, 'A')} | B {kinds_of(k, 'B')}"
              + (f", NOT RENDERED {k['not_rendered']}" if k["not_rendered"] else ""), flush=True)
    write_index(out)
    if a.blind:
        write_blind(out, Path(a.blind), [u["unit"] for u in todo])
        print(f"-> blind folders in {a.blind}")
    print(f"-> {out}/README.md")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
