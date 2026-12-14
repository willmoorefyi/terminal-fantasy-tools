"""PA scratch: a pseudo-3D proxy of LM2 b_7 (the approved side view), rendered from any yaw / elevation.

Ship coords in b_7 native px: X = column (bow +X, the approved file faces right), Z = -row (up), Y lateral.
Envelope = a solid of revolution; hull = a U-section boat; cabin = a box; sail, spar and stern curl = flat cards at
Y = 0 cut straight from b_7; struts = thin posts. Colours are sampled from b_7 by (X, row) (side projection).
Point splats into a z-buffer at SS px per native px; normals from the depth gradient; light from the top left.
"""
from __future__ import annotations
import sys
import numpy as np
from PIL import Image, ImageFilter

B7 = '/Users/wlmmoor/personal/ff-game/assets-src/gen/approved/vehicles/airship.png'
src = np.asarray(Image.open(B7).convert('RGBA')).astype(np.float32)
H7, W7 = src.shape[:2]
ALPHA = src[..., 3] > 128

ZC = 36.5          # envelope axis row
R = 26.5           # envelope radius
EX0, EX1 = 40.0, 170.0
CREAM = np.array([236, 222, 190.]); WOOD = np.array([120, 78, 44.]); DECK = np.array([150, 100, 58.])
BRASS = np.array([190, 140, 60.]); DARK = np.array([70, 44, 28.])


def env_r(X):
    u = (X - EX0) / (EX1 - EX0); m = 0.6
    t = np.where(u < m, (m - u) / m, (u - m) / (1 - m))
    p = np.where(u < m, 1.5, 2.6)
    return R * np.clip(1 - np.clip(t, 0, 1) ** p, 0, 1) ** (1 / p)


def sample(X, row, fallback, mask=None):
    xi = np.clip(np.round(X).astype(int), 0, W7 - 1); yi = np.clip(np.round(row).astype(int), 0, H7 - 1)
    c = src[yi, xi, :3].copy(); ok = ALPHA[yi, xi]
    if mask is not None: ok &= mask[yi, xi]
    c[~ok] = fallback
    return c


# region masks on b_7 (native px)
rows, cols = np.mgrid[0:H7, 0:W7]
in_env = (np.abs(rows - ZC) <= env_r(cols.astype(float)) + 0.5) & (cols >= EX0) & (cols <= EX1)
sail_mask = ALPHA & ~in_env & (rows < 36) & (cols >= 44) & (cols <= 118)
curl_mask = ALPHA & (cols <= 36) & (rows >= 52) & (rows <= 82)
env_tex = in_env & ALPHA & ~((rows < 30) & (cols < 82))      # the sail covers the tail's top in the side view
# fill the envelope texture's holes column-wise from the nearest good row of the mirrored angle
envc = src[..., :3].copy()
for x in range(int(EX0), int(EX1) + 1):
    good = np.where(env_tex[:, x])[0]
    if len(good) == 0: continue
    for y in np.where(in_env[:, x] & ~env_tex[:, x])[0]:
        y2 = int(round(2 * ZC - y))                           # the same height on the lower half is shaded; use the
        y2 = good[np.argmin(np.abs(good - y))]                # nearest good row instead
        envc[y, x] = src[y2, x, :3]


# clean: outline-dark envelope pixels take the nearest lighter pixel of their column toward the axis
envc_clean = envc.copy()
lum = envc.mean(2)
for x in range(int(EX0), int(EX1) + 1):
    for y in np.where(in_env[:, x] & (lum[:, x] < 75))[0]:
        step = 1 if y < ZC else -1; yy = y
        while 0 <= yy < H7 and in_env[yy, x] and lum[yy, x] < 75 and abs(yy - ZC) > 1: yy += step
        envc_clean[y, x] = envc[yy, x]


def deck_row(X):
    return np.where(X > 112, 77 - (X - 112) * 0.5, np.where(X < 44, 77 - (44 - X) * 0.6, 77.0))


keel = np.full(W7, np.nan)
for x in range(30, 140):
    ys = np.where(ALPHA[:, x] & (rows[:, x] > 70))[0]
    if len(ys): keel[x] = ys.max()


def keel_row(X):
    xi = np.clip(np.round(X).astype(int), 30, 139)
    k = keel[xi]; return np.where(np.isnan(k), 90, k)


def beam(X):
    u = np.clip((X - 33) / (138 - 33), 0, 1)
    return 15.0 * np.clip(np.where(u < 0.25, 0.55 + 0.45 * (u / 0.25) ** 0.7, np.where(u > 0.6, 1 - ((u - 0.6) / 0.4) ** 1.6, 1)), 0, 1)


def build(n=1.0):
    P, C = [], []
    # envelope
    X, ph = np.meshgrid(np.linspace(EX0, EX1, int(1400 * n)), np.linspace(0, 2 * np.pi, int(1400 * n)))
    X = X.ravel(); ph = ph.ravel(); r = env_r(X)
    Y = r * np.sin(ph); Z = -ZC + r * np.cos(ph)
    row = ZC - r * np.cos(ph)
    Xs = np.clip(X, 54, 158)                                   # the ends' side pixels are outline: sample the body
    rs = ZC - np.minimum(r, env_r(Xs) - 1.5) * np.cos(ph) * (env_r(Xs) - 1.5) / np.maximum(r, 1e-3)
    rs = ZC - (env_r(Xs) - 2.0) * np.cos(ph)
    xi = np.clip(np.round(Xs).astype(int), 0, W7 - 1); yi = np.clip(np.round(rs).astype(int), 0, H7 - 1)
    col = envc_clean[yi, xi].copy(); bad = ~in_env[yi, xi]; col[bad] = CREAM
    # the longitudinal gores of b_7 run along the hull; add seams every 30 deg so the end-on views show spokes
    seam = (np.abs(((ph / (np.pi / 6)) % 1) - 0.5) > 0.475)
    col[seam] = col[seam] * 0.8
    P.append(np.c_[X, Y, Z]); C.append(col)
    # nose cap: a brass disc + hub at the bow tip
    rr, th = np.meshgrid(np.linspace(0, 9, 120), np.linspace(0, 2 * np.pi, 400))
    rr = rr.ravel(); th = th.ravel()
    Xn = EX1 - 3 + 0 * rr; P.append(np.c_[Xn + 2.5 * (1 - rr / 9), rr * np.sin(th), -ZC + rr * np.cos(th)])
    cn = np.where((rr < 3.5)[:, None], DARK, np.where((rr > 7.5)[:, None], DARK * 1.2, BRASS))
    C.append(cn)
    # hull sides: s in [0,1] from deck (0) to keel (1), side = +-1
    X, s, sd = np.meshgrid(np.linspace(33, 138, int(900 * n)), np.linspace(0, 1, int(160 * n)), [-1, 1])
    X = X.ravel(); s = s.ravel(); sd = sd.ravel()
    d0 = deck_row(X); k = keel_row(X); row = d0 + (k - d0) * s
    Y = sd * beam(X) * np.sqrt(np.clip(1 - s ** 2.2, 0, 1))
    P.append(np.c_[X, Y, -row]); C.append(sample(X, row, WOOD))
    # transom at the stern end (X=33): fill between the two sides
    s, t = np.meshgrid(np.linspace(0, 1, 120), np.linspace(-1, 1, 120)); s = s.ravel(); t = t.ravel()
    X = np.full_like(s, 33.0); d0 = deck_row(X); k = keel_row(X); row = d0 + (k - d0) * s
    Y = t * beam(X) * np.sqrt(np.clip(1 - s ** 2.2, 0, 1))
    P.append(np.c_[X, Y, -row]); C.append(np.tile(WOOD * 0.85, (len(s), 1)))
    # deck with planks along X and a brass rail at the edge
    X, t = np.meshgrid(np.linspace(33, 138, int(900 * n)), np.linspace(-1, 1, int(200 * n))); X = X.ravel(); t = t.ravel()
    Y = t * beam(X) * 0.98; row = deck_row(X)
    cd = np.tile(DECK, (len(X), 1)); cd[(np.abs((Y / 3.0) % 1 - 0.5) > 0.42)] *= 0.7
    cd[np.abs(t) > 0.9] = BRASS * 0.9
    P.append(np.c_[X, Y, -row + 0.01]); C.append(cd)
    # cabin box X 55..95, rows 63..77, |Y| < 9
    def box(x0, x1, r0, r1, w, cside, ctop):
        out_p, out_c = [], []
        g = 140
        a, b = np.meshgrid(np.linspace(x0, x1, g), np.linspace(r0, r1, g)); a = a.ravel(); b = b.ravel()
        for sy in (-w, w):
            out_p.append(np.c_[a, np.full_like(a, sy), -b]); out_c.append(sample(a, b, cside))
        a, b = np.meshgrid(np.linspace(-w, w, g), np.linspace(r0, r1, g)); a = a.ravel(); b = b.ravel()
        for sx in (x0, x1):
            out_p.append(np.c_[np.full_like(a, sx), a, -b]); out_c.append(np.tile(cside, (len(a), 1)))
        a, b = np.meshgrid(np.linspace(x0, x1, g), np.linspace(-w, w, g)); a = a.ravel(); b = b.ravel()
        out_p.append(np.c_[a, b, np.full_like(a, -r0)]); out_c.append(np.tile(ctop, (len(a), 1)))
        return out_p, out_c
    bp, bc = box(55, 95, 63, 77, 9, WOOD * 1.1, DARK * 1.3); P += bp; C += bc
    # cards at Y = 0: sail + spar, stern curl
    for m in (sail_mask, curl_mask):
        ys, xs = np.where(m)
        sub = np.linspace(-0.5, 0.5, 6)
        ox, oy = np.meshgrid(sub, sub); ox = ox.ravel(); oy = oy.ravel()
        X = (xs[:, None] + ox).ravel(); row = (ys[:, None] + oy).ravel()
        for yo in (-1.0, 0.0, 1.0):
            P.append(np.c_[X, np.full_like(X, yo), -row]); C.append(np.repeat(src[ys, xs, :3], len(ox), axis=0))
    # two short brass funnels on the deck behind the bow (the raw render's pair)
    for fx in (114.0, 120.0):
        z = np.linspace(0, 1, 120); ang = np.linspace(0, 2 * np.pi, 40)
        zz, aa = np.meshgrid(z, ang); zz = zz.ravel(); aa = aa.ravel()
        d0 = deck_row(np.array([fx]))[0]; row = d0 - 9 * zz
        P.append(np.c_[fx + 2.2 * np.cos(aa), 2.2 * np.sin(aa), -row]); C.append(np.tile(BRASS, (len(zz), 1)))
    # struts: posts from the envelope's underside to the deck at Y = +-7
    for xs_ in (62, 100, 110, 124, 132):
        for sy in (-7, 7):
            z = np.linspace(0, 1, 300); ang = np.linspace(0, 2 * np.pi, 12)
            zz, aa = np.meshgrid(z, ang); zz = zz.ravel(); aa = aa.ravel()
            top = ZC + np.sqrt(np.maximum(env_r(np.array([float(xs_)])) ** 2 - sy ** 2, 0))[0] - 1
            row = top + (deck_row(np.array([float(xs_)]))[0] - top) * zz
            P.append(np.c_[xs_ + 0.8 * np.cos(aa), sy + 0.8 * np.sin(aa), -row]); C.append(np.tile(DARK * 1.4, (len(zz), 1)))
    return np.concatenate(P), np.concatenate(C)


def render(yaw_deg, elev_deg, ss=6, pts=None):
    """yaw 0 = seen from straight behind (camera at -X looking +X); 180 = from the front; 90 = the side."""
    Pp, Cc = pts if pts is not None else build()
    a = np.radians(yaw_deg); e = np.radians(elev_deg)
    f = np.array([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), -np.sin(e)])
    r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    c = Pp - np.array([100, 0, -50.0])
    sx = c @ r; sy = -(c @ u); dz = c @ f
    x0, y0 = sx.min() - 3, sy.min() - 3
    W = int((sx.max() - x0 + 3) * ss); Hh = int((sy.max() - y0 + 3) * ss)
    ix = ((sx - x0) * ss).astype(int); iy = ((sy - y0) * ss).astype(int)
    order = np.lexsort((dz, iy * W + ix))
    lin = (iy * W + ix)[order]
    first = np.r_[True, lin[1:] != lin[:-1]]
    sel = order[first]
    zb = np.full(Hh * W, np.inf); cb = np.zeros((Hh * W, 3))
    zb[(iy * W + ix)[sel]] = dz[sel]; cb[(iy * W + ix)[sel]] = Cc[sel]
    zb = zb.reshape(Hh, W); cb = cb.reshape(Hh, W, 3); m = np.isfinite(zb)
    # close the splat holes
    mi = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    m2 = np.asarray(mi) > 0
    zb, cb = fill(zb, cb, m, m2)
    return shade(zb, cb, m2, ss), m2


def fill(zb, cb, m, want, passes=4):
    zb = zb.copy(); cb = cb.copy(); have = m.copy()
    for _ in range(passes):
        need = want & ~have
        if not need.any(): break
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            sh = np.roll(np.roll(have, dy, 0), dx, 1)
            take = need & sh
            zb[take] = np.roll(np.roll(zb, dy, 0), dx, 1)[take]
            cb[take] = np.roll(np.roll(cb, dy, 0), dx, 1)[take]
            have |= take; need &= ~take
    return zb, cb


def shade(zb, cb, m, ss):
    z = np.where(m, zb, np.nan)
    # smooth depth, then a normal from its gradient (screen x right, y down, z away)
    zs = np.where(m, zb, 0.0); w = m.astype(float)
    k = max(1, ss // 2)
    def blur(a):
        out = a.copy()
        for _ in range(2):
            out = (np.roll(out, k, 0) + np.roll(out, -k, 0) + np.roll(out, k, 1) + np.roll(out, -k, 1) + out) / 5
        return out
    zsm = blur(zs) / np.maximum(blur(w), 1e-6)
    gx = (np.roll(zsm, -1, 1) - np.roll(zsm, 1, 1)) / 2 * ss
    gy = (np.roll(zsm, -1, 0) - np.roll(zsm, 1, 0)) / 2 * ss
    gx = np.clip(gx, -4, 4); gy = np.clip(gy, -4, 4)
    n = np.dstack([-gx, -gy, -np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array([-0.55, -0.65, -0.52]); L /= np.linalg.norm(L)
    lam = np.clip((n * L).sum(2), 0, 1)
    out = cb * (0.62 + 0.55 * lam)[..., None]
    out = np.clip(out, 0, 255)
    # depth-edge ink
    dz = np.maximum(np.abs(np.roll(zsm, 1, 0) - zsm), np.abs(np.roll(zsm, 1, 1) - zsm))
    rgba = np.dstack([out, m * 255]).astype(np.uint8)
    return rgba, dz


if __name__ == '__main__':
    print('import me')
