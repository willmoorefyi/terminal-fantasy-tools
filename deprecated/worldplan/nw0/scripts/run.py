"""NW-0 pilot: generate the three presets, run the offline checks and metrics, render the review images, and write the
scratch world source of preset B for the compile. Scratch only: reads the repo, writes /tmp/nw0 and the review folder."""
import sys
sys.path.insert(0, "/tmp/nw0")
import json  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402
import yaml  # noqa: E402
from PIL import Image  # noqa: E402

import checks  # noqa: E402
import compose  # noqa: E402
import metrics  # noqa: E402
import render  # noqa: E402
import spec  # noqa: E402
import today  # noqa: E402
from compose import REGIONS  # noqa: E402
from noise import N  # noqa: E402

OUT = spec.OUT
OUT.mkdir(parents=True, exist_ok=True)
REF = Image.open(spec.OUT.parent / "ref" / "ff1_world_map.jpg").convert("RGB")
NOW = Image.open(spec.OUT.parent / "now.png").convert("RGB")


def per_region_index(g, region):
    sea = g == "o"
    out = {}
    for i, r in enumerate(REGIONS):
        mine = ~sea & (region == i)
        e = 0
        for ax in (0, 1):
            for s in (1, -1):
                e += int((mine & np.roll(sea, s, ax)).sum())
        n = int(mine.sum())
        out[r] = round(e / np.sqrt(n), 1) if n else None
    return out


def vacuity_demo(g, meta):
    """3.8 as worded makes prewalk pass even with a required entrance sealed off: ring Elfheim's gate with rock."""
    h = g.copy()
    x, y = meta["entrances"]["elf_elfheim"]
    for yy in range(y - 3, y + 4):
        for xx in range(x - 3, x + 4):
            if max(abs(xx - x), abs(yy - y)) == 3:
                h[yy, xx] = "m"
    as_worded = checks.prewalk(h, meta, vacuous=True)["ok"]
    corrected = checks.prewalk(h, meta)["ok"]
    return {"elfheim_sealed_in_rock": {"prewalk_as_worded_ok": as_worded, "prewalk_corrected_ok": corrected}}


def anchor_table(meta):
    rows = {}
    for a in spec.ANCHORS["anchors"]:
        e = a["entrance"]
        tx = round(spec.C[0] + spec.S_STAR * a["ref"][0])
        ty = round(spec.C[1] + spec.S_STAR * a["ref"][1])
        x, y = meta["entrances"][e]
        rows[a["name"]] = {"cell": [x, y], "s*_target": [tx, ty], "dx": x - tx, "dy": y - ty,
                           "rule": "act-1 pin (today's cell relative to Cornelia)" if e in today.ENTRANCES_A1 else "anchor"}
    return rows


def write_source(g, meta, path):
    """The scratch world source for build_map.py (ground, entrances, patches; tundra -> grass and snow -> sand, since
    the compiler has no legend for them before NW-2)."""
    sub = g.copy()
    sub[sub == "t"] = "."
    sub[sub == "n"] = "s"
    objs = []
    keep = meta["keep"]
    for o in today.act1_objects():
        x, y = o["x"] + spec.OFF[0], o["y"] + spec.OFF[1]
        parts = o.get("parts") or [[None]]
        h, w = len(parts), max(len(r) for r in parts)
        if all(keep[y + j, x + i] for j in range(-1, h + 1) for i in range(-1, w + 1)
               if 0 <= y + j < N and 0 <= x + i < N):
            objs.append({**o, "x": x, "y": y})
    ents = dict(meta["entrances"])
    ents = {"cornelia": ents.pop("cornelia"), **ents}           # the first entrance is the reachability root
    meta = {**meta, "entrances": ents}
    src = {"id": "overworld", "name": "World Map (NW-0 pilot, preset B, scratch)", "kits": ["overworld", "town", "temple"],
           "music": "overworld", "terrain": "organic",
           "entrances": meta["entrances"], "objects": objs,
           "patches": [{"id": "north_bridge", "flag": "BRIDGE_BUILT", "ground": "=", "cells": [list(c) for c in meta["bridge"]]},
                       {"id": "canal", "flag": "CANAL_OPEN", "ground": "o", "cells": [list(c) for c in meta["canal"]]}],
           "docks": meta["docks"]}
    from geom import flood
    w = ~np.isin(g, ["o", "m", "r", "≈"])
    seen = flood(w, [tuple(meta["entrances"]["cornelia"])])
    src["unreachable_ok"] = [e for e, (x, y) in meta["entrances"].items() if not seen[y, x]]
    path.parent.mkdir(parents=True, exist_ok=True)
    ground = "ground: |\n" + "".join("  " + "".join(r) + "\n" for r in sub)
    path.write_text("# NW-0 scratch pilot source (not a repo file)\n" + ground
                    + yaml.safe_dump(src, sort_keys=False, allow_unicode=True, width=400))
    return len(objs)


def main():
    summary = {}
    maps = {}
    for pr in spec.PRESETS:
        t0 = time.time()
        g, m = compose.compose(pr)
        gen_s = time.time() - t0
        r = metrics.gates(g, m["exempt"])
        ch = checks.run_all(g, m)
        res = {"generation_s": round(gen_s, 2), "gates": {k: v for k, v in r.items()}, "shares_pct_of_land": metrics.shares(g),
               "coast_index_by_region": per_region_index(g, m["region"]), "exempt_cells": int(m["exempt"].sum()),
               "jogs": m["jogs"], "ford_cuts": m["ford_cuts"], "fords": {k: v for k, v in m["fords"].items() if v},
               "checks": ch, "anchors": anchor_table(m)}
        if pr == "B_classic":
            res["prewalk_vacuity"] = vacuity_demo(g, m)
            n = write_source(g, m, __import__("pathlib").Path("/tmp/nw0/src/overworld.yaml"))
            res["compile_source_objects"] = n
            np.save("/tmp/nw0/g_B.npy", g)
        summary[pr] = res
        (OUT / f"{pr}_metrics.json").write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
        big = render.flat(g, m, px=4)
        big.save(OUT / f"{pr}_map.png")
        maps[pr] = (big, r, res)
        h = 1024
        sbs = render.hstack([render.caption(render.fit(REF, h), ["classic (reference only)"]),
                             render.caption(render.fit(NOW, h), ["today (192x192)"]),
                             render.caption(render.fit(big, h), [f"NW-0 {pr} (256x256)"])])
        sbs.save(OUT / f"{pr}_sidebyside.png")
        a1 = render.flat(g, m, px=8)
        x0, y0 = spec.A1((60, 66))
        x1, y1 = spec.A1((146, 150))
        a1 = a1.crop((x0 * 8, y0 * 8, x1 * 8, y1 * 8))
        tg = np.array([list(rw) for rw in today.ground()])
        img = np.zeros(tg.shape + (3,), np.uint8)
        for c, col in render.COL.items():
            img[tg == c] = col
        tod = Image.fromarray(img).resize((192 * 8, 192 * 8), Image.NEAREST).crop((60 * 8, 66 * 8, 146 * 8, 150 * 8))
        render.hstack([render.caption(tod, ["act 1 today (x 60-146, y 66-150)"]),
                       render.caption(a1, [f"act 1 NW-0 {pr} (same cells relative to Cornelia)"])]).save(OUT / f"{pr}_act1.png")
        print(pr, "gen", round(gen_s, 2), "s", {k: r[k] for k in ("land", "G2_index", "G1_fail_runs_gt6", "G3_fail_runs_gt6")},
              {k: v["ok"] for k, v in ch.items()})
    panels = []
    for pr, (big, r, res) in maps.items():
        ok = sum(v["ok"] for v in res["checks"].values())
        lines = [f"{pr}", f"coast index {r['G2_index']} (gate >= 30)   land {r['land']}",
                 f"G-NW1 runs > 6: {r['G1_fail_runs_gt6']}   G-NW3 chunk-line runs > 6: {r['G3_fail_runs_gt6']}",
                 f"mountain {res['shares_pct_of_land']['mountain']} %   checks {ok}/{len(res['checks'])} OK   jogs {res['jogs']}"]
        panels.append(render.caption(big.resize((900, 900), Image.LANCZOS), lines, sz=24))
    render.hstack(panels).save(OUT / "00_presets.png")
    (OUT / "summary.json").write_text(json.dumps({k: {"gates": {a: b for a, b in v["gates"].items() if "list" not in a},
                                                       "checks_ok": {a: b["ok"] for a, b in v["checks"].items()}}
                                                   for k, v in summary.items()}, indent=1, default=str))


if __name__ == "__main__":
    main()
