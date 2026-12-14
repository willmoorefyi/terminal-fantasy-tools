"""PA scratch: pixelize a render (proxy or Bedrock) to b_7's native scale and palette, plus mock-up helpers."""
from __future__ import annotations
import sys
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src')
from gen.pixelize import flood_bg, components  # noqa: E402

B7 = '/Users/wlmmoor/personal/ff-game/assets-src/gen/approved/vehicles/airship.png'
b7 = np.asarray(Image.open(B7).convert('RGBA'))
PAL = np.unique(b7[b7[..., 3] > 128][:, :3], axis=0).astype(np.float32)
OUT_C = PAL[np.argmin(PAL.sum(1))]


def cut_white(path, tol=30):
    rgb = np.asarray(Image.open(path).convert('RGB'))
    fg = ~flood_bg(rgb, tol)
    lab, n = components(fg)
    if n:
        sizes = np.bincount(lab.ravel())[1:]
        keep = np.zeros_like(fg)
        for i, s in enumerate(sizes, 1):
            if s >= 0.03 * sizes.max(): keep |= lab == i
        fg = keep
    # enclosed white pockets (between the envelope, the struts and the deck) are background too
    white = fg & (rgb.min(axis=2) > 236) & (rgb.max(axis=2) - rgb.min(axis=2) < 14)
    lab, n = components(white)
    if n:
        sizes = np.bincount(lab.ravel())
        big = np.isin(lab, np.where(sizes >= 150)[0]) & (lab > 0)
        fg &= ~big
    return np.dstack([rgb, fg * 255]).astype(np.uint8)


def to_native(rgba, height=None, width=None, scale=None, sy=1.0, pal=PAL, outline=True, sharpen=0.6):
    a = rgba[..., 3] > 128
    ys, xs = np.where(a)
    rgba = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = rgba.shape[:2]
    if scale is None:
        scale = (height / h) if height else (width / w)
    tw, th = max(1, round(w * scale)), max(1, round(h * scale * sy))
    pm = rgba.astype(np.float32); pm[..., :3] *= pm[..., 3:4] / 255
    sm = np.asarray(Image.fromarray(pm.astype(np.uint8)).resize((tw, th), Image.BOX)).astype(np.float32)
    al = sm[..., 3]; col = np.where(al[..., None] > 0, sm[..., :3] * 255 / np.maximum(al[..., None], 1), 0)
    if sharpen:
        col = np.asarray(Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).filter(
            ImageFilter.UnsharpMask(1, int(80 * sharpen), 2))).astype(np.float32)
    solid = al > 110
    q = pal[((col[..., None, :] - pal[None, None]) ** 2).sum(-1).argmin(-1)]
    out = np.zeros((th + 2, tw + 2, 4), np.uint8)
    out[1:-1, 1:-1, :3] = q; out[1:-1, 1:-1, 3] = solid * 255
    if outline:
        m = out[..., 3] > 0
        edge = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
        out[edge, :3] = OUT_C
    return out


def x(img, k):
    im = Image.fromarray(img) if isinstance(img, np.ndarray) else img
    return im.resize((im.width * k, im.height * k), Image.NEAREST)
