"""NW-0 scratch: the 3.8 checks that run offline on the flat map (basins, docks, walls, barriers, routes, north,
landings, straits, prewalk, act 1's promises, the act-1 walk table, detours)."""
import fnmatch

import numpy as np
import yaml

import spec
import today
from compose import REGIONS
from geom import bfs_dist, components, flood
from noise import N

BLOCK = ["o", "m", "r", "≈"]


def with_patches(g, meta, bridge=True, canal=True):
    h = g.copy()
    if bridge:
        for x, y in meta["bridge"]:
            h[y, x] = "="
    else:
        for x, y in meta["bridge"][:4]:          # the two gap rows stay open water
            h[y, x] = "o"
    if canal:
        for x, y in meta["canal"]:
            h[y, x] = "o"
    return h


def walk(h):
    return ~np.isin(h, BLOCK)


def canoe(h):
    return walk(h) | np.isin(h, ["r", "≈"])


def basins(g, meta):
    out = {}
    off = with_patches(g, meta, False, False)
    lab, sz = components(off == "o")
    ax, ay = spec.A1(today.ALDI_SEED)
    a, o = lab[ay, ax], lab[2, 2]
    stray = int(((off == "o") & (lab != a) & (lab != o)).sum())
    on = with_patches(g, meta, True, True)
    lab2, _ = components(on == "o")
    joined = lab2[ay, ax] == lab2[2, 2]
    docks_ok = []
    off = with_patches(g, meta, True, False)
    lab, _ = components(off == "o")
    a, o = lab[ay, ax], lab[2, 2]
    for d in meta["docks"]:
        want = a if d["basin"] == "aldi" else o
        docks_ok.append((d["id"], bool(lab[d["y"], d["x"]] == want and off[d["y"], d["x"]] == "o")))
    ok = a != o and a > 0 and stray == 0 and joined and all(v for _, v in docks_ok)
    out.update(ok=bool(ok), aldi_cells=int(sz[a]), ocean_cells=int(sz[o]), disjoint=bool(a != o), stray_water=stray,
               canal_joins=bool(joined), docks=docks_ok)
    return out


def docks(g, meta):
    h = with_patches(g, meta)
    w = walk(h)
    bad = []
    for d in meta["docks"]:
        x, y = d["x"], d["y"]
        if h[y, x] != "o" or not any(w[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            bad.append(d["id"])
    return {"ok": not bad, "bad": bad}


def walls(g, meta):
    off = with_patches(g, meta, False, False)
    res = {}
    import shape  # noqa: F401
    for name, m in meta["wall_masks"].items():
        res[name] = int(np.isin(off[m], ["o", "r", "≈"]).sum())
    return {"ok": all(v == 0 for v in res.values()), "water_cells_in_wall_core_3wide": res}


def joined(pass_mask, a, b):
    return bool(flood(pass_mask, [a])[b[1], b[0]])


def barriers(g, meta):
    S = meta["entrances"]
    on = with_patches(g, meta)
    off = with_patches(g, meta, bridge=False)
    r = {}
    r["spine_foot_bridge_off"] = joined(walk(off), S["cornelia"], S["a1_pravoka"])
    r["spine_foot_bridge_on"] = joined(walk(on), S["cornelia"], S["a1_pravoka"])
    r["spine_canoe_bridge_off"] = joined(canoe(off), S["cornelia"], S["a1_pravoka"])
    gw = S["ert_giant_west"]
    r["western_range_foot"] = joined(walk(on), S["ert_melmond"], S["ert_sarda"])
    r["western_range_canoe"] = joined(canoe(on), S["ert_melmond"], S["ert_sarda"])
    r["giant_west_to_sarda_foot"] = joined(walk(on), gw, S["ert_sarda"])
    r["crescent_ring_foot"] = any(joined(walk(on), S["fir_crescent"], S[k]) for k in ("fir_volcano", "fir_ice", "fir_desert"))
    r["crescent_ring_canoe"] = any(joined(canoe(on), S["fir_crescent"], S[k]) for k in ("fir_volcano", "fir_ice", "fir_desert"))
    ok = (not r["spine_foot_bridge_off"] and r["spine_foot_bridge_on"] and not r["spine_canoe_bridge_off"]
          and not r["western_range_foot"] and not r["western_range_canoe"] and r["giant_west_to_sarda_foot"]
          and not r["crescent_ring_foot"])
    return {"ok": ok, **r}


def routes(g, meta):
    res = {}
    for name, cells in meta["routes"].items():
        m = np.isin(g, ["r", "≈"])
        a, b = cells[0], cells[-1]
        conn = joined(m, a, b)
        fords = sum(1 for x, y in cells if g[y, x] == "=")
        res[name] = {"connected": conn, "ford_cells": fords}
    return {"ok": all(v["connected"] and not v["ford_cells"] for v in res.values()), **res}


def north(g, meta):
    h = with_patches(g, meta)
    lab, sz = components(canoe(h))
    reg = meta["region"]
    nset = [REGIONS.index(r) for r in ("water", "ordeal", "wind")]
    isn = np.isin(reg, nset)
    bad = []
    for k in np.unique(lab[isn & (lab > 0)]):
        comp = lab == k
        mixed = int((comp & ~isn).sum())
        if mixed:
            bad.append((int(k), int(sz[k]), mixed))
    dock_north = [d["id"] for d in meta["docks"] if any(
        isn[d["y"] + dy, d["x"] + dx] and canoe(h)[d["y"] + dy, d["x"] + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    return {"ok": not bad and not dock_north, "mixed_components": bad[:6], "north_docks": dock_north}


def landings(g, meta):
    h = with_patches(g, meta)
    w = walk(h)
    ents = {tuple(v) for v in meta["entrances"].values()}
    res = {}
    for e in spec.NORTH_ANCHORS:
        d = bfs_dist(w, [tuple(meta["entrances"][e])])
        ok = np.isin(h, [".", "t"]) & (d >= 0) & (d <= 8)
        cells = [tuple(c[::-1]) for c in np.argwhere(ok)]
        res[e] = any(c not in ents for c in cells)
    return {"ok": all(res.values()), **res}


def straits(g, meta):
    def lane(h, a, b):
        wat = h == "o"
        er = wat.copy()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                er &= np.roll(np.roll(wat, dy, 0), dx, 1)
        def near(d):
            x, y = d["x"], d["y"]
            for r in range(0, 5):
                for yy in range(y - r, y + r + 1):
                    for xx in range(x - r, x + r + 1):
                        if er[yy, xx]:
                            return (xx, yy)
            return None
        pa, pb = near(a), near(b)
        return bool(pa and pb and joined(er, pa, pb))
    D = {d["id"]: d for d in meta["docks"]}
    off = with_patches(g, meta, True, False)
    on = with_patches(g, meta, True, True)
    res = {"pravoka-elf_port": lane(off, D["a1_pravoka"], D["elf_port"]),
           "pravoka-dwarf": lane(off, D["a1_pravoka"], D["ert_dwarf"]),
           "dwarf-melmond (canal)": lane(on, D["ert_dwarf"], D["ert_melmond"]),
           "melmond-crescent": lane(on, D["ert_melmond"], D["fir_crescent"])}
    return {"ok": all(res.values()), **res}


def _closure(stages, sid):
    out, todo = set(), list(stages[sid].get("after") or [])
    while todo:
        s = todo.pop()
        if s not in out:
            out.add(s)
            todo += stages[s].get("after") or []
    return out


ENTRY_SPOT = {(93, 92): "north_shore", (74, 76): "a1_matoya", (93, 97): "@bridge_foot", (60, 125): "elf_keep",
              (131, 101): "a1_pravoka", (82, 150): "elf_elfheim", (55, 104): "ert_dwarf", (28, 112): "ert_giant",
              (30, 126): "ert_earth_cave", (42, 112): "ert_melmond"}


def prewalk(g, meta, vacuous=False):
    """3.8 prewalk over S0-S14. Starts: S's entry spot, the overworld entrances of its ancestors' maps (with
    `vacuous`, also of its own maps, as 3.8 words it), the ship's docks; a multi-entrance map of S joins its
    entrances once one is reached."""
    q = yaml.safe_load((today.REPO / "assets/data/quest.yaml").read_text())
    stages = {s["id"]: s for s in q["stages"]}
    ids = [f"S{i}" for i in range(15)]
    ent_map = {e: tm for e, ((_dx, _dy), tm) in meta["doors"].items()}
    S = meta["entrances"]
    res = {}
    for sid in ids:
        st = stages[sid]
        anc = _closure(stages, sid)
        flags = {f for a in anc for f in (stages[a]["grants"].get("flags") or [])}
        vehicles = {v for a in anc for v in (stages[a]["grants"].get("vehicles") or [])}
        h = with_patches(g, meta, bridge="BRIDGE_BUILT" in flags, canal="CANAL_OPEN" in flags)
        w = walk(h)
        def ents_of(maps):
            return [e for e, tm in ent_map.items() if any(fnmatch.fnmatch(tm, m) for m in maps)]
        req = ents_of(st.get("maps") or [])
        starts = []
        en = st.get("entry")
        if en and en.get("map") == "overworld":
            nm = ENTRY_SPOT.get((en["x"], en["y"]))
            starts.append(spec.A1(today.BRIDGE_FOOT) if nm == "@bridge_foot" else tuple(S[nm]))
        if sid == "S0":
            starts.append(tuple(S["cornelia"]))
        for a in anc:
            starts += [tuple(S[e]) for e in ents_of(stages[a].get("maps") or [])]
        if vacuous:
            starts += [tuple(S[e]) for e in req]
        if "ship" in vehicles:
            for d in meta["docks"]:
                if d["basin"] == "aldi" or "CANAL_OPEN" in flags:
                    starts += [(d["x"] + dx, d["y"] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        reach = flood(w, starts)
        changed = True
        while changed:                          # a multi-entrance map of S joins its entrances
            changed = False
            for m in st.get("maps") or []:
                es = ents_of([m])
                if any(reach[S[e][1], S[e][0]] for e in es) and not all(reach[S[e][1], S[e][0]] for e in es):
                    reach = flood(w, starts + [tuple(S[e]) for e in es])
                    changed = True
        miss = [e for e in req if not reach[S[e][1], S[e][0]]]
        res[sid] = {"required": req, "missing": miss}
    return {"ok": all(not v["missing"] for v in res.values()), **res}


def act1(g, meta):
    S = meta["entrances"]
    on, off = with_patches(g, meta), with_patches(g, meta, bridge=False)
    r = {}
    tomb = spec.A1(today.TOMB_END)
    r["tomb_reachable"] = joined(walk(off), S["cornelia"], tomb)
    h = off.copy()
    for q in today.FOOTBRIDGE:
        x, y = spec.A1(q)
        h[y, x] = "r"
    r["tomb_only_over_footbridge"] = not joined(walk(h), S["cornelia"], tomb)
    r["temple_before_bridge"] = joined(walk(off), S["cornelia"], S["temple"])
    r["matoya_after_bridge"] = joined(walk(on), S["cornelia"], S["a1_matoya"])
    r["pravoka_after_bridge"] = joined(walk(on), S["cornelia"], S["a1_pravoka"])
    x0, y0, x1, y1 = today.CHANNEL
    rows = []
    for y in range(y0, y1 + 1):
        a, yy = spec.A1((x0, y))
        n = sum(1 for x in range(a, a + 40) if on[yy, x] == "o" and all(on[yy, xx] == "o" for xx in range(a, x + 1)))
        rows.append(n)
    r["channel_min_water"] = min(rows)
    pen = flood(walk(off), [S["cornelia"]]).sum()
    beyond = flood(walk(off), [S["north_shore"]]).sum()
    r["beyond_bridge_cells"], r["peninsula_cells"] = int(beyond), int(pen)
    bould = [spec.A1(q) for q in ((84, 111), (101, 105), (75, 115))]
    r["boulders_on_grass"] = all(g[y, x] == "." for x, y in bould)
    r["roads_routed"] = meta["roads_ok"]
    ok = (r["tomb_reachable"] and r["tomb_only_over_footbridge"] and r["temple_before_bridge"]
          and r["matoya_after_bridge"] and r["pravoka_after_bridge"] and r["channel_min_water"] >= 6
          and beyond > pen and r["boulders_on_grass"] and all(r["roads_routed"]))
    return {"ok": ok, **r}


def _walks(h_on, h_off, cells):
    out = {}
    for name, a, b, br in cells:
        d = bfs_dist(walk(h_on if br else h_off), [a])
        out[name] = int(d[b[1], b[0]])
    return out


def walks(g, meta):
    tg = np.array([list(r) for r in today.ground()])
    t_on, t_off = tg.copy(), tg.copy()
    for x, y in today.BRIDGE_PATCH:
        t_on[y, x] = "="
    for x, y in today.BRIDGE_PATCH[:4]:
        t_off[y, x] = "o"
    E = today.entrances()
    tw = [("south gate -> bridge gate", tuple(E["cornelia"]), today.BRIDGE_GATE, False),
          ("Cornelia -> Temple door", tuple(E["cornelia"]), tuple(E["temple"]), False),
          ("bridge -> Pravoka gate", today.BRIDGE_GATE, tuple(E["a1_pravoka"]), True),
          ("bridge -> Matoya's door", today.BRIDGE_GATE, tuple(E["a1_matoya"]), True)]
    now = _walks(t_on, t_off, tw)
    nw_cells = [(n, spec.A1(a), spec.A1(b), br) for n, a, b, br in tw]
    new = _walks(with_patches(g, meta), with_patches(g, meta, bridge=False), nw_cells)
    rows = {n: {"today": now[n], "new": new[n], "ratio": round(new[n] / now[n], 3) if now[n] > 0 and new[n] >= 0 else None}
            for n in now}
    ok = all(v["ratio"] is not None and 0.9 <= v["ratio"] <= 1.1 for v in rows.values())
    return {"ok": ok, **rows}


def detours(g, meta):
    S = meta["entrances"]
    h = with_patches(g, meta)
    w = walk(h)
    hops = [("cornelia", "a1_pravoka", 2.5), ("cornelia", "a1_matoya", 2.5), ("elf_elfheim", "elf_keep", 2.5),
            ("elf_elfheim", "elf_marsh", 2.5), ("ert_melmond", "ert_earth_cave", 2.5), ("ert_melmond", "ert_giant", 2.5),
            ("fir_ice", "fir_desert", 2.5)]
    out = {}
    for a, b, f in hops:
        d = bfs_dist(w, [tuple(S[a])])[S[b][1], S[b][0]]
        e = float(np.hypot(S[a][0] - S[b][0], S[a][1] - S[b][1]))
        out[f"{a}-{b}"] = round(d / e, 2) if d >= 0 else None
    d1 = bfs_dist(w, [tuple(S["ert_melmond"])])[S["ert_giant"][1], S["ert_giant"][0]]
    d2 = bfs_dist(w, [tuple(S["ert_giant_west"])])[S["ert_sarda"][1], S["ert_sarda"][0]]
    e = float(np.hypot(S["ert_melmond"][0] - S["ert_sarda"][0], S["ert_melmond"][1] - S["ert_sarda"][1]))
    out["ert_melmond-ert_sarda (tunnel)"] = round((d1 + d2) / e, 2) if d1 >= 0 and d2 >= 0 else None
    lim = {"ert_melmond-ert_sarda (tunnel)": 3.0}
    ok = all(v is not None and v <= lim.get(k, 2.5) for k, v in out.items())
    return {"ok": ok, **out}


def run_all(g, meta):
    return {"basins": basins(g, meta), "docks": docks(g, meta), "walls": walls(g, meta), "barriers": barriers(g, meta),
            "routes": routes(g, meta), "north": north(g, meta), "landings": landings(g, meta),
            "straits": straits(g, meta), "prewalk": prewalk(g, meta), "act1": act1(g, meta), "walks": walks(g, meta),
            "detours": detours(g, meta)}
