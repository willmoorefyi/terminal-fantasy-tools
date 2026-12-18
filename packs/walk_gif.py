#!/usr/bin/env python3
"""The walk as the game will play it (specs/walk_cycle.md W7).

Runs the gate on a drawn walk sheet, then imports the four keys the way the importer places a hero key:
one scale for all four (from features that do not change between poses, measured on the class's approved
battle sheet and on the drawn keys), each key's feet line on native row 76 and its torso centre on the
approved READY torso centre, the approved sheet's palette. Writes, at 250 ms a frame:

  walk_native.gif    80 x 80 on magenta
  walk_3x.gif        the same at 3x, the mannequin's walk beside it
  walk_battle.gif    over a battle background, at battle scale (with --background)
  walk_keys.png      the four imported keys, 3x, on magenta
  walk_gif.json      scale, features, placement, bob before and after the import

With --fail it also runs on a FAIL record and stamps FAIL and the failure lines on every frame.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import walk_check as G  # noqa: E402
import walk_model as WM  # noqa: E402

CELL = 80
FEET_ROW = 76
FRAME_MS = 250
MAG = (255, 0, 255)
SCALE_AGREE = 0.05


# ---------------------------------------------------------------- scale
def scale_from(native_feats, drawn_feats):
    """(scale, None | "SCALE UNSURE"): native px per drawn px, the median of the feature ratios; unsure when
    any two ratios differ by more than 5 %."""
    ratios = {k: native_feats[k] / drawn_feats[k] for k in native_feats if k in drawn_feats and drawn_feats[k] > 0}
    if not ratios:
        return None, "SCALE UNSURE"
    vals = list(ratios.values())
    s = float(np.median(vals))
    if max(vals) / min(vals) - 1 > SCALE_AGREE:
        return s, "SCALE UNSURE"
    return s, None


def mask_features(body, feet, low_band=0.42):
    """torso: the torso band's core width; brim: the head band's widest row; hat: top to that row."""
    rows = np.flatnonzero(body.any(1))
    top = rows.min()
    U = feet - top + 1
    cx = int(np.median(np.nonzero(body[int(feet - 0.58 * U):int(feet - 0.35 * U) + 1])[1]))
    torso = G.core_width(body, slice(int(feet - 0.58 * U), int(feet - 0.35 * U) + 1), cx)
    best, brow = 0, top
    for r in range(top, int(top + low_band * U)):
        xs = np.flatnonzero(body[r])
        if len(xs):
            w = max(len(q) for q in np.split(xs, np.flatnonzero(np.diff(xs) > 1) + 1))
            if w > best:
                best, brow = w, r
    return {"torso": float(torso), "brim": float(best), "hat": float(brow - top + 1)}, cx


STATIC_KEYS = ((0, 0), (2, 1))     # READY and VICTORY on the approved 3 x 2 battle sheet


def approved_features(path, keys=STATIC_KEYS):
    """Features of the static keys of the approved battle sheet (READY first), medians."""
    a = np.asarray(Image.open(path).convert("RGBA"))
    feats, ready_cx = [], None
    for i, (cx_, cy_) in enumerate(keys):
        c = a[cy_ * CELL:(cy_ + 1) * CELL, cx_ * CELL:(cx_ + 1) * CELL]
        body = c[..., 3] > 0
        f, cx = mask_features(body, FEET_ROW)
        feats.append(f)
        if i == 0:
            ready_cx = cx
    med = {k: float(np.median([f[k] for f in feats])) for k in feats[0]}
    pal = np.unique(a[a[..., 3] > 0][:, :3], axis=0).astype(np.int16)
    return med, ready_cx, pal


# ---------------------------------------------------------------- import
def to_native(F, FR, s, pal, ready_cx):
    """One drawn key (work canvas) to an 80 x 80 native RGBA cell."""
    H, W = F.body.shape
    out = np.zeros((CELL, CELL, 4), np.uint8)
    # native cell (y, x) samples the work canvas around FR + (y - FEET_ROW) / s, W/2 + (x - ready_cx) / s
    step = 1.0 / s
    for y in range(CELL):
        y0 = FR + (y - FEET_ROW - 0.5) * step
        y1 = y0 + step
        r0, r1 = int(math.floor(y0)) + 1, int(math.floor(y1)) + 1
        if r1 <= 0 or r0 >= H:
            continue
        r0, r1 = max(0, r0), min(H, max(r0 + 1, r1))
        for x in range(CELL):
            x0 = W / 2 + (x - ready_cx - 0.5) * step
            c0, c1 = int(math.floor(x0)) + 1, int(math.floor(x0 + step)) + 1
            if c1 <= 0 or c0 >= W:
                continue
            c0, c1 = max(0, c0), min(W, max(c0 + 1, c1))
            m = F.body[r0:r1, c0:c1] | F.weapon[r0:r1, c0:c1]
            if m.mean() < 0.5:
                continue
            # the colour at the native pixel's centre (pixel art upscaled by nearest-neighbour: the centre is
            # never a neighbour's), the block's median where the centre is background
            yc, xc = min(H - 1, int(y0 + step / 2)), min(W - 1, int(x0 + step / 2))
            if F.body[yc, xc] or F.weapon[yc, xc]:
                col = F.rgb[yc, xc].astype(np.float32)
            else:
                col = np.median(F.rgb[r0:r1, c0:c1][m], 0)
            k = int(np.argmin(((pal - col) ** 2).sum(1)))
            out[y, x, :3] = pal[k]
            out[y, x, 3] = 255
    return out


def native_bob(cells):
    """Torso-band rise of each PASS key over each CONTACT key, native px (whole-px IoU match)."""
    def body(c):
        return c[..., 3] > 0
    tops = [np.flatnonzero(body(c).any(1)).min() for c in cells]
    U = float(np.median([FEET_ROW - t + 1 for t in tops]))
    res = {}
    for pi in (1, 3):
        for ci in (0, 2):
            A = body(cells[ci])
            B = body(cells[pi])
            r = slice(int(FEET_ROW - 0.555 * U), int(FEET_ROW - 0.295 * U) + 1)
            best = (-1, 0)
            for dy in range(-6, 7):
                Bs = np.roll(B, dy, 0)
                for dx in range(-3, 4):
                    v = G.iou(A[r], np.roll(Bs, dx, 1)[r])
                    if v > best[0] + 1e-9:
                        best = (v, dy)
            res[f"{G.KEYS[pi]}/{G.KEYS[ci]}"] = best[1]
    return res


# ---------------------------------------------------------------- output
def on_bg(cell, k=1, bg=MAG):
    im = Image.new("RGB", (CELL, CELL), bg)
    im.paste(Image.fromarray(cell, "RGBA"), (0, 0), Image.fromarray(cell, "RGBA"))
    return im.resize((CELL * k, CELL * k), Image.NEAREST) if k != 1 else im


def stamp(im, lines):
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 14)
    except OSError:
        f = ImageFont.load_default()
    y = 2
    for t in ["FAIL"] + lines:
        d.text((3, y), t[:60], fill=(255, 255, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
        y += 16
    return im


def save_gif(frames, path):
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=FRAME_MS, loop=0, disposal=2)


def mannequin_frames(lay, h):
    fr = WM.frames(robe=lay.get("robe", True), weapon_hand=lay.get("weapon_hand", "far"))
    out = []
    for im in fr:
        im = im.convert("RGB")
        a = np.asarray(im).astype(np.int16)
        ys = np.nonzero(~G.is_bg(a))[0]
        s = h / (ys.max() - ys.min() + 1) * 0.9
        out.append(im.resize((round(im.width * s), round(im.height * s)), Image.NEAREST))
    return out


def run(sheet, out_dir, approved, marker=None, mark="#00FF00", lay=None, fail=False, background=None,
        static_keys=STATIC_KEYS):
    lay = lay or G.default_layout()
    os.makedirs(out_dir, exist_ok=True)
    rec = G.check(sheet, marker, mark, lay, weapon=lay.get("weapon", "none") != "none")
    info = {"sheet": os.path.abspath(sheet), "result": rec["result"],
            "failures": [f["code"] for f in rec["failures"]]}
    if rec["result"] != "PASS" and not fail:
        print("walk_gif: the gate FAILED (use --fail to see it anyway):", ", ".join(info["failures"]))
        return 1
    if "_canvases" not in rec:
        print("walk_gif: the gate stopped before the figures were measured:", ", ".join(info["failures"]))
        return 1
    Fs, U, FR = rec["_canvases"]
    nat, ready_cx, pal = approved_features(approved, static_keys)
    drawn = [mask_features(F.body, FR)[0] for F in Fs]
    dmed = {k: float(np.median([d[k] for d in drawn])) for k in drawn[0]}
    s, unsure = scale_from(nat, dmed)
    info.update({"native_features": nat, "drawn_features": dmed, "scale": s, "ready_cx": ready_cx})
    if unsure:
        info["scale_unsure"] = {k: round(nat[k] / dmed[k], 5) for k in nat}
        json.dump(info, open(os.path.join(out_dir, "walk_gif.json"), "w"), indent=1)
        print("walk_gif: SCALE UNSURE", info["scale_unsure"])
        if not fail or s is None:
            return 2
        print("walk_gif: --fail: review GIF at the median scale", round(s, 5))
    cells = [to_native(F, FR, s, pal, ready_cx) for F in Fs]
    nb = native_bob(cells)
    sheet_bob = {k: v["torso"]["dy_U"] * U * s for k, v in rec["values"].get("bob", {}).items()}
    info["bob_native_px"] = {"sheet": {k: round(v, 2) for k, v in sheet_bob.items()}, "import": nb}
    keep = all(abs(nb[k] - sheet_bob[k]) <= 1.0 for k in nb if k in sheet_bob)
    info["bob_kept"] = keep
    print("walk_gif: scale %.4f, bob sheet %s, import %s (%s)" % (
        s, info["bob_native_px"]["sheet"], nb, "kept" if keep else "NOT kept within 1 px"))
    lines = info["failures"] if rec["result"] != "PASS" else []
    nf = [on_bg(c) for c in cells]
    big = [on_bg(c, 3) for c in cells]
    if lines:
        big = [stamp(b, lines) for b in big]
    save_gif(nf, os.path.join(out_dir, "walk_native.gif"))
    man = mannequin_frames(lay, CELL * 3)
    side = []
    for b, m in zip(big, man):
        im = Image.new("RGB", (b.width + m.width + 12, max(b.height, m.height)), MAG)
        im.paste(b, (0, 0))
        im.paste(m, (b.width + 12, im.height - m.height))
        side.append(im)
    save_gif(side, os.path.join(out_dir, "walk_3x.gif"))
    keys = Image.new("RGB", (CELL * 3 * 4 + 30, CELL * 3), MAG)
    for i, b in enumerate(big):
        keys.paste(b, (i * (CELL * 3 + 10), 0))
    keys.save(os.path.join(out_dir, "walk_keys.png"))
    if background:
        bg = Image.open(background).convert("RGB").resize((960, 540), Image.BOX)
        bf = []
        for c in cells:
            im = bg.copy()
            sp = Image.fromarray(c, "RGBA")
            im.paste(sp, (int(960 * 0.72), int(540 * 0.66) - FEET_ROW), sp)
            bf.append(im)
        save_gif(bf, os.path.join(out_dir, "walk_battle.gif"))
    for i, c in enumerate(cells):
        Image.fromarray(c, "RGBA").save(os.path.join(out_dir, f"walk_{['c1', 'p1', 'c2', 'p2'][i]}.png"))
    json.dump(info, open(os.path.join(out_dir, "walk_gif.json"), "w"), indent=1, default=float)
    return 0 if (rec["result"] == "PASS" and keep) else 1
