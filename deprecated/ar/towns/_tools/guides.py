"""Structure-control guide sketches for the AR-W town house modules (scratch, outside the repo).

A guide is a clean line drawing on white whose geometry sits on the kit's part grid: a w x h cell house in the box
BOX (cell px C), roof rows 0..roof-1, then wall rows (up2, up, lo), door at column `door` over the last two rows,
windows at `windows` columns. The render is cropped at the same box and resampled to 48 px per cell.
"""
from __future__ import annotations

import math

from PIL import Image, ImageDraw

C = 160                       # guide px per cell
M = 112                       # margin


def canvas(w: int, h: int):
    W, H = w * C + 2 * M, h * C + 2 * M
    W, H = (W + 63) // 64 * 64, (H + 63) // 64 * 64
    im = Image.new("RGB", (W, H), "white")
    ox, oy = (W - w * C) // 2, (H - h * C) // 2
    return im, ImageDraw.Draw(im), ox, oy


def box(w: int, h: int):
    im, _, ox, oy = canvas(w, h)
    return im.size, (ox, oy, ox + w * C, oy + h * C)


def window(d, cx, cy, kind, ww=64, wh=84, lw=6):
    x0, y0, x1, y1 = cx - ww // 2, cy - wh // 2, cx + ww // 2, cy + wh // 2
    if kind == "square":
        d.rectangle([x0, y0, x1, y1], outline="black", width=lw)
        d.line([cx, y0, cx, y1], fill="black", width=lw - 2); d.line([x0, cy, x1, cy], fill="black", width=lw - 2)
        d.rectangle([x0 - 8, y1, x1 + 8, y1 + 14], outline="black", width=lw - 2)          # sill / flower box
    elif kind in ("arch", "ogee", "leaf"):
        d.line([x0, y1, x0, y0 + ww // 2], fill="black", width=lw); d.line([x1, y1, x1, y0 + ww // 2], fill="black", width=lw)
        d.line([x0, y1, x1, y1], fill="black", width=lw)
        if kind == "arch":
            d.arc([x0, y0, x1, y0 + ww], 180, 360, fill="black", width=lw)
        else:                                  # pointed: two arcs meeting at a tip (ogee / leaf)
            tip = y0 - (18 if kind == "ogee" else 8)
            d.line([x0, y0 + ww // 2, cx, tip], fill="black", width=lw); d.line([x1, y0 + ww // 2, cx, tip], fill="black", width=lw)
        d.line([cx, y0 + 10, cx, y1], fill="black", width=lw - 3)
    elif kind == "round":
        d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], outline="black", width=lw)
        d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], outline="black", width=lw - 3)
    elif kind == "boarded":
        d.rectangle([x0, y0, x1, y1], outline="black", width=lw)
        d.line([x0 - 6, y0 + 10, x1 + 6, y1 - 10], fill="black", width=12)
        d.line([x0 - 6, y1 - 10, x1 + 6, y0 + 10], fill="black", width=12)
    elif kind == "slit":
        d.rectangle([cx - 14, y0, cx + 14, y1], outline="black", width=lw)
        d.line([cx - 30, cy, cx + 30, cy], fill="black", width=lw - 2)


def door(d, cx, top, bot, kind, dw=96, lw=7):
    x0, x1 = cx - dw // 2, cx + dw // 2
    if kind == "rect":
        d.rectangle([x0, top, x1, bot], outline="black", width=lw)
        for x in (x0 + dw // 3, x0 + 2 * dw // 3):
            d.line([x, top, x, bot], fill="black", width=3)
    elif kind in ("arch", "ogee", "round"):
        r = dw // 2
        d.line([x0, bot, x0, top + r], fill="black", width=lw); d.line([x1, bot, x1, top + r], fill="black", width=lw)
        if kind == "ogee":
            d.line([x0, top + r, cx, top - 10], fill="black", width=lw); d.line([x1, top + r, cx, top - 10], fill="black", width=lw)
        else:
            d.arc([x0, top, x1, top + dw], 180, 360, fill="black", width=lw)
        if kind == "round":
            d.ellipse([cx - 8, (top + bot) // 2, cx + 8, (top + bot) // 2 + 16], outline="black", width=4)
        d.line([cx, top + r, cx, bot], fill="black", width=3)
    elif kind == "slide":                       # Lufenia: a framed sliding door with a lit lintel
        d.rectangle([x0 - 10, top - 14, x1 + 10, bot], outline="black", width=lw)
        d.rectangle([x0, top, x1, bot], outline="black", width=lw)
        d.line([cx, top, cx, bot], fill="black", width=lw)
        d.line([x0 - 10, top - 4, x1 + 10, top - 4], fill="black", width=4)


def roof(d, x0, y0, x1, y1, kind, lw=5, fill=None):
    """The roof plane, rows 0..roof-1 (viewed from above at a steep angle, as the town kit draws it)."""
    if kind == "tile":                         # courses of tiles
        d.rectangle([x0, y0, x1, y1], outline="black", width=lw)
        for k, y in enumerate(range(y0 + 34, y1, 34)):
            d.line([x0, y, x1, y], fill="black", width=3)
            for x in range(x0 + (k % 2) * 20, x1, 40):
                d.line([x, y - 34, x, y], fill="black", width=2)
        d.rectangle([x0, y0, x1, y0 + 22], outline="black", width=lw)                      # ridge cap
    elif kind == "thatch":
        d.rounded_rectangle([x0, y0, x1, y1], radius=60, outline="black", width=lw)
        for x in range(x0 + 14, x1, 18):
            d.line([x, y0 + 30, x + 6, y1 - 6], fill="black", width=2)
    elif kind == "shingle":                    # tarred shingles, a ragged eave
        d.rectangle([x0, y0, x1, y1], outline="black", width=lw)
        for y in range(y0 + 30, y1, 30):
            d.line([x0, y, x1, y], fill="black", width=3)
    elif kind == "curved":                     # elf: swept roof, eaves curling up at the corners
        cx, top = (x0 + x1) / 2, y0 + 30
        span = cx - 150 - (x0 - 6)
        def cy_(t): return y1 - 50 - (y1 - 50 - top) * (1 - (1 - t) ** 2.2)
        left = [(x0 - 6 + span * t, cy_(t)) for t in [i / 20 for i in range(21)]]
        right = [(2 * cx - x, y) for x, y in left]
        outline = left + right[::-1] + [(x1 - 30, y1), (x0 + 30, y1)]
        d.polygon(outline, fill=fill, outline="black", width=lw)
        d.line([(x0 - 6, y1 - 50), (x0 + 30, y1)], fill="black", width=lw)
        d.line([(x1 + 6, y1 - 50), (x1 - 30, y1)], fill="black", width=lw)
        for x in range(x0 + 40, x1 - 30, 30):
            xx = min(x, 2 * cx - x); t = min(1.0, max(0.0, (xx - (x0 - 6)) / span))
            d.line([x, cy_(t) + 10, x, y1 - 8], fill="black", width=2)
        d.line([(x0 + x1) // 2, y0, (x0 + x1) // 2, y0 + 40], fill="black", width=lw)       # finial
    elif kind == "lowtile":                    # Venetian: low terracotta pitch, a parapet cornice
        d.rectangle([x0, y0 + 40, x1, y1], outline="black", width=lw)
        for x in range(x0 + 20, x1, 26):
            d.line([x, y0 + 40, x, y1 - 30], fill="black", width=3)
        d.rectangle([x0 - 6, y1 - 30, x1 + 6, y1], outline="black", width=lw)
    elif kind == "dome":
        d.chord([x0 + 20, y0, x1 - 20, y1 + (y1 - y0)], 180, 360, outline="black", width=lw)
        for k in range(1, 6):
            a = math.pi * k / 6
            cx, rx = (x0 + x1) / 2, (x1 - x0 - 40) / 2
            d.line([cx - rx * math.cos(a), y1, cx - rx * math.cos(a) * 0.15, y0 + 10], fill="black", width=3)
        d.rectangle([x0, y1 - 26, x1, y1], outline="black", width=lw)                     # the drum cornice
    elif kind == "turf":
        d.rectangle([x0, y0 + 30, x1, y1], outline="black", width=lw)
        pts = [(x, y0 + 30 - (14 if (x // 40) % 2 else 0)) for x in range(x0, x1 + 1, 40)]
        d.line(pts, fill="black", width=lw)
        for y in range(y0 + 70, y1 - 10, 40):
            d.line([x0, y, x1, y], fill="black", width=2)
    elif kind == "flat":                       # a flat roof terrace with a balustrade
        d.rectangle([x0, y0 + 60, x1, y1], outline="black", width=lw)
        for x in range(x0, x1 + 1, 32):
            d.line([x, y0 + 60, x, y0 + 100], fill="black", width=4)
        d.line([x0, y0 + 100, x1, y0 + 100], fill="black", width=lw)


def house(w=5, h=5, roof_rows=2, roof_kind="tile", win="square", door_kind="rect", door_col=2, windows=(1, 3),
          timber=False, balcony=False, stilts=False, columns=False, awning=False, shutters=False, boards=False,
          fills=None):
    im, d, ox, oy = canvas(w, h)
    x0, x1 = ox, ox + w * C
    ry1 = oy + roof_rows * C
    if fills:
        d.rectangle([x0 + 10, ry1, x1 - 10, oy + h * C], fill=fills["wall"])
        d.rectangle([x0, oy + (8 if roof_kind not in ("dome", "flat", "lowtile", "turf") else 40), x1, ry1], fill=fills["roof"])
        if roof_kind == "dome":
            d.rectangle([x0, oy, x1, ry1], fill="white")
            d.chord([x0 + 20, oy, x1 - 20, ry1 + (ry1 - oy)], 180, 360, fill=fills["roof"])
        if roof_kind == "curved":
            d.rectangle([x0, oy, x1, ry1], fill="white")
        d.rectangle([x0 + 10, oy + h * C - 26, x1 - 10, oy + h * C], fill=fills.get("trim", fills["wall"]))
    roof(d, x0, oy, x1, ry1, roof_kind, fill=fills["roof"] if fills else None)
    d.rectangle([x0, ry1 - 24, x1, ry1], outline="black", width=6)                         # eave shadow band
    wall_rows = h - roof_rows
    wy0, wy1 = ry1, oy + h * C
    d.rectangle([x0 + 10, wy0, x1 - 10, wy1], outline="black", width=6)
    d.line([x0 + 10, wy1 - 26, x1 - 10, wy1 - 26], fill="black", width=4)                  # plinth
    for xc in (x0 + 34, x1 - 34):                                                           # corner pilasters / posts
        d.line([xc, wy0, xc, wy1], fill="black", width=5)
    if columns:
        for i in range(1, w):
            xc = x0 + i * C
            d.rectangle([xc - 12, wy0 + 10, xc + 12, wy1 - 26], outline="black", width=4)
    rows = list(range(roof_rows, h))
    for j in rows:
        cy = oy + j * C + C // 2
        last2 = j >= h - 2
        for i in range(w):
            cx = x0 + i * C + C // 2
            if i == door_col and last2:
                continue
            if j == h - 1:
                continue                                   # the lo row: plain
            if i in windows or (i == door_col and not last2):
                if fills:
                    kw_ = "boarded" if boards == "all" or (boards and (i + j) % 2 == 0) else win
                    if kw_ == "round":
                        d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=fills["window"])
                    else:
                        d.rectangle([cx - 32, cy - 30, cx + 32, cy + 42], fill=fills["window"])
                        if kw_ in ("ogee", "leaf", "arch"):
                            d.polygon([(cx - 32, cy - 30), (cx, cy - 64), (cx + 32, cy - 30)], fill=fills["window"])
                window(d, cx, cy, "boarded" if boards == "all" or (boards and (i + j) % 2 == 0) else win)
                if shutters:
                    d.rectangle([cx - 56, cy - 42, cx - 38, cy + 42], outline="black", width=3)
                    d.rectangle([cx + 38, cy - 42, cx + 56, cy + 42], outline="black", width=3)
    if timber:
        for j in rows[:-1]:
            yb = oy + (j + 1) * C
            d.line([x0 + 10, yb, x1 - 10, yb], fill="black", width=10)
        for i in range(w + 1):
            d.line([x0 + i * C, wy0, x0 + i * C, wy1 - 26], fill="black", width=9)
        d.line([x0 + 10, wy0 + C, x0 + C // 2, wy0], fill="black", width=8)
        d.line([x1 - 10, wy0 + C, x1 - C // 2, wy0], fill="black", width=8)
    if balcony and wall_rows >= 3:
        yb = oy + (roof_rows + 1) * C - 6
        d.rectangle([x0 + C - 20, yb - 30, x1 - C + 20, yb], outline="black", width=5)
        for x in range(x0 + C - 10, x1 - C + 20, 22):
            d.line([x, yb - 30, x, yb], fill="black", width=3)
    if awning:
        cx = x0 + door_col * C + C // 2
        ya = oy + (h - 2) * C + 10
        d.polygon([(cx - 90, ya + 40), (cx - 70, ya), (cx + 70, ya), (cx + 90, ya + 40)], outline="black", width=5)
        for x in range(cx - 80, cx + 90, 30):
            d.line([x, ya + 2, x + 4, ya + 40], fill="black", width=3)
    dcx = x0 + door_col * C + C // 2
    if fills:
        dt = oy + (h - 2) * C + 30
        d.rectangle([dcx - 48, dt + 40, dcx + 48, wy1 - 4], fill=fills["door"])
        if door_kind in ("arch", "round", "ogee"):
            d.ellipse([dcx - 48, dt, dcx + 48, dt + 96], fill=fills["door"])
        else:
            d.rectangle([dcx - 48, dt, dcx + 48, dt + 40], fill=fills["door"])
    door(d, dcx, oy + (h - 2) * C + 30, wy1 - 4, door_kind)
    if stilts:
        for i in range(w + 1):
            x = min(x1 - 14, max(x0 + 14, x0 + i * C))
            d.line([x, wy1 - 26, x, wy1], fill="black", width=10)
    return im


if __name__ == "__main__":
    import sys
    house(**eval(sys.argv[1]) if len(sys.argv) > 1 else {}).save(sys.argv[2] if len(sys.argv) > 2 else "/tmp/ar-w/g.png")
