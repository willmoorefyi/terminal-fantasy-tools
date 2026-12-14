"""AR-W: cut every town's candidates and build its mock-up (scratch; offline, reads the render cache copies in
~/temp/ff-game/ar/towns/<town>/raw/, writes only under ~/temp/ff-game/ar/towns/).

    python3 -I /tmp/ar-w/build_towns.py [town ...]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, "/tmp/ar-w")
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import argen as A  # noqa: E402
import cut as K  # noqa: E402
import mock as M  # noqa: E402

BM = M.BM
T = 48
OUT = A.OUT

# theme spec: house render, the wall tints (hue, sat, val on the wall colour only), the inn render, set pieces
# (render, name, cells w x h, cut kwargs), props sheets (render, [(name, cells)] left to right), the mock box
SPEC = {
    "cornelia": dict(theme="cor_timber", house="cor_house", inn="cor_inn",
                     tints={"cor_timber_ochre": (-14, 1.6, 0.95), "cor_timber_rose": (-30, 1.3, 0.97)},
                     pieces=[("cor_hall2", "cor_hall", (4, 4), {})],
                     props=[("cor_props", [("cor_well", (2, 2)), ("cor_haycart", (2, 2)), ("cor_shed", (2, 2)),
                                           ("cor_board", (2, 1))])],
                     box=(10, 50, 52, 66), near=[(27, 63), (8, 56), (30, 52), (40, 63)]),
    "pravoka": dict(theme="pra_tar", house="pra_house", prefabs=[("pra_house2", "pra_house_a")], inn="pra_inn",
                    tints={"pra_tar_drift": (0, 0.6, 1.6), "pra_tar_red": (-10, 1.4, 1.25)},
                    pieces=[("pra_tavern", "pra_tavern", (5, 4), {})],
                    swap={"pirates_den": "pra_tavern"},
                    props=[("pra_stalls", [("pra_stall", (2, 2)), ("pra_crane", (1, 2)), ("pra_cargo", (2, 1))])],
                    box=(0, 17, 34, 36), near=[(14, 27), (29, 33), (13, 23)]),
    "elfheim": dict(theme="elf_moon", house="elf_house", inn="elf_inn",
                    tints={"elf_moon_jade": (60, 2.0, 0.95), "elf_moon_lilac": (-60, 2.0, 1.0)},
                    pieces=[("elf_tree", "elf_tree", (3, 4), {})],
                    props=[("elf_props", [("elf_lamp", (1, 2)), ("elf_pool", (2, 1))]),
                           ("elf_props2", [("elf_moongate", (2, 2)), ("elf_shrine", (2, 2))])],
                    box=(5, 16, 46, 42), near=[(24, 27), (10, 25), (30, 40), (37, 26), (22, 38)]),
    "melmond": dict(theme="mel_siege", house="mel_house2",
                    patch={"wall_up_window": ("mel_inn", 2, 2), "wall_up2_window": ("mel_inn", 2, 2)}, inn="mel_inn",
                    tints={"mel_siege_ash": (0, 0.3, 1.2), "mel_siege_rot": (10, 1.1, 0.8)},
                    pieces=[("mel_barricade", "mel_barricade", (3, 2), {})],
                    props=[("mel_props", [("mel_cross", (1, 1)), ("mel_stone", (1, 1)), ("mel_brazier", (1, 1))])],
                    soft=("grass", "dirt"), box=(2, 4, 44, 33), near=[(24, 20), (40, 30), (8, 33), (10, 34), (26, 12)]),
    "crescent": dict(theme="cre_venice", house="cre_house_i2", inn="cre_inn",
                     tints={"cre_venice_ochre": (25, 1.6, 1.05), "cre_venice_sienna": (8, 1.4, 0.9)},
                     pieces=[("cre_bridge2", "cre_bridge", (3, 2), {})],
                     props=[("cre_gondola", [("cre_gondola", (2, 2)), ("cre_gondola2", (1, 2)), ("cre_wellhead", (1, 2))])],
                     water=[("cre_gondola", (6, 10)), ("cre_gondola2", (35, 24)), ("cre_gondola", (16, 24))],
                     canals=True, box=(0, 2, 47, 27), near=[(27, 16), (5, 31)]),
    "lufenia": dict(theme="luf_marble", house="luf_house", inn="luf_inn",
                    tints={"luf_marble_azure": (200, 0.4, 0.97)},
                    pieces=[("luf_forum", "luf_forum", (2, 3), {})],
                    props=[("luf_props", [("luf_pylon", (1, 2))]),
                           ("luf_props2", [("luf_legionary", (1, 2)), ("luf_aqueduct", (3, 2))])],
                    box=(0, 0, 35, 31), near=[(17, 16), (12, 18), (23, 18), (17, 27)]),
    "onrac": dict(theme="onr_coral", house="onr_house", inn="onr_inn", proposal=True,
                  tints={"onr_coral_pink": (-20, 3.0, 0.97), "onr_coral_sea": (150, 2.0, 0.95)},
                  pieces=[],
                  props=[("onr_props", [("onr_netrack", (1, 2)), ("onr_shells", (1, 1)), ("onr_lantern", (1, 2))])],
                  box=(0, 4, 48, 30), near=[(22, 16), (8, 24), (36, 24)]),
    "gaia": dict(theme="gai_turf", house="gai_house", inn="gai_inn", proposal=True,
                 tints={"gai_turf_slate": (200, 0.6, 0.9), "gai_turf_sand": (25, 1.4, 1.1)},
                 pieces=[],
                 props=[("gai_props", [("gai_kite", (2, 3)), ("gai_shrine", (1, 2)), ("gai_glass", (1, 2))])],
                 box=(2, 12, 48, 42), near=[(15, 22), (33, 22), (28, 32)]),
}


def raw(town: str, rid: str) -> Image.Image:
    return Image.open(OUT / town / "raw" / f"{rid}.png")


def tint(cells: dict, theme: str, new: str, hsv: tuple) -> dict:
    """Wall-colour variants: only the pixels near the wall's own colour (the median of wall_lo_plain) are
    recoloured, so windows, doors and trims keep theirs."""
    ref = np.asarray(cells[f"wall_lo_plain@{theme}"])
    a = ref[..., 3] > 0
    med = np.median(ref[a][:, :3], 0)
    out = {}
    for n, im in cells.items():
        if not n.startswith(("wall_", )):
            continue
        arr = np.asarray(im).copy()
        near = (np.abs(arr[..., :3].astype(int) - med).sum(-1) < 90) & (arr[..., 3] > 0)
        rec = np.asarray(BM._recolor(im, *hsv))
        arr[near] = rec[near]
        arr[..., :3] = K.snap15(arr[..., :3].astype(np.float32))
        out[n.replace(f"@{theme}", f"@{new}")] = Image.fromarray(arr)
    for n in ("wall_door_top", "wall_door_bottom"):
        out[f"{n}@{new}"] = cells[f"{n}@{theme}"]
    return out


def prefab_cells(img: Image.Image, name: str) -> dict:
    w, h = img.width // T, img.height // T
    return {f"{name}_{r}_{c}": img.crop((c * T, r * T, (c + 1) * T, (r + 1) * T)) for r in range(h) for c in range(w)}


def deco_parts(name: str, w: int, h: int) -> list:
    return [[f"{name}_{r}_{c}" for c in range(w)] for r in range(h)]


def free_spot(src: dict, w: int, h: int, near, taken: set, water: bool = False, soft=("grass",)):
    grid = BM.parse_ground(src["ground"])
    H, W = len(grid), len(grid[0])
    own = set(taken)
    for o in src["objects"]:
        own |= set(BM.footprint(o))
    ok = (lambda m: m in ("water",)) if water else (lambda m: m in soft)
    best = None
    for y in range(1, H - h - 1):
        for x in range(1, W - w - 1):
            cells = [(x + i, y + j) for j in range(h) for i in range(w)]
            if any(c in own or not ok(grid[c[1]][c[0]]) for c in cells):
                continue
            ring = [(x + i, y + j) for j in range(-1, h + 1) for i in range(-1, w + 1)]
            if any(c in own for c in ring) and not water:
                continue
            d = abs(x - near[0]) + abs(y - near[1])
            if best is None or d < best[0]:
                best = (d, x, y)
    return best[1:] if best else None


def canals(src: dict) -> dict:
    """Crescent's terrace rock bands (rows 10-11, 24-25) become canals; the stairs through them become bridges."""
    g = src["ground"].split("\n")
    for y in (10, 11, 24, 25):
        row = list(g[y])
        for x in range(2, 45):
            row[x] = "~" if row[x] == "m" else "=" if row[x] == ":" else row[x]
        g[y] = "".join(row)
    src["ground"] = "\n".join(g)
    return src


def build(town: str) -> dict:
    sp = SPEC[town]
    d = OUT / town
    (d / "cut").mkdir(parents=True, exist_ok=True)
    theme = sp["theme"]
    report = {"town": town, "theme": theme, "proposal": bool(sp.get("proposal")), "candidates": {}}
    # house modules
    hkw = A.REQ[sp["house"]][2][1]
    house = K.module(raw(town, sp["house"]), hkw)
    house.save(d / "cut" / f"{theme}_house_5x5.png"); K.x2(house).save(d / "cut" / f"{theme}_house_5x5_x2.png")
    K.x2(K.one_storey(house)).save(d / "cut" / f"{theme}_house_5x4_x2.png")
    cells = K.cells_of(house, theme)
    for new, hsv in sp["tints"].items():
        cells.update(tint(cells, theme, new, hsv))
    report["candidates"][sp["house"]] = f"house modules @{theme} (+ tints {', '.join(sp['tints'])})"
    for cname, (rid, col, row) in (sp.get("patch") or {}).items():       # a cell taken from another render
        src_im = K.module(raw(town, rid), A.REQ[rid][2][1])
        cells[f"{cname}@{theme}"] = src_im.crop((col * T, row * T, (col + 1) * T, (row + 1) * T))
    if sp.get("patch"):
        for new, hsv in sp["tints"].items():
            cells.update(tint(cells, theme, new, hsv))
    hpref = {}
    for rid, name in sp.get("prefabs") or []:                          # whole-house prefabs (5x5 and 5x4)
        im = K.module(raw(town, rid), A.REQ[rid][2][1])
        K.x2(im).save(d / "cut" / f"{name}_5x5_x2.png")
        cells.update(prefab_cells(im, f"{name}5")); cells.update(prefab_cells(K.one_storey(im), f"{name}4"))
        hpref[name] = im
        report["candidates"][rid] = f"house prefabs {name}5 (5x5), {name}4 (5x4)"
    # the inn prefab
    ikw = A.REQ[sp["inn"]][2][1]
    inn = K.module(raw(town, sp["inn"]), ikw)
    K.x2(inn).save(d / "cut" / f"inn_{theme}_x2.png")
    cells.update(prefab_cells(inn, f"inn_{theme}"))
    report["candidates"][sp["inn"]] = f"inn prefab inn_{theme} (4x5)"
    pieces = {}
    for rid, name, size, ck in sp["pieces"]:
        im = K.sprite(raw(town, rid), size, ck)
        im.save(d / "cut" / f"{name}.png"); K.x2(im).save(d / "cut" / f"{name}_x2.png")
        cells.update(prefab_cells(im, name)); pieces[name] = size
        report["candidates"][rid] = f"set piece {name} {size[0]}x{size[1]}"
    for rid, items in sp["props"]:
        figs = K.split(raw(town, rid), len(items))
        for (name, size), fig in zip(items, figs):
            im = K.sprite(fig, size)
            im.save(d / "cut" / f"{name}.png"); K.x2(im).save(d / "cut" / f"{name}_x2.png")
            cells.update(prefab_cells(im, name)); pieces[name] = size
        report["candidates"][rid] = "props " + ", ".join(f"{n} {s[0]}x{s[1]}" for n, s in items[:len(figs)])
    # kit sheet (the cells in rows of 8, a json listing them in the kit format)
    names = sorted(cells)
    cols = 8
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * T, rows * T))
    grid = [[None] * cols for _ in range(rows)]
    for i, n in enumerate(names):
        sheet.paste(cells[n], ((i % cols) * T, (i // cols) * T)); grid[i // cols][i % cols] = n
    sheet.save(d / f"theme_{town}.png")
    (d / f"theme_{town}.json").write_text(json.dumps({"kit": "town", "sheet": f"theme_{town}", "backend": "bedrock",
                                                      "candidate": True, "tile": T, "cells": grid}, indent=1))
    # mock-up
    src = M.source(town)
    s = M.themed(src, theme)
    hs = [o for o in s["objects"] if o["type"] == "house"]
    tints = [theme, *sp["tints"]]
    for i, o in enumerate(hs):
        o["wall"] = tints[i % len(tints)]
    for i, o in enumerate(hs):
        if hpref and i % 2 == 1 and o.get("w") == 5:
            name = list(hpref)[(i // 2) % len(hpref)]
            o.update({"type": "prefab", "prefab": f"{name}{o['h']}", "ridge_rows": 1})
            for k in ("roof", "wall", "storeys", "windows", "chimney"):
                o.pop(k, None)
    for o in s["objects"]:
        if o["type"] == "prefab" and o.get("prefab") == "inn":
            o["prefab"] = f"inn_{theme}"
    for hname, pf in (sp.get("swap") or {}).items():
        for o in s["objects"]:
            if o.get("name") == hname:
                w, h = pieces[pf]
                o.update({"type": "prefab", "prefab": pf, "w": w, "h": h, "ridge_rows": 1})
                for k in ("roof", "wall", "storeys", "windows", "chimney"):
                    o.pop(k, None)
    if sp.get("canals"):
        s = canals(s)
    taken: set = set()
    placed = []
    todo = [(n, sz) for n, sz in pieces.items() if n not in (sp.get("swap") or {}).values()
            and n not in [w[0] for w in sp.get("water", [])] and not n.startswith("cre_bridge")]
    for (n, (w, h)), near in zip(todo, sp["near"] + [sp["near"][0]] * 9):
        spot = free_spot(s, w, h, near, taken, soft=sp.get("soft", ("grass",)))
        if spot:
            s["objects"].append({"type": "deco", "parts": deco_parts(n, w, h), "x": spot[0], "y": spot[1],
                                 "collide": "alpha"})
            taken |= {(spot[0] + i, spot[1] + j) for j in range(-1, h + 1) for i in range(-1, w + 1)}
            placed.append((n, spot))
    for n, near in sp.get("water", []):
        w, h = pieces[n]
        spot = free_spot(s, w, h, near, taken, water=True)
        if spot:
            s["objects"].append({"type": "deco", "parts": deco_parts(n, w, h), "x": spot[0], "y": spot[1],
                                 "on_water": True})
            taken |= {(spot[0] + i, spot[1] + j) for j in range(h) for i in range(w)}
            placed.append((n, spot))
    report["placed"] = placed
    a = M.render(src)
    try:
        b = M.render(s, cells); report["validate"] = "OK (the themed mock compiles and passes the map checks)"
    except BM.MapError as e:
        report["validate"] = f"map checks: {str(e)[:400]}"
        orig = BM.validate; BM.validate = lambda *_: None
        try:
            b = M.render(s, cells)
        finally:
            BM.validate = orig
    M.side_by_side(a, b, sp["box"], d / f"mock_{town}.png", labels=("today", f"themed: {theme}"
                                                                     + (" (PROPOSAL)" if sp.get("proposal") else "")))
    M.side_by_side(a, b, sp["box"], d / f"mock_{town}_small.png", scale=0.5,
                   labels=("today", f"themed: {theme}" + (" (PROPOSAL)" if sp.get("proposal") else "")))
    (d / "report.json").write_text(json.dumps(report, indent=1))
    return report


if __name__ == "__main__":
    for t in sys.argv[1:] or list(SPEC):
        r = build(t)
        print(t, r["validate"][:200], r["placed"])
