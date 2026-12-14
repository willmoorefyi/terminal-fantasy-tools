"""LM pilot pixelizer: cut-out render -> w*T x h*T native landmark (scratch)."""
import sys, json
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src')
import numpy as np
from PIL import Image, ImageFilter
from gen.pixelize import snap15, kmeans, flood_bg, components, OUTLINE
T = 48
SIZE = {'volcano': (3, 2), 'windmill': (2, 3), 'cave_mouth': (2, 2), 'buried_hull': (3, 2)}

def cutout(raw_path, nobg_path=None, tol=28):
    if nobg_path:
        im = np.asarray(Image.open(nobg_path).convert('RGBA'))
        return im[..., :3], im[..., 3] > 128
    rgb = np.asarray(Image.open(raw_path).convert('RGB'))
    fg = ~flood_bg(rgb, tol)
    light = rgb.min(axis=2) > 215                      # pale anti-aliased fringe / drop shadow next to the background
    for _ in range(3):
        bg = ~fg
        nb = np.zeros_like(bg); nb[1:] |= bg[:-1]; nb[:-1] |= bg[1:]; nb[:, 1:] |= bg[:, :-1]; nb[:, :-1] |= bg[:, 1:]
        fg &= ~(light & nb)
    return rgb, fg

def keep_main(mask, min_frac=0.02, drop_float=True):
    small = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).resize((mask.shape[1] // 8, mask.shape[0] // 8), Image.BOX)) > 100
    lab, n = components(small)
    if n == 0: return mask
    sizes = [(lab == i).sum() for i in range(1, n + 1)]
    big = max(sizes); keep = np.zeros_like(small)
    for i, s in enumerate(sizes, 1):
        if s >= min_frac * big: keep |= lab == i
    keep = np.asarray(Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).resize(mask.shape[::-1], Image.NEAREST)) > 0
    return mask & keep

def pix(name, rgb, mask, fill=0.92, colors=14, hfill=None, seed=0, outline='selective', sharpen=1.0, bottom_pad=1, apron=0.0):
    w, h = SIZE[name]; W, H = int(w * T), int(h * T)
    mask = keep_main(mask)
    ys, xs = np.where(mask)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgb, mask = rgb[y0:y1, x0:x1], mask[y0:y1, x0:x1]
    bw, bh = x1 - x0, y1 - y0
    s = min((W - 2) * fill / bw, (H - 2) * (hfill or fill) / bh)
    tw, th = max(1, round(bw * s)), max(1, round(bh * s))
    rgba = np.dstack([rgb, mask * 255]).astype(np.uint8)
    pm = rgba.astype(np.float32); pm[..., :3] *= pm[..., 3:4] / 255
    small = np.asarray(Image.fromarray(pm.astype(np.uint8), 'RGBA').resize((tw, th), Image.BOX)).astype(np.float32)
    a = small[..., 3]; col = np.where(a[..., None] > 0, small[..., :3] * 255 / np.maximum(a[..., None], 1), 0)
    if sharpen:
        im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1, int(60 * sharpen), 2))
        col = np.asarray(im).astype(np.float32)
    solid = a > 127
    px = col[solid]
    rng = np.random.default_rng(seed)
    cent = snap15(kmeans(px[rng.choice(len(px), min(len(px), 20000), replace=False)], colors, seed=seed)).astype(np.float32)
    lab = ((px[:, None] - cent[None]) ** 2).sum(-1).argmin(1)
    q = np.zeros((th, tw, 3), np.float32); q[solid] = cent[lab]
    li = np.full((th, tw), -1); li[solid] = lab
    # speckle: a lone pixel whose 4 neighbours share another colour takes it
    for y in range(1, th - 1):
        for x in range(1, tw - 1):
            if li[y, x] < 0: continue
            nb = [li[y - 1, x], li[y + 1, x], li[y, x - 1], li[y, x + 1]]
            if nb.count(nb[0]) >= 3 and nb[0] >= 0 and nb[0] != li[y, x] and nb.count(li[y, x]) == 0:
                lum_self = q[y, x].sum(); lum_nb = cent[nb[0]].sum()
                if abs(lum_self - lum_nb) < 200:      # keep strong highlights / ink
                    li[y, x] = nb[0]; q[y, x] = cent[nb[0]]
    out = np.zeros((H, W, 4), np.uint8)
    fig = np.zeros((th + 2, tw + 2, 4), np.uint8)
    fig[1:-1, 1:-1, :3] = q.astype(np.uint8); fig[1:-1, 1:-1, 3] = solid * 255
    al = fig[..., 3] > 0
    ring = np.zeros_like(al)
    ring[1:] |= al[:-1]; ring[:-1] |= al[1:]; ring[:, 1:] |= al[:, :-1]; ring[:, :-1] |= al[:, 1:]
    ring &= ~al
    if apron:                                            # no outline round the ground apron: it melts into the terrain
        rows = np.where(al.any(1))[0]; cut = int(rows.max() - apron * (rows.max() - rows.min()))
        ring[cut:] = False
    if outline == 'selective':      # dark tint of the touching figure colour (SNES "sel-out")
        src = np.zeros_like(fig[..., :3], dtype=np.float32); cnt = np.zeros(al.shape, np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sh = np.roll(np.roll(fig, dy, 0), dx, 1); m = sh[..., 3] > 0
            src += sh[..., :3] * m[..., None]; cnt += m
        oc = snap15(src / np.maximum(cnt[..., None], 1) * 0.28 + np.array(OUTLINE) * 0.5)
        fig[ring, :3] = oc[ring]
    else:
        fig[ring, :3] = OUTLINE
    fig[ring, 3] = 255
    fh, fw = fig.shape[:2]
    ox = (W - fw) // 2; oy = H - bottom_pad - fh
    fy0 = max(0, -oy); oy = max(0, oy)
    out[oy:oy + fh - fy0, ox:ox + fw] = fig[fy0:, :]
    return Image.fromarray(out, 'RGBA'), {"fig_px": [fw, fh], "colors": colors, "fill": fill}

if __name__ == '__main__':
    name, raw, nobg, dst = sys.argv[1:5]
    kw = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
    rgb, m = cutout(raw, None if nobg == '-' else nobg)
    im, info = pix(name, rgb, m, **kw); im.save(dst); print(info)
