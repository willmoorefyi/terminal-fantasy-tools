"""NW-0 scratch: the 256x256 world spec. Every point is relative to Cornelia's south-gate arrival (east +x, south +y),
in new-world cells; act 1's own cells come from today's source (today.py) by 3.6.2's rule."""
from pathlib import Path

import yaml

import today

C = (146, 155)                      # CORNELIA_NW (the plan's "about (150, 156)"; fixed here so the margins are even)
S_STAR = 0.86
OFF = (C[0] - today.CORNELIA_TODAY[0], C[1] - today.CORNELIA_TODAY[1])      # act-1 translation, today -> NW


def W(p):
    return (C[0] + p[0], C[1] + p[1])


def A1(p):
    """Today's act-1 cell -> NW cell."""
    return (p[0] + OFF[0], p[1] + OFF[1])


def poly(pts):
    return [W(p) for p in pts]


# ── continents: (name, region, polygon, extra warp for fjords) ──
EXT_A1 = [(-47, -29), (-47, -36), (-41, -41), (-36, -47), (-28, -50), (-20, -47), (-12, -52), (-2, -50), (6, -54),
          (14, -50), (22, -53), (30, -47), (38, -49), (45, -45), (49, -41), (47, -34), (30, -31), (0, -31),
          (-30, -31), (-42, -27)]
CONTINENTS = [
    ("a1_ext", "a1", EXT_A1, 1.0),
    ("isthmus", "earth", [(-53, -31), (-45, -31), (-43, -22), (-45, -17), (-46, -12), (-44, -6), (-43, 2), (-44, 10),
                          (-42, 17), (-48, 21), (-53, 14), (-55, 6), (-54, -4), (-53, -10), (-54, -16), (-56, -24)], 0.0),
    ("melmond", "earth", [(-60, -13), (-66, -18), (-76, -16), (-86, -20), (-96, -16), (-104, -10), (-110, -2), (-108, 8),
                          (-102, 14), (-98, 24), (-90, 30), (-80, 34), (-72, 30), (-66, 24), (-62, 16), (-61, 8),
                          (-61, 0), (-61, -6)], 0.5),
    ("elfland", "elf", [(-52, 15), (-44, 16), (-38, 19), (-32, 25), (-24, 31), (-16, 36), (-8, 35), (0, 37), (8, 36),
                        (16, 34), (22, 34), (20, 42), (14, 50), (8, 58), (-2, 64), (-14, 70), (-28, 74), (-42, 77),
                        (-54, 74), (-62, 66), (-64, 54), (-61, 42), (-58, 32), (-55, 22)], 0.5),
    ("southeast", "fire", [(60, -40), (65, -44), (71, -40), (77, -30), (81, -16), (80, -2), (83, 12), (85, 26), (83, 40),
                           (80, 54), (72, 64), (60, 69), (46, 68), (34, 64), (24, 58), (18, 48), (19, 40), (26, 35),
                           (40, 33), (52, 30), (59, 24), (60, 10), (61, -8), (60, -24)], 1.0),
    ("onrac", "water", [(-110, -128), (-98, -136), (-84, -138), (-70, -132), (-62, -122), (-62, -110), (-66, -100),
                        (-68, -94), (-71, -90), (-73, -82), (-80, -73), (-92, -70), (-104, -74), (-114, -80),
                        (-122, -92), (-124, -106), (-120, -120)], 1.6),
    ("citadel", "ordeal", [(-46, -84), (-44, -98), (-36, -112), (-22, -122), (-6, -126), (10, -122), (16, -114),
                           (6, -110), (-8, -112), (-14, -104), (-16, -96), (-22, -86), (-34, -80)], 1.2),
    ("gaia", "wind", [(20, -102), (22, -114), (32, -124), (46, -130), (62, -134), (76, -130), (86, -120), (88, -106),
                      (82, -96), (84, -86), (82, -74), (76, -67), (68, -69), (66, -80), (70, -90), (62, -94), (52, -86),
                      (40, -80), (28, -82), (20, -90)], 1.4),
]

# ── wall lines (forced land, mountain) and barrier ridges ──
WALLS = {
    "W_west": [(-44, -31), (-47, -28), (-50, -24)],
    "W_isthmus": [(-50, -24), (-49.5, -16), (-49, -6), (-48.5, 4), (-48, 12)],
    "W_arm": [(-49, 10), (-48, 19), (-42, 24), (-34, 28)],
    "W_south": [(12, 39), (18, 35.5), (24, 37.5)],
    "W_east": [(48, -42), (51, -36), (48.5, -30), (51, -24), (48.5, -18), (51.5, -12), (49, -6), (51.5, 0), (49, 6),
               (51.5, 12), (49, 18), (50.5, 24), (45, 30), (34, 35), (24, 36)],
}
BARRIER_RIDGES = {
    "western_range": [(-86, -22), (-81, -12), (-84, -4), (-82, 3), (-79, 10), (-83, 18), (-80, 27), (-84, 37)],
    "crescent_ring": [(45, 29), (52, 31), (58, 32), (64, 32.5), (71, 32), (76, 27), (79, 18), (84, 10), (92, 6)],
}
SPINE_TODAY = today.SPINE
CANAL_ROWS = (-15, -14, -13)
CANAL_X = (-53, -46)                   # the patch cells x range (inclusive), on the saddle
PASSES = [(-49.5, -14, 4.0)]            # the canal saddle on the hogback
# ridges: (polyline, height, width)
RIDGES = [
    ([(-36, -44), (-24, -46), (-12, -44)], 0.8, 2.6),          # mainland: the north-west downs
    ([(8, -48), (20, -47), (30, -42), (38, -40)], 0.85, 2.8),   # mainland: the north-east ridge
    ([(-90, -132), (-88, -116), (-86, -100), (-89, -84)], 1.1, 3.8),   # Onrac's spine
    ([(-114, -96), (-106, -84)], 0.6, 2.5),
    ([(-42, -92), (-36, -106), (-20, -118), (-2, -121), (8, -118)], 1.05, 3.0),   # the Citadel's arc spine
    ([(26, -96), (30, -112), (46, -124), (64, -126), (80, -114), (82, -100)], 1.0, 3.6),   # Gaia's north ring
    ([(42, -86), (56, -92), (66, -100)], 0.9, 3.0),             # the Mirage's south ring
    ([(78, -92), (78, -78)], 0.9, 2.4),                         # Lufenia's mesa cliffs
    ([(-100, -8), (-94, 6)], 0.6, 2.4),
    ([(-36, 44), (-20, 50), (-4, 50)], 0.55, 2.5),              # Elfland's low fells
    ([(6, 42), (12, 50)], 0.7, 2.6),
    ([(62, -30), (70, -18), (74, -4)], 0.8, 3.0),               # the south-east's north hills
    ([(64, 46), (72, 56)], 0.6, 2.4),
    ([(50, -30), (54, -28)], 0.8, 1.6), ([(51, -6), (54.5, -3)], 0.8, 1.6), ([(50, 18), (54, 20)], 0.8, 1.6),  # spurs
]
TOWNS = {"cornelia", "a1_pravoka", "elf_elfheim", "ert_melmond", "fir_crescent", "wat_onrac", "wnd_gaia", "wnd_lufenia"}
DOCK_LINKS = {"elf_port", "ert_dwarf", "ert_melmond", "fir_crescent"}
CONES = [((28, 46), 1.25, 4.5)]          # Gurgu's cone (the volcanic arc's peak)

# ── sea forces: (polyline, radius) ──
SEA_LINES = [
    ([(56.5, -52), (56.5, -30), (56, -10), (56.5, 10), (56, 27)], 2.8),     # the outer fjord (ocean)
    ([(-140, -60), (-100, -61), (-60, -59), (-20, -60), (20, -60), (60, -58), (110, -59)], 3.2),   # the north sea
    ([(-56.5, -24), (-57, 0), (-57.5, 10), (-61, 22), (-66, 34), (-74, 44)], 1.6),   # Melmond's strait
    ([(-57.5, -14), (-54.5, -14)], 1.7), ([(-44.5, -14), (-41.5, -14)], 1.7),  # the canal's two mouths
]
# the Aldi's open water (forced sea outside act 1's template land; walls and kept cells win)
ALDI = [(-42, -26), (-30, -28), (-27, -22), (-27, -12), (-26, 0), (-20, 12), (0, 12), (16, 8), (20, -2), (32, -4),
        (36, -16), (39, -20), (46, -20), (46, 30), (36, 31), (22, 32), (8, 31), (-6, 30), (-8, 34), (-15, 34),
        (-18, 30), (-30, 25), (-38, 19), (-43, 10), (-43, 0), (-43, -14)]
SEA_DISCS = [((-66, -83), 4.5)]          # the Sea Shrine bay

LAKES = [((67, 22), 5.0)]               # Crescent Lake (in the caldera)
ROUTES = {                              # pinned canoe routes (rel)
    "R-ice": [(64, 26), (61, 31), (55, 34.5), (48, 33.5), (42, 36.5), (40, 38)],
    "R-volcano": [(70, 26), (72, 33), (68, 44), (58, 56), (44, 58), (34, 52), (32, 50)],
    "R-waterfall": [(-76, -118), (-75, -110), (-74, -100), (-72, -92), (-69, -86)],
}

# ── islands: (centre, radius, count, seed) ──
ISLES = [
    ((10, -73), 13, 7, 101),            # Cardia (around Bahamut's isle)
    ((-36, 2), 3, 1, 102), ((-6, 23), 3, 1, 103),   # the Aldi islets
    ((-118, 8), 10, 4, 104),            # off Sarda's coast
    ((-98, -46), 16, 9, 105),           # the Sunken isles (the second archipelago, look only)
    ((-22, 88), 12, 4, 106), ((94, 30), 9, 4, 107), ((98, -126), 7, 3, 108), ((-40, -64), 7, 3, 109),
]
CLIMATE = {
    "arid": [((-103, -100), 16), ((40, -100), 18), ((64, 56), 12), ((48, 51), 8), ((-70, 18), 10)],
    "wet": [((-46, 64), 12), ((-98, 4), 9)],
    "mild": [((2, -6), 26)],             # Cornelia's open fields (act 1's look: grass with stands of forest)
}
COLD_Y = 62          # world row: cold from about here north (2.4 rule 5)

# ── sites: NW anchors (CORNELIA_NW + s* x ref, act 1 by its pins) and the non-anchor entrances ──
ANCHORS = yaml.safe_load((today.REPO / "assets/data/world-anchors.yaml").read_text())
MOVES = {"ert_melmond": (-2, 0), "fir_crescent": (2, 0)}   # inside the anchors' +-2 window
EXTRA_REL = {"ert_giant_west": (-85, 3), "ord_meadow": (-21, -95), "ord_isle_hermit": (0, -82),
             "ord_isle_north": (11, -86), "ord_isle_east": (27, -66), "ord_isle_stack": (20, -79),
             "ord_isle_west": (-2, -64)}
DOCKS = {"a1_pravoka": None, "elf_port": (-12, 33), "ert_dwarf": (-42, -3), "ert_melmond": (-60, 3),
         "fir_crescent": (58, 17)}
DOCK_BASIN = {"a1_pravoka": "aldi", "elf_port": "aldi", "ert_dwarf": "aldi", "ert_melmond": "ocean",
              "fir_crescent": "ocean"}
NORTH_ANCHORS = ["ord_citadel", "ord_bahamut", "wat_onrac", "wat_waterfall", "wat_caravan", "wnd_gaia", "wnd_mirage",
                 "wnd_lufenia"]


def sites():
    """{entrance: (x, y)} in NW cells."""
    out = {}
    for name, p in today.entrances().items():
        if name in today.ENTRANCES_A1:
            out[name] = A1(p)
    for a in ANCHORS["anchors"]:
        e = a["entrance"]
        if e in out:
            continue
        dx, dy = MOVES.get(e, (0, 0))
        out[e] = (round(C[0] + S_STAR * a["ref"][0]) + dx, round(C[1] + S_STAR * a["ref"][1]) + dy)
    for e, r in EXTRA_REL.items():
        out[e] = W(r)
    return out


def door_offsets():
    """Each entrance's door cell offset, from today's transitions (the door is the transition cell)."""
    ents = today.entrances()
    best = {}
    for t in today.transitions():
        for name, (x, y) in ents.items():
            d = abs(t["x"] - x) + abs(t["y"] - y)
            if d <= 1 and (name not in best or d < best[name][0]):
                best[name] = (d, (t["x"] - x, t["y"] - y), t["targetMap"])
    return {k: (v[1], v[2]) for k, v in best.items()}


def corridors():
    """Walking corridors (2.4 rule 4b) between the S0-S14 walk ends, as NW polylines."""
    s = sites()
    a = lambda p: A1(p)  # noqa: E731
    return {
        "a1_bridge": [s["cornelia"], a(today.BRIDGE_FOOT)],
        "a1_temple": [s["cornelia"], a((86, 106)), s["temple"]],
        "a1_pravoka": [s["north_shore"], a((101, 89)), a((116, 88)), a((124, 93)), a((126, 97)), s["a1_pravoka"]],
        "a1_matoya": [s["north_shore"], a((88, 86)), a((80, 80)), s["a1_matoya"]],
        "elf_port": [W(DOCKS["elf_port"]), W((-12, 36)), s["elf_elfheim"]],
        "elf_keep": [s["elf_elfheim"], W((-26, 38)), W((-36, 30)), s["elf_keep"]],
        "elf_marsh": [s["elf_elfheim"], W((-24, 50)), W((-38, 60)), s["elf_marsh"]],
        "ert_dwarf": [W(DOCKS["ert_dwarf"]), s["ert_dwarf"]],
        "ert_melmond": [W(DOCKS["ert_melmond"]), s["ert_melmond"]],
        "ert_cave": [s["ert_melmond"], W((-70, 10)), W((-75, 17)), s["ert_earth_cave"]],
        "ert_giant": [s["ert_melmond"], W((-72, 4)), s["ert_giant"]],
        "ert_sarda": [s["ert_giant_west"], s["ert_sarda"]],
        "fir_crescent": [W(DOCKS["fir_crescent"]), s["fir_crescent"]],
    }



PRESETS = {
    "A_calm":    dict(warp=9, swarp=3.0, coast=9, mid=8, detail=12, finger=6, fjord=3.0, grow=6.5, isles=0.7, a1=0.25),
    "B_classic": dict(warp=12, swarp=6.0, coast=12, mid=14, detail=22, finger=14, fjord=9.0, grow=6.5, isles=1.0, a1=0.35),
    "C_rugged":  dict(warp=15, swarp=8.0, coast=15, mid=18, detail=30, finger=20, fjord=14.0, grow=6.5, isles=1.4, a1=0.45),
}
SEED = 1987
OUT = Path.home() / "temp/ff-game/worldplan/nw0"
