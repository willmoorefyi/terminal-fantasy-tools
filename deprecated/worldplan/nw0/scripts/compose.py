"""NW-0 scratch: the pipeline of 3.1 (shape, relief, hydro, climate, biomes, roads, stamps, owners) for one preset."""
import heapq
import time

import numpy as np

import hydro
import spec
import today
from geom import components, disc, edt_signed, raster_line
from noise import N, XX, YY, fbm
from shape import from_today, relief, shape, tidy_land

REGIONS = ["a1", "elf", "earth", "fire", "ordeal", "water", "wind"]
LANDISH = set(".fswmtn,:=")


def gauss(c0, r):
    x, y = spec.W(c0)
    return np.exp(-((XX - x) ** 2 + (YY - y) ** 2) / (r * spec.S_STAR) ** 2 * 3)


def climate(land, elev, field, seed):
    moist = np.zeros((N, N))
    for y in range(N):
        m = 1.0
        for x in range(N):
            if not land[y, x]:
                m = min(1.0, m + 0.1)
            else:
                m = max(0.0, min(1.0, m - 0.004 - 0.12 * max(elev[y, x] - 0.5, 0)))
            moist[y, x] = m
    k = np.ones(7) / 7                                   # smooth the per-row sweep across rows (no banding)
    moist = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 3, mode="edge"), k, "valid"), 0, moist)
    moist = 0.7 * moist + 0.3 * np.clip(1 - np.abs(field) / 20, 0, 1) + 0.45 * fbm(seed + 61, (24, 12, 6, 3))
    hn = 1 + 2.2 * fbm(seed + 63, (10, 5, 2.5))          # hints are ragged, never discs
    for c0, r in spec.CLIMATE["arid"]:
        moist -= 0.9 * gauss(c0, r) * hn
    for c0, r in spec.CLIMATE["mild"]:
        moist -= 0.3 * gauss(c0, r)
    wet = sum(gauss(c0, r) for c0, r in spec.CLIMATE["wet"]) * np.clip(1 + 2.2 * fbm(seed + 64, (8, 4, 2)), 0, 2)
    moist += 0.8 * wet
    cold = np.clip((spec.COLD_Y - YY - 40 * fbm(seed + 71, (32, 16, 8, 4))) / 26, 0, 1)
    cold = np.clip(cold + 0.6 * np.clip(elev - 0.45, 0, 1) * (cold > 0.05), 0, 1)
    return moist, cold, wet


def biomes(land, elev, moist, cold, wet, river, lake, seed, h_m=0.46):
    g = np.full((N, N), "o")
    beachn = fbm(seed + 91, (6, 3))
    coast1 = land & ~(np.roll(land, 1, 0) & np.roll(land, -1, 0) & np.roll(land, 1, 1) & np.roll(land, -1, 1))
    g[land] = "."
    mf = moist + 0.35 * fbm(seed + 92, (10, 5, 2.5))     # forests come in stands, not sheets
    qf, qs = np.quantile(mf[land], 0.72), np.quantile(moist[land], 0.05)
    g[land & (mf > qf)] = "f"
    g[land & (moist < qs)] = "s"
    g[land & coast1 & (cold < 0.1) & (elev < 0.14) & (beachn > 0.18)] = "s"
    g[land & (wet + 0.5 * fbm(seed + 93, (6, 3)) > 0.45) & (elev < 0.32) & (moist > 0.5)] = "w"
    g[land & (cold > 0.5)] = "t"
    g[land & (cold > 0.93) & (moist > 0.4)] = "n"
    g[land & (elev > h_m)] = "m"
    g[river & land] = "r"
    g[lake & land] = "≈"
    return g


def tidy_blobs(g, frozen, min_blob=3):
    for ch in "mfswtn":
        lab, sz = components(g == ch)
        for k in np.nonzero(sz < min_blob)[0]:
            if k == 0:
                continue
            for y, x in np.argwhere(lab == k):
                if frozen[y, x]:
                    continue
                nb = [g[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                      if 0 <= x + dx < N and 0 <= y + dy < N and g[y + dy, x + dx] in ".fstwn" and g[y + dy, x + dx] != ch]
                g[y, x] = max(set(nb), key=nb.count) if nb else "."
    # one-cell ocean inlets (3 land 4-neighbours) become land
    for _ in range(2):
        o = g == "o"
        n_land = sum((~np.roll(o, s, a)).astype(int) for s in (1, -1) for a in (0, 1))
        fix = o & (n_land >= 3) & ~frozen
        g[fix] = "."
    return g


COST = {".": 1, ",": 0.6, ":": 0.6, "s": 2, "f": 2, "t": 1.2, "n": 1.5, "w": 4, "=": 1}


def astar(g, a, b):
    """A* road (2.4 rule 8): grass 1, sand or forest 2, swamp 4; mountain, water and river refused; ties (y, x)."""
    (ax, ay), (bx, by) = a, b
    pq = [(0, ay, ax)]
    best = {(ax, ay): 0}
    came = {}
    while pq:
        f, y, x = heapq.heappop(pq)
        if (x, y) == (bx, by):
            break
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < N and 0 <= ny < N):
                continue
            c = COST.get(g[ny, nx])
            if c is None and (nx, ny) != (bx, by):
                continue
            nc = best[(x, y)] + (c or 1)
            if nc < best.get((nx, ny), 1e18):
                best[(nx, ny)] = nc
                came[(nx, ny)] = (x, y)
                heapq.heappush(pq, (nc + abs(nx - bx) + abs(ny - by), ny, nx))
    if (bx, by) not in came:
        return None
    path, c = [], (bx, by)
    while c != (ax, ay):
        path.append(c)
        c = came[c]
    return [(ax, ay)] + path[::-1]


def owners(sh, land, g):
    cont = sh["cont"]
    names = list(cont)
    stack = np.stack([cont[k] for k in names])
    best = np.argmax(stack, axis=0)
    reg_of = {n: r for n, r, _, _ in spec.CONTINENTS}
    reg_of["a1_tpl"] = "a1"
    region = np.array([REGIONS.index(reg_of[n]) for n in names])[best]
    cx, cy = spec.W(spec.ISLES[0][0])
    region[(np.hypot(XX - cx, YY - cy) < spec.ISLES[0][1] + 3) & (YY < spec.C[1] - 60)] = REGIONS.index("ordeal")
    lab, sz = components(g != "o")                       # an island belongs to the region most of it lies in
    for k in range(1, len(sz)):
        m = lab == k
        vals = np.bincount(region[m], minlength=len(REGIONS))
        region[m] = int(np.argmax(vals))
    return region


def compose(preset, seed=spec.SEED):
    t0 = time.time()
    p = spec.PRESETS[preset]
    sh = shape(p, seed)
    S = spec.sites()
    doors = spec.door_offsets()
    pinned = sh["keep"].copy()
    for e, (x, y) in S.items():
        pinned |= disc(x, y, 2.5)
    for c0, r in spec.LAKES:
        pinned |= disc(*spec.W(c0), r)
    land = sh["land"] | (pinned & ~sh["keep"])
    for name in spec.DOCK_LINKS:                         # the dock's walk to its town is land (2.4 rule 4b)
        for x, y in raster_line(spec.corridors()[name])[1:]:
            land[y - 1:y + 2, x - 1:x + 2] |= ~sh["sea"][y - 1:y + 2, x - 1:x + 2]
            land[y, x] = True
    land = np.where(sh["keep"], sh["keepch"] != "o", land)
    land, lake0 = tidy_land(land, pinned)
    elev = relief(sh, p, seed, land)
    # pinned canoe routes carve their valley first (2.4 rule 4)
    routes = {k: raster_line(spec.poly(v)) for k, v in spec.ROUTES.items()}
    rmask = np.zeros((N, N), bool)
    for cells in routes.values():
        for x, y in cells:
            rmask[y, x] = True
    valley = edt_signed(rmask)
    nobar = ~(sh["walls"] | np.logical_or.reduce(list(sh["barriers"].values()))) | rmask
    elev = np.where(land & (valley > -3) & nobar, np.minimum(elev, 0.05 + 0.1 * np.clip(-valley, 0, 3)), elev)
    corr = {k: raster_line(v) for k, v in spec.corridors().items()}
    cmask = np.zeros((N, N), bool)
    for cells in corr.values():
        for x, y in cells:
            cmask[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = True
    walls_all = sh["walls"] | np.logical_or.reduce(list(sh["barriers"].values()))
    elev = np.where(cmask & land & ~walls_all, np.minimum(elev, 0.45), elev)
    for e, (x, y) in S.items():
        elev = np.where(disc(x, y, 2.5) & land, np.minimum(elev, 0.3), elev)
    moist, cold, wet = climate(land, elev, sh["field"], seed)
    banned = walls_all | sh["keep"] | pinned
    river, lake, acc = hydro.rivers(land, elev, moist, seed, 55, banned)
    g = biomes(land, elev, moist, cold, wet, river, lake, seed)
    g[lake0] = "≈"
    g = tidy_blobs(g, pinned | rmask | sh["hard"])
    # stamps (3.6.2 and the sites)
    keepch = sh["keepch"].copy()
    cx, cy = spec.A1((92, 109))
    roadish = np.isin(keepch, [",", ":"]) & ~disc(cx, cy, 6.5)
    keepch[roadish] = "."
    g = np.where(sh["keep"], keepch, g)
    exempt = np.zeros((N, N), bool)
    entr = {}
    for e, (x, y) in S.items():
        entr[e] = [int(x), int(y)]
        if e in today.ENTRANCES_A1:
            continue
        (dx, dy), _tm = doors.get(e, ((0, -1), None))
        for q in np.argwhere(disc(x, y, 1.6)):
            if g[q[0], q[1]] not in ",:=":
                g[q[0], q[1]] = "."
        g[y, x] = "."
        g[y + dy, x + dx] = "."
        if e in spec.TOWNS:
            exempt[y + dy - 1:y + dy + 2, x + dx - 1:x + dx + 2] = True
        else:
            exempt[y + dy, x + dx] = True
    for cells in (today.CITY_ICON, today.PRAVOKA_ICON, today.TEMPLE_ICON):
        for q in cells:
            x, y = spec.A1(q)
            exempt[y, x] = True
    for c0, r in spec.LAKES:
        m = disc(*spec.W(c0), r)
        g[m] = "≈"
    for cells in routes.values():
        for x, y in cells:
            if g[y, x] != "≈":
                g[y, x] = "r"
    canal = [spec.W((x, y)) for y in spec.CANAL_ROWS for x in range(spec.CANAL_X[0], spec.CANAL_X[1] + 1)]
    for x, y in canal:
        g[y, x] = "."
        exempt[y, x] = True
    docks = []
    for d, rp in spec.DOCKS.items():
        x, y = spec.A1(today.PRAVOKA_DOCK) if rp is None else spec.W(rp)
        if rp is not None:
            g[y, x] = "o"
            tx, ty = {"elf_port": S["elf_elfheim"], "ert_dwarf": S["ert_dwarf"], "ert_melmond": S["ert_melmond"],
                      "fir_crescent": S["fir_crescent"]}[d]
            sx, sy = int(np.sign(tx - x)), int(np.sign(ty - y))
            nx, ny = (x + sx, y) if abs(tx - x) >= abs(ty - y) else (x, y + sy)
            g[ny, nx] = "."
            # the cove: open water from the dock away from the town until the basin's open water (max 8 cells)
            ddx, ddy = (-sx, 0) if abs(tx - x) >= abs(ty - y) else (0, -sy)
            cx_, cy_ = x + ddx, y + ddy
            for _ in range(8):
                if sh["hard"][cy_, cx_] and g[cy_, cx_] == "o":
                    break
                if not sh["keep"][cy_, cx_]:
                    g[cy_, cx_] = "o"
                cx_, cy_ = cx_ + ddx, cy_ + ddy
        exempt[y, x] = True
        docks.append({"id": d, "x": int(x), "y": int(y), "basin": spec.DOCK_BASIN[d]})
    fl, cut = hydro.fords(g, corr, [c for v in routes.values() for c in v], sh["keep"])
    for cells in fl.values():
        for x, y in cells:
            exempt[y, x] = True
    bridge = [spec.A1(q) for q in today.BRIDGE_PATCH]
    for q in bridge + [spec.A1(q) for q in today.FOOTBRIDGE + today.JETTY]:
        exempt[q[1], q[0]] = True
    # roads (act 1's pinned roads)
    roads_ok = []
    for pts in today.ROADS:
        pts = [spec.A1(q) for q in pts]
        ok = True
        for a, b in zip(pts, pts[1:]):
            path = astar(g, a, b)
            if path is None:
                ok = False
                continue
            for x, y in path:
                if g[y, x] in ".sftnw":
                    g[y, x] = ","
        roads_ok.append(ok)
    ring = exempt.copy()
    for s_, a_ in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
        ring |= np.roll(exempt, s_, a_)
    exempt = ring
    import finish
    frozen = sh["keep"] | exempt | rmask | sh["inner"]
    for e, (x, y) in S.items():
        frozen |= disc(x, y, 1.6)
    sealed = finish.seal(g, {"bridge": bridge})
    jogs = finish.jog(g, {"exempt": exempt, "hard": sh["hard"], "keep": sh["keep"]}, frozen, cores=sh["cores"])
    sealed += finish.seal(g, {"bridge": bridge})
    region = owners(sh, g != "o", g)
    meta = dict(entrances=entr, docks=docks, routes=routes, corridors=corr, fords=fl, ford_cuts=cut, canal=canal,
                bridge=bridge, exempt=exempt, region=region, roads_ok=roads_ok, elev=elev, walls=sh["walls"],
                barriers=sh["barriers"], keep=sh["keep"], doors=doors, wall_masks=sh["wall_cores"], inner=sh["inner"], sealed=sealed, jogs=jogs, hard=sh["hard"],
                gen_s=time.time() - t0)
    return g, meta
