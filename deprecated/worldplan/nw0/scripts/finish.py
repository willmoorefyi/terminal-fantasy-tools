"""NW-0 scratch, the last tidy (3.1 biomes 'tidy'): seal stray water (a pocket left by the stamps becomes lake or
land), then break any coast run or chunk-line material run longer than 6 with a one-cell jog (counted and reported)."""
import numpy as np

import metrics
import spec
import today
from geom import components


def seal(g, meta):
    h = g.copy()
    for x, y in meta["bridge"][:4]:
        h[y, x] = "o"
    lab, sz = components(h == "o")
    ax, ay = spec.A1(today.ALDI_SEED)
    keep = {lab[ay, ax], lab[2, 2]}
    n = 0
    for k in range(1, len(sz)):
        if k in keep:
            continue
        m = (lab == k) & (g == "o")
        g[m] = "." if sz[k] < 6 else "≈"
        n += int(m.sum())
    return n


def jog(g, meta, frozen, rounds=10, cores=None):
    """One-cell jogs on runs > 6 (outside the exemptions): a bump on the run's midpoint cell (sea side becomes land of
    the neighbour's char, or land side becomes sea when the sea side is a hard sea)."""
    n = 0
    for _ in range(rounds):
        runs, _, _ = metrics.coast_runs(g, meta["exempt"])
        bad = [r for r in runs if r[3] > 6 and not r[4]]
        cr = [r for r in metrics.chunk_runs(g, meta["exempt"]) if r[3] > 6 and not r[4]]
        if not bad and not cr:
            break
        for k, line, s, ln, _ in bad:
            for j0 in range(s + 3, s + ln - 3, 6) if ln > 6 else []:
              for j in sorted(range(max(s + 1, j0 - 2), min(s + ln - 1, j0 + 3)), key=lambda q: abs(q - j0)):
                if k == "v":           # edge between (j, line) and (j, line+1): y = j, x = line / line+1
                    c1, c2 = (j, line), (j, line + 1)
                else:
                    c1, c2 = (line, j), (line + 1, j)
                sea_c, land_c = (c1, c2) if g[c1] == "o" else (c2, c1)
                dy, dx = sea_c[0] - land_c[0], sea_c[1] - land_c[1]
                wide = 0                                 # open water beyond the bumped cell, across the run
                y, x = sea_c[0] + dy, sea_c[1] + dx
                while 0 <= y < g.shape[0] and 0 <= x < g.shape[1] and g[y, x] == "o" and wide < 6:
                    wide += 1
                    y, x = y + dy, x + dx
                thick = 0                                # land behind the cut cell (a wall stays >= 3 wide)
                y, x = land_c[0] - dy, land_c[1] - dx
                while 0 <= y < g.shape[0] and 0 <= x < g.shape[1] and g[y, x] not in "o≈r" and thick < 4:
                    thick += 1
                    y, x = y - dy, x - dx
                if not frozen[sea_c] or (wide >= 4 and not meta["keep"][sea_c] and not meta["exempt"][sea_c]):
                    g[sea_c] = g[land_c] if g[land_c] in ".fstm" else "."
                elif not frozen[land_c] and not cores[land_c] and thick >= 3:
                    g[land_c] = "o"
                else:
                    continue
                n += 1
                break
        for k, line, s, ln, _ in cr:
            for j0 in range(s + 3, s + ln - 3, 6) if ln > 6 else []:
              for j in sorted(range(max(s + 1, j0 - 2), min(s + ln - 1, j0 + 3)), key=lambda q: abs(q - j0)):
                c1, c2 = ((j, line - 1), (j, line)) if k == "v" else ((line - 1, j), (line, j))
                a, b = g[c1], g[c2]
                if a in ".fstwn" and b in ".fstwnm" and not frozen[c1]:
                    g[c1] = b
                elif b in ".fstwn" and a in ".fstwnmr" and not frozen[c2]:
                    g[c2] = a
                elif a in ".fstwn" and b == "r" and not frozen[c1]:
                    g[c1] = b
                else:
                    continue
                n += 1
                break
    return n
