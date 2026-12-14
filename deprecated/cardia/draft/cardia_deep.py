"""CD-P DRAFT (scratch, not the repo's): the layout of `cardia-deep`, the dragon great village under Cardia.
Writes /tmp/cd-p/maps/cardia-deep.yaml (common.MAPS redirected). The implementer ports this to
assets-src/tools/layouts/ordeal/cardia_deep.py (+ cardia_people.py)."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, "/Users/wlmmoor/personal/ff-game/assets-src/tools/layouts")
sys.path.insert(1, "/Users/wlmmoor/personal/ff-game/assets-src/tools")
import common  # noqa: E402
common.MAPS = Path("/tmp/cd-p/maps")
from common import Room  # noqa: E402
sys.path.insert(0, "/tmp/cd-p/draft")
from cardia_people import people  # noqa: E402

W, H = 72, 60
NOTE = ("Concept: one dragon-kin city carved in the basalt under the whole Cardia archipelago, every islet's cave a stair "
        "down into it, every road meeting in the Wyrmhall below Bahamut's Court.\n"
        "Distinct: five island stairs that all end under one roof, each through a short wild warren of roosting wyverns "
        "and a wing-shaped ward arch; a hatchery of ember nests beside a steaming spring channel; a sea grotto pool "
        "under the west islet; a court where the eldest receives the party before a throne carved as a seated dragon.\n"
        "Topology: one map, no floors: overworld (ord_bahamut, ord_isle_north, ord_isle_east, ord_isle_stack, "
        "ord_isle_west) -> five warrens -> Wyrmhall -> Court | Roost | Sanctum | Hatchery | Market | Gate hall | "
        "Grotto -> Hoard; every stair leads back to its own islet; no boss.")
r = Room("cardia-deep", "Cardia Deep", W, H)
g = r.g
# ── districts (inclusive rects) ──
D = {
    "court":    (42, 6, 67, 17),   # Bahamut's Court (throne, dais)
    "roost":    (12, 6, 34, 15),   # the Roost Galleries
    "hall":     (14, 23, 46, 34),  # the Wyrmhall (great hall, the crossroads)
    "sanctum":  (2, 21, 10, 32),   # the Elders' Sanctum
    "hatchery": (52, 24, 66, 37),  # the Hatchery (lava channel)
    "market":   (20, 39, 38, 48),  # the Ember Market
    "gatehall": (42, 39, 50, 47),  # the Sea Gate hall
    "grotto":   (2, 37, 16, 46),   # the Tide Grotto
    "hoard":    (2, 51, 10, 57),   # the Hoard Vaults
}
for x0, y0, x1, y1 in D.values():
    g.carve(x0, y0, x1, y1)
# links between districts (2 wide)
LINKS = [(44, 18, 46, 22),        # hall <-> court: the Processional
         (22, 16, 23, 22),        # roost <-> hall
         (11, 27, 13, 28),        # sanctum <-> hall
         (47, 28, 51, 29),        # hall <-> hatchery
         (29, 35, 30, 38),        # hall <-> market
         (39, 43, 41, 44),        # market <-> gate hall
         (44, 35, 45, 38),        # hall <-> gate hall
         (14, 35, 15, 36),        # hall <-> grotto
         (5, 47, 6, 50)]          # grotto <-> hoard
for x0, y0, x1, y1 in LINKS:
    g.carve(x0, y0, x1, y1)
# ── the five warrens: an island stair chamber and its tunnel (the wild part: encounters) ──
WARRENS = {   # entrance: (chamber rect, tunnel polyline, the overworld entrance). bahamut_gate FIRST: its stair's
    # transitions come first in the map, so NW2's wayOutSearch (worldRevalidate.ts) leaves a v4 save by Bahamut's isle
    "bahamut_gate": ((50, 52, 55, 55), [(48, 53), (46, 53), (46, 48)], "ord_bahamut"),
    "north": ((2, 6, 7, 8), [(4, 9), (4, 13), (10, 13)], "ord_isle_north"),
    "east": ((62, 42, 67, 44), [(60, 43), (56, 43), (56, 38)], "ord_isle_east"),
    "stack": ((27, 53, 32, 56), [(33, 54), (36, 54), (36, 49)], "ord_isle_stack"),
    "west": ((14, 52, 19, 55), [(12, 53), (11, 53)], "ord_isle_west"),
}
zone_rects = []
for name, ((x0, y0, x1, y1), line, _ow) in WARRENS.items():
    g.carve(x0, y0, x1, y1)
    cells = g.line(line, "-", 2)
    xs = [x for x, _ in cells] + [x0, x1]; ys = [y for _, y in cells] + [y0, y1]
    zone_rects.append([min(xs), min(ys), max(xs), max(ys)])
# set dressing on the ground
g.carve(50, 6, 59, 9, "+")                 # the dais's crimson cloth
g.rect(6, 40, 12, 43, "~")                 # the tide pool (sea water under the isle)
g.rect(58, 24, 59, 37, "~")                # the hatchery's lava channel (water char; material swap tested in the mock)
g.rect(58, 30, 59, 31, "=")                # its bridge
g.faces(2)
# ── stairs up to the islands ──
for name, ((x0, y0, x1, y1), _line, ow) in WARRENS.items():
    r.stairs_up(x0 + 2, y0 - 2, "overworld", ow)
ents = {name: [x0 + 2, y0] for name, ((x0, y0, _x1, _y1), _l, _o) in WARRENS.items()}
ents["court"] = [54, 11]                   # before the dais (a retired-save relocation target)
# ── set pieces (candidate theme cells; placeholders stand in on a real compile) ──
P = lambda n, w, h: [[f"{n}_{rr}_{c}" for c in range(w)] for rr in range(h)]  # noqa: E731
r.deco(P("drg_throne", 3, 3), 53, 4, on_wall=True, collide="alpha")
for x in (47, 62):
    r.deco(P("drg_statue_big", 2, 2), x, 7, collide="alpha")
for x in (44, 49, 60, 65):
    r.deco(P("drg_pillar", 1, 2), x, 12, fit=True)
for x0, y0, x1, y1, ax in [(44, 18, 46, 22, 44)]:
    pass
for x, y in ((18, 25), (26, 25), (34, 25), (42, 25), (18, 31), (26, 31), (34, 31), (42, 31)):
    r.deco(P("drg_pillar", 1, 2), x, y, fit=True)
for x in (28, 32):
    r.deco(P("drg_statue", 1, 2), x, 24)
for x, y in ((16, 28), (44, 28)):
    r.deco(P("drg_brazier", 1, 2), x, y, collide="alpha")
for x, y in ((53, 26), (62, 26), (53, 33), (62, 33)):
    r.deco(P("drg_nest", 2, 2), x, y, collide="alpha")
for x, y in ((14, 8), (19, 8), (24, 8), (29, 8)):
    r.deco(P("drg_perch", 1, 2), x, y, collide="alpha")
r.deco([["gold_heap"]], 4, 53); r.deco([["gold_heap"]], 8, 53); r.deco([["gold_heap"]], 6, 56)
for x in (22, 26, 30, 34):
    r.deco([["counter"]], x, 41) if False else None
# ward arches over the warren mouths (passage decos, 4 x 3, the 2-wide opening in the middle)
r.npcs += [{"id": "chest_grotto", "sprite": "chest", "x": 15, "y": 45, "chestItem": "diamond_armlet",
            "chestFlag": "CHEST_ORD_O_GROTTO", "dialog": ["You found a Diamond Armlet!"]}]
r.npcs += people()
r.transitions += []
FIGHTS = [{"groups": [{"id": "wyrm", "min": 1}], "weight": 2},
          {"groups": [{"id": "basilisk", "min": 1, "max": 2}], "weight": 3},
          {"groups": [{"id": "wyvern", "min": 1, "max": 2}], "weight": 2}]
r.write("Cardia Deep: the dragon great village under the Cardia isles (CD-P draft).\n" + NOTE,
        ents, kits=["castle", "interior", "temple", "town"],
        mats={"floor_stone": {"from": "ar_temple_rubble_cool", "shade": 0.85, "hue": 12, "sat": 0.8},
              "in_wall_face": {"from": "temple_wall_face", "shade": 0.7, "hue": 18, "sat": 0.7},
              "in_wall_top": {"from": "slate", "shade": 0.3}},
        trim=[200, 160, 70], quiet={"encounterRate": {"min": 999, "max": 999}, "encounters": []},
        script="ordeal/cardia_deep.py", legend="legend: W wall top  F wall face  - floor  + dais cloth  ~ water  = bridge",
        music="town", extra={"exit": {"map": "overworld", "entrance": "ord_bahamut"},
                             "battleBackgrounds": {"default": "cave"},
                             "encounterZones": [{"id": "ord_deep_warrens", "name": "Cardia Warrens", "rects": zone_rects,
                                                 "encounterRate": {"min": 24, "max": 36}, "encounters": FIGHTS}],
                             "no_static_chokepoints": True, "no_unreachable_walkable": True})
print(g.text())
print("warren rects", zone_rects)
