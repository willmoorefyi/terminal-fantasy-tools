"""LM4 review rows (scratch): per item, the candidates (pick first): raw, cut, native x1 / x2, and the native icon
placed on a real crop of the compiled map (x2) next to a hero sprite for scale."""
import sys, os, json, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '/tmp/lm5')
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from gen import landmark_pix as LP
from crops import crop
T = 48
F = ImageFont.load_default()
OUT = '/tmp/lm5/out/'
NATIVE = os.path.expanduser('~/temp/ff-game/lm5/native')
REPO = '/Users/wlmmoor/personal/ff-game'
_atlas = json.load(open(f'{REPO}/assets/sprites/characters-ai.json'))
_sheet = Image.open(f'{REPO}/assets/sprites/characters-ai.png').convert('RGBA')

def hero(cls='warrior'):
    s = _atlas['sheets'][cls]   # the png is the 2x atlas; sheet offsets are native
    return _sheet.crop((2 * s['x'], 2 * s['y'], 2 * s['x'] + 96, 2 * s['y'] + 192)).resize((48, 96), Image.NEAREST)

# item: (map, (x, y, w, h) of the new icon, [(clear x0, y0, x1, y1, fill cell x, y)], hero cell, the old footprint)
SITES = {
 'western_keep': ('overworld', (59, 122, 2, 3), [(59, 123, 61, 125, 56, 125)], (60, 126), (59, 123, 2, 2)),
 'citadel': ('overworld', (74, 25, 3, 3), [(73, 26, 77, 28, 75, 30)], (75, 29), (74, 26, 2, 2)),
}
PILLARS = {'citadel': [((73, 26), (73, 26)), ((73, 26), (77, 26))]}   # (source cell, destination) of the 1x2 pillar

def checker(w, h, s=8):
    im = Image.new('RGBA', (w, h), (200, 200, 200, 255)); d = ImageDraw.Draw(im)
    for y in range(0, h, s):
        for x in range(0, w, s):
            if (x // s + y // s) % 2: d.rectangle([x, y, x + s - 1, y + s - 1], fill=(160, 160, 160, 255))
    return im

def label(im, text, color=(255, 255, 255, 255)):
    lines = text.split('\n')
    out = Image.new('RGBA', (max(im.width, max(6 * len(l) for l in lines) + 6), im.height + 12 * len(lines) + 2), (28, 28, 34, 255))
    d = ImageDraw.Draw(out)
    for i, l in enumerate(lines): d.text((2, 1 + 12 * i), l, fill=color, font=F)
    out.alpha_composite(im, (0, 12 * len(lines) + 2)); return out

def make(name, tag, size, cut=None, pix=None, nobg=False, post=None, suffix=''):
    raw = Image.open(OUT + tag + '_raw.png').convert('RGBA')
    nb = Image.open(OUT + tag + '_nobg.png') if nobg else None
    rgb, fg = LP.cutout(raw, nb, **(cut or {}))
    px, fig = LP.pix(size, rgb, fg, **(pix or {}))
    if post == 'taupe': px = LP.hue_nudge(px)
    if post == 'flip': px = px.transpose(Image.FLIP_LEFT_RIGHT)
    cutimg = Image.fromarray(np.dstack([rgb, fg * 255]).astype(np.uint8))
    os.makedirs(NATIVE, exist_ok=True)
    fn = f'{tag}{suffix}_{size[0]}x{size[1]}.png'; px.save(f'{NATIVE}/{fn}')
    meta = json.load(open(OUT + tag + '_raw.json'))
    return dict(name=name, tag=tag, raw=raw, cut=cutimg, px=px, file=fn,
                note=f"{fn}  seed {meta['seed']} key {meta['key']}  {'remove_bg' if nobg else 'flood'} {cut or {}} {pix or {}} {post or ''}  fig {fig[0]}x{fig[1]} px")

def site(name, art, pad=3):
    m, (x, y, w, h), clears, (hx, hy), _ = SITES[name]
    X0, Y0, X1, Y1 = x - pad, y - pad - 1, x + w + pad, y + h + pad
    a = crop(m, X0, Y0, X1, Y1)
    if art is None:
        a.alpha_composite(hero(), ((hx - X0) * T, (hy - 1 - Y0) * T)); return a
    for cx0, cy0, cx1, cy1, fx, fy in clears:
        cell = crop(m, fx, fy, fx + 1, fy + 1)
        for cy in range(cy0, cy1):
            for cx in range(cx0, cx1):
                if X0 <= cx < X1 and Y0 <= cy < Y1: a.paste(cell, ((cx - X0) * T, (cy - Y0) * T))
    pil = crop(m, 73, 26, 74, 28) if name in PILLARS else None
    for cx0, cy0, cx1, cy1, fx, fy in clears[:0]: pass
    if pil is not None:
        for _, (px_, py_) in PILLARS[name]: a.alpha_composite(pil, ((px_ - X0) * T, (py_ - Y0) * T))
    a.alpha_composite(art, ((x - X0) * T, (y - Y0) * T))
    a.alpha_composite(hero(), ((hx - X0) * T, (hy - 1 - Y0) * T))
    return a

def block(name, cands, note=''):
    tiles = []
    ph = site(name, None); tiles.append(label(ph.resize((ph.width * 2, ph.height * 2), Image.NEAREST),
                                              f'{name}: now (compiled map {SITES[name][0]}, x2)'))
    for i, c in enumerate(cands):
        r = c['raw']; r = r.resize((int(r.width * 200 / r.height), 200))
        ct = c['cut'].resize(r.size); cb = checker(*ct.size); cb.alpha_composite(ct)
        px = c['px']; p1 = checker(*px.size, 4); p1.alpha_composite(px); p2 = p1.resize((px.width * 2, px.height * 2), Image.NEAREST)
        s = site(name, px); s = s.resize((s.width * 2, s.height * 2), Image.NEAREST)
        left = Image.new('RGBA', (max(r.width, p2.width), r.height * 2 + 8 + p2.height), (28, 28, 34, 255))
        left.alpha_composite(r, (0, 0)); left.alpha_composite(cb, (0, r.height + 4)); left.alpha_composite(p2, (0, r.height * 2 + 8))
        col = Image.new('RGBA', (left.width + 8 + s.width, max(left.height, s.height)), (28, 28, 34, 255))
        col.alpha_composite(left, (0, 0)); col.alpha_composite(s, (left.width + 8, 0))
        head = ('PICK  ' if i == 0 else f'alt {i}  ') + c['file']
        tiles.append(label(col, head + '\n' + c['note'], (255, 230, 80, 255) if i == 0 else (255, 255, 255, 255)))
    W = sum(t.width + 10 for t in tiles); H = max(t.height for t in tiles)
    out = Image.new('RGBA', (W, H + 20), (16, 16, 20, 255))
    ImageDraw.Draw(out).text((4, 4), f'{name.upper()}   {note}', fill=(120, 220, 255, 255), font=F)
    xx = 0
    for t in tiles: out.alpha_composite(t, (xx, 20)); xx += t.width + 10
    return out

def stack(blocks, dst, maxw=None):
    W = max(b.width for b in blocks); H = sum(b.height + 8 for b in blocks)
    out = Image.new('RGBA', (W, H), (8, 8, 10, 255)); yy = 0
    for b in blocks: out.alpha_composite(b, (0, yy)); yy += b.height + 8
    if maxw and W > maxw: out = out.resize((maxw, int(H * maxw / W)), Image.LANCZOS)
    out.convert('RGB').save(dst); return out.size

SITES.update({
 'town_pravoka': ('overworld', (130, 99, 2, 2), [(130, 99, 132, 101, 129, 101)], (131, 101), (130, 100, 2, 1)),
 'town_elfheim': ('overworld', (81, 151, 3, 3), [(81, 151, 84, 154, 85, 151)], (82, 150), (81, 151, 3, 3)),
 'town_crescent': ('overworld', (149, 123, 3, 3), [(149, 123, 152, 126, 153, 121)], (148, 124), (149, 123, 3, 3)),
 'town_gaia': ('overworld', (150, 12, 3, 2), [(150, 11, 153, 14, 154, 14)], (150, 14), (150, 12, 2, 2)),
})
