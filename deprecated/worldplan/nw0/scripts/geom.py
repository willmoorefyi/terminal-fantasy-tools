"""NW-0 scratch: signed polygon distance, polyline distance, raster distance, flood fills, components."""
from collections import deque

import numpy as np

from noise import N, XX, YY

D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def sdist(poly, px=None, py=None):
    """Signed distance to a closed polygon: + inside, - outside."""
    px = XX + .5 if px is None else px
    py = YY + .5 if py is None else py
    best = np.full(px.shape, np.inf)
    inside = np.zeros(px.shape, bool)
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((px - x0) * dx + (py - y0) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
        best = np.minimum(best, np.hypot(px - (x0 + t * dx), py - (y0 + t * dy)))
        if y0 != y1:
            inside ^= ((y0 > py) != (y1 > py)) & (px < x0 + (py - y0) * dx / dy)
    return np.where(inside, best, -best)


def pline(pts, px=None, py=None):
    """Distance to an open polyline."""
    px = XX + .5 if px is None else px
    py = YY + .5 if py is None else py
    best = np.full(px.shape, np.inf)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((px - x0) * dx + (py - y0) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
        best = np.minimum(best, np.hypot(px - (x0 + t * dx), py - (y0 + t * dy)))
    return best


def raster_line(pts):
    """4-connected cells along a polyline (cell coords), in order, no repeats."""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        x, y = int(round(x0)), int(round(y0))
        x1, y1 = int(round(x1)), int(round(y1))
        n = max(abs(x1 - x), abs(y1 - y), 1) * 4
        for i in range(n + 1):
            t = i / n
            cx = int(round(x + (x1 - x) * t))
            cy = int(round(y + (y1 - y) * t))
            if out and (cx, cy) == out[-1]:
                continue
            if out:
                px, py = out[-1]
                if cx != px and cy != py:           # diagonal: insert the orthogonal step
                    out.append((cx, py))
            out.append((cx, cy))
    return out


def edt_signed(mask):
    """Signed Euclidean distance of a boolean mask (+ inside to the nearest outside cell, - outside)."""
    edge = mask & ~(np.roll(mask, 1, 0) & np.roll(mask, -1, 0) & np.roll(mask, 1, 1) & np.roll(mask, -1, 1))
    edge2 = ~mask & (np.roll(mask, 1, 0) | np.roll(mask, -1, 0) | np.roll(mask, 1, 1) | np.roll(mask, -1, 1))
    pts = np.argwhere(edge | edge2).astype(float) + .5
    if not len(pts):
        return np.where(mask, 1e3, -1e3)
    cy, cx = YY.ravel() + .5, XX.ravel() + .5
    best = np.full(cy.shape, np.inf)
    for i in range(0, len(pts), 256):
        p = pts[i:i + 256]
        d = np.hypot(cy[:, None] - p[None, :, 0], cx[:, None] - p[None, :, 1]).min(axis=1)
        best = np.minimum(best, d)
    best = best.reshape(mask.shape) - .5
    return np.where(mask, best, -best)


def bilinear(a, px, py):
    """Sample a raster at fractional cell-centre coords (clamped)."""
    fx = np.clip(px - .5, 0, a.shape[1] - 1.001)
    fy = np.clip(py - .5, 0, a.shape[0] - 1.001)
    x0, y0 = fx.astype(int), fy.astype(int)
    tx, ty = fx - x0, fy - y0
    return (a[y0, x0] * (1 - tx) + a[y0, x0 + 1] * tx) * (1 - ty) + (a[y0 + 1, x0] * (1 - tx) + a[y0 + 1, x0 + 1] * tx) * ty


def flood(passable, seeds):
    """BFS from seeds over a boolean grid (4-connected); returns the reached mask."""
    seen = np.zeros(passable.shape, bool)
    q = deque()
    for x, y in seeds:
        if 0 <= x < N and 0 <= y < N and passable[y, x] and not seen[y, x]:
            seen[y, x] = True
            q.append((x, y))
    while q:
        x, y = q.popleft()
        for dx, dy in D4:
            nx, ny = x + dx, y + dy
            if 0 <= nx < N and 0 <= ny < N and passable[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                q.append((nx, ny))
    return seen


def bfs_dist(passable, seeds):
    """Step distances (4-connected) from seeds; -1 unreachable."""
    dist = np.full(passable.shape, -1, int)
    q = deque()
    for x, y in seeds:
        if passable[y, x] and dist[y, x] < 0:
            dist[y, x] = 0
            q.append((x, y))
    while q:
        x, y = q.popleft()
        for dx, dy in D4:
            nx, ny = x + dx, y + dy
            if 0 <= nx < passable.shape[1] and 0 <= ny < passable.shape[0] and passable[ny, nx] and dist[ny, nx] < 0:
                dist[ny, nx] = dist[y, x] + 1
                q.append((nx, ny))
    return dist


def components(mask):
    """Label 4-connected components; returns (labels, sizes) with label 0 = background."""
    lab = np.zeros(mask.shape, int)
    sizes = [0]
    k = 0
    for y, x in np.argwhere(mask):
        if lab[y, x]:
            continue
        k += 1
        lab[y, x] = k
        q = deque([(x, y)])
        n = 0
        while q:
            cx, cy = q.popleft()
            n += 1
            for dx, dy in D4:
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < mask.shape[1] and 0 <= ny < mask.shape[0] and mask[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = k
                    q.append((nx, ny))
        sizes.append(n)
    return lab, np.array(sizes)


def disc(cx, cy, r):
    return np.hypot(XX + .5 - (cx + .5), YY + .5 - (cy + .5)) <= r
