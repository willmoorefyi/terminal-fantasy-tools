import numpy as np
def runs(m, axis, n):
    """True where m lies on a straight run of >= n along axis."""
    a = m if axis == 0 else m.T
    out = np.zeros_like(a)
    H, W = a.shape
    for x in range(W):
        col = a[:, x]; y = 0
        while y < H:
            if col[y]:
                e = y
                while e < H and col[e]: e += 1
                if e - y >= n: out[y:e, x] = True
                y = e
            else: y += 1
    return out if axis == 0 else out.T
def clean(img, rows=None, lo=110, hi=228, sat=34, run=9, share=0.45, k=3):
    a = np.asarray(img).copy()
    rgb = a[..., :3].astype(int); al = a[..., 3] > 0
    mx, mn = rgb.max(-1), rgb.min(-1)
    cand = al & (mx - mn < sat) & (mx >= lo) & (mx <= hi)
    base = al & (mx - mn < sat) & (mx > hi)
    if rows is not None:
        band = np.zeros_like(cand); band[rows[0]:rows[1]] = True; cand &= band
    dark = al & (mx < hi)
    prot = runs(dark, 0, run) | runs(dark, 1, run)
    H, W = cand.shape
    pad = np.pad(cand, k); padb = np.pad(base, k)
    out = a.copy()
    ys, xs = np.where(cand & ~prot)
    for y, x in zip(ys, xs):
        win = pad[y:y + 2 * k + 1, x:x + 2 * k + 1]
        if win.mean() > share: continue
        wb = padb[y:y + 2 * k + 1, x:x + 2 * k + 1]
        if wb.sum() < 4: continue
        yy, xx = np.where(wb)
        cols = a[yy + y - k, xx + x - k, :3]
        vals, cnt = np.unique(cols, axis=0, return_counts=True)
        out[y, x, :3] = vals[cnt.argmax()]
    return out
