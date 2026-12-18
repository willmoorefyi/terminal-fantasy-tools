"""Sword eval harness: blind evaluation packets (two per unit) with hidden control frames.

  python3 -I -B packets.py --worktree W --units units.json --out DIR --seed N [--only unit,unit]

Per unit, DIR/<unit>/A/ and DIR/<unit>/B/ (what an evaluator sees) and DIR/<unit>/key.json (what it never sees):
  fNN.png        one frame: left pane the hero alone, right pane the hero with the sword; nearest-neighbour 8x (7x or 6x
                 for a frame whose hero + sword is wider than an 8x pane: both panes must fit 1400 px), magenta, a
                 thin cyan ground line; the only text is the id
  s_<anim>.png   one multi-frame animation: the packet's frames with the sword, in playback order, 4x, id captions
  packet.json    per id the action sentence and its animation(s); per strip its ordered ids; the packet's name
About 15 % of a packet's frames (at least 4) are CONTROLS: the same hero frame with the sword placed deliberately
wrong (kinds below). A's and B's control sets are disjoint, so every real frame is shown real in at least one packet.
DIR/README.md and DIR/index.json summarise every unit found under DIR.

Design choices that are not in the task text (all deterministic for a seed):
  - `ready` is never a control (it opens four strips; a wrong `ready` would spoil them all) and `down` never (task).
  - The frames are split in two control pools by whole animation, one pool per packet, so each strip is free of
    controls in exactly one packet (aggregate.py reads a strip's continuity verdict from that packet).
  - Every image of a packet has the same size and caption style; a control is composed by the same code path as a
    real frame (compose.Composer.render with a placement), so nothing but the sword's placement differs.

Control kinds (the search rejects any candidate that would leave the pane, sink under the ground or be ambiguous):
  angle   same grip point, layer and fist patch; the blade turned 90..180 degrees (either way), the sword still
          >= 60 % visible. A turned sword in a closed fist is often still a believable hold (seen on the first trial
          sheets: an upright blade on a cast or a kneel reads fine), so a turn is used ONLY where it is wrong for
          a reason an evaluator can see (FLOOR_*, ANGLE_ARCS):
            - any frame but the kneel with the blade turned down so that it passes 6..14 px through the ground
              line (preferred);
            - the impact frame with the blade pointing away from the enemy (and >= 90 degrees from the direction
              the pose brief asked for, hero_hw.PRIOR / hero_hw.yaml `prior`).
          Tried and dropped after looking at them: the victory frame with the blade pointing down and the wind-up
          with the blade pointing at the enemy (both read as believable holds). A pool with no usable frame gets
          another kind instead, so some packets have no angle control (README).
  offset  same angle and layer; the grip moved 8..12 px to a point in the air: no hand-coloured px (approved
          battle.json `hand_colours`) and no body px at all within 4 px of the grip, no hand-coloured px within
          2 px of any sword px, no sword px over or under a body px (a blade crossing the body read as "worn on
          the back" on the trial sheets).
  hidden  the sword on the back layer with its grip inside the body, at the angle / point nearest the real one for
          which under 8 % of its px show (the task's limit is 10 %).
"""
from __future__ import annotations

import argparse
import json
import math
import random
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont

import compose as C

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
KINDS = ["angle", "offset", "hidden"]
MAX_PER_ANIM = 2         # controls of one packet inside one animation
GROUND_TOL = 4           # weapon-motion.yaml groundRule.tolerance: a control may not sink deeper than a real frame may
ANGLE_MIN_VISIBLE, OFFSET_MIN_VISIBLE, HIDDEN_MAX_VISIBLE = 0.60, 0.85, 0.08   # hidden: safely under the task's 10 %
HAND_CLEAR, SWORD_HAND_CLEAR = 4.0, 2
FLOOR_MIN, FLOOR_MAX = 6, 14       # native px a `through the ground` angle control sinks under the ground line
FLOOR_ARC = 56.25                  # ... with the blade within this of straight down
# pose -> (centre, half width, why) of blade directions that contradict the ACTION (0 left = toward the enemy,
# 90 up, 180 right, 270 down), and the order the reasons are preferred in (strongest first)
ANGLE_ARCS = {"slash_strike": (180.0, 33.75, "points away from the enemy at the moment of impact")}
ANGLE_RANK = {"floor": 0, "slash_strike": 1}


def font(size: int):
    try:
        return ImageFont.truetype(FONT, size)
    except OSError:                      # not on macOS: Pillow's bundled scalable font (still deterministic per host)
        return ImageFont.load_default(size)


def angdiff(a: float, b: float) -> float:
    d = abs(a - b) % 360
    return min(d, 360 - d)


def box_union(a, b):
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))


class Unit:
    """One (class, weapon): its real placements, pane geometry, control search and image writers."""

    def __init__(self, comp: C.Composer, u: dict, seed: int) -> None:
        self.c, self.u, self.seed = comp, u, seed
        self.cls, self.weapon = u["class"], u["weapon"]
        self.frames = {f["id"]: f for f in u["frames"]}
        self.real = {fid: comp.placement(self.cls, f["pose"], self.weapon, f["anim"]) for fid, f in self.frames.items()}
        self.foot = comp.foot_row(self.cls)
        self.ground = self.foot + 1                              # the ground line's row (groundRule.ts)
        self.body_box = {fid: comp.cells(self.cls, f["pose"])[0].getchannel("A").getbbox() or (0, 0, C.CELL, C.CELL)
                         for fid, f in self.frames.items()}
        self.wa = [np.asarray(comp.weapon_image(self.weapon, i).getchannel("A")) > 0 for i in range(C.ANGLES)]
        self._bm: dict[str, np.ndarray] = {}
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
        """The blade direction each pose's BRIEF asked for (degrees), per pose; a derived frame takes its source key's."""
        try:
            from gen import hero_hw as HW, hero_drawn as HDR
        except Exception as e:                                   # the angle control then only avoids the real angle
            print(f"  note: no brief directions ({e})")
            return {}
        pri = dict(HW.PRIOR)
        rec = (yaml.safe_load(HW.RECIPES.read_text()) or {}).get(self.cls) or {}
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

    def body_mask(self, fid: str) -> np.ndarray:
        if fid not in self._bm:
            self._bm[fid] = np.asarray(self.c.cells(self.cls, self.frames[fid]["pose"])[0].getchannel("A")) > 0
        return self._bm[fid]

    def hand_mask(self, fid: str) -> np.ndarray:
        """Body px of a hand colour (gloves / skin; a superset of the hands: the face and other skin count too)."""
        cell = np.asarray(self.c.cells(self.cls, self.frames[fid]["pose"])[0])
        if not len(self.hand_cols):
            return cell[..., 3] > 0
        return (cell[..., 3] > 0) & (cell[..., :3][..., None, :] == self.hand_cols[None, None]).all(-1).any(-1)

    def weapon_box(self, p: C.Placed):
        ys, xs = np.nonzero(self.wa[p.index])
        return (p.left + int(xs.min()), p.top + int(ys.min()), p.left + int(xs.max()) + 1, p.top + int(ys.max()) + 1)

    def content(self, fid: str, p: C.Placed | None):
        b = self.body_box[fid]
        return box_union(b, self.weapon_box(p)) if p else b

    def share(self, fid: str, p: C.Placed) -> float:
        return self.c.visible_share(self.cls, self.frames[fid]["pose"], self.weapon, p)

    def share_back(self, fid: str, index: int, left: int, top: int) -> float:
        """Fast visible share of a BACK-layer sword (the hidden search calls this ~13,000 times a frame)."""
        wa, bm = self.wa[index], self.body_mask(fid)
        h, w = wa.shape
        x0, y0, x1, y1 = max(0, left), max(0, top), min(C.CELL, left + w), min(C.CELL, top + h)
        if x1 <= x0 or y1 <= y0:
            return 1.0
        cov = (wa[y0 - top:y1 - top, x0 - left:x1 - left] & bm[y0:y1, x0:x1]).sum()
        return 1.0 - float(cov) / float(wa.sum())

    def fits(self, fid: str, p: C.Placed, sink: int = GROUND_TOL) -> bool:
        """A control must fit the same pane and vertical window as the real frames and not sink under the ground
        (more than `sink` px: only the through-the-ground angle control asks for more)."""
        b = self.content(fid, p)
        wb = self.weapon_box(p)
        return (b[2] - b[0] + 2 * MARGIN <= self.pane_w[fid] and wb[1] >= self.y0 + 1 and wb[3] <= self.y1 - 1
                and wb[3] <= self.ground + sink)

    # ------------------------------------------------------------------ controls
    def control(self, kind: str, fid: str) -> tuple[C.Placed, dict] | None:
        p = self.real[fid]
        if p is None or p.drop:
            return None
        return {"angle": self._angle, "offset": self._offset, "hidden": self._hidden}[kind](fid, p, self.rng("ctl", kind, fid))

    def _angle(self, fid: str, p: C.Placed, rng: random.Random):
        pose = self.frames[fid]["pose"]
        prior = self.prior.get(pose)
        arc = ANGLE_ARCS.get(pose)
        cands = []
        for t in range(8, 25):                                   # 90..270 degrees on = 90..180 either way
            q = self.c.override(self.weapon, p.index + t, p.grip, p.z, p.fist)
            sink = self.weapon_box(q)[3] - self.ground           # hero_hw_ground.sink_of, on the opaque px
            # through the ground is wrong whatever the brief wanted; only the kneel is left out (its brief plants
            # the point on the ground, so a sunk blade could be read as planted)
            if (FLOOR_MIN <= sink <= FLOOR_MAX and angdiff(q.angle, 270) <= FLOOR_ARC and not pose.startswith("kneel")
                    and self.fits(fid, q, FLOOR_MAX)):
                rank, off, why = ANGLE_RANK["floor"], abs(10.0 - sink), f"passes {sink} px through the ground"
            elif (arc and angdiff(q.angle, arc[0]) <= arc[1] and self.fits(fid, q)
                  and (prior is None or angdiff(q.angle, prior) >= 90)):   # and far from what the brief wanted
                rank, off, why = ANGLE_RANK[pose], angdiff(q.angle, arc[0]), arc[2]
            else:
                continue                                         # a turn with no visible reason to be wrong: not used
            if self.share(fid, q) < ANGLE_MIN_VISIBLE:
                continue
            cands.append((rank, off, rng.random(), q, why))
        if not cands:
            return None
        rank, _off, _r, q, why = min(cands, key=lambda c: c[:3])
        return q, {"turned_deg": angdiff(q.angle, p.angle), "brief_deg": prior, "why_wrong": why, "rank": rank}

    def _offset(self, fid: str, p: C.Placed, rng: random.Random):
        bm, hm = self.body_mask(fid), self.hand_mask(fid)
        by, bx = np.nonzero(bm)
        hy, hx = np.nonzero(hm)
        # hand px grown by SWORD_HAND_CLEAR (square): no sword px may touch it, so no hand seems to hold the blade
        grown = np.zeros((C.CELL + 2 * C.PAD,) * 2, bool)
        r = SWORD_HAND_CLEAR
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
                q = self.c.override(self.weapon, p.index, (gx, gy), p.z, False)
                if not self.fits(fid, q):
                    continue
                wm, vis, _b = self.c.masks(self.cls, self.frames[fid]["pose"], self.weapon, q)
                if (wm & grown).any() or vis.sum() < OFFSET_MIN_VISIBLE * wm.sum():
                    continue
                if (wm & bfull).any():
                    continue                                     # a blade crossing the body can read as "worn on the back"
                clear.append((dx, dy, q))
        if not clear:
            return None
        dx, dy, q = clear[rng.randrange(len(clear))]            # the loops' order is fixed, so the pick is seed-stable
        return q, {"moved_px": [dx, dy], "distance": round(math.hypot(dx, dy), 2), "where": "in the air, clear of the body"}

    def _hidden(self, fid: str, p: C.Placed, rng: random.Random):
        bm = self.body_mask(fid)
        frames = self.c.weapon_frames(self.weapon)
        best = None
        for y in range(0, C.CELL, 2):
            for x in range(0, C.CELL, 2):
                if not bm[y, x]:
                    continue
                for i in range(C.ANGLES):
                    f = frames[i]
                    left, top = round(C.PAD + x + 0.5 - f[4]) - C.PAD, round(C.PAD + y + 0.5 - f[5]) - C.PAD
                    s = self.share_back(fid, i, left, top)
                    if s >= HIDDEN_MAX_VISIBLE:
                        continue
                    turn = min(abs(i - p.index), C.ANGLES - abs(i - p.index))
                    # nearest to the real hold: a px of grip travel costs 1, an 11.25-degree step 1.5
                    cost = (math.hypot(x + 0.5 - p.grip[0], y + 0.5 - p.grip[1]) + 1.5 * turn, y, x, i)
                    if best is None or cost < best[0]:
                        best = (cost, s)
        if best is None:
            return None
        (_c, y, x, i), s = best
        q = self.c.override(self.weapon, i, (x + 0.5, y + 0.5), "back", False)
        if not self.fits(fid, q):
            return None
        return q, {"visible_share": round(self.share(fid, q), 3)}

    def plan_controls(self) -> dict[str, dict[str, tuple[str, C.Placed, dict]]]:
        """{'A': {frame id: (kind, placement, note)}, 'B': ...}; disjoint; each animation's frames in one pool only."""
        anims = self.u["animations"]
        groups = []
        for an, ids in anims.items():
            groups.append((an, [f for f in dict.fromkeys(ids) if f != "ready" and self.real[f] and not self.real[f].drop]))
        in_anim = {f for ids in anims.values() for f in ids}
        for fid in self.frames:                                  # each one-frame pose is its own group
            if fid not in in_anim and self.real[fid] and not self.real[fid].drop:
                groups.append((fid, [fid]))
        rng = self.rng("pools")
        rng.shuffle(groups)
        # groups that can give an angle control go first, so A and B each get one when the unit has two; then big
        # groups first, each to the smaller pool (balanced sizes). sorted() is stable: ties keep the shuffled order.
        can_angle = {an: any(self.control("angle", f) for f in ids) for an, ids in groups}
        pools: dict[str, list[tuple[str, str]]] = {"A": [], "B": []}
        has_angle = {"A": 0, "B": 0}
        for an, ids in sorted(groups, key=lambda g: (not can_angle[g[0]], -len(g[1]))):
            side = min(pools, key=lambda s: ((has_angle[s] if can_angle[an] else 0), len(pools[s]), s))
            pools[side] += [(an, f) for f in ids]
            has_angle[side] += can_angle[an]
        k = max(CONTROL_MIN, int(CONTROL_SHARE * len(self.frames) + 0.5))
        order = KINDS[:]
        self.rng("kinds").shuffle(order)
        out: dict[str, dict] = {}
        for n, side in enumerate(("A", "B")):
            pool = pools[side][:]
            self.rng("pick", side).shuffle(pool)
            kinds = [order[(n + j) % 3] for j in range(k)]       # B starts one kind later: the unit's kinds balance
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
        self.wanted = k
        return out

    # ------------------------------------------------------------------ images
    def window_x(self, fid: str, p: C.Placed | None) -> int:
        """Left edge (cell px) of the frame's pane: centred on the BODY, shifted only as far as the sword needs."""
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
                if px[x, y] == C.MAGENTA:                        # never over the figure or the sword
                    px[x, y] = CYAN
        return out

    def frame_png(self, fid: str, p: C.Placed | None, label: str) -> Image.Image:
        pose = self.frames[fid]["pose"]
        z, w = self.zoom[fid], self.pane_w[fid]
        x0 = self.window_x(fid, p)
        left = self.pane(self.c.render(self.cls, pose), x0, w, z)
        right = self.pane(self.c.render(self.cls, pose, self.weapon, placed=p) if p else self.c.render(self.cls, pose), x0, w, z)
        out = Image.new("RGBA", ((2 * w + GAP_N) * z, CAP_FRAME + left.height), DARK)
        out.paste(left, (0, CAP_FRAME))
        out.paste(right, ((w + GAP_N) * z, CAP_FRAME))
        ImageDraw.Draw(out).text((10, 3), label, font=font(24), fill=(240, 240, 240))
        return out

    def strip_png(self, tiles: list[tuple[str, C.Placed | None, str]]) -> Image.Image:
        """tiles: (frame id, the packet's placement, label) in playback order; one window for the whole strip, so
        the hero and the sword keep their true positions from tile to tile."""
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
            pose = self.frames[fid]["pose"]
            im = self.c.render(self.cls, pose, self.weapon, placed=p) if p else self.c.render(self.cls, pose)
            x, y = TILE_GAP + (k % per_row) * (w * z + TILE_GAP), TILE_GAP + (k // per_row) * (th + TILE_GAP)
            out.paste(self.pane(im, x0, w, z), (x, y + CAP_STRIP))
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
        pj = {"packet": f"{u['unit']}/{side}", "frames": {}, "strips": {}}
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


def write_index(out: Path) -> None:
    """README.md and index.json over every unit folder under `out` (so --only runs keep the listing whole)."""
    keys = [json.loads(p.read_text()) for p in sorted(out.glob("*/key.json"))]
    if not keys:
        return
    lines = [f"# Sword evaluation packets", "",
             f"Rendered from `{keys[0]['worktree']}` at `{keys[0]['head'][:8]}`, seed {keys[0]['seed']}, by "
             f"`tools/packets.py`. {len(keys)} units, {2 * len(keys)} packets.", "",
             "Give an evaluator ONE packet folder (`<unit>/A` or `<unit>/B`) and `tools/rubric.md`. Never give it "
             "`key.json`, this file or the other packet of the unit. `key.json` sits one folder above the packet: for an "
             "evaluator that can browse files, hand over a COPY of the packet folder made somewhere else.", "",
             "Baseline files beside this one: `units.json` (tools/units.py) and `parity.json` (tools/parity.py).", "",
             "| unit | class | weapon (art shape) | frames | frame zoom | controls A (angle / offset / hidden) | controls B | strips | aliases differing from their source |",
             "|---|---|---|---|---|---|---|---|---|"]
    index = []
    for k in keys:
        def cnt(side):
            kinds = [c["kind"] for c in k["packets"][side]["controls"].values()]
            return f"{len(kinds)} ({kinds.count('angle')} / {kinds.count('offset')} / {kinds.count('hidden')})"
        bad = [f"{a['alias']} != {a['source']} ({a['diff_px']} px)" for a in k["aliases"] if not a["identical"]]
        lines.append(f"| {k['unit']} | {k['class']} | {k['weapon']} ({k['shape']}) | {len(k['frames'])} | {zooms(k)} | "
                     f"{cnt('A')} | {cnt('B')} | {len(k['packets']['A']['strips'])} | {'; '.join(bad) or 'none'} |")
        for side in ("A", "B"):
            index.append({"packet": f"{k['unit']}/{side}", "dir": str(out / k["unit"] / side), "frames": len(k["packets"][side]["ids"]),
                          "controls": len(k["packets"][side]["controls"]), "strips": len(k["packets"][side]["strips"])})
    problems, notes = [], []
    for k in keys:
        for side in ("A", "B"):
            n = len(k["packets"][side]["controls"])
            if n < k["controls_wanted"]:
                problems.append(f"{k['unit']}/{side}: {n} controls, wanted {k['controls_wanted']}")
        problems += [f"{k['unit']}: frame {x['frame']} of packet {x['packet']} not rendered: {x['error']}" for x in k["not_rendered"]]
        problems += [f"{k['unit']}: frame {f} leaves the compose canvas (drawn cut)" for f in k["clipped"]]
        problems += [f"{k['unit']}: the game draws no sword on {f}" for f in k["no_weapon_drawn"]]
        for side in ("A", "B"):
            have = {c["kind"] for c in k["packets"][side]["controls"].values()}
            lacking = [kd for kd in KINDS if kd not in have]
            if lacking:
                notes.append(f"{k['unit']}/{side}: no `{'`, `'.join(lacking)}` control (no frame of its pool can take one)")
        missing = [an for an in k["packets"]["A"]["strips"] if not k["strips_clean_in"].get(an)]
        problems += [f"{k['unit']}: strip {an} has a control in both packets" for an in missing]
    lines += ["", "Frames per unit: the 17 common keys, the three slash keys, seven derived frames (idle_b, cast_gather, "
              "cast_rise, cast_release, kneel_in1, kneel_in2, kneel_b) and the three slash bridges = 30; `ready@walk` is "
              "added where the walk places the sword on READY differently from the idle (31).", "",
              "Each `<unit>/key.json` holds: opaque id -> frame for both packets, the controls and their kind and "
              "placement, every real placement (grip, angle, layer, hand, fist patch, visible share), the recorded atlas "
              "grip, the alias check and the source file paths.", "",
              "## Control kinds", "",
              "`angle`: the blade turned 90 to 180 degrees so that it passes 6 to 14 px through the ground line, or (impact "
              "frame) points away from the enemy. `offset`: the sword moved 8 to 12 px into the air beside the figure. "
              "`hidden`: the sword behind the body with under 8 % showing. Never `ready` or `down`. Packets without one of "
              "the kinds:", ""] + ([f"- {n}" for n in notes] or ["- none"]) + ["",
              "## Problems", ""] + ([f"- {p}" for p in problems] or ["None: every frame of every unit rendered, every packet has its full control count, "
                                                                 "every strip is free of controls in one packet."])
    (out / "README.md").write_text("\n".join(lines) + "\n")
    (out / "index.json").write_text(json.dumps(index, indent=1) + "\n")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--worktree", required=True)
    ap.add_argument("--units", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--only", help="unit,unit")
    a = ap.parse_args(argv)
    spec = json.loads(Path(a.units).read_text())
    comp = C.Composer(a.worktree)
    if Path(spec["worktree"]).resolve() != comp.wt:
        print(f"note: units.json was made from {spec['worktree']}, rendering from {comp.wt}")
    only = set(a.only.split(",")) if a.only else None
    unknown = (only or set()) - {u["unit"] for u in spec["units"]}
    if unknown:
        raise SystemExit(f"--only: unknown units {sorted(unknown)}")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    import subprocess
    head = subprocess.run(["git", "-C", str(comp.wt), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    for u in spec["units"]:
        if only and u["unit"] not in only:
            continue
        k = build_unit(comp, u, out, a.seed, head)
        kinds = {s: [c["kind"] for c in k["packets"][s]["controls"].values()] for s in ("A", "B")}
        print(f"{u['unit']}: {len(k['frames'])} frames, {zooms(k)}, controls A {kinds['A']} B {kinds['B']}"
              + (f", NOT RENDERED {k['not_rendered']}" if k["not_rendered"] else ""), flush=True)
    write_index(out)
    print(f"-> {out}/README.md")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
