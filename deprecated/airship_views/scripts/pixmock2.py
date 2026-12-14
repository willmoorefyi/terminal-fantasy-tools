import sys; sys.path.insert(0,'/tmp/pa')
import numpy as np
from PIL import Image
import pixtool as T, mock as M, proxy3d as P
VIEWS = {'back30': (0, 30), 'front30': (180, 30), 'back30y20': (20, 30), 'front30y20': (160, 30), 'back25y30': (30, 25),
         'front25y30': (150, 25), 'back30y55': (55, 30), 'front30y125': (125, 30)}
pts = P.build()
_w = {}
def proxy_w(view):
    if view not in _w:
        (rgba, dz), m = P.render(*VIEWS[view], ss=6, pts=pts)
        _w[view] = T.to_native(rgba, scale=1/6).shape[1] - 2
    return _w[view]
b7 = np.asarray(Image.open(T.B7).convert('RGBA')); B7S = b7[b7[..., 3] > 128][:, :3].astype(np.float32)
def match(rgba):
    a = rgba[..., 3] > 128; px = rgba[..., :3].astype(np.float32)
    m, s = px[a].mean(0), px[a].std(0); tm, ts = B7S.mean(0), B7S.std(0)
    out = rgba.copy(); out[..., :3] = np.clip((px - m) / s * ts + tm, 0, 255).astype(np.uint8); return out
def nat(path, view, scale=1.0):
    rgba = match(T.cut_white(path, 30))
    return Image.fromarray(T.to_native(rgba, width=round(proxy_w(view) * scale), sharpen=0.9))
if __name__ == '__main__':
    tags = sys.argv[1:]
    b7i = Image.open(T.B7).convert('RGBA'); b7i = b7i.crop(b7i.getbbox())
    sp = []
    for t in tags:
        view = t.split('_')[0]
        im = nat(f'/tmp/pa/out/{t}.png', view); im.save(f'/tmp/pa/out/{t}_native.png'); sp.append(im)
        M.mode7_mock(im, label=t).save(f'/tmp/pa/out/{t}_m7.png')
        print(t, im.size, flush=True)
    M.topdown_mock([b7i] + sp, gap=2).save('/tmp/pa/td_C.png')
