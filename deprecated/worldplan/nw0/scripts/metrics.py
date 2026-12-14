"""NW-0 scratch: G-NW1-3 exactly as 0.1.1 defines them (sea is `o` only; runs on grid lines; chunk lines 16)."""
import numpy as np

CLASS = {"o": 0, "≈": 1, "r": 1, "m": 2, "f": 3, "s": 4, "w": 5, "n": 6, "t": 7, ".": 8, ",": 8, ":": 8, "=": 8}


def _runs(e, side, ex):
    """Runs along axis 1 of edge arrays: e (edge present), side (sea side flag), ex (edge touches an exempt cell).
    Returns list of (line, start, length, all_exempt)."""
    out = []
    H, L = e.shape
    for i in range(H):
        j = 0
        while j < L:
            if not e[i, j]:
                j += 1
                continue
            k = j
            allx = True
            while k < L and e[i, k] and side[i, k] == side[i, j]:
                allx &= bool(ex[i, k])
                k += 1
            out.append((i, j, k - j, allx))
            j = k
    return out


def coast_runs(g, exempt=None):
    sea = g == "o"
    ex = np.zeros(g.shape, bool) if exempt is None else exempt
    # vertical edges between columns x and x+1, running along y: arrays indexed [x, y]
    ev = (sea[:, :-1] != sea[:, 1:]).T
    sv = sea[:, :-1].T
    xv = (ex[:, :-1] | ex[:, 1:]).T
    # horizontal edges between rows y and y+1, running along x: [y, x]
    eh = sea[:-1, :] != sea[1:, :]
    shh = sea[:-1, :]
    xh = ex[:-1, :] | ex[1:, :]
    runs = [("v",) + r for r in _runs(ev, sv, xv)] + [("h",) + r for r in _runs(eh, shh, xh)]
    return runs, int(ev.sum() + eh.sum()), int((~sea).sum())


def chunk_runs(g, exempt=None, chunk=16):
    cls = np.vectorize(lambda c: CLASS.get(c, 8))(g)
    ex = np.zeros(g.shape, bool) if exempt is None else exempt
    out = []
    H, W = g.shape
    for x in range(chunk, W, chunk):              # the line between columns x-1 and x
        e = cls[:, x - 1] != cls[:, x]
        xx = ex[:, x - 1] | ex[:, x]
        out += [("v", x, s, n, a) for _, s, n, a in _runs(e[None, :], np.zeros((1, H), bool), xx[None, :])]
    for y in range(chunk, H, chunk):
        e = cls[y - 1, :] != cls[y, :]
        xx = ex[y - 1, :] | ex[y, :]
        out += [("h", y, s, n, a) for _, s, n, a in _runs(e[None, :], np.zeros((1, W), bool), xx[None, :])]
    return out


def gates(g, exempt=None):
    runs, edges, land = coast_runs(g, exempt)
    idx = edges / np.sqrt(max(land, 1))
    fails1 = [r for r in runs if r[3] > 6 and not r[4]]
    ge8 = [r for r in runs if r[3] >= 8]
    cr = chunk_runs(g, exempt)
    fails3 = [r for r in cr if r[3] > 6 and not r[4]]
    return {
        "coast_edges": edges, "land": land, "G2_index": round(float(idx), 1),
        "G1_fail_runs_gt6": len(fails1), "G1_longest": max([r[3] for r in runs], default=0),
        "G1_longest_nonexempt": max([r[3] for r in runs if not r[4]], default=0),
        "runs_ge8": len(ge8), "G3_fail_runs_gt6": len(fails3),
        "G3_longest": max([r[3] for r in cr if not r[4]], default=0),
        "G1_fail_list": [(r[0], r[1], r[2], r[3]) for r in sorted(fails1, key=lambda r: -r[3])[:12]],
        "G3_fail_list": [(r[0], r[1], r[2], r[3]) for r in sorted(fails3, key=lambda r: -r[3])[:12]],
    }


def shares(g):
    land = g != "o"
    n = max(int(land.sum()), 1)
    return {k: round(100 * float((g == c).sum()) / n, 1) for k, c in
            (("mountain", "m"), ("forest", "f"), ("sand", "s"), ("swamp", "w"), ("tundra", "t"), ("snow", "n"),
             ("river", "r"), ("lake", "≈"), ("grass", "."))}
