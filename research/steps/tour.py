"""Shared BFS and tour helpers (nearest neighbour + 2-opt, fixed start and end)."""
from collections import deque

def bfs(start, passable, W, H, wrap=False, blocked_end=None):
    """Distances from `start` (or a list of starts) over 4-neighbours. passable(x, y) -> bool.
    blocked_end: cells you may step onto but not through (teleports, doors); they get a distance."""
    starts = start if isinstance(start, list) else [start]
    dist = {s: 0 for s in starts}
    q = deque(starts)
    while q:
        c = q.popleft()
        if blocked_end and c in blocked_end and dist[c] > 0:
            continue
        x, y = c
        d = dist[c] + 1
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if wrap:
                nx %= W; ny %= H
            elif not (0 <= nx < W and 0 <= ny < H):
                continue
            n = (nx, ny)
            if n in dist:
                continue
            if passable(nx, ny) or (blocked_end and n in blocked_end):
                dist[n] = d
                q.append(n)
    return dist

def tour(points, dmat, start, end=None):
    """points: indices; dmat[i][j] distances. Visit all points from start, finish at end (if given)."""
    rest = [p for p in points if p != start and p != end]
    route = [start]
    cur = start
    while rest:
        nxt = min(rest, key=lambda p: dmat[cur][p])
        route.append(nxt); rest.remove(nxt); cur = nxt
    if end is not None and end != start:
        route.append(end)
    def length(r):
        return sum(dmat[r[i]][r[i + 1]] for i in range(len(r) - 1))
    best = length(route)
    improved = True
    lo = 1
    hi_off = 1 if end is not None else 0
    while improved:
        improved = False
        for i in range(lo, len(route) - 1 - hi_off + 1):
            for j in range(i + 1, len(route) - hi_off):
                r2 = route[:i] + route[i:j + 1][::-1] + route[j + 1:]
                l2 = length(r2)
                if l2 < best:
                    route, best, improved = r2, l2, True
    return best, route
