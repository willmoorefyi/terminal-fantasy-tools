"""NW-0 scratch, stages shape and relief (3.1): the land field, islands, forced masks, the elevation."""
import numpy as np

import spec
import today
from geom import bilinear, components, disc, edt_signed, pline, sdist
from noise import N, XX, YY, fbm, ridged


def from_today(arr, fill):
    """Place a 192x192 today-cell array into the NW grid by the act-1 offset."""
    out = np.full((N, N), fill, dtype=arr.dtype)
    ox, oy = spec.OFF
    h, w = arr.shape
    ys, xs = slice(max(0, oy), min(N, oy + h)), slice(max(0, ox), min(N, ox + w))
    out[ys, xs] = arr[ys.start - oy:ys.stop - oy, xs.start - ox:xs.stop - ox]
    return out


def shape(p, seed):
    """Returns dict: land, field, cont (per-continent fields), keep, keepch, forced masks."""
    wx = XX + p["warp"] * fbm(seed + 11, (48, 24, 12))
    wy = YY + p["warp"] * fbm(seed + 12, (48, 24, 12))
    sx_ = p["swarp"] * fbm(seed + 83, (14, 7, 3.5), 0.6)
    sy_ = p["swarp"] * fbm(seed + 84, (14, 7, 3.5), 0.6)
    fx = p["fjord"] * fbm(seed + 81, (9, 4.5, 2.2), 0.6)
    fy = p["fjord"] * fbm(seed + 82, (9, 4.5, 2.2), 0.6)
    lw = 4.0 * fbm(seed + 85, (16, 8)), 4.0 * fbm(seed + 86, (16, 8))      # line features wobble
    lpx, lpy = XX + .5 + lw[0], YY + .5 + lw[1]
    tpl_land, tchars = today.template_masks()
    keep = from_today(today.keep_mask_today(), False)
    keepch = from_today(tchars, "o")
    tland = from_today(tpl_land, False)
    tsd = edt_signed(tland)
    cont = {}
    for name, _reg, pts, fj in spec.CONTINENTS:
        cont[name] = sdist(spec.poly(pts), wx + .5 + sx_ + fj * fx, wy + .5 + sy_ + fj * fy) + p["grow"]
    # the act-1 template: today's outline, warped gently (pins sit in it)
    aw = 0.25
    cont["a1_tpl"] = bilinear(tsd, XX + .5 + aw * (wx - XX), YY + .5 + aw * (wy - YY))
    field = np.maximum.reduce(list(cont.values()))
    # protect: the coast noise fades to 0 near act 1's kept cells, the sound and the channel
    prot = keep.copy()
    sx = [spec.A1(q) for q in today.SOUND_LINE]
    prot |= pline(sx) < 2.5
    x0, y0, x1, y1 = today.CHANNEL
    (a, b), (c, d) = spec.A1((x0, y0)), spec.A1((x1, y1))
    prot[b:d + 1, a:c + 1] = True
    dprot = np.where(prot, 0, -edt_signed(prot))
    w = np.clip((dprot - 1.5) / 6, 0, 1)
    a1 = (cont["a1_tpl"] >= np.maximum.reduce([v for k, v in cont.items() if k != "a1_tpl"])) & (np.abs(cont["a1_tpl"]) < 30)
    w = np.where(a1, w * p["a1"], 1.0)
    coastn = fbm(seed + 21, (24, 12, 6, 3, 1.5), 0.6)
    mid = fbm(seed + 22, (12, 6, 3), 0.65)
    detail = fbm(seed + 23, (8, 4, 2, 1), 0.7)
    fade = np.clip(1 - np.abs(field) / 16, 0, 1)
    fing = ridged(seed + 24, (10, 5, 2.5)) - 0.55
    wbig = np.where(a1, 0.0, 1.0)                        # act 1 keeps today's outline: only the small terms
    # sea forces are soft carves (the coast beside them stays fractal) round a hard core
    lw2 = 2.5 * fbm(seed + 88, (6, 3, 1.5)), 2.5 * fbm(seed + 89, (6, 3, 1.5))
    lpx2, lpy2 = lpx + lw2[0], lpy + lw2[1]
    carve = np.zeros((N, N))
    hard = np.zeros((N, N), bool)
    inner = np.zeros((N, N), bool)
    for pts, r in spec.SEA_LINES:
        dd = pline(spec.poly(pts), lpx2, lpy2)
        carve = np.maximum(carve, np.clip((r + 6 - dd) / 6.0, 0, 1))
        hard |= dd < max(r - 0.6, 0.8)
        inner |= pline(spec.poly(pts), lpx, lpy) < max(r - 0.8, 0.8)
    for c0, r in spec.SEA_DISCS:
        cx_, cy_ = spec.W(c0)
        dd = np.hypot(lpx2 - cx_ - .5, lpy2 - cy_ - .5)
        carve = np.maximum(carve, np.clip((r + 3 - dd) / 3.0, 0, 1))
        hard |= dd < r - 1
    sda = np.where(cont["a1_tpl"] < -1, sdist(spec.poly(spec.ALDI), lpx2, lpy2), -99)
    carve = np.maximum(carve, np.clip((sda + 4) / 6, 0, 1))
    hard |= sda > 2.5
    de = np.minimum.reduce([XX, YY, N - 1 - XX, N - 1 - YY])
    carve = np.maximum(carve, np.clip((14 - de) / 8, 0, 1))
    f2 = field - 10 * carve + wbig * p["coast"] * coastn + w * (p["mid"] * mid + p["detail"] * detail + p["finger"] * fing) * fade
    land = f2 > 0
    # islands seeded in hint discs
    rng = np.random.default_rng(seed + 7)
    for (c0, r, n, s) in spec.ISLES:
        cx, cy = spec.W(c0)
        k = max(1, int(round(n * p["isles"]))) if n > 1 else n
        r2 = np.random.default_rng(s)
        for i in range(k):
            ang, dd = r2.random() * 6.283, r2.random() * r
            x, y = cx + dd * np.cos(ang), cy + dd * np.sin(ang)
            rad = 2.0 + r2.random() * 2.2
            land |= np.hypot(XX + .5 - x + 3 * coastn, YY + .5 - y + 3 * mid) < rad
    del rng
    for e, rp in spec.EXTRA_REL.items():
        if e.startswith("ord_isle"):
            x, y = spec.W(rp)
            land |= np.hypot(XX + .5 - x - .5 + 2 * coastn, YY + .5 - y - .5 + 2 * mid) < 2.8
    # Bahamut's isle
    bx, by = spec.sites()["ord_bahamut"]
    land |= np.hypot(XX - bx + 3 * coastn, YY - by + 3 * mid) < 4.2
    rn = ridged(seed + 31)
    walls = np.zeros((N, N), bool)
    cores = np.zeros((N, N), bool)
    wall_masks, wall_cores = {}, {}
    for k, pts in spec.WALLS.items():
        hx, hy = (XX + .5 + lw[0] / 2, YY + .5 + lw[1] / 2) if k == "W_east" else (lpx, lpy)
        dw = pline(spec.poly(pts), hx, hy)
        wall_masks[k] = dw < np.maximum(1.6 + 1.2 * rn + 1.5 * np.clip(detail, -0.3, 1), 1.5)
        cores |= dw < 1.5
        wall_cores[k] = dw < 1.5
        walls |= wall_masks[k]
    spine = pline([spec.A1(q) for q in spec.SPINE_TODAY]) < 1.6 + 0.8 * rn
    barriers = {k: pline(spec.poly(v), lpx, lpy) < 1.7 + 1.0 * rn for k, v in spec.BARRIER_RIDGES.items()}
    barriers["spine"] = spine
    land |= walls
    sea = hard | (pline(sx) < 1.3)
    fj = spec.SEA_LINES[0]
    fjord = pline(spec.poly(fj[0]), lpx, lpy) < fj[1] - 0.6          # the fjord wins over W_east (3 wide)
    land &= ~(sea & ~walls)
    wcore = pline(spec.poly(spec.WALLS["W_east"]), XX + .5 + lw[0] / 2, YY + .5 + lw[1] / 2) < 1.6          # W_east's core is never carved
    fjord &= ~wcore
    land &= ~fjord
    land &= ~(inner & ~cores)
    chan = np.zeros((N, N), bool)                        # Pravoka's channel (>= 6 Water cells per row) wins over W_east
    chan[b:d + 1, a:c + 1] = True
    extra = (XX > c) & (XX <= c + 2) & (YY >= b) & (YY <= d) & (XX - c < 1 + 3 * (fbm(seed + 87, (4, 2)) + .5))
    chan |= extra & ~wcore
    land &= ~chan
    for k in wall_masks:
        wall_masks[k] &= ~chan & ~fjord
    e = 5
    land[:e, :] = land[-e:, :] = False
    land[:, :e] = land[:, -e:] = False
    # act 1's kept cells: today's land / water exactly
    land = np.where(keep, keepch != "o", land)
    return dict(land=land, field=f2, cont=cont, keep=keep, keepch=keepch, walls=walls & ~chan & ~fjord, wall_masks=wall_masks,
                hard=hard, cores=cores, inner=inner, wall_cores=wall_cores,
                barriers=barriers, sea=sea,
                rn=rn, coastn=coastn, wx=wx, wy=wy)


def tidy_land(land, pinned, min_island=8):
    """Drop land components under min_island cells (unless pinned) and fill enclosed sea pockets: returns (land,
    lake) where lake marks enclosed water components kept as lakes."""
    lab, sz = components(land)
    small = (sz < min_island)
    small[0] = False
    keep_lab = np.unique(lab[pinned & land])
    small[keep_lab] = False
    land = land & ~small[lab]
    water = ~land
    lab, sz = components(water)
    big = lab[2, 2]
    seeds = {big}
    ax, ay = spec.A1(today.ALDI_SEED)
    seeds.add(lab[ay, ax])
    lake = np.zeros((N, N), bool)
    for k in range(1, len(sz)):
        if k in seeds:
            continue
        m = lab == k
        if sz[k] < 6:
            land = land | m
        else:
            lake |= m
    return land, lake


def relief(sh, p, seed, land):
    """Elevation in [0, ~1.4] on land, -1 at sea."""
    dist_in = np.clip(edt_signed(land), 0, 30) / 30
    rn = sh["rn"]
    ridge = np.zeros((N, N))
    for pts, h, w in spec.RIDGES:
        d = pline(spec.poly(pts))
        ridge = np.maximum(ridge, h * np.exp(-(d / (w * (0.8 + rn))) ** 2))
    for c0, h, w in spec.CONES:
        x, y = spec.W(c0)
        ridge = np.maximum(ridge, h * np.exp(-((XX - x) ** 2 + (YY - y) ** 2) / (w * w)))
    elev = 0.25 * dist_in + 0.85 * ridge * (0.75 + 0.5 * rn) + 0.08 * fbm(seed + 41)
    elev = np.where(sh["walls"], np.maximum(elev, 0.8), elev)
    for m in sh["barriers"].values():
        elev = np.where(m, np.maximum(elev, 0.85), elev)
    for x, y, r in spec.PASSES:
        cx, cy = spec.W((x, y))
        elev = np.where(disc(cx, cy, r), np.minimum(elev, 0.3), elev)
    return np.where(land, elev, -1.0)
