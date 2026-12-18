#!/usr/bin/env python3
"""Walk gate: does a drawn 4-key walk sheet move? (spec specs/walk_cycle.md rev 8, W4-W7)

  python3 -I packs/walk_check.py --drawn SHEET [--weapon-marker M --marker-colour HEX]
      [--layout LAYOUT.json] [--no-weapon] [--json] [--out RECORD.json]
  python3 -I packs/walk_check.py --gif SHEET OUT_DIR --approved APPROVED_BATTLE.png [--fail] ...
  python3 -I packs/walk_check.py --selftest

The sheet holds the four keys in a 2 x 2 grid in reading order: CONTACT 1, PASS 1 /
CONTACT 2, PASS 2, on magenta. No scipy: labelling is run-based, morphology by cumsum.
"""
import argparse
import hashlib
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import walk_model as WM  # noqa: E402

KEYS = WM.KEYS
WORK_U = 260            # figure height in work px

T = {                   # thresholds (calibrated: see the spec's calibration table)
    "leg": 0.80,        # neighbour leg-band IoU, at most
    "copy": 0.80,       # opposite-pair colour IoU, at most
    "size": 0.10,       # head-band width off the median, at most
    "apart": 0.09,      # contact boots apart (U), at least (3/4 view: near-leg-forward contacts look narrow)
    "ground": 0.045,    # a boot on the ground: its lowest row within this of the frame's lowest boot (U);
                        # covers the 3/4 view's depth offset between the feet (up to about 0.035 U)
    "lift": 0.05,       # a lifted boot's lowest row above the standing boot's (U), at least
    "lift_max": 0.15,   # ... and at most (U); from the mannequin's lifted ankle + 0.05
    "hand_clear": 0.05, # a lifted-boot candidate this far from the hands (U)
    "air_width": 0.04,  # a lifted boot's width of columns in the air (U), at least
    "boot": 18.0,       # boot colour distance on a*, b*
    "boot_area": 0.004, # boot component share of the figure's bbox area, at least
    "match": 0.55,      # bob span match IoU, at least
    "bob": 0.018,       # torso rise (U), at least
    "rigid": 1 / 60,    # torso and top rise equal within (U): 1 native px
    "arm": 0.06,        # the free hand's x shift between the contacts (U), at least
    "role_l": 6.0,      # near minus far boot L*, for a sure leg order
    "facing": 0.05,     # facing vote margins
    "marker_iou": 0.85,
    "marker_on": 0.80,
    "marker_len": 0.55, "marker_knob": 0.10,  # largest marker component length / expected weapon length
}

FIXUP = {
    "FOUR FIGURES NOT FOUND": "Draw exactly four figures, one in each box of the 2 x 2 grid.",
    "SHADOW OR GUIDE LINES DRAWN": "No shadow under him, no box lines, no ground line, no text or labels: only the character on the plain magenta background.",
    "FRAMES DRAWN AT DIFFERENT SIZES": "Draw all four at exactly the same size.",
    "FACING MIXED": "All four face the same way.",
    "COPY": "Box {b} repeats box {a}: draw box {b} in its own pose, exactly as the grey mannequin in box {b}.",
    "FEET NOT APART": "In box {b} his legs are a full stride apart: front heel down, back toe on the ground, both feet on the ground line.",
    "NO FOOT LIFTED": "In box {b} both boots are on the ground: lift his {swing} boot off the ground, knee bent forward, passing his {stand} ankle; his standing {stand} leg is straight and its foot stays on the ground line.",
    "NO BOB": "In boxes 2 and 4 the standing leg is straight, so his head and shoulders are higher than in boxes 1 and 3 (where his legs are apart); his feet stay on the ground line in every box.",
    "BODY STRETCHED, NOT RAISED": "Do not stretch him: in boxes 2 and 4 his whole body is the same size as in 1 and 3, only raised a little because the standing leg is straight.",
    "ARMS DO NOT SWING": "His free (left) arm swings: back in box 1, forward in box 3, at his side in boxes 2 and 4; the weapon stays in his right hand.",
    "LEGS IN THE WRONG ORDER": "The legs take turns: box 1 left leg forward, box 2 right knee lifted, box 3 right leg forward, box 4 left knee lifted; his far (right) leg is drawn darker.",
}
BOXN = {k: i + 1 for i, k in enumerate(KEYS)}


# ---------------------------------------------------------------- basics
def sha(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def load(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.int16)


def is_bg(a):
    return (a[..., 0] > 170) & (a[..., 2] > 170) & (a[..., 1] < 110)


def hexcol(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.int16)


def dist(a, col):
    return np.sqrt(((a.astype(np.float32) - np.asarray(col, np.float32)) ** 2).sum(-1))


def to_lab(a):
    c = a.astype(np.float32) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]], np.float32)
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883], np.float32)
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    L = 116 * f[..., 1] - 16
    A = 500 * (f[..., 0] - f[..., 1])
    B = 200 * (f[..., 1] - f[..., 2])
    return np.stack([L, A, B], -1)


def hsv(a):
    c = a.astype(np.float32) / 255.0
    mx, mn = c.max(-1), c.min(-1)
    d = mx - mn + 1e-6
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    h = np.where(mx == r, (g - b) / d % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    s = np.where(mx > 0, d / (mx + 1e-6), 0)
    return h, s, mx


def box_any(m, r):
    """Binary dilation by a (2r+1) square, by cumsum."""
    if r <= 0:
        return m.copy()
    out = m.astype(np.int32)
    for ax in (0, 1):
        c = np.cumsum(out, axis=ax)
        pad = [(0, 0), (0, 0)]
        pad[ax] = (1, 0)
        c = np.pad(c, pad)
        n = out.shape[ax]
        lo = np.clip(np.arange(n) - r, 0, n)
        hi = np.clip(np.arange(n) + r + 1, 0, n)
        if ax == 0:
            out = c[hi, :] - c[lo, :]
        else:
            out = c[:, hi] - c[:, lo]
        out = (out > 0).astype(np.int32)
    return out.astype(bool)


def close(m, r):
    return ~box_any(~box_any(m, r), r)


def label(m):
    """8-connected labels by row runs and union-find. Returns (labels, n)."""
    h, w = m.shape
    parent = [0]

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    lab = np.zeros((h, w), np.int32)
    prev = []
    for y in range(h):
        row = m[y]
        if not row.any():
            prev = []
            continue
        d = np.diff(np.concatenate([[0], row.astype(np.int8), [0]]))
        starts, ends = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
        cur = []
        for s_, e_ in zip(starts.tolist(), ends.tolist()):
            ids = [pl for ps, pe, pl in prev if ps <= e_ and pe >= s_]   # 8-connected overlap
            if ids:
                root = find(ids[0])
                for o in ids[1:]:
                    ro = find(o)
                    if ro != root:
                        parent[ro] = root
                lid = root
            else:
                lid = len(parent)
                parent.append(lid)
            cur.append((s_, e_, lid))
            lab[y, s_:e_] = lid
        prev = cur
    roots = np.array([find(i) for i in range(len(parent))], np.int32)
    uniq, inv = np.unique(roots, return_inverse=True)
    return inv.astype(np.int32)[lab], len(uniq) - 1


def comps(m):
    lab, n = label(m)
    out = []
    if n == 0:
        return lab, out
    idx = np.flatnonzero(lab.ravel())
    ys, xs = np.divmod(idx, m.shape[1])
    ls = lab.ravel()[idx]
    order = np.argsort(ls, kind="stable")
    ls, ys, xs = ls[order], ys[order], xs[order]
    cuts = np.flatnonzero(np.diff(ls)) + 1
    for a, b in zip(np.concatenate([[0], cuts]), np.concatenate([cuts, [len(ls)]])):
        y, x = ys[a:b], xs[a:b]
        out.append({"id": int(ls[a]), "n": int(b - a), "x0": int(x.min()), "x1": int(x.max()), "y0": int(y.min()),
                    "y1": int(y.max()), "cx": float(x.mean()), "cy": float(y.mean())})
    return lab, out


def resample(a, s, nearest=False):
    h, w = a.shape[:2]
    im = Image.fromarray(a.astype(np.uint8))
    im = im.resize((max(1, round(w * s)), max(1, round(h * s))), Image.NEAREST if (nearest or s > 1) else Image.BOX)
    return np.asarray(im).astype(np.int16)


# ---------------------------------------------------------------- figures
def split_at(occ):
    """The cut between two figures: the middle of the widest empty run in the central 30-70 %."""
    nz = np.flatnonzero(occ > max(1, occ.max() * 0.01))
    first, last = (nz[0], nz[-1]) if len(nz) else (0, len(occ) - 1)
    n = last - first + 1
    lo, hi = first + int(n * 0.3), first + int(n * 0.7)
    seg = occ[lo:hi]
    thr = max(1, seg.max() * 0.01)
    empty = seg < thr
    best, cur, start = (0, first + n // 2), 0, 0
    for i, e in enumerate(empty):
        if e:
            if cur == 0:
                start = i
            cur += 1
            if cur > best[0]:
                best = (cur, lo + start + cur // 2)
        else:
            cur = 0
    if best[0] == 0:
        return lo + int(np.argmin(seg))
    return best[1]


def quarters(shape, fg=None):
    h, w = shape[:2]
    if fg is None:
        cx, cy = w // 2, h // 2
    else:
        cx, cy = split_at(fg.sum(0)), split_at(fg.sum(1))
    return [(0, 0, cx, cy), (cx, 0, w, cy), (0, cy, cx, h), (cx, cy, w, h)]


def find_figures(a):
    """Per quarter: the figure mask (bool, full size) or None, plus the other components."""
    fg = ~is_bg(a)
    lab, cs = comps(fg)
    r = max(2, int(a.shape[1] * 0.02))
    out = []
    for qx0, qy0, qx1, qy1 in quarters(a.shape, fg):
        ids = [c for c in cs if qx0 <= c["cx"] < qx1 and qy0 <= c["cy"] < qy1]
        qm = np.zeros(fg.shape, bool)
        if not ids:
            out.append((None, [], qm))
            continue
        sel = np.isin(lab, [c["id"] for c in ids])
        sub = sel[qy0:qy1, qx0:qx1]
        cl = close(sub, r) | sub
        clab, ccs = comps(cl)
        best = max(ccs, key=lambda c: int((sub & (clab == c["id"])).sum()))
        fm = np.zeros(fg.shape, bool)
        fm[qy0:qy1, qx0:qx1] = sub & (clab == best["id"])
        biggest = max(c["n"] for c in ids)
        others = [c for c in ids if not (fm & (lab == c["id"])).any() and c["n"] >= 0.002 * biggest]
        qm[qy0:qy1, qx0:qx1] = True
        out.append((fm, others, qm))
    return out, lab


# ---------------------------------------------------------------- marker
def phase_shift(a, b):
    A, B = np.fft.fft2(a), np.fft.fft2(b)
    R = A * np.conj(B)
    R /= np.abs(R) + 1e-9
    r = np.fft.ifft2(R).real
    y, x = np.unravel_index(np.argmax(r), r.shape)
    h, w = r.shape
    dy = y if y <= h // 2 else y - h
    dx = x if x <= w // 2 else x - w
    return int(dy), int(dx)


def shift(a, dy, dx, fill):
    out = np.empty_like(a)
    out[...] = fill
    h, w = a.shape[:2]
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
    xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
    out[yd, xd] = a[ys, xs]
    return out


def register_marker(drawn, marker, mark):
    """Shift the marker copy onto the drawing; returns (marker, (dy, dx))."""
    mk = dist(marker, mark) < 90
    ring = box_any(mk, 3)
    g1 = drawn.astype(np.float32).mean(-1)
    g2 = marker.astype(np.float32).mean(-1)
    g1 = np.where(ring, g1.mean(), g1)
    g2 = np.where(ring, g2.mean(), g2)
    dy, dx = phase_shift(g1 - g1.mean(), g2 - g2.mean())
    return shift(marker, dy, dx, np.array([255, 0, 255], np.int16)), (dy, dx)


def marker_check(drawn, marker, mark, figs, U, weapon_len):
    """Marker validity over the four figures; returns (ok, info, weapon mask)."""
    mk = (dist(marker, mark) < 90) & (dist(drawn, mark) > 60)
    fg_d = ~is_bg(drawn)
    fg_m = ~is_bg(marker) | mk
    info = {"figures": []}
    ok = True
    wmask = np.zeros(mk.shape, bool)
    for fm, _o, qm in figs:
        reg = box_any(fm, int(U * 0.05)) & qm
        d, m = fg_d & reg, fg_m & reg
        iou = (d & m).sum() / max(1, (d | m).sum())
        k = mk & reg
        on = (k & fg_d).sum() / max(1, k.sum())
        _, cs = comps(k)
        length, compact, th, thick_info = 0.0, False, [], None
        bbox_area = (np.ptp(np.nonzero(fm)[0]) + 1) * (np.ptp(np.nonzero(fm)[1]) + 1)
        ky, kx = np.nonzero(k)
        if len(kx) > 2:
            # the weapon's length: the extent of all its pixels along their main axis (a hand may split it)
            pts = np.stack([kx, ky], 1).astype(np.float32)
            pts -= pts.mean(0)
            _u, _s, vt = np.linalg.svd(pts, full_matrices=False)
            proj = pts @ vt[0]
            length = float(proj.max() - proj.min())
            # thickness along the weapon: a painted glove is a wide lump on the thin shaft
            perp = pts @ vt[1]
            step = max(2.0, 0.02 * U)
            th, mid = [], []
            end = T["marker_knob"] * U   # a knob, orb or head at either end is weapon design, not a glove
            for b0 in np.arange(proj.min(), proj.max(), step):
                sel = (proj >= b0) & (proj < b0 + step)
                if sel.sum() > 1:
                    th.append(float(sel.sum()) / step)   # mean width over the bin: robust to pixel steps
                    c = b0 + step / 2
                    if proj.min() + end <= c <= proj.max() - end:
                        mid.append(th[-1])
            if th:
                med_t = float(np.median(th))
                fat = max(mid) if mid else max(th)
                if fat > max(2.5 * med_t, med_t + 0.02 * U):
                    compact = True
                thick_info = (round(med_t / U, 3), round(fat / U, 3))
        for c in cs:
            area = (c["x1"] - c["x0"] + 1) * (c["y1"] - c["y0"] + 1)
            w_, h_ = c["x1"] - c["x0"] + 1, c["y1"] - c["y0"] + 1
            if c["n"] / area > 0.5 and c["n"] > 0.015 * bbox_area and min(w_, h_) > 0.35 * max(w_, h_):   # a blob, not a straight shaft
                compact = True
        need = T["marker_len"] * weapon_len * U
        fi = {"thickness_U": thick_info, "iou": round(float(iou), 3), "on_figure": round(float(on), 3), "length_U": round(length / U, 3),
              "need_U": round(need / U, 3), "compact": compact}
        good = iou >= T["marker_iou"] and on >= T["marker_on"] and length >= need and not compact
        fi["ok"] = bool(good)
        ok &= good
        info["figures"].append(fi)
        wmask |= k & fg_d
    wmask = box_any(wmask, max(1, round(U / 60)))
    return ok, info, wmask


# ---------------------------------------------------------------- canvases
class Fig:
    pass


def canvases(a, figs, wmask, U=None):
    """Body canvases aligned on the feet line and the torso centre."""
    h_, s_, v_ = hsv(a)
    shadow_hue = (np.minimum(np.abs(h_ - 300), 360 - np.abs(h_ - 300)) < 20) & (s_ > 0.3) & (v_ < 0.85) & (v_ > 0.3)  # darker than the bg, not a near-black outline or face
    pre = []
    for fm, _o, _q in figs:
        body = fm & ~wmask & ~shadow_hue
        ys = np.nonzero(body)[0]
        pre.append((body, ys.max(), ys.min()))
    if U is None:
        U = float(np.median([f - t + 1 for _b, f, t in pre]))
    Hc, Wc = int(1.35 * U), int(1.5 * U)
    FR = Hc - 1 - int(0.04 * U)
    out = []
    for (fm, _o, _q), (body, feet, top) in zip(figs, pre):
        F = Fig()
        rows = slice(int(feet - 0.58 * U), int(feet - 0.35 * U) + 1)
        xs = np.nonzero(body[rows])[1]
        cx = int(np.median(xs)) if len(xs) else int(np.nonzero(body)[1].mean())
        # shadow: magenta-hued pixels at the figure's bottom, wider than its feet
        sh = fm & shadow_hue
        # (on or under the soles' rows only: a robe hem's JPEG fringe sits above them)
        bot = slice(max(0, int(feet - 0.01 * U)), min(a.shape[0], int(feet + 0.06 * U)))
        shx = np.nonzero(sh[bot])[1]
        bx = np.nonzero(body[max(0, int(feet - 0.03 * U)):feet + 1])[1]
        F.shadow = bool(len(shx) > 0.002 * U * U and len(bx) and np.ptp(shx) > 1.1 * np.ptp(bx))
        F.feet, F.top, F.cx = int(feet), int(top), cx
        oy, ox = FR - feet, Wc // 2 - cx

        def place(src, fill=0):
            c = np.full((Hc, Wc) + src.shape[2:], fill, src.dtype)
            sy0, sx0 = max(0, -oy), max(0, -ox)
            sy1, sx1 = min(src.shape[0], Hc - oy), min(src.shape[1], Wc - ox)
            c[sy0 + oy:sy1 + oy, sx0 + ox:sx1 + ox] = src[sy0:sy1, sx0:sx1]
            return c
        F.body = place(body, False)
        F.weapon = place(wmask & box_any(fm, int(0.05 * U)), False)
        F.rgb = place(a, 0)
        F.lab = to_lab(F.rgb)
        F.width = core_width(F.body, rows_h(FR, U, 0.35, 0.58, Hc), Wc // 2)
        F.height = float(FR - np.flatnonzero(F.body.any(1)).min()) if F.body.any() else 0.0
        out.append(F)
    return out, U, FR


def core_width(m, rows, cx):
    """Median over the band's rows of the run of body pixels through the centre column (arms apart)."""
    ws = []
    for row in m[rows]:
        if not row[cx]:
            continue
        l = cx
        while l > 0 and row[l - 1]:
            l -= 1
        r = cx
        while r < len(row) - 1 and row[r + 1]:
            r += 1
        ws.append(r - l + 1)
    return float(np.percentile(ws, 25)) if ws else 0.0


def head_width(F, FR, U, low):
    """The head band's widest contiguous row (every row above `low` U over the feet line: the hat brim, or the
    head); poses do not change it."""
    best = 1
    for row in range(max(0, int(FR - 1.3 * U)), int(FR - low * U)):
        # a staff crossing the brim does not cut it, nor does a staff beside it widen it
        both = F.body[row] | F.weapon[row]
        xs = np.flatnonzero(both)
        for r in np.split(xs, np.flatnonzero(np.diff(xs) > 1) + 1) if len(xs) else []:
            bx = r[F.body[row][r]]
            if len(bx):
                best = max(best, bx.max() - bx.min() + 1)
    return float(best)


def rescale(F, s, FR):
    """F scaled by s about (canvas centre x, feet line), same canvas size."""
    if abs(s - 1) < 1e-3:
        return F
    H, W = F.body.shape
    G = Fig()
    G.__dict__.update(F.__dict__)
    ys, xs = np.mgrid[0:H, 0:W]
    sy = np.clip(np.round(FR + (ys - FR) / s).astype(int), 0, H - 1)
    sx = np.clip(np.round(W // 2 + (xs - W // 2) / s).astype(int), 0, W - 1)
    for k in ("body", "weapon", "rgb", "lab"):
        setattr(G, k, getattr(F, k)[sy, sx].copy())
    G.width = F.width * s
    G.height = F.height * s
    return G


def guide_lines(figs, lab, U0, wmask):
    """Thin components in a quarter (box borders, ground lines, a dashed guide) other than the weapon."""
    for fm, others, qm in figs:
        for c in others:
            if max(c["x1"] - c["x0"], c["y1"] - c["y0"]) < 0.15 * U0:
                continue
            w_, h_ = c["x1"] - c["x0"] + 1, c["y1"] - c["y0"] + 1
            sub = (lab == c["id"])
            if (wmask & sub).sum() > 0.5 * c["n"]:
                continue
            if max(w_, h_) / max(1, min(w_, h_)) > 10 or c["n"] / (w_ * h_) < 0.15:
                return True
    return False


def mirror(F):
    G = Fig()
    G.__dict__.update(F.__dict__)
    for k in ("body", "weapon", "rgb", "lab"):
        setattr(G, k, getattr(F, k)[:, ::-1].copy())
    return G


def rows_h(FR, U, h0, h1, H):
    """Canvas row slice for heights h0..h1 (in U) above the feet line."""
    return slice(max(0, int(round(FR - h1 * U))), min(H, int(round(FR - h0 * U)) + 1))


def iou(a, b):
    return float((a & b).sum() / max(1, (a | b).sum()))


# ---------------------------------------------------------------- tests
def boots(F, FR, U, sample):
    """Boot components of a canvas, given the colour sample (list of (L, a, b, chroma))."""
    lab = F.lab
    H = F.body.shape[0]
    zone = np.zeros_like(F.body)
    zone[rows_h(FR, U, -0.05, 0.35, H)] = True
    m = F.body & zone & ~F.weapon
    ab = lab[..., 1:]
    chroma = np.hypot(ab[..., 0], ab[..., 1])
    ok = np.zeros_like(m)
    Ls = [s[0] for s in sample]
    lo, hi = min(Ls) - 25, max(Ls) + 25
    for L, a_, b_, c in sample:
        d = np.hypot(ab[..., 0] - a_, ab[..., 1] - b_)
        ok |= (d <= T["boot"]) & (chroma >= 0.5 * c)
    ok &= (lab[..., 0] >= lo) & (lab[..., 0] <= hi) & m
    r = max(1, round(U / 60))
    joined = close(ok, r) & m
    _, cs = comps(joined)
    ok = joined
    ys, xs = np.nonzero(F.body)
    bbox_area = (np.ptp(ys) + 1) * (np.ptp(xs) + 1)
    out = []
    for c in cs:
        if c["n"] >= T["boot_area"] * bbox_area:
            out.append({"lowest": (FR - c["y1"]) / U, "cx": c["cx"], "cy": c["cy"], "n": c["n"],
                        "L": float(lab[..., 0][(_lab_of(ok, c))].mean())})
    return out


def _lab_of(mask, c):
    sub = np.zeros_like(mask)
    sub[c["y0"]:c["y1"] + 1, c["x0"]:c["x1"] + 1] = mask[c["y0"]:c["y1"] + 1, c["x0"]:c["x1"] + 1]
    return sub


def boot_sample(F, FR, U):
    H = F.body.shape[0]
    g = F.body[rows_h(FR, U, -0.05, 0.02, H)] & ~F.weapon[rows_h(FR, U, -0.05, 0.02, H)]
    xs = np.nonzero(g)[1]
    if len(xs) == 0:
        return None
    # the standing boot: the ground run nearest the torso centre
    x0, x1 = xs.min(), xs.max()
    Wc = F.body.shape[1]
    runs = np.flatnonzero(np.diff(np.concatenate([[0], np.isin(np.arange(Wc), xs).astype(np.int8), [0]])))
    best = None
    for s, e in zip(runs[::2], runs[1::2]):
        d = abs((s + e) / 2 - Wc / 2)
        if best is None or d < best[0]:
            best = (d, s, e)
    _, x0, x1 = best
    pad = int(0.02 * U)
    r = rows_h(FR, U, 0.03, 0.12, H)
    reg = np.zeros_like(F.body)
    reg[r, max(0, x0 - pad):x1 + pad] = True
    m = reg & F.body & ~F.weapon
    if m.sum() < 5:
        return None
    L = F.lab[..., 0][m]
    keep = L >= np.percentile(L, 25)
    px = F.lab[m][keep]
    a_, b_ = float(np.median(px[:, 1])), float(np.median(px[:, 2]))
    return (float(np.median(px[:, 0])), a_, b_, math.hypot(a_, b_))


def bob(C, P, FR, U, split=0.68):
    H, W = C.body.shape
    res = {}
    ctop = (FR - np.nonzero(C.body)[0].min()) / U
    core = np.zeros(W, bool)
    core[int(W // 2 - 0.14 * U):int(W // 2 + 0.14 * U) + 1] = True
    # the torso span holds the shoulder line and the neck: a band filled across (a robe's skirt) matches any
    # dy and measures nothing
    # the top span starts at `split` (the layout's head band: a hat's brim and cone together, so a moving hat
    # tip cannot slide the match along a bare cone); the torso span ends there
    for name, (h0, h1, cols) in (("torso", (split - 0.26, split, core)), ("top", (split + 0.02, ctop + 0.01, None))):
        r = rows_h(FR, U, h0, h1, H)
        A = C.body[r] & (cols if cols is not None else True)
        best = (-1, 0, 0)
        rng_y = int(0.08 * U)
        rng_x = int(0.05 * U)
        for dy in range(-rng_y, rng_y + 1):
            y0, y1 = r.start - dy, r.stop - dy
            if y0 < 0 or y1 > H:
                continue
            Bw = P.body[y0:y1]
            for dx in range(-rng_x, rng_x + 1, 1):
                Bs = np.roll(Bw, -dx, axis=1) & (cols if cols is not None else True)
                v = iou(A, Bs)
                if v > best[0] + 1e-9 or (abs(v - best[0]) <= 1e-9 and (abs(dy), abs(dx)) < (abs(best[1]), abs(best[2]))):
                    best = (v, dy, dx)
        res[name] = {"iou": round(best[0], 3), "dy_U": round(best[1] / U, 4)}
    return res


def boot_mask(F, samples):
    """Pixels of the boot (and glove) colour: within T_boot of a sampled boot colour."""
    lab = F.lab
    ab = lab[..., 1:]
    chroma = np.hypot(ab[..., 0], ab[..., 1])
    Ls = [x[0] for x in samples]
    m = np.zeros_like(F.body)
    for L_, a_, b_, c in samples:
        m |= (np.hypot(ab[..., 0] - a_, ab[..., 1] - b_) <= T["boot"]) & (chroma >= 0.5 * c)
    return m & (lab[..., 0] >= min(Ls) - 25) & (lab[..., 0] <= max(Ls) + 25) & F.body & ~F.weapon


def free_hand(F, FR, U, samples):
    """The free hand: the largest glove-coloured blob at arm height (0.25-0.62 U) away from the weapon."""
    H = F.body.shape[0]
    m = boot_mask(F, samples) & ~box_any(F.weapon, max(1, round(0.03 * U)))
    band = np.zeros_like(m)
    r = rows_h(FR, U, 0.25, 0.62, H)
    band[r] = m[r]
    _, cs = comps(band)
    cs = [c for c in cs if c["n"] >= 0.00015 * U * U]
    if not cs:
        return None
    c = max(cs, key=lambda c: c["n"])
    return ((c["x0"] + c["x1"]) / 2 - F.body.shape[1] / 2) / U, (FR - (c["y0"] + c["y1"]) / 2) / U


def free_arm_xor(C1, C2, FR, U):
    H = C1.body.shape[0]
    r = rows_h(FR, U, 0.35, 0.70, H)
    excl = box_any(C1.weapon | C2.weapon, max(1, round(U / 60)))
    a, b = C1.body[r] & ~excl[r], C2.body[r] & ~excl[r]
    return float((a ^ b).sum() / max(1, a.sum()))


def colour_copy(A, B, r=2):
    """Share of pixels equal in place and colour, at the best shift within r px (a pasted copy may sit a
    pixel off after the canvases' alignment)."""
    best = 0.0
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            Bb = np.roll(np.roll(B.body, dy, 0), dx, 1)
            Bl = np.roll(np.roll(B.lab, dy, 0), dx, 1)
            both = A.body & Bb
            de = np.sqrt(((A.lab - Bl) ** 2).sum(-1))
            same = both & (de < 10)
            best = max(best, float(same.sum() / max(1, (A.body | Bb).sum())))
    return best


def foot_columns(F, FR, U, samples, hands):
    """Per column: the body's lowest run. Groups of columns whose run touches the ground with boot colour at
    its bottom (ground groups), and groups whose lowest boot-coloured run ends in the air, with background
    below it, between T_lift and T_lift_max above the ground (air groups)."""
    H, W = F.body.shape
    lab = F.lab
    ab = lab[..., 1:]
    chroma = np.hypot(ab[..., 0], ab[..., 1])
    Ls = [x[0] for x in samples]
    bootc = np.zeros_like(F.body)
    for L_, a_, b_, c in samples:
        bootc |= (np.hypot(ab[..., 0] - a_, ab[..., 1] - b_) <= T["boot"]) & (chroma >= 0.5 * c)
    bootc &= (lab[..., 0] >= min(Ls) - 25) & (lab[..., 0] <= max(Ls) + 25) & F.body & ~F.weapon
    tip = max(2, round(U * 0.04))
    zone_top = int(FR - 0.35 * U)
    ground_px = []
    for x in range(W):
        col = F.body[zone_top:FR + int(0.05 * U), x]
        if not col.any():
            continue
        ys = np.flatnonzero(col) + zone_top
        bottom = ys.max()
        ground_px.append(bottom)
    floor = max(ground_px) if ground_px else FR
    gcols, acols = [], []
    cx_c = W // 2
    for x in range(W):
        col = F.body[zone_top:floor + 1, x]
        if not col.any():
            continue
        # runs from the bottom up
        ys = np.flatnonzero(col) + zone_top
        runs = np.split(ys, np.flatnonzero(np.diff(ys) > 1) + 1)
        runs = sorted(runs, key=lambda r: -r.max())
        for ri, r in enumerate(runs):
            b = r.max()
            h = (floor - b) / U
            seg = bootc[max(b - tip, r.min()):b + 1, x]
            if not seg.any():
                continue
            Lm = float(lab[..., 0][max(b - tip, r.min()):b + 1, x][seg].mean())
            if ri == 0 and h <= T["ground"]:
                gcols.append((x, Lm))
            elif T["lift"] <= h <= T["lift_max"]:
                hx, hy = (x - cx_c) / U, h
                if any(math.hypot(hx - px, hy - py) < T["hand_clear"] + 0.06 for px, py in hands):
                    continue
                acols.append((x, Lm, h))
                break

    def groups(cs, gap):
        out = []
        for c in cs:
            if out and c[0] - out[-1][-1][0] <= gap:
                out[-1].append(c)
            else:
                out.append([c])
        res = []
        for g in out:
            xs = [c[0] for c in g]
            d = {"cx": float(np.mean(xs)), "width": len(xs), "L": float(np.mean([c[1] for c in g]))}
            if len(g[0]) > 2:
                d["h"] = float(np.median([c[2] for c in g]))
            res.append(d)
        return res
    gap = max(2, round(0.02 * U))
    gg = [g for g in groups(gcols, gap) if g["width"] >= 0.02 * U]
    return {"ground_groups": gg, "air_groups": groups(acols, gap), "floor": int(floor)}


def check(drawn_path, marker_path=None, mark="#00FF00", layout=None, weapon=True, ref_frames=None):
    """Run the gate. Returns the record dict."""
    lay = layout or default_layout()
    raw = load(drawn_path)
    rec = {"drawn": os.path.abspath(drawn_path), "drawn_sha256": sha(drawn_path), "failures": [], "notes": [],
           "values": {}, "margins": {}}
    # work scale: the figures about WORK_U px tall
    s0 = 512 / raw.shape[1]
    coarse = resample(raw, s0)
    cf, _ = find_figures(coarse)
    hs = [np.ptp(np.nonzero(f)[0]) + 1 for f, _o, _q in cf if f is not None and f.any()]
    if len(hs) < 4:
        rec["failures"].append({"code": "FOUR FIGURES NOT FOUND", "fix": FIXUP["FOUR FIGURES NOT FOUND"]})
        rec["result"], rec["retry"] = "FAIL", "drawing"
        return rec
    s = WORK_U / (np.median(hs) / s0)
    a = resample(raw, s)
    figs, _lab = find_figures(a)
    if any(f is None or not f.any() for f, _o, _q in figs):
        rec["failures"].append({"code": "FOUR FIGURES NOT FOUND", "fix": FIXUP["FOUR FIGURES NOT FOUND"]})
        rec["result"], rec["retry"] = "FAIL", "drawing"
        return rec
    U0 = float(np.median([np.ptp(np.nonzero(f)[0]) + 1 for f, _o, _q in figs]))
    wmask = np.zeros(a.shape[:2], bool)
    if weapon and lay.get("weapon", "none") != "none":
        if not marker_path:
            rec["failures"].append({"code": "WEAPON MARKER MISSING", "fix": "Request the weapon marker copy (W4)."})
            rec["result"], rec["retry"] = "FAIL", "marker"
            return rec
        rec["marker"], rec["marker_sha256"] = os.path.abspath(marker_path), sha(marker_path)
        mraw = np.asarray(Image.open(marker_path).convert("RGB").resize((raw.shape[1], raw.shape[0]), Image.BOX)).astype(np.int16)
        m = resample(mraw, s)
        m, sh = register_marker(a, m, hexcol(mark))
        ok, info, wmask = marker_check(a, m, hexcol(mark), figs, U0, lay["weapon_len_U"])
        info["shift_work_px"] = sh
        # registration absorbs a small slip; a copy moved further was redrawn, not copied
        if math.hypot(*sh) > 0.05 * U0:
            ok = False
            info["shift_too_far"] = True
        rec["marker_check"] = info
        if not ok and guide_lines(figs, _lab, U0, wmask):
            rec["failures"].append({"code": "SHADOW OR GUIDE LINES DRAWN", "fix": FIXUP["SHADOW OR GUIDE LINES DRAWN"]})
            rec["result"], rec["retry"] = "FAIL", "drawing"
            return rec
        if not ok:
            rec["failures"].append({"code": "MARKER INVALID", "fix": "Make the marker copy again: paint only the weapon, nothing else."})
            rec["result"], rec["retry"] = "FAIL", "marker"
            return rec
    guides = guide_lines(figs, _lab, U0, wmask)
    Fs, U, FR = canvases(a, figs, wmask)
    if guides or any(F.shadow for F in Fs):
        rec["failures"].append({"code": "SHADOW OR GUIDE LINES DRAWN", "fix": FIXUP["SHADOW OR GUIDE LINES DRAWN"]})
    # facing, per sheet
    if ref_frames is None:
        ref_frames = reference_canvases(lay, U, Fs[0].body.shape, FR)
    st = [iou(F.body, R) for F, R in zip(Fs, ref_frames)]
    mi = [iou(F.body[:, ::-1], R) for F, R in zip(Fs, ref_frames)]
    rec["values"]["facing"] = {"straight": [round(v, 3) for v in st], "mirrored": [round(v, 3) for v in mi]}
    if abs(sum(st) - sum(mi)) < T["facing"]:
        rec["notes"].append("FACING UNSURE: ask the user")
        rec["facing"] = "unsure"
    flip = sum(mi) > sum(st)
    rec["facing"] = rec.get("facing", "right (mirrored)" if flip else "left")
    for i, (x, y) in enumerate(zip(st, mi)):
        if (y - x if not flip else x - y) > T["facing"]:
            rec["failures"].append({"code": "FACING MIXED", "frame": KEYS[i], "fix": FIXUP["FACING MIXED"]})
    if flip:
        Fs = [mirror(F) for F in Fs]
    # size
    # size: the head band's widest row (the hat brim, or the head) does not change between poses. A frame off
    # the median by more than T_size is a size failure; within it, each frame is scaled to the median about its
    # feet line and torso centre, so a small drawing-size wobble neither fakes nor hides the bob
    # no per-frame rescale: a 60 px figure's brim is known to +-1 px (2 %), as coarse as the bob itself, and
    # one import scale serves all four keys, so a frame drawn a few % off would pulse in the game too
    ws = [head_width(F, FR, U, lay.get("head_band_U", 0.60)) for F in Fs]
    med = float(np.median(ws))
    off = [abs(w - med) / med for w in ws]
    rec["values"]["head_width_off"] = [round(o, 3) for o in off]
    rec["margins"]["size"] = round((T["size"] - max(off)) / T["size"], 2)
    if max(off) > T["size"]:
        rec["failures"].append({"code": "FRAMES DRAWN AT DIFFERENT SIZES", "fix": FIXUP["FRAMES DRAWN AT DIFFERENT SIZES"]})
    wd = [F.width for F in Fs]
    rec["values"]["torso_width_off"] = [round(abs(w - float(np.median(wd))) / max(1.0, float(np.median(wd))), 3) for w in wd]
    C1, P1, C2, P2 = Fs
    H = C1.body.shape[0]
    leg = rows_h(FR, U, -0.05, 0.30, H)
    # copies: neighbours by leg band, opposites by colour
    vals = {}
    for (i, j) in ((0, 1), (1, 2), (2, 3), (3, 0)):
        v = iou(Fs[i].body[leg], Fs[j].body[leg])
        vals[f"{KEYS[i]}-{KEYS[j]}"] = round(v, 3)
        if v > T["leg"]:
            a_, b_ = sorted((i, j))
            rec["failures"].append({"code": f"{KEYS[b_] if b_ - a_ == 1 else KEYS[a_]} IS A COPY OF {KEYS[a_] if b_ - a_ == 1 else KEYS[b_]}",
                                    "fix": FIXUP["COPY"].format(a=BOXN[KEYS[min(i, j)]], b=BOXN[KEYS[max(i, j)]])})
    rec["values"]["leg_iou"] = vals
    rec["margins"]["leg"] = round((T["leg"] - max(vals.values())) / T["leg"], 2)
    cc = {}
    for (i, j) in ((0, 2), (1, 3)):
        v = colour_copy(Fs[i], Fs[j])
        cc[f"{KEYS[i]}-{KEYS[j]}"] = round(v, 3)
        if v >= T["copy"]:
            rec["failures"].append({"code": f"{KEYS[j]} IS A COPY OF {KEYS[i]}", "fix": FIXUP["COPY"].format(a=i + 1, b=j + 1)})
    rec["values"]["opposite_colour_iou"] = cc
    # boots: vertical runs of the body, per column, with boot colour at their bottom
    samples = [x for x in (boot_sample(F, FR, U) for F in (P1, P2)) if x]
    bvals, roles = {}, {}
    if not samples:
        for k in ("PASS 1", "PASS 2"):
            rec["failures"].append({"code": f"{k}: NO FOOT LIFTED", "fix": lift_fix(k)})
    else:
        cols = [foot_columns(F, FR, U, samples, lay["hands_U"][k]) for k, F in zip(KEYS, Fs)]
        for i, (k, fc) in enumerate(zip(KEYS, cols)):
            g = fc["ground_groups"]
            if k.startswith("CONTACT"):
                apart = (g[-1]["cx"] - g[0]["cx"]) / U if len(g) >= 2 else 0.0
                bvals[k] = {"apart_U": round(apart, 3), "ground_groups": len(g)}
                rec["margins"].setdefault("apart", []).append(round((apart - T["apart"]) / T["apart"], 2))
                if apart < T["apart"]:
                    rec["failures"].append({"code": f"{k}: FEET NOT APART", "fix": FIXUP["FEET NOT APART"].format(b=BOXN[k])})
                else:
                    roles[k] = {"front": g[0], "back": g[-1]}   # screen-left is forward
            else:
                air = [a_ for a_ in fc["air_groups"] if a_["width"] >= T["air_width"] * U]
                # a contact frame with boot-coloured air at the same place and height: not a lifted foot
                real = []
                for a_ in air:
                    # a static boot-coloured shape (a hem, a glove) shows in both contact frames at the same
                    # place; a contact's raised back heel shows in one of them only
                    seen = all(any(b["width"] >= T["air_width"] * U and abs(b["h"] - a_["h"]) <= 0.02
                                   and abs(b["cx"] - a_["cx"]) / U <= 0.03 for b in cols[c]["air_groups"])
                               for c in (0, 2))
                    if not seen:
                        real.append(a_)
                best = max(real, key=lambda a_: a_["width"]) if real else None
                bvals[k] = {"ground_groups": len(g), "lifted_U": round(best["h"], 3) if best else None,
                            "lifted_width_U": round(best["width"] / U, 3) if best else None,
                            "air_candidates": [(round(a_["h"], 3), round(a_["width"] / U, 3)) for a_ in fc["air_groups"]]}
                if best:
                    rec["margins"].setdefault("lift", []).append(round((best["h"] - T["lift"]) / T["lift"], 2))
                    rec["margins"].setdefault("air_width", []).append(round((best["width"] / U - T["air_width"]) / T["air_width"], 2))
                # both feet on the ground a stride apart is a contact pose, whatever the heel does
                spread = (g[-1]["cx"] - g[0]["cx"]) / U if len(g) >= 2 else 0.0
                bvals[k]["ground_spread_U"] = round(spread, 3)
                if not g or not best or spread >= T["apart"]:
                    rec["failures"].append({"code": f"{k}: NO FOOT LIFTED", "fix": lift_fix(k)})
                else:
                    stand = min(g, key=lambda b: abs(b["cx"] - Fs[0].body.shape[1] / 2))
                    roles[k] = {"lifted": best, "stand": stand}
    rec["values"]["boots"] = bvals
    # bob
    bb = {}
    nob, stretched = False, False
    for p in (P1, P2):
        for c in (C1, C2):
            r = bob(c, p, FR, U, lay.get("bob_split_U", 0.60))
            nm = f"{KEYS[Fs.index(p)]}/{KEYS[Fs.index(c)]}"
            bb[nm] = r
            if min(r["torso"]["iou"], r["top"]["iou"]) < T["match"] or r["torso"]["dy_U"] < T["bob"]:
                nob = True
            elif abs(r["torso"]["dy_U"] - r["top"]["dy_U"]) > T["rigid"] + 1e-9:
                stretched = True
            rec["margins"].setdefault("bob", []).append(round((r["torso"]["dy_U"] - T["bob"]) / T["bob"], 2))
            rec["margins"].setdefault("rigid", []).append(round((T["rigid"] - abs(r["torso"]["dy_U"] - r["top"]["dy_U"])) / T["rigid"], 2))
            rec["margins"].setdefault("match", []).append(round((min(r["torso"]["iou"], r["top"]["iou"]) - T["match"]) / T["match"], 2))
    rec["values"]["bob"] = bb
    if nob:
        rec["failures"].append({"code": "NO BOB", "fix": FIXUP["NO BOB"]})
    if stretched:
        rec["failures"].append({"code": "BODY STRETCHED, NOT RAISED", "fix": FIXUP["BODY STRETCHED, NOT RAISED"]})
    # free arm
    # the free hand moves from behind the body (CONTACT 1) to in front of it (CONTACT 2); a silhouette XOR
    # cannot see it (the torso's turn and the robe move the outline as much), its glove colour can
    h1 = free_hand(C1, FR, U, samples) if samples else None
    h2 = free_hand(C2, FR, U, samples) if samples else None
    if h1 and h2:
        ax = abs(h1[0] - h2[0])
        rec["values"]["free_hand_U"] = [[round(v, 3) for v in h1], [round(v, 3) for v in h2]]
    else:
        ax = free_arm_xor(C1, C2, FR, U) * 0.6   # no glove found: the outline's change, scaled to the hand test
        rec["notes"].append("free hand not found: arm swing judged on the outline")
    rec["values"]["arm_swing"] = round(ax, 3)
    rec["margins"]["arm"] = round((ax - T["arm"]) / T["arm"], 2)
    if ax < T["arm"]:
        rec["failures"].append({"code": "ARMS DO NOT SWING", "fix": FIXUP["ARMS DO NOT SWING"]})
    # leg roles: (near boot, far boot) per key
    want = {"CONTACT 1": ("front", "back"), "PASS 1": ("stand", "lifted"),
            "CONTACT 2": ("back", "front"), "PASS 2": ("lifted", "stand")}
    diffs = {}
    for k, (near, far) in want.items():
        if k in roles:
            diffs[k] = round(roles[k][near]["L"] - roles[k][far]["L"], 1)
    rec["values"]["near_minus_far_L"] = diffs
    if diffs:
        if any(v <= -T["role_l"] for v in diffs.values()):
            rec["failures"].append({"code": "LEGS IN THE WRONG ORDER", "fix": FIXUP["LEGS IN THE WRONG ORDER"]})
        elif len(diffs) < 4 or any(v < T["role_l"] for v in diffs.values()):
            rec["notes"].append("LEG ORDER UNSURE: first on the user's checklist")
    rec["U_work_px"] = round(U, 1)
    rec["result"] = "FAIL" if rec["failures"] else "PASS"
    sizey = [f for f in rec["failures"] if f["code"] == "FRAMES DRAWN AT DIFFERENT SIZES"]
    rec["retry"] = None if not rec["failures"] else ("size" if len(sizey) == len(rec["failures"]) else "drawing")
    rec["_canvases"] = (Fs, U, FR)
    return rec


def lift_fix(k):
    swing, stand = ("right", "left") if k == "PASS 1" else ("left", "right")
    return FIXUP["NO FOOT LIFTED"].format(b=BOXN[k], swing=swing, stand=stand)


# ---------------------------------------------------------------- layout and references
def default_layout(robe=True, hat=True, weapon="staff", weapon_hand="far"):
    """Mannequin-derived values the gate needs (normally written to the layout json)."""
    hands, unit, wl, lift = {}, None, None, None
    for k in KEYS:
        im, m = WM.render_box(k, robe=robe, weapon_hand=weapon_hand, hat=hat, weapon=weapon)
        arr = np.asarray(im).astype(np.int16)
        fg = ~is_bg(arr)
        ys = np.nonzero(fg)[0]
        feet, top = ys.max(), ys.min()
        fig_h = feet - top + 1
        band = fg[int(feet - 0.58 * fig_h):int(feet - 0.35 * fig_h) + 1]
        cx = float(np.median(np.nonzero(band)[1]))
        hands[k] = []
        for side in ("near", "far"):
            hx, hy = m[side + "_hand"]
            hands[k].append(((hx - cx) / fig_h, (feet - hy) / fig_h))
        unit = fig_h
        wl = m["weapon_len_px"] / fig_h
        if k.startswith("PASS"):
            sw = "far" if k == "PASS 1" else "near"
            lift = (feet - m[sw + "_ankle"][1]) / fig_h
    return {"robe": robe, "hat": hat, "weapon": weapon, "weapon_hand": weapon_hand, "hands_U": hands,
            "weapon_len_U": wl if weapon != "none" else 0.0, "lift_ankle_U": lift,
            "head_band_U": 0.555 if hat else 0.86, "bob_split_U": 0.555 if hat else 0.70, "yaw": round(math.degrees(WM.YAW))}


def reference_canvases(lay, U, shape, FR):
    """The mannequin's body masks at the drawn U, on the drawn canvas geometry."""
    out = []
    for k in KEYS:
        im, _m = WM.render_box(k, robe=lay.get("robe", True), weapon_hand=lay.get("weapon_hand", "far"),
                               hat=lay.get("hat", True), weapon="none")
        arr = np.asarray(im).astype(np.int16)
        fg = ~is_bg(arr)
        ys, xs = np.nonzero(fg)
        u = np.ptp(ys) + 1
        s = U / u
        arr = resample(arr, s, nearest=True)
        fg = ~is_bg(arr)
        ys, xs = np.nonzero(fg)
        feet = ys.max()
        r = slice(int(feet - 0.58 * U), int(feet - 0.35 * U) + 1)
        cx = int(np.median(np.nonzero(fg[r])[1]))
        c = np.zeros(shape, bool)
        oy, ox = FR - feet, shape[1] // 2 - cx
        yy, xx = ys + oy, xs + ox
        ok = (yy >= 0) & (yy < shape[0]) & (xx >= 0) & (xx < shape[1])
        c[yy[ok], xx[ok]] = True
        out.append(c)
    return out


# ---------------------------------------------------------------- CLI
def strip_private(rec):
    return {k: v for k, v in rec.items() if not k.startswith("_")}


def record_path(drawn):
    return os.path.splitext(drawn)[0] + ".walk_check.json"


def report(rec):
    print(f"{rec['result']}  {os.path.basename(rec['drawn'])}  facing {rec.get('facing')}  U {rec.get('U_work_px')}")
    for f in rec["failures"]:
        print("  FAIL", f["code"], "--", f.get("fix", ""))
    for n in rec["notes"]:
        print("  NOTE", n)
    for k, v in rec.get("margins", {}).items():
        print(f"  margin {k}: {v}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--drawn")
    ap.add_argument("--weapon-marker")
    ap.add_argument("--marker-colour", default="#00FF00")
    ap.add_argument("--layout")
    ap.add_argument("--no-weapon", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--gif", nargs=2, metavar=("SHEET", "OUT_DIR"))
    ap.add_argument("--approved")
    ap.add_argument("--background")
    ap.add_argument("--fail", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        import walk_check_selftest
        sys.exit(walk_check_selftest.run())
    lay = json.load(open(a.layout)) if a.layout else default_layout()
    if a.gif:
        import walk_gif
        sys.exit(walk_gif.run(a.gif[0], a.gif[1], a.approved, a.weapon_marker, a.marker_colour, lay, a.fail, a.background))
    rec = check(a.drawn, a.weapon_marker, a.marker_colour, lay, weapon=not a.no_weapon)
    out = a.out or record_path(a.drawn)
    with open(out, "w") as fh:
        json.dump(strip_private(rec), fh, indent=1)
    if a.json:
        print(json.dumps(strip_private(rec), indent=1))
    else:
        report(rec)
        print("  record", out)
    sys.exit(0 if rec["result"] == "PASS" else 1)


if __name__ == "__main__":
    main()
