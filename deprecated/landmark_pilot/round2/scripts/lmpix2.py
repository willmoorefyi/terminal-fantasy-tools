"""LM2 cut-out cleaning on top of the round-1 pixelizer (scratch)."""
import sys, colorsys
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src'); sys.path.insert(0, '/tmp/lm-pilot')
import numpy as np
from PIL import Image, ImageFilter
from gen.pixelize import flood_bg
import lmpix
lmpix.SIZE.update({'tower': (2, 3), 'shrine': (2, 2), 'dock_post': (1, 1), 'sky_ring': (2, 2), 'ice_floe': (2, 2),
                   'waterfall': (2, 3), 'tent': (2, 2), 'dome': (2, 2), 'tuft': (1, 1), 'town_melmond': (2, 1),
                   'town_onrac': (2, 1), 'airship': (4, 2), 'ship': (4, 2), 'canoe': (1, 0.5), 'canoe_l': (1.5, 0.5)})

def _m(a): return Image.fromarray((a * 255).astype(np.uint8))
def _b(im): return np.asarray(im) > 127
def hsv(rgb):
    f = rgb.astype(np.float32) / 255; mx, mn = f.max(2), f.min(2); d = mx - mn
    s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    h = np.where(d == 0, 0, np.where(mx == r, ((g - b) / np.maximum(d, 1e-6)) % 6, np.where(mx == g, (b - r) / np.maximum(d, 1e-6) + 2, (r - g) / np.maximum(d, 1e-6) + 4))) * 60
    return h, s, mx

def clean(rgb, fg, rim=0, rim_lum=170, rim_sat=0.16, pocket=0, pocket_min=236, base_y=None, green_y=None, drop_hue=None, water_y=None, flip=False):
    """rim: peel up to `rim` px of light, low-saturation pixels inward from the background (a sticker rim);
    pocket: erase near-white blobs >= `pocket` px wide trapped inside the figure (background seen through gaps);
    base_y / green_y: fractions of the render height: drop every row from base_y, and grass-green pixels from green_y."""
    h, s, v = hsv(rgb)
    info = {}
    if rim:
        light = fg & (((v * 255) > rim_lum) & (s < rim_sat) | (rgb.min(2) > 200))
        reach = ~fg
        for _ in range(rim):
            grow = _b(_m(reach).filter(ImageFilter.MaxFilter(3))) & light
            if not (grow & ~reach).any(): break
            reach |= grow
        info['rim_px'] = int((reach & fg).sum()); fg = fg & ~reach
    if pocket:
        nw = fg & (rgb.min(2) >= pocket_min) & (s < 0.12)
        k = pocket | 1
        blob = _b(_m(nw).filter(ImageFilter.MinFilter(k)).filter(ImageFilter.MaxFilter(k)))
        blob = _b(_m(blob).filter(ImageFilter.MaxFilter(5))) & (rgb.min(2) > 200)
        info['pocket_px'] = int((blob & fg).sum()); fg = fg & ~blob
    H = fg.shape[0]
    if base_y is not None:
        fg = fg.copy(); fg[int(base_y * H):] = False
    if green_y is not None:
        gr = (h > 55) & (h < 165) & (s > 0.22)
        if drop_hue: gr |= drop_hue(h, s, v)
        band = np.zeros_like(fg); band[int(green_y * H):] = True
        fg = fg & ~(gr & band)
    if water_y is not None:                      # the sea the render draws under a ship: blue / cyan below the waterline
        wt = (h > 170) & (h < 235) & (s > 0.18)
        band = np.zeros_like(fg); band[int(water_y * H):] = True
        fg = fg & ~(wt & band)
    return fg, info

def cutout(raw, nobg=None, tol=28, **kw):
    if nobg:
        im = np.asarray(Image.open(nobg).convert('RGBA')); rgb, fg = im[..., :3], im[..., 3] > 128
    else:
        rgb = np.asarray(Image.open(raw).convert('RGB')); fg = ~flood_bg(rgb, tol)
    flip = kw.pop('flip', False)
    fg, info = clean(rgb, fg, **kw)
    if flip: rgb, fg = rgb[:, ::-1].copy(), fg[:, ::-1].copy()
    return rgb, fg, info

def hue_nudge(img, src=(180, 270), dst=28, sat_mul=0.55, sat_add=0.05, max_sat=0.6):
    """Recolour cool grey rock (hue in src, low saturation) toward a warm taupe hue (native art, after the palette)."""
    a = np.asarray(img).copy(); rgb = a[..., :3]
    out = rgb.copy()
    h, s, v = hsv(rgb)
    m = (a[..., 3] > 0) & (h >= src[0]) & (h <= src[1]) & (s < max_sat)
    for y, x in zip(*np.where(m)):
        r, g, b = colorsys.hsv_to_rgb(dst / 360, min(1, s[y, x] * sat_mul + sat_add), v[y, x])
        out[y, x] = [int(r * 255), int(g * 255), int(b * 255)]
    from gen.pixelize import snap15
    a[..., :3] = snap15(out.astype(np.float32)); return Image.fromarray(a)
