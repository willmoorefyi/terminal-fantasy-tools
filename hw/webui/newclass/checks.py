"""The automatic checks of a new-class render (plan 4). Each prints PASS / FAIL per figure with its numbers and exits 1
on any FAIL.

  checks.py layout <render> <layout.json>
      the planned number of figures; each figure inside its box; its feet within 6 render px of the row line
      (the layout's planned line, else the median of its row's figures)
  checks.py rods <rod drawing> <layout.json> [--base <group>] [--group <group>] [--bare <bare copy>]
      one rod per rod-holding figure; none on the keys that must have none; green #00FF00 / cyan #00FFFF nowhere
      else; each rod straight; its length against the stated length (the key's own hold group in the layout, else
      --base; a rod whose butt ends inside the fist is measured against the stated length less its butt stub) is
      printed, and past 15 % marked as a NOTE: a length never fails the check (ACCEPTANCE.md N3, the user's ruling
      of 2026-12-25 on bead tf-pt5r: the cutter normalises it, and a short reading is often a hidden rod).
      --group <group> (or --type): a group copy. Each key whose rod that copy changes (the layout's `copies`; on an
      attack sheet only the rows whose move serves the group) is measured as that group, the others as drawn; with
      a layout that has no such list (recipe-layout) every rod is that group.
      A `place: dual` class: the figures the layout gives a second rod must hold exactly one more rod in the second
      marker pair (the layout's `second_rod` colours, orange #FF8000 with a blue #0000FF tip unless the card says
      otherwise), counted and measured the same way; no other figure may show those colours
      Dull rods (a fix drawing and its same-chat copies: about 100,175,85 in place of pure green) are read as the
      importer reads them (common.marker_tol: a wider colour tolerance, 115 to 190, when the plain 90 misses a
      large share of the marker px; it is printed). --bare <bare copy> is the importer's guard (no px of the bare
      copy within the tolerance plus 15); without it the tolerance stops at 140. `skeleton` and `bare` read the
      rods the same way. A piece of a rod that touches no figure (a tip past its box, cut off by a dull join)
      belongs to the rod whose line it lies on
  checks.py bare <rod drawing> <bare copy> <layout.json>
      the copy scaled to the drawing by nearest when the sizes differ; at most 2 % of a figure's px changed outside
      its rod band and fist boxes; no marker colour left (either rod of a dual class); the figure's box within 2 px
  checks.py skeleton <render> <layout.json> [--bare <bare copy>]
      the pose model (skel.py, skelcheck.py): per figure the fist's place against the skeleton's main hand, the arm
      it is on, the rod's direction (an upside-down weapon), with --bare the fist in a hand, the body's place; and
      one arm per sequence. The skeletons are sticks_<name>.json beside the layout, else built from the card
  checks.py skeleton-atlas <class> [<class> ...] [--game <checkout>] [--md]
      the same on an imported class's built atlas (skelaudit.py); --md writes review/ra/skeleton/AUDIT.md
  checks.py skeleton-selftest
      synthetic figures: a clean sheet passes; a swap, a reversed rod and a rod beside the fist fail; then the
      layer verdict's cases (skeleton-layer-selftest) and the limb audit's (skeleton-limbs-selftest)
  checks.py skeleton-layer <class> [<class> ...] | all [--game <checkout>] [--md] [--out <dir>]
      the staff layer audit (skellayer.py): per staff frame the holding arm, the layer the rule expects (far arm
      behind, near arm in front, a far hand clear in front of the body in front, H9 wins) against the layer the game
      draws; --md writes the review page, LAYER.md and fixes.md under <dir> (review/hw/staff-layer). No art changes
  checks.py skeleton-layer-selftest
      hand-made cases of each layer verdict, the clear-in-front measure and the scope rule
  checks.py skeleton-limbs <class> [<class> ...] | all [--game <checkout>] [--md] [--out <dir>]
      the limb audit (skellimbs.py): per frame of a class's battle sheet the skeleton laid over the figure and each
      arm, hand, leg and foot asked for: OK, MISSING (the bone), HIDDEN, EXTRA, NOT-JUDGED (the reason); --md writes
      the review page, LIMBS.md, gaps.md and gaps.json under <dir> (review/hw/limbs). No art changes
  checks.py skeleton-limbs-selftest
      a real frame passes; with an arm or a leg painted out it is MISSING for that limb; an arm behind the body is HIDDEN
  checks.py recipe-layout <classic class> <job> <out.json>
      a classic class's render-row layout (hero_hw.yaml) as a layout.json, to run the checks on its renders

A render on another canvas than the layout's is measured with the layout scaled to it.
A figure that an accepted fix replaces in the game's recipe (hero_hw.yaml `fixes`) is not counted on its old sheet: its
failing lines are printed as NOTE (`replaced`).
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
import yaml
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

FEET_PX, LEN_TOL, CHANGED_MAX, BOX_PX = 6.0, 0.15, 0.02, 2.0
BIG = 0.15            # a piece this share of the largest is a figure (figs.py)
RESIDUAL = 1.5        # native px: a rod's RMS distance from its own line (the importer's RESIDUAL_MAX)
OFFLINE = 2.5         # native px off the line: not part of this rod (PIECE_SPREAD)
MIN_PIECE = 2.0       # native px^2: smaller green / cyan is render noise
BAND, FIST = 5.0, 9.0  # native px: the band round a rod, and the half side of a fist box, left out of the bare diff
TIP_ONLY = 0.9        # this share of a rod's px in the tip colour: only the cap was read (a dull shaft past the tolerance). Was caught by the length, which no longer fails
FIST_HALF = 2.0       # native px: half a fist along the rod (the importer's FIST_HALF)
CAP_START, CAP_MAX = 1.5, 9.0   # native px: a tip cap starts this close to the rod's end and is at most this long (measured 3.3 to 7.3 on the accepted sheets)
OWN = 8.0             # native px: a rod piece this close to a figure is that figure's (OWN_DROP)
JOIN = 8.0            # native px: a piece that touches no figure and lies on a rod's line this near its end is that rod's


class Sheet:
    def __init__(self, path, lay: dict, rgb: np.ndarray | None = None, bare=None):
        """`bare`: the bare copy's px (the guard of a wider marker tolerance), None (no guard: up to C.TOL_BLIND), or
        False (the plain tolerance only: a bare copy itself)."""
        self.rgb = C.rgb_of(path) if rgb is None else rgb
        self.tol = None if bare is False else C.marker_tol(self.rgb, bare)
        if self.tol:                                      # dull rods: read as the importer reads them
            self.rgb = C.snap(self.rgb, self.tol)
        self.lay = lay; h, w = self.rgb.shape[:2]; self.newclass = "newclass" in lay
        self.boxes, self.k = C.scaled_boxes(lay, (w, h))
        self.ks = float(lay.get("scale", 4.0)) * self.k           # render px per native px
        g, c = C.rod_masks(self.rgb); self.green, self.cyan, self.rod = g, c, g | c
        sr = lay.get("newclass", {}).get("second_rod")           # a dual class: the other hand's rod, its own colours
        self.pair2 = (C.hex_rgb(sr["shaft"]), C.hex_rgb(sr["tip"])) if sr else None
        self.rod1 = self.rod; self.rod2 = self.tip2 = np.zeros_like(g)
        if self.pair2:
            g2, c2 = C.rod_masks(self.rgb, C.TOL2, self.pair2); self.rod2, self.tip2 = g2 | c2, c2
            self.rod = self.rod | self.rod2
        fg = C.fg_mask(self.rgb)
        self.body = fg & ~C.grow(self.rod, 2)
        # a figure = a connected piece of the render (its rod included, so a rod across the body does not split it),
        # sized and boxed by its body px only
        lab, n = C.label8(fg); sz = np.bincount(lab[self.body], minlength=n + 1); sz[0] = 0
        self.figs = []                                             # (key, [x0, y0, x1, y1], body px)
        for i in [i for i in range(1, n + 1) if sz[i] >= BIG * sz.max()]:
            ys, xs = np.nonzero((lab == i) & self.body)
            self.figs.append((self.key_at(xs.mean(), ys.mean()), [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1], int(sz[i])))
        self.figmask = np.isin(lab, [i for i in range(1, n + 1) if sz[i] >= BIG * sz.max()]) & self.body

    def key_at(self, x, y) -> str:
        def far(b):
            return max(b[0] - x, 0, x - b[2]) + max(b[1] - y, 0, y - b[3])
        return min(self.boxes, key=lambda k: far(self.boxes[k]))

    def of(self, key):
        return [f for f in self.figs if f[0] == key]

    def crop(self, m, key):
        b = [int(round(v)) for v in self.boxes[key]]
        return m[max(0, b[1]):b[3], max(0, b[0]):b[2]]


def rows(lay: dict) -> list[list[str]]:
    if lay.get("k_groups"):
        got = [k for r in lay["k_groups"] for k in r]
        if sorted(got) == sorted(lay["keys"]):
            return lay["k_groups"]
    ks = sorted(lay["keys"], key=lambda k: lay["boxes"][k][1] + lay["boxes"][k][3]); out = [[ks[0]]]
    for k in ks[1:]:
        b, p = lay["boxes"][k], lay["boxes"][out[-1][-1]]
        (out[-1].append(k) if (b[1] + b[3]) / 2 < p[3] else out.append([k]))
    return out


def bare_rgb(path, like: np.ndarray) -> np.ndarray:
    """A bare copy's px, scaled by nearest to the drawing's size."""
    b = C.rgb_of(path)
    if b.shape != like.shape:
        b = np.asarray(Image.fromarray(b).resize((like.shape[1], like.shape[0]), Image.NEAREST))
    return b


def tol_note(s: Sheet, guarded: bool) -> None:
    if s.tol:
        print(f"NOTE dull rod colours: read with the marker tolerance {s.tol:.0f} in place of {C.TOL:.0f}, as the importer does (its `marker_tol`); "
              + ("the bare copy has no px near it" if guarded else f"no bare copy given (--bare): the tolerance stops at {C.TOL_BLIND:.0f}"))


def no_rod_keys(lay: dict) -> set[str]:
    figs = lay.get("newclass", {}).get("figures")
    if figs:
        return {k for k in lay["keys"] if not figs[k].get("rod")}
    return {k for k, g in lay.get("grips", {}).items() if g in ("none", "fist")}


REPLACED: dict[str, str] = {}     # per key of the sheet being checked: the accepted fix render that replaces its figure in the game


def replaced(lay: dict) -> dict[str, str]:
    """{key: the fix's file} for the figures of this sheet that the game does not import: the class's recipe row of
    this sheet (hero_hw.yaml, the row with the same keys) lists `fixes`, each an accepted render of some of its keys
    (the legionnaire's CHANT_B and OFFHAND of sheet D, WALK_C of sheet W). {} for a fix's own layout, a class with no
    recipe yet, or a layout with no class."""
    if lay.get("fix") or not lay.get("class"):
        return {}
    try:
        rec = yaml.safe_load((C.GEN / "hero_hw.yaml").read_text()).get(lay["class"]) or {}
    except OSError:
        return {}
    for row in rec.get("renders") or []:
        if sorted((row.get("layout") or {}).get("keys") or []) == sorted(lay["keys"]):
            return {k: os.path.basename(f["file"]) for f in row.get("fixes") or [] for k in f.get("keys") or []}
    return {}


def note_replaced(lay: dict) -> None:
    REPLACED.clear(); REPLACED.update(replaced(lay))
    for k, f in REPLACED.items():
        print(f"NOTE {k}: the game takes this figure from the accepted fix {f} (hero_hw.yaml), not from this sheet: its lines are printed, a failing one as a NOTE, and do not fail the sheet. Check the fix render with its own layout")


def say(ok: bool, key: str, text: str) -> bool:
    if not ok and key in REPLACED:
        print(f"NOTE {key}: (replaced by {REPLACED[key]}, not counted) {text}"); return True
    print(f"{'PASS' if ok else 'FAIL'} {key}: {text}"); return ok


def layout(render, layp) -> bool:
    lay = json.loads(open(layp).read()); s = Sheet(render, lay); good = True; note_replaced(lay)
    good &= say(len(s.figs) == len(lay["keys"]), "sheet", f"{len(s.figs)} figures, {len(lay['keys'])} planned ({s.rgb.shape[1]} x {s.rgb.shape[0]}, layout x{s.k:.3f})")
    planned = lay.get("newclass", {}).get("feet", {}); ky = s.rgb.shape[0] / lay["canvas"][1]
    for row in rows(lay):
        bots = [f[1][3] for k in row for f in s.of(k)]
        med = float(np.median(bots)) if bots else 0.0
        for k in row:
            f = s.of(k)
            if len(f) != 1:
                good &= say(False, k, f"{len(f)} figures in its box"); continue
            b, box = f[0][1], s.boxes[k]
            m = [b[0] - box[0], b[1] - box[1], box[2] - b[2], box[3] - b[3]]
            line = planned[k] * ky if k in planned else med
            d = b[3] - line
            good &= say(min(m) >= 0 and abs(d) <= FEET_PX, k, f"inside its box by {min(m):.0f} px at the nearest side; feet {d:+.1f} px from the {'planned' if k in planned else 'row median'} line (limit {FEET_PX:.0f})")
    return good


def rod_lines(s: Sheet, second: bool = False) -> dict[str, dict]:
    """Per key: its rod pieces, the fitted line and what lies off it (second: the second marker pair's rod)."""
    rod, tip = (s.rod2, s.tip2) if second else (s.rod1, s.cyan)
    lab, n = C.label8(rod); sz = np.bincount(lab.ravel(), minlength=n + 1)
    near = {k: C.grow(s.figmask & box_mask(s, k), int(round(OWN * s.ks))) for k in s.boxes}
    own: dict[str, list[int]] = {k: [] for k in s.boxes}; loose = []
    for i in range(1, n + 1):
        if sz[i] < MIN_PIECE * s.ks ** 2:
            continue
        m = lab == i
        touch = {k: int((m & near[k]).sum()) for k in s.boxes}
        (own[max(touch, key=touch.get)] if max(touch.values()) else loose).append(i)
    for i in loose:
        # a piece that touches no figure (a tip past its figure's box, cut from the shaft by a dull join): it is the
        # rod's whose line it lies on and whose end it continues; else the nearest box's
        ys, xs = np.nonzero(lab == i); q = np.array([xs.mean(), ys.mean()]); best = None
        for k, ids in own.items():
            if not ids:
                continue
            yy, xx = np.nonzero(lab == max(ids, key=lambda j: sz[j])); p = np.stack([xx, yy], 1).astype(float); c = p.mean(0)
            if len(p) < 3:
                continue
            d = np.linalg.svd(p - c, full_matrices=False)[2][0]; t = (p - c) @ d; v = q - c
            along = float(v @ d); gap = max(float(t.min()) - along, along - float(t.max()), 0.0)
            if abs(v[0] * d[1] - v[1] * d[0]) <= OFFLINE * s.ks and gap <= JOIN * s.ks and (best is None or gap < best[0]):
                best = (gap, k)
        own[best[1] if best else s.key_at(q[0], q[1])].append(i)
    out = {}
    for k, ids in own.items():
        if not ids:
            out[k] = None; continue
        main = max(ids, key=lambda i: sz[i]); ys, xs = np.nonzero(lab == main)
        p = np.stack([xs, ys], 1).astype(float); c = p.mean(0)
        d = np.linalg.svd(p - c, full_matrices=False)[2][0]
        on, off = [main], []
        for i in ids:
            if i == main:
                continue
            yy, xx = np.nonzero(lab == i); q = np.array([xx.mean(), yy.mean()]) - c
            (on if abs(q[0] * d[1] - q[1] * d[0]) <= OFFLINE * s.ks else off).append(i)
        ys, xs = np.nonzero(np.isin(lab, on)); q = np.stack([xs, ys], 1) - c
        t = q[:, 0] * d[0] + q[:, 1] * d[1]; perp = q[:, 0] * d[1] - q[:, 1] * d[0]
        ts = np.sort(t); gaps = [(ts[j] + ts[j + 1]) / 2 for j in np.nonzero(np.diff(ts) > 3.0 * s.ks)[0]]
        out[k] = {"c": c, "d": d, "t": t, "len": float(t.max() - t.min()), "rms": float(np.sqrt((perp ** 2).mean())),
                  "cyan_t": t[tip[ys, xs]], "off": [(i, int(sz[i])) for i in off], "px": int(len(t)),
                  "marks": [float(t.min()), float(t.max())] + gaps}
    return out


def bbox(m: np.ndarray) -> list[int]:
    ys, xs = np.nonzero(m)
    return [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1] if xs.size else [0, 0, 0, 0]


def box_mask(s: Sheet, key: str) -> np.ndarray:
    m = np.zeros(s.rod.shape, bool); b = [int(round(v)) for v in s.boxes[key]]
    m[max(0, b[1]):b[3], max(0, b[0]):b[2]] = True
    return m


def cap_at_end(ct: np.ndarray, lo: float, hi: float, ks: float) -> bool:
    """The tip colour is one unbroken cap that starts at an end of the rod. A drawn cap is 4 to 7 native px long
    whatever the rod's length, so on a short rod (a knife, a sword whose butt ends in the fist) it is longer than the
    fifth of the rod the plain reading allows: the accepted knife copies and the ronin's sheet A read 'off the tip'
    with the cap exactly at the tip. The cap may reach CAP_MAX native px, never past the rod's middle."""
    d = np.sort(hi - ct if abs(ct.mean() - lo) > abs(ct.mean() - hi) else ct - lo)      # from the end the cap is nearer
    return bool(d[0] <= CAP_START * ks and d[-1] <= min(CAP_MAX * ks, 0.5 * (hi - lo)) and (np.diff(d) <= CAP_START * ks).all())


def measure(s: Sheet, r: dict, t: str, dims: dict, tipname: str = "cyan") -> tuple[bool, str]:
    """One rod: straight, alone on its line, the tip; its length against its group's stated length is printed and
    never fails (LEN_TOL marks it as a NOTE: ACCEPTANCE.md N3)."""
    full = dims[t][0] * s.ks; hid = (dims[t][0] * (1 - dims[t][1]) - FIST_HALF) * s.ks     # the butt may end inside the fist
    stub = ", butt hidden in the fist" + (" (a pole is held a third of the way up: look at this rod; an unchanged sword rod measures the same)" if t == "pole" and s.newclass else "")
    cands = [(full, "")] + ([] if t in C.NO_STUB else [(hid, stub)])
    want, how = min(cands, key=lambda w: abs(r["len"] / w[0] - 1))
    dev = r["len"] / want - 1; L = max(r["len"], 1.0); end = max(0.2 * L, 4.0 * s.ks)
    lo, hi = float(r["t"].min()), float(r["t"].max()); ct = r["cyan_t"]
    tip = f"no {tipname} tip" if not ct.size else f"only the {tipname} tip cap was read, no shaft: the rod is not read whole (dull rod colours? give --bare)" if ct.size >= TIP_ONLY * r["t"].size \
        else f"{tipname} at one end" if ((ct - lo) <= end).all() or ((hi - ct) <= end).all() or cap_at_end(ct, lo, hi, s.ks) \
        else f"{tipname} at both ends (logged, spec 6.5)" if (((ct - lo) <= end) | ((hi - ct) <= end)).all() else f"{tipname} off the tip"
    ok = (not r["off"] and r["rms"] <= RESIDUAL * s.ks and tip.startswith(f"{tipname} at"))
    return ok, (f"{1 + len(r['off'])} rod{'s' if r['off'] else ''}{' (marker colour off its line: ' + str([a for _, a in r['off']]) + ' px)' if r['off'] else ''}; "
                f"straight to {r['rms'] / s.ks:.2f} native px (limit {RESIDUAL}); length {r['len']:.0f} px = {r['len'] / s.ks:.1f} native, "
                f"stated {t} {want:.0f} px{how} ({dev:+.0%}{'' if abs(dev) <= LEN_TOL else f'; NOTE: past {LEN_TOL:.0%}, not a reject reason, ACCEPTANCE.md N3'}); {tip}")


def rods(render, layp, base: str | None, typ: str | None, barep: str | None = None) -> bool:
    lay = json.loads(open(layp).read()); raw = C.rgb_of(render); note_replaced(lay)
    s = Sheet(None, lay, raw, bare_rgb(barep, raw) if barep else None); good = True; tol_note(s, bool(barep))
    dims = C.rod_dims(); nc = lay.get("newclass", {}); figs = nc.get("figures", {}); none = no_rod_keys(lay)
    base = base or nc.get("base_group") or nc.get("base_rod") or "sword"
    if typ and typ not in dims:
        raise SystemExit(f"--group {typ}: one of {', '.join(dims)}")
    lines = rod_lines(s); lines2 = rod_lines(s, True) if s.pair2 else {}
    for k in lay["keys"]:
        r = lines[k]; r2 = lines2.get(k); f = figs.get(k, {})
        if k in none:
            good &= say(r is None and r2 is None, k, "no rod, as planned" if r is None and r2 is None else f"{(r or r2)['px']} px of a marker colour on a key that holds no rod"); continue
        if r is None:
            good &= say(False, k, "no rod found" + ("" if barep or s.tol else f" (dull rod colours? give --bare <bare copy>: with its guard the marker tolerance goes to {C.TOLS[-1]:.0f}, as in the importer; without it, to {C.TOL_BLIND:.0f})")); continue
        t = (typ if typ and (not figs or typ in (f.get("copies") or [])) else None) or f.get("rod") or base
        ok, text = measure(s, r, t, dims)
        good &= say(ok, k, text + (" (unchanged by this copy)" if typ and t != typ else ""))
        if f.get("rod2"):
            if r2 is None:
                good &= say(False, k, "second rod: none found (one rod per hand is planned)")
            else:
                ok, text = measure(s, r2, f["rod2"], dims, "blue"); good &= say(ok, k, "second rod: " + text)
        elif r2 is not None:
            good &= say(False, k, f"second rod: {r2['px']} px of the second marker pair on a key planned with one rod")
    return good


def bare(drawing, copy, layp) -> bool:
    lay = json.loads(open(layp).read()); raw = C.rgb_of(drawing); good = True; note_replaced(lay)
    bi = Image.open(copy); size0 = bi.size
    brgb = bare_rgb(copy, raw)
    a = Sheet(None, lay, raw, brgb); tol_note(a, True)
    b = Sheet(None, lay, brgb, False)
    print(f"drawing {a.rgb.shape[1]} x {a.rgb.shape[0]}, copy {size0[0]} x {size0[1]}" + (f" (scaled by nearest x{a.rgb.shape[1] / size0[0]:.3f})" if size0 != (a.rgb.shape[1], a.rgb.shape[0]) else ""))
    skip = C.grow(a.rod, int(round(BAND * a.ks))); half = int(round(FIST * a.ks))
    lines = list(rod_lines(a).values()) + (list(rod_lines(a, True).values()) if a.pair2 else [])
    for r in [x for x in lines if x]:
        for t in r["marks"]:
            x, y = (r["c"] + t * r["d"]).round().astype(int)
            skip[max(0, y - half):y + half + 1, max(0, x - half):x + half + 1] = True
    diff = (np.abs(a.rgb.astype(int) - b.rgb.astype(int)).max(2) > 60) & ~skip
    diff = np.asarray(Image.fromarray((diff * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))) > 0    # not 1-px outline flicker
    for k in lay["keys"]:
        fa, fb = a.of(k), b.of(k)
        n = int(a.crop(a.body, k).sum()); ch = int(a.crop(diff, k).sum()); left = int(b.crop(b.rod, k).sum())
        share = ch / max(1, n)
        if len(fa) != 1 or len(fb) != 1:
            good &= say(False, k, f"{len(fa)} figures in the drawing's box, {len(fb)} in the copy's"); continue
        ba, bb = bbox(a.crop(a.figmask & ~skip, k)), bbox(b.crop(b.figmask & ~skip, k))      # the figure less its rod band and fists
        box = max(abs(p - q) for p, q in zip(ba, bb))
        ok = share <= CHANGED_MAX and left <= MIN_PIECE * a.ks ** 2 and box <= BOX_PX
        good &= say(ok, k, f"changed outside the rod band and fist boxes {share:.1%} of {n} px (limit {CHANGED_MAX:.0%}); marker colour left {left} px; figure box moved {box} px (limit {BOX_PX:.0f})")
    return good


def recipe_layout(cls: str, job: str, out: str) -> None:
    r = yaml.safe_load((C.GEN / "hero_hw.yaml").read_text())[cls]
    row = next(x for x in r["renders"] if x["job"] == job)
    open(out, "w").write(json.dumps({"class": cls, "sheet": job, **row["layout"]}, indent=1) + "\n")
    print(out, row["layout"]["keys"])


if __name__ == "__main__":
    a = sys.argv[1:]
    def opt(name):
        if name in a:
            i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return v
        return None
    base, typ = opt("--base"), opt("--group") or opt("--type")
    barep = opt("--bare")
    if a and a[0].startswith("skeleton"):
        import skelaudit, skelcheck
        gamep = opt("--game"); outp = opt("--out"); md = "--md" in a; a = [x for x in a if x != "--md"]
        if a[0] == "skeleton" and len(a) == 3:
            ok = skelcheck.render(a[1], a[2], barep)
        elif a[0] == "skeleton-atlas" and len(a) >= 2:
            ok = skelaudit.run(a[1:], skelaudit.game(gamep), md)
        elif a[0] == "skeleton-selftest":
            import skellayer
            ok = skelaudit.selftest()
            ok = skellayer.selftest() and ok              # the layer verdict's cases run with the pose model's
            import skellimbs
            ok = skellimbs.selftest() and ok              # and the limb audit's
        elif a[0] == "skeleton-limbs-selftest":
            import skellimbs
            ok = skellimbs.selftest()
        elif a[0] == "skeleton-limbs" and len(a) >= 2:
            import skellimbs
            from pathlib import Path
            ok = skellimbs.run(a[1:], skelaudit.game(gamep), md, Path(outp).expanduser() if outp else None)
        elif a[0] == "skeleton-layer-selftest":
            import skellayer
            ok = skellayer.selftest()
        elif a[0] == "skeleton-layer" and len(a) >= 2:
            import skellayer
            from pathlib import Path
            ok = skellayer.run(a[1:], skelaudit.game(gamep), md, Path(outp).expanduser() if outp else None)
        else:
            raise SystemExit(__doc__)
    elif len(a) == 3 and a[0] == "layout":
        ok = layout(a[1], a[2])
    elif len(a) == 3 and a[0] == "rods":
        ok = rods(a[1], a[2], base, typ, barep)
    elif len(a) == 4 and a[0] == "bare":
        ok = bare(a[1], a[2], a[3])
    elif len(a) == 4 and a[0] == "recipe-layout":
        recipe_layout(a[1], a[2], a[3]); sys.exit(0)
    else:
        raise SystemExit(__doc__)
    print("RESULT", "PASS" if ok else "FAIL")
    print("Before rejecting a render on these lines, read " + os.path.join(os.path.dirname(os.path.abspath(__file__)), "ACCEPTANCE.md")
          + ": the weapon in another hand than READY's on a separate pose (CAST, CHANT_B, ITEM, an attack, victory), a mirrored figure, sizes and rod lengths are NOT defects; "
          "a hand change inside one move or the walk, a rod in no fist and a third hand ARE.")
    sys.exit(0 if ok else 1)
