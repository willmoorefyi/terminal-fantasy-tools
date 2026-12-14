"""AR-W3: colour guides for Lufenia's buildings on the town part grid (scratch).

Every guide is a flat-shaded colour drawing on white, the building exactly on the w x h cell grid at C px per cell
(guides.canvas: the same box town_theme_pix.module crops), light from the top left.
"""
from __future__ import annotations

import math

from PIL import ImageDraw

import guides as G

C = G.C
INK = (30, 28, 40)
MARBLE, MARBLE_LT, MARBLE_SH = (236, 232, 222), (250, 248, 242), (196, 198, 210)
GOLD, GOLD_LT, GOLD_SH = (214, 172, 66), (246, 222, 128), (160, 118, 40)
TERRA, TERRA_LT, TERRA_SH = (196, 96, 58), (228, 136, 92), (140, 62, 40)
CYAN, CYAN_LT = (60, 210, 236), (190, 250, 255)
GLASS, GLASS_LT = (52, 92, 180), (120, 170, 230)
BRASS = (186, 146, 70)


def window(d, cx, cy):
    """A narrow arched window of blue glass with a gold keystone and a marble sill."""
    x0, x1, y0, y1 = cx - 26, cx + 26, cy - 44, cy + 40
    d.rectangle([x0 - 8, y0 - 4, x1 + 8, y1 + 8], fill=MARBLE_SH)
    d.pieslice([x0, y0, x1, y0 + 52], 180, 360, fill=GLASS, outline=INK, width=5)
    d.rectangle([x0, y0 + 26, x1, y1], fill=GLASS, outline=INK, width=5)
    d.rectangle([x0 + 2, y0 + 26, x1 - 2, y0 + 30], fill=GLASS)
    d.rectangle([x0 + 8, y0 + 30, x0 + 16, y1 - 8], fill=GLASS_LT)
    d.line([cx, y0 + 4, cx, y1], fill=INK, width=3)
    d.polygon([(cx - 9, y0 - 10), (cx + 9, y0 - 10), (cx + 6, y0 + 6), (cx - 6, y0 + 6)], fill=GOLD, outline=INK)
    d.rectangle([x0 - 10, y1, x1 + 10, y1 + 12], fill=MARBLE_LT, outline=INK, width=3)


def door(d, cx, top, bot):
    """A brass sliding door under a lit cyan lintel, marble jambs."""
    d.rectangle([cx - 60, top - 22, cx + 60, bot], fill=MARBLE_SH, outline=INK, width=5)
    d.rectangle([cx - 60, top - 22, cx + 60, top - 6], fill=CYAN, outline=INK, width=4)
    d.rectangle([cx - 46, top, cx + 46, bot], fill=BRASS, outline=INK, width=5)
    d.line([cx, top, cx, bot], fill=INK, width=5)
    for x in (cx - 30, cx + 14):
        d.rectangle([x, top + 12, x + 16, bot - 12], outline=GOLD_SH, width=3)


def pilaster(d, xc, y0, y1, w=22):
    """A fluted marble pilaster with a gilded capital and base."""
    d.rectangle([xc - w // 2, y0, xc + w // 2, y1], fill=MARBLE_LT, outline=INK, width=4)
    for x in (xc - 4, xc + 4):
        d.line([x, y0 + 18, x, y1 - 14], fill=MARBLE_SH, width=2)
    d.rectangle([xc - w // 2 - 6, y0, xc + w // 2 + 6, y0 + 14], fill=GOLD, outline=INK, width=3)
    d.rectangle([xc - w // 2 - 4, y1 - 12, xc + w // 2 + 4, y1], fill=GOLD_SH, outline=INK, width=3)


def walls(d, x0, x1, wy0, wy1, w, door_col, windows, rows, oy, h, cols=True):
    d.rectangle([x0 + 10, wy0, x1 - 10, wy1], fill=MARBLE, outline=INK, width=6)
    d.rectangle([x0 + 10, wy0, x0 + 40, wy1], fill=MARBLE_LT)
    d.rectangle([x0 + 10, wy1 - 28, x1 - 10, wy1], fill=GOLD_SH, outline=INK, width=4)       # plinth
    d.line([x0 + 10, wy1 - 20, x1 - 10, wy1 - 20], fill=GOLD, width=4)
    for j in rows:                                                                            # storey band
        if j > rows[0]:
            yb = oy + j * C
            d.rectangle([x0 + 10, yb - 6, x1 - 10, yb + 6], fill=MARBLE_SH, outline=INK, width=2)
    pilaster(d, x0 + 26, wy0, wy1 - 28)
    pilaster(d, x1 - 26, wy0, wy1 - 28)
    if cols:
        for i in range(1, w):
            if i in (door_col, door_col + 1):
                continue
            pilaster(d, x0 + i * C, wy0, wy1 - 28)
    for j in rows:
        cy = oy + j * C + C // 2
        for i in range(w):
            cx = x0 + i * C + C // 2
            if j == h - 1 or (i == door_col and j >= h - 2):
                continue
            if i in windows or i == door_col:
                window(d, cx, cy)
    dcx = x0 + door_col * C + C // 2
    door(d, dcx, oy + (h - 2) * C + 44, wy1 - 4)


def cornice(d, x0, x1, y):
    """The eave: a gold cornice with dentils over a lit cyan frieze (y = the roof's bottom edge)."""
    d.rectangle([x0 - 4, y - 34, x1 + 4, y - 14], fill=MARBLE_LT, outline=INK, width=5)
    for x in range(x0 + 6, x1 - 4, 20):
        d.rectangle([x, y - 30, x + 9, y - 18], fill=MARBLE_SH)
    d.rectangle([x0 + 6, y - 14, x1 - 6, y], fill=GOLD, outline=INK, width=4)
    d.rectangle([x0 + 10, y - 9, x1 - 10, y - 5], fill=CYAN_LT)


def tile_roof(d, x0, x1, y0, y1):
    """A Roman terracotta roof of rows of half-round imbrex tiles running down the slope (repeats every 40 px),
    a gilded ridge with small antefixes at the top."""
    d.rectangle([x0, y0 + 18, x1, y1], fill=TERRA, outline=INK, width=5)
    for x in range(x0 + 20, x1, 40):
        d.rectangle([x - 9, y0 + 34, x + 9, y1 - 34], fill=TERRA_LT)
        d.line([x + 9, y0 + 34, x + 9, y1 - 34], fill=TERRA_SH, width=5)
        d.line([x - 11, y0 + 34, x - 11, y1 - 34], fill=INK, width=2)
    for y in range(y0 + 34 + 56, y1 - 40, 56):
        d.line([x0, y, x1, y], fill=TERRA_SH, width=3)
    d.rectangle([x0 - 4, y0 + 6, x1 + 4, y0 + 34], fill=GOLD, outline=INK, width=5)            # ridge
    d.line([x0, y0 + 14, x1, y0 + 14], fill=GOLD_LT, width=4)
    for x in range(x0 + 20, x1, 40):
        d.polygon([(x - 8, y0 + 6), (x, y0 - 6), (x + 8, y0 + 6)], fill=GOLD, outline=INK)


def ribbed_dome(d, x0, x1, y0, y1, fill, lt, sh, ribs=7, finial=True):
    """A dome over the roof rows: a half ellipse with bold gold ribs, a lit drum band, a finial with a cyan orb."""
    cx, rx, ry = (x0 + x1) / 2, (x1 - x0) / 2 - 24, (y1 - y0) - 40
    base = y1 - 34
    box = [cx - rx, base - ry, cx + rx, base + ry]
    d.pieslice(box, 180, 360, fill=fill, outline=INK, width=6)
    d.pieslice([cx - rx * 0.8, base - ry * 0.85, cx + rx * 0.2, base + ry * 0.85], 180, 270, fill=lt)
    d.pieslice([cx - rx * 0.1, base - ry * 0.9, cx + rx * 0.95, base + ry * 0.9], 290, 360, fill=sh)
    for k in range(1, ribs + 1):
        a = math.pi * k / (ribs + 1)
        bx = cx - rx * math.cos(a)
        pts = [(cx + (bx - cx) * math.sin(t * math.pi / 2), base - ry * math.cos(t * math.pi / 2))
               for t in [i / 12 for i in range(13)]]
        d.line(pts, fill=INK, width=14)
        d.line(pts, fill=GOLD, width=8)
    if finial:
        d.rectangle([cx - 10, base - ry - 30, cx + 10, base - ry + 4], fill=GOLD, outline=INK, width=4)
        d.ellipse([cx - 16, base - ry - 58, cx + 16, base - ry - 26], fill=CYAN, outline=INK, width=4)
        d.ellipse([cx - 8, base - ry - 52, cx, base - ry - 44], fill=CYAN_LT)
    d.rectangle([x0 + 6, base, x1 - 6, y1], fill=MARBLE_LT, outline=INK, width=5)                # drum
    d.rectangle([x0 + 10, base + 14, x1 - 10, base + 22], fill=CYAN)
    for x in range(int(x0) + 24, int(x1) - 10, 32):
        d.rectangle([x, base + 4, x + 8, base + 12], fill=GOLD)


def pediment(d, cx, base, half, rise):
    d.polygon([(cx - half, base), (cx, base - rise), (cx + half, base)], fill=MARBLE_LT, outline=INK, width=6)
    d.polygon([(cx - half + 26, base - 8), (cx, base - rise + 18), (cx + half - 26, base - 8)], fill=MARBLE_SH)
    d.ellipse([cx - 14, base - rise / 2 - 10, cx + 14, base - rise / 2 + 18], fill=GOLD, outline=INK, width=3)
    d.rectangle([cx - half, base, cx + half, base + 12], fill=GOLD, outline=INK, width=4)


def modular(w=5, h=5, roof_rows=2, door_col=2, windows=(1, 3)):
    """The modular townhouse: a terracotta roof that repeats across any width, a gold cornice and cyan frieze."""
    im, d, ox, oy = G.canvas(w, h)
    x0, x1 = ox, ox + w * C
    ry1 = oy + roof_rows * C
    tile_roof(d, x0, x1, oy, ry1 - 30)
    cornice(d, x0, x1, ry1)
    walls(d, x0, x1, ry1, oy + h * C, w, door_col, windows, list(range(roof_rows, h)), oy, h)
    return im


def villa(w=5, h=5, roof_rows=2, door_col=2, windows=(1, 3), dome="terra", portico=True):
    """A whole domed villa: a ribbed dome on a lit drum over the roof rows, a pedimented porch over the door."""
    im, d, ox, oy = G.canvas(w, h)
    x0, x1 = ox, ox + w * C
    ry1 = oy + roof_rows * C
    fill = {"terra": (TERRA, TERRA_LT, TERRA_SH), "marble": (MARBLE, MARBLE_LT, MARBLE_SH)}[dome]
    d.rectangle([x0, ry1 - 46, x1, ry1], fill=TERRA if dome == "marble" else MARBLE_SH)       # roof terrace edge
    ribbed_dome(d, x0 + 40, x1 - 40, oy, ry1 - 6, *fill)
    cornice(d, x0, x1, ry1)
    walls(d, x0, x1, ry1, oy + h * C, w, door_col, windows, list(range(roof_rows, h)), oy, h)
    if portico:
        dcx = x0 + door_col * C + C // 2
        top = oy + (h - 2) * C + 6
        pediment(d, dcx, top + 8, 104, 46)
        for xc in (dcx - 84, dcx + 84):
            pilaster(d, xc, top + 20, oy + h * C - 28, w=26)
    return im


def rotunda(w=4, h=5, roof_rows=2, door_col=2, windows=(1,)):
    """The inn: a round temple with a big gold-ribbed marble dome and a ring of columns."""
    im, d, ox, oy = G.canvas(w, h)
    x0, x1 = ox, ox + w * C
    ry1 = oy + roof_rows * C
    ribbed_dome(d, x0 + 4, x1 - 4, oy - 10, ry1 - 4, MARBLE, MARBLE_LT, MARBLE_SH, ribs=9)
    cornice(d, x0, x1, ry1)
    walls(d, x0, x1, ry1, oy + h * C, w, door_col, windows, list(range(roof_rows, h)), oy, h, cols=False)
    for i in range(1, w):
        if i in (door_col, door_col + 1):
            continue
        pilaster(d, x0 + i * C, ry1 + 6, oy + h * C - 28, w=26)
    dcx = x0 + door_col * C + C // 2
    for xc in (dcx - 84, dcx + 84):
        pilaster(d, xc, ry1 + 6, oy + h * C - 28, w=26)
    return im


def hall(w=8, h=5, roof_rows=2, door_col=4, windows=(1, 3, 5, 6)):
    """The elder's hall as one building: a pedimented temple front under a terracotta roof, a ribbed dome behind."""
    im, d, ox, oy = G.canvas(w, h)
    x0, x1 = ox, ox + w * C
    ry1 = oy + roof_rows * C
    tile_roof(d, x0, x1, oy + 30, ry1 - 30)
    ribbed_dome(d, x0 + 2.5 * C, x1 - 2.5 * C, oy - 40, oy + C + 10, TERRA, TERRA_LT, TERRA_SH)
    cornice(d, x0, x1, ry1)
    walls(d, x0, x1, ry1, oy + h * C, w, door_col, windows, list(range(roof_rows, h)), oy, h)
    dcx = x0 + door_col * C + C // 2
    pediment(d, dcx, ry1 + 10, 190, 80)
    return im
