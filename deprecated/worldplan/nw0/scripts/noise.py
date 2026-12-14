"""NW-0 scratch: one value noise, fbm, ridged noise and domain warp on global cells (seeded numpy only)."""
import numpy as np

N = 256
YY, XX = np.mgrid[0:N, 0:N].astype(float)


def vnoise(cell, seed, px=None, py=None):
    """Smooth value noise with lattice spacing `cell`, sampled at (px, py) (default the cell centres)."""
    px = XX + .5 if px is None else px
    py = YY + .5 if py is None else py
    m = int(N / cell) + 8
    g = np.random.default_rng(seed).random((m, m))
    fx, fy = px / cell + 2, py / cell + 2
    fx = np.clip(fx, 0, m - 2.001)
    fy = np.clip(fy, 0, m - 2.001)
    x0, y0 = fx.astype(int), fy.astype(int)
    tx, ty = fx - x0, fy - y0
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a, b, c, d = g[y0, x0], g[y0, x0 + 1], g[y0 + 1, x0], g[y0 + 1, x0 + 1]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


def fbm(seed, cells=(40, 20, 10, 5, 2.5), gain=0.55, px=None, py=None):
    """Sum of octaves, centred on 0, standard deviation STD."""
    out, amp, tot = 0.0, 1.0, 0.0
    for i, c in enumerate(cells):
        out = out + amp * vnoise(c, seed * 31 + i, px, py)
        tot += amp
        amp *= gain
    out = out / tot
    return (out - out.mean()) / (out.std() + 1e-9) * STD


STD = 0.3          # every fbm field is normalised to this standard deviation (so an amplitude is in cells)


def ridged(seed, cells=(12, 6, 3)):
    """1 on crests, 0 in the folds."""
    return np.clip(1 - np.abs(2 * fbm(seed, cells)), 0, 1)
