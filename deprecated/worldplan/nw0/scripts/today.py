"""NW-0 scratch: today's world source (read only) -> act 1's template, keep masks and pins, by 3.6.2's rule
rel = p_today - (92, 111); world = CORNELIA_NW + rel."""
from pathlib import Path

import numpy as np
import yaml

REPO = Path("/Users/wlmmoor/personal/ff-game")
SRC = REPO / "assets-src" / "maps" / "overworld.yaml"
CORNELIA_TODAY = (92, 111)

_doc = None


def doc():
    global _doc
    if _doc is None:
        _doc = yaml.safe_load(SRC.read_text())
    return _doc


def ground():
    return doc()["ground"].rstrip("\n").split("\n")


def rel(p):
    return (p[0] - CORNELIA_TODAY[0], p[1] - CORNELIA_TODAY[1])


# act 1's template box (today's cells): the act-1 block without Pravoka's range strip (regenerated as W_east)
TPL_X0, TPL_X1, TPL_Y0, TPL_Y1 = 64, 137, 64, 145

# keep masks: today's chars are copied there (pins and stamps of 3.6.2), in today's cells
KEEP_RECTS = {
    "bridge": (88, 89, 99, 98),          # the strait, both stubs, the gate cells and the north shore
    "pravoka": (124, 95, 137, 105),      # shelf, headland, pass, cairn, icon, quay, channel rows
    "jetty": (90, 114, 94, 121),         # the jetty and the Aldi seed below it
}
KEEP_DISCS = {
    "cornelia": ((92, 109), 6.5),
    "temple": ((79, 102), 4.5),
    "matoya": ((74, 75), 2.5),
    "tomb": ((114, 107), 4.5),
    "boulder1": ((84, 111), 1.5), "boulder2": ((101, 105), 1.5), "boulder3": ((75, 115), 1.5),
}
STREAM = [(90, 110), (90, 114), (88, 116), (86, 117), (85, 119)]
# the east river and its tarn are the pinned river (today's r / lake cells, x 100-118, y 99-122) with a 2-cell buffer
EAST_RIVER_BOX = (100, 99, 118, 122)

ENTRANCES_A1 = ["cornelia", "cornelia_west", "cornelia_east", "cornelia_north", "castle", "north_shore", "temple",
                "a1_matoya", "a1_pravoka"]
BRIDGE_PATCH = [(93, 94), (94, 94), (93, 95), (94, 95), (93, 96), (94, 96)]
BRIDGE_GATE = (93, 96)
BRIDGE_FOOT = (93, 97)
JETTY = [(92, 118), (92, 119), (92, 120)]
ALDI_SEED = (92, 121)
PRAVOKA_DOCK = (132, 102)
PRAVOKA_ICON = [(x, y) for x in range(130, 133) for y in range(98, 101)]
CITY_ICON = [(x, y) for x in range(90, 95) for y in range(107, 111)]
TEMPLE_ICON = [(x, y) for x in range(78, 81) for y in range(101, 103)]
FOOTBRIDGE = [(109, 109), (110, 109)]
TOMB_END = (114, 108)
CHANNEL = (132, 92, 137, 110)        # x 132-137 stay Water on rows 92-110 (>= 6 cells)
# the sound's centre line (today's cells): the Aldi water between the peninsula and the mainland, west of the strait
SOUND_LINE = [(62, 95), (70, 95.5), (80, 95), (88, 94.6), (93, 94.8), (98, 93.5), (103, 92.5), (105, 92)]
SPINE = [(106.8, 91.5), (109, 95), (112, 98.6), (115.5, 101.5), (119, 104.5), (121, 107.6), (123.2, 110.4)]
# act 1's routed roads (2.4 rule 8): south gate -> bridge foot; -> the temple; -> the east footbridge -> TOMB_END
ROADS = [[(92, 111), (93, 97)], [(92, 111), (79, 103)], [(92, 111), (108, 109), (111, 109), TOMB_END]]


def entrances():
    return doc()["entrances"]


def transitions():
    return doc()["transitions"]


def act1_objects():
    """Today's objects inside the act-1 template box (translated by the caller)."""
    out = []
    for o in doc().get("objects") or []:
        if TPL_X0 <= o.get("x", -1) <= 141 and TPL_Y0 <= o.get("y", -1) <= TPL_Y1:
            out.append(o)
    return out


def template_masks():
    """(land, chars) of the act-1 template in today's cells; chars is the full 192x192 char array."""
    g = ground()
    h, w = len(g), len(g[0])
    chars = np.array([list(r) for r in g])
    land = np.zeros((h, w), bool)
    land[TPL_Y0:TPL_Y1 + 1, TPL_X0:TPL_X1 + 1] = chars[TPL_Y0:TPL_Y1 + 1, TPL_X0:TPL_X1 + 1] != "o"
    return land, chars


def keep_mask_today():
    """Boolean 192x192 of the cells whose chars are copied (today's cells)."""
    g = ground()
    h, w = len(g), len(g[0])
    yy, xx = np.mgrid[0:h, 0:w]
    m = np.zeros((h, w), bool)
    for x0, y0, x1, y1 in KEEP_RECTS.values():
        m[y0:y1 + 1, x0:x1 + 1] = True
    for (cx, cy), r in KEEP_DISCS.values():
        m |= np.hypot(xx - cx, yy - cy) <= r
    for (x0, y0), (x1, y1) in zip(STREAM, STREAM[1:]):
        for t in np.linspace(0, 1, 20):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            m |= np.hypot(xx - x, yy - y) <= 1.5
    chars = np.array([list(r) for r in g])
    x0, y0, x1, y1 = EAST_RIVER_BOX
    river = np.zeros((h, w), bool)
    river[y0:y1 + 1, x0:x1 + 1] = np.isin(chars[y0:y1 + 1, x0:x1 + 1], ["r", "≈", "="])
    buf = river.copy()
    for _ in range(2):
        buf = buf | np.roll(buf, 1, 0) | np.roll(buf, -1, 0) | np.roll(buf, 1, 1) | np.roll(buf, -1, 1)
    m |= buf
    return m
