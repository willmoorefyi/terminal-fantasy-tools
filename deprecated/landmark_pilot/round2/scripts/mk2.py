"""Round-2 review rows: per landmark, candidates (pick first) + placeholder vs new on the real compiled map crop."""
import sys, os, json, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '/tmp/lm-pilot/r2'); sys.path.insert(0, '/tmp/lm-pilot')
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src/tools'); sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src')
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import lmpix, lmpix2
from crops2 import crop
from sites import SITES
import build_map as BM
T = 48
F = ImageFont.load_default()
NATIVE = os.path.expanduser('~/Desktop/landmark_pilot/round2/native')
DIRS = ['/tmp/lm-pilot/r2/out/', '/tmp/lm-pilot/out/']

def find(tag):
    for d in DIRS:
        if os.path.exists(d + tag + '_raw.png'): return d
    raise FileNotFoundError(tag)

def checker(w, h, s=8):
    im = Image.new('RGBA', (w, h), (200, 200, 200, 255)); d = ImageDraw.Draw(im)
    for y in range(0, h, s):
        for x in range(0, w, s):
            if (x // s + y // s) % 2: d.rectangle([x, y, x + s - 1, y + s - 1], fill=(160, 160, 160, 255))
    return im

def label(im, text, color=(255, 255, 255, 255)):
    out = Image.new('RGBA', (max(im.width, 6 * len(text) + 6), im.height + 14), (28, 28, 34, 255))
    ImageDraw.Draw(out).text((2, 1), text, fill=color, font=F); out.alpha_composite(im, (0, 14)); return out

def make(name, tag, cut=None, pix=None, nobg=False, post=None):
    d = find(tag)
    rgb, fg, info = lmpix2.cutout(d + tag + '_raw.png', d + tag + '_nobg.png' if nobg else None, **(cut or {}))
    px, pinfo = lmpix.pix(name, rgb, fg, **(pix or {}))
    if post == 'taupe': px = lmpix2.hue_nudge(px)
    cutimg = Image.fromarray(np.dstack([rgb, fg * 255]).astype(np.uint8))
    os.makedirs(NATIVE, exist_ok=True); px.save(f'{NATIVE}/{tag}' + (f'_{post}' if post else '') + '.png')
    meta = json.load(open(d + tag + '_raw.json'))
    return dict(name=name, tag=tag, raw=Image.open(d + tag + '_raw.png').convert('RGBA'), cut=cutimg, px=px,
                note=f"{tag}  seed {meta['seed']}  {'remove_bg' if nobg else 'flood'} {cut or {}} {pix or {}} {post or ''} fig {pinfo['fig_px']} {info}")

def site(name, art):
    m, x, y, w, h, dx, dy, style = SITES[name]
    X0, Y0, X1, Y1 = x - 2, y - 2, x + w + 2, y + h + 1
    a = crop(m, X0, Y0, X1, Y1)
    if art is None: return a
    b = a.copy()
    if (dx, dy) != (0, 0):
        b.paste(crop(m, x + dx, y + dy, x + dx + w, y + dy + h), ((x - X0) * T, (y - Y0) * T))
    if style in BM.RECOLOR: art = BM._recolor(art, *BM.RECOLOR[style])
    b.alpha_composite(art, ((x - X0) * T, (y - Y0) * T)); return b

def block(name, cands, pick_note=''):
    tiles = []
    ph = site(name, None); tiles.append(label(ph.resize((ph.width * 2, ph.height * 2), Image.NEAREST), f'{name}: placeholder (current map, x2)'))
    for i, c in enumerate(cands):
        r = c['raw']; r = r.resize((int(r.width * 180 / r.height), 180))
        ct = c['cut']; ct = ct.resize(r.size); cb = checker(*ct.size); cb.alpha_composite(ct)
        px = c['px']; p1 = checker(*px.size, 4); p1.alpha_composite(px); p2 = p1.resize((px.width * 2, px.height * 2), Image.NEAREST)
        s = site(name, px); s = s.resize((s.width * 2, s.height * 2), Image.NEAREST)
        col = Image.new('RGBA', (max(r.width, p2.width) + 6 + s.width, max(r.height * 2 + 6, p1.height + p2.height + 6, s.height)), (28, 28, 34, 255))
        col.alpha_composite(r, (0, 0)); col.alpha_composite(cb, (0, r.height + 4))
        xx = max(r.width, p2.width) + 6
        col.alpha_composite(s, (xx, 0))
        col2 = Image.new('RGBA', (col.width + p2.width + 6, max(col.height, p1.height + p2.height + 6)), (28, 28, 34, 255))
        col2.alpha_composite(col, (0, 0)); col2.alpha_composite(p1, (col.width + 6, 0)); col2.alpha_composite(p2, (col.width + 6, p1.height + 6))
        tiles.append(label(col2, ('PICK  ' if i == 0 else f'alt {i}  ') + c['note'], (255, 230, 80, 255) if i == 0 else (255, 255, 255, 255)))
    W = sum(t.width + 10 for t in tiles); H = max(t.height for t in tiles)
    out = Image.new('RGBA', (W, H + 18), (16, 16, 20, 255)); ImageDraw.Draw(out).text((4, 3), f'{name.upper()}   {pick_note}', fill=(120, 220, 255, 255), font=F)
    xx = 0
    for t in tiles: out.alpha_composite(t, (xx, 18)); xx += t.width + 10
    return out

def stack(blocks, dst, scale=1.0):
    W = max(b.width for b in blocks); H = sum(b.height + 8 for b in blocks)
    out = Image.new('RGBA', (W, H), (8, 8, 10, 255)); yy = 0
    for b in blocks: out.alpha_composite(b, (0, yy)); yy += b.height + 8
    if scale != 1.0: out = out.resize((int(W * scale), int(H * scale)), Image.LANCZOS)
    out.convert('RGB').save(dst); return out.size
