"""LM3: cut and pixelize the airship views at b_7's native scale; optional remap onto b_7's own palette."""
import sys, json, os, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '/tmp/lm-pilot/r2'); sys.path.insert(0, '/tmp/lm-pilot')
import numpy as np
from PIL import Image
import lmpix, lmpix2
B7_NATIVE = '/tmp/lm-pilot/r3/b7_native.png'
CELL = (96, 96)
lmpix.SIZE['airship_view'] = (CELL[0] / 48, CELL[1] / 48)

def b7():
    rgb, fg, _ = lmpix2.cutout('/tmp/lm-pilot/r2/out/airship_ultra_b_7_raw.png', None, rim=4, pocket=5)
    px, info = lmpix.pix('airship', rgb, fg, fill=0.98); px.save(B7_NATIVE)
    return rgb, fg, px

def env_width(fg, top_frac=0.65):
    """Widest run of the figure in its upper part: the envelope's diameter (struts and ropes are thin, so use
    the 80th-percentile row width, which ignores single long rope rows)."""
    ys = np.where(fg.any(1))[0]; y0, y1 = ys.min(), ys.max()
    rows = fg[y0:y0 + int((y1 - y0) * top_frac)]
    w = np.array([np.ptp(np.where(r)[0]) + 1 if r.any() else 0 for r in rows])
    return float(np.percentile(w, 97)), y1 - y0 + 1

def palette_of(img):
    a = np.asarray(img); m = a[..., 3] > 0
    return np.unique(a[m][:, :3], axis=0).astype(np.float32)

def remap(img, pal):
    a = np.asarray(img).copy(); m = a[..., 3] > 0; px = a[m][:, :3].astype(np.float32)
    w = np.array([0.35, 0.45, 0.2], np.float32)
    idx = (((px[:, None] - pal[None]) ** 2) * w).sum(-1).argmin(1)
    a[m, :3] = pal[idx].astype(np.uint8); return Image.fromarray(a)

def view(tag, env_px, cut=None):
    raw = f'/tmp/lm-pilot/r3/out/{tag}_raw.png'; nb = raw.replace('_raw.png', '_nobg.png')
    rgb, fg, info = lmpix2.cutout(raw, nb if os.path.exists(nb) else None, **(cut or dict(rim=4, pocket=5)))
    ew, bh = env_width(lmpix.keep_main(fg))
    want_h = bh * env_px / ew                              # the envelope's diameter = b_7's envelope height in px
    px, pinfo = lmpix.pix('airship_view', rgb, fg, fill=10.0, hfill=min(0.98, want_h / (CELL[1] - 2)))
    return rgb, fg, px, dict(info, env_render=round(ew), want_h=round(want_h), **pinfo)
