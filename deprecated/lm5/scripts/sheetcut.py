"""LM5: a structure-guided 3x3 render (or a 3x1 back strip) -> native 48x96 field cells (scale 1/6 = the guide's)."""
import sys
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src')
import numpy as np
from PIL import Image
from gen import landmark_pix as LP
from gen.pixelize import OUTLINE, components, flood_bg, kmeans, snap15

GW, GH, FOOT = 48, 96, 93
ERODE = 7

def cell_masks(raw, rows, tol=14):
    rgb = np.asarray(raw.convert('RGB')); fg = ~flood_bg(rgb, tol)
    from PIL import ImageFilter
    fg = np.asarray(Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(ERODE))) > 127
    H, W = fg.shape; ch, cw = H // rows, W // 3
    out = []
    for r in range(rows):
        for c in range(3):
            m = np.zeros_like(fg); sub = fg[r*ch:(r+1)*ch, c*cw:(c+1)*cw]
            lab, n = components(sub)
            if n:
                sizes = np.bincount(lab.ravel())[1:]; big = sizes.argmax() + 1
                keep = lab == big
                ys, xs = np.where(keep); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
                for i, s in enumerate(sizes, 1):      # attached-looking pieces inside the figure box (wing tips)
                    if i != big and s >= 0.01 * sizes.max():
                        yy, xx = np.where(lab == i)
                        if yy.min() >= y0 and yy.max() <= y1 + 4 and xx.min() >= x0 - 4 and xx.max() <= x1 + 4:
                            keep |= lab == i
                m[r*ch:(r+1)*ch, c*cw:(c+1)*cw] = keep
            out.append((r, c, m))
    return rgb, out, ch, cw

def down(rgb, m, box, size):
    x0, y0, x1, y1 = box
    rgba = np.dstack([rgb[y0:y1, x0:x1], m[y0:y1, x0:x1] * 255]).astype(np.float32)
    rgba[..., :3] *= rgba[..., 3:4] / 255
    sm = np.asarray(Image.fromarray(rgba.astype(np.uint8), 'RGBA').resize(size, Image.BOX)).astype(np.float32)
    a = sm[..., 3]; col = np.where(a[..., None] > 0, sm[..., :3] * 255 / np.maximum(a[..., None], 1), 0)
    col = np.asarray(Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).filter(
        __import__('PIL.ImageFilter', fromlist=['x']).UnsharpMask(1, 60, 2))).astype(np.float32)
    return col, a > 170

def frames(raw, rows):
    rgb, cells, ch, cw = cell_masks(raw, rows)
    out = []
    for r, c, m in cells:
        col, solid = down(rgb, m, (c*cw, r*ch, (c+1)*cw, (r+1)*ch), (GW, GH))
        out.append((col, solid))
    return out

def quantize(frs, colors=16, seed=0):
    px = np.concatenate([c[s] for c, s in frs])
    rng = np.random.default_rng(seed)
    cent = snap15(kmeans(px[rng.choice(len(px), min(len(px), 20000), replace=False)], colors, seed=seed)).astype(np.float32)
    res = []
    for col, solid in frs:
        q = np.zeros((GH, GW, 4), np.uint8)
        lab = ((col[solid][:, None] - cent[None]) ** 2).sum(-1).argmin(1)
        q[solid, :3] = cent[lab]; q[solid, 3] = 255
        # lone pixels (speckle): drop isolated alpha pixels
        al = q[..., 3] > 0
        nb = np.zeros_like(al, np.int8)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): nb += np.roll(np.roll(al, dy, 0), dx, 1)
        q[al & (nb == 0)] = 0
        res.append(outline(q))
    return res

def outline(q):
    al = q[..., 3] > 0
    ring = np.zeros_like(al)
    ring[1:] |= al[:-1]; ring[:-1] |= al[1:]; ring[:, 1:] |= al[:, :-1]; ring[:, :-1] |= al[:, 1:]
    ring &= ~al
    src = np.zeros(q.shape[:2] + (3,), np.float32); cnt = np.zeros(al.shape, np.float32)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sh = np.roll(np.roll(q, dy, 0), dx, 1); mm = sh[..., 3] > 0
        src += sh[..., :3] * mm[..., None]; cnt += mm
    oc = snap15(src / np.maximum(cnt[..., None], 1) * 0.2 + np.array(OUTLINE) * 0.7)
    q = q.copy(); q[ring, :3] = oc[ring]; q[ring, 3] = 255
    return q

def place(q):
    """bottom of the figure on FOOT; figure kept within the cell."""
    ys = np.where(q[..., 3].any(1))[0]
    dy = FOOT - ys.max()
    out = np.zeros_like(q)
    if dy >= 0: out[dy:] = q[:GH - dy]
    else: out[:GH + dy] = q[-dy:]
    return Image.fromarray(out, 'RGBA')

def sheet(rows_src, colors=16):
    """rows_src: [(raw image, rows in it, row index)] for down, up, side -> 144x288 field.png (side row as drawn)."""
    picked = []
    for raw, rows, ri in rows_src:
        fr = frames(raw, rows); picked += fr[ri*3:ri*3+3]
    q = quantize(picked, colors)
    out = Image.new('RGBA', (3*GW, 3*GH))
    for i, f in enumerate(q): out.alpha_composite(place(f), ((i % 3) * GW, (i // 3) * GH))
    return out
