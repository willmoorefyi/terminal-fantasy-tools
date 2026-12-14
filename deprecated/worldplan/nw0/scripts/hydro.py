"""NW-0 scratch, stage hydro (2.4 rule 4): priority flood, D8 flow, accumulation, 4-connected rivers, lakes, pinned
canoe routes, corridor fords and reroutes."""
import heapq

import numpy as np

from geom import components, raster_line
from noise import N, fbm

D8 = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))


def flow(land, elev, seed):
    """Returns (fill, receiver_y, receiver_x, order) of a priority flood from every water cell (ties by (e, y, x))."""
    fill = np.where(land, elev, -1.0).copy()
    seen = ~land.copy()
    ry = np.full((N, N), -1, int)
    rx = np.full((N, N), -1, int)
    pq = []
    for y in range(N):
        for x in range(N):
            if not land[y, x]:
                continue
            for dx, dy in D8[:4]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < N and 0 <= ny < N and not land[ny, nx]:
                    heapq.heappush(pq, (fill[y, x], y, x))
                    seen[y, x] = True
                    ry[y, x], rx[y, x] = ny, nx
                    break
    order = []
    while pq:
        e, y, x = heapq.heappop(pq)
        order.append((y, x))
        for dx, dy in D8:
            nx, ny = x + dx, y + dy
            if 0 <= nx < N and 0 <= ny < N and not seen[ny, nx]:
                seen[ny, nx] = True
                fill[ny, nx] = max(fill[ny, nx], e + 1e-4)
                ry[ny, nx], rx[ny, nx] = y, x
                heapq.heappush(pq, (fill[ny, nx], ny, nx))
    return fill, ry, rx, order


def rivers(land, elev, moist, seed, thr, banned):
    fill, ry, rx, order = flow(land, elev, seed)
    rain = np.clip(0.5 + 0.8 * fbm(seed + 51) + 0.6 * moist, 0.1, 1.6)
    acc = np.where(land, rain, 0.0)
    for y, x in reversed(order):
        py, px = ry[y, x], rx[y, x]
        if py >= 0 and land[py, px]:
            acc[py, px] += acc[y, x]
    river = land & (acc > thr) & (elev < 0.75) & ~banned
    # 4-connect: a diagonal step to the receiver gets its orthogonal cell (the lower one)
    add = []
    for y, x in np.argwhere(river):
        py, px = ry[y, x], rx[y, x]
        if py < 0:
            continue
        if py != y and px != x:
            a, b = (y, px), (py, x)
            pick = a if elev[a] <= elev[b] else b
            add.append(pick)
    for c in add:
        if land[c] and not banned[c]:
            river[c] = True
    lab, sz = components(river)
    river &= (sz >= 6)[lab]
    pit = land & (fill - elev > 0.035) & ~banned & (elev < 0.6)
    lab, sz = components(pit)
    lake = pit & (sz >= 5)[lab]
    return river, lake, acc


def route_cells(pts):
    return raster_line(pts)


def fords(grid, corridors, routes_cells, keep, max_fords=2):
    """2.4 rule 4b: an unpinned river crossing a corridor gets a ford (a bridge cell on the centre line with grass
    banks) at most twice per corridor; any further crossing is cut (the band's river cells become grass and the cell
    upstream a lake pit). Returns {corridor: [ford cells]} and the cut count."""
    out, cut = {}, 0
    pinned = set(routes_cells)
    for name, cells in corridors.items():
        line = set(cells)
        band = set()
        for x, y in cells:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    band.add((x + dx, y + dy))
        crossings, seen = [], set()
        for c in cells:
            x, y = c
            if grid[y, x] == "r" and c not in seen and c not in pinned and not keep[y, x]:
                comp, stack = [], [c]
                while stack:
                    q = stack.pop()
                    if q in seen or q not in band or grid[q[1], q[0]] != "r" or keep[q[1], q[0]]:
                        continue
                    seen.add(q)
                    comp.append(q)
                    for dx, dy in D8[:4]:
                        stack.append((q[0] + dx, q[1] + dy))
                crossings.append(comp)
        crossings.sort(key=len)
        fl = []
        for i, comp in enumerate(crossings):
            if i < max_fords:
                for q in comp:
                    if q in line:
                        grid[q[1], q[0]] = "="
                        fl.append(q)
            else:
                cut += 1
                for q in comp:
                    grid[q[1], q[0]] = "."
        out[name] = fl
    return out, cut
