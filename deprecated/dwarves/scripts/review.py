"""AR-N review: cut candidates with npc_field_cut's cutter, build 4 facings, puppet walk and a field mockup."""
import sys, os, json
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/.claude/worktrees/dw/assets-src'); sys.path.insert(0, '/tmp/dw')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from gen import npc_field_cut as C
from gen import puppet as PU
F = ImageFont.load_default()
REPO = '/Users/wlmmoor/personal/ff-game'; APP = f'{REPO}/assets-src/gen/approved'
OUT = '/tmp/dw/out'; D = os.path.expanduser('~/temp/ff-game/ar/npcs'); NAT = f'{D}/native'
GW, GH = 48, 96
_fr = {}
TOL = {}
HOLES = {}   # render tag -> colour distance: enclosed background-coloured areas (>= 400 render px) cut away   # render tag -> flood tolerance (default 14, npc_field_cut's)
def frames(tag, rows, scale):
    k = (tag, rows, scale)
    if k not in _fr:
        raw = Image.open(f'{OUT}/{tag}.png'); tol = TOL.get(tag, 14)
        if tag in HOLES:
            rgb, cells, ch, cw = C.cell_masks(raw, rows, tol)
            bg = np.median(np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]]), axis=0)
            near = np.linalg.norm(rgb.astype(np.float32) - bg, axis=2) < HOLES[tag]
            lab, n = C.components(near)
            sizes = np.bincount(lab.ravel())
            hole = near & (sizes[lab] >= 400) & (lab > 0)
            size = (round(GW * scale), round(GH * scale))
            _fr[k] = [C.down(rgb, m & ~hole, (c * cw, r * ch, (c + 1) * cw, (r + 1) * ch), size) for r, c, m in cells]
        elif tol == 14: _fr[k] = C.frames(raw, rows, scale)
        else:
            rgb, cells, ch, cw = C.cell_masks(raw, rows, tol)
            size = (round(GW * scale), round(GH * scale))
            _fr[k] = [C.down(rgb, m, (c * cw, r * ch, (c + 1) * cw, (r + 1) * ch), size) for r, c, m in cells]
    return _fr[k]

def build_sheet(rows, scale=1.0, mirror=None, colors=16):
    picked = []
    for tag, nrows, ri in rows: picked += frames(tag, nrows, scale)[ri * 3:ri * 3 + 3]
    q = C.quantize(picked, colors)
    out = Image.new('RGBA', (3 * GW, 3 * GH))
    for i, f in enumerate(q): out.alpha_composite(C.place(f), ((i % 3) * GW, (i // 3) * GH))
    for r in (mirror or []):
        out.paste(out.crop((GW, r * GH, 2 * GW, (r + 1) * GH)).transpose(Image.Transpose.FLIP_LEFT_RIGHT), (2 * GW, r * GH))
    return out

def appr(cid): return Image.open(f'{APP}/{cid}/field.png').convert('RGBA')
def rows_of(sheet):
    fr = lambda r: [sheet.crop((i * 48, r * 96, (i + 1) * 48, (r + 1) * 96)) for i in range(3)]
    right = fr(2); left = [f.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for f in right]
    return {'down': fr(0), 'up': fr(1), 'left': left, 'right': right}
def walk(sheet):
    r = rows_of(sheet)
    out = {d: PU.walk_row(d if d in ('down', 'up') else 'side', r[d], None) for d in ('down', 'up', 'left')}
    out['right'] = [f.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for f in out['left']]
    return out
def grid(rows, bg=(60, 90, 60, 255), s=2):
    keys = list(rows); n = max(len(v) for v in rows.values())
    im = Image.new('RGBA', (n * 50, len(keys) * 98), bg)
    for j, k in enumerate(keys):
        for i, f in enumerate(rows[k]): im.alpha_composite(f, (i * 50 + 1, j * 98 + 1))
    return im.resize((im.width * s, im.height * s), Image.NEAREST)
def label(im, text, color=(255, 255, 255, 255)):
    lines = text.split('\n')
    out = Image.new('RGBA', (max(im.width, max(6 * len(l) for l in lines) + 6), im.height + 12 * len(lines) + 4), (28, 28, 34, 255))
    d = ImageDraw.Draw(out)
    for i, l in enumerate(lines): d.text((2, 1 + 12 * i), l, fill=color, font=F)
    out.alpha_composite(im, (0, 12 * len(lines) + 4)); return out
def hstack(ims, gap=10, bg=(16, 16, 20, 255)):
    out = Image.new('RGBA', (sum(i.width + gap for i in ims), max(i.height for i in ims)), bg); x = 0
    for i in ims: out.alpha_composite(i, (x, 0)); x += i.width + gap
    return out
def vstack(ims, gap=10, bg=(8, 8, 10, 255)):
    out = Image.new('RGBA', (max(i.width for i in ims), sum(i.height + gap for i in ims)), bg); y = 0
    for i in ims: out.alpha_composite(i, (0, y)); y += i.height + gap
    return out
def crop(mapid, x0, y0, x1, y1, T=48):
    R = f'{REPO}/assets/maps/ai/{mapid}/'
    out = Image.new('RGBA', ((x1 - x0) * T, (y1 - y0) * T), (0, 0, 0, 255))
    for layer in ('below',):
        for cy in range(16):
            for cx in range(16):
                p = f'{R}{layer}_{cy}_{cx}.png'
                if not os.path.exists(p): continue
                ch = Image.open(p).convert('RGBA'); s = ch.width // 16
                ch = ch.resize((ch.width * T // s, ch.height * T // s), Image.NEAREST) if s != T else ch
                out.paste(ch, (cx * 16 * T - x0 * T, cy * 16 * T - y0 * T), ch)
    return out
SITES = {  # map, npc cell
 'lufenia': ('lufenia', (18, 13)), 'bahamut': ('bahamut-lair', (12, 8)), 'sky': ('sky-castle-1f', (19, 31)),
 'circle': ('crescent-circle', (13, 14)), 'unne': ('melmond-house-unne', (6, 4))}
_crops = {}
def mock(site, sprites, hero_cls='warrior'):
    mapid, (x, y) = SITES[site]
    with open(f'{REPO}/assets/maps/ai/{mapid}.yaml') as f: pass
    x0, y0 = max(0, x - 4), max(0, y - 3); x1, y1 = x0 + 9, y0 + 6
    if (mapid, x0, y0) not in _crops: _crops[(mapid, x0, y0)] = crop(mapid, x0, y0, x1, y1)
    a = _crops[(mapid, x0, y0)].copy()
    hero = appr(hero_cls).crop((0, 0, 48, 96))
    cells = [(x - 1, y, hero)] + [(x + i, y, s) for i, s in enumerate(sprites)]
    for cx, cy, s in cells: a.alpha_composite(s, ((cx - x0) * 48, (cy - 1 - y0) * 48))
    return a.resize((a.width * 2, a.height * 2), Image.NEAREST)

def block(cid, note, sheet, site, pick=False):
    os.makedirs(NAT, exist_ok=True); sheet.save(f'{NAT}/{cid}_field.png')
    r = rows_of(sheet); w = walk(sheet); war = rows_of(appr('warrior'))
    stand = {k: [war[k][0]] + v for k, v in r.items()}
    g1 = label(grid(stand, s=2), 'stand / step L / step R (warrior first, x2)')
    g2 = label(grid({k: v for k, v in w.items()}, s=1), 'puppet walk x1')
    m = label(mock(site, [r['down'][0], r['left'][0]]), f'{SITES[site][0]} (x2): warrior, candidate down + left')
    return label(hstack([g1, g2, m]), ('PICK  ' if pick else '') + f'{cid}: {note}', (255, 230, 80, 255) if pick else (255, 255, 255, 255))

def build_cells(rows, scale=1.0, colors=16, fit=None):
    """rows: 3 rows (down, up, side-facing-right) of 3 cells (tag, render_rows, cell_index, mirror)."""
    picked, flips = [], []
    for row in rows:
        for tag, nrows, idx, mir in row:
            picked.append(frames(tag, nrows, scale)[idx]); flips.append(mir)
    q = C.quantize(picked, colors)
    out = Image.new('RGBA', (3 * GW, 3 * GH))
    for i, (f, mir) in enumerate(zip(q, flips)):
        im = C.place(f)
        if mir: im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        out.alpha_composite(im, ((i % 3) * GW, (i // 3) * GH))
    return out

def S(tag, nrows=3, row=0, cols=(0, 1, 2), mir=(0, 0, 0)):
    return [(tag, nrows, row * 3 + c, bool(m)) for c, m in zip(cols, mir)]

def heights(sheet):
    a = np.asarray(sheet)[..., 3] > 0
    return [int(np.ptp(np.where(a[r*96:(r+1)*96, c*48:(c+1)*48].any(1))[0]) + 1) for r in range(3) for c in range(3)]

def recolor_back(sheet, row=1, ref_rows=(0, 2), share=0.01, wh=0.6, ws=0.3, wv=1.0, keep_dark=0.18):
    """Back row colours the front rows hardly use -> the front colour nearest in (hue, sat, value); the outline and
    near-black stay. A generalised npc_field_cut.recolor_row (the mermaid step) for back strips drawn in other hues."""
    import colorsys
    a = np.asarray(sheet).copy()
    px = np.concatenate([a[r*96:(r+1)*96][a[r*96:(r+1)*96][..., 3] > 0][:, :3] for r in ref_rows])
    cols, counts = np.unique(px, axis=0, return_counts=True)
    ref = [tuple(int(v) for v in c) for c, n in zip(cols, counts) if n >= share * len(px)]
    hsv = lambda c: colorsys.rgb_to_hsv(*(np.asarray(c, float) / 255))
    def dist(c, d):
        h1, s1, v1 = hsv(c); h2, s2, v2 = hsv(d)
        dh = min(abs(h1 - h2), 1 - abs(h1 - h2)) * 2 * min(s1, s2) * 2
        return wh * dh + ws * abs(s1 - s2) + wv * abs(v1 - v2)
    band = a[row*96:(row+1)*96]
    used = {tuple(int(v) for v in c) for c in band[band[..., 3] > 0][:, :3]}
    remap = {}
    for c in used:
        if c in ref or hsv(c)[2] < keep_dark: continue
        remap[c] = min(ref, key=lambda d: (dist(c, d), d))
    for s, d in remap.items():
        m = (band[..., 3] > 0) & np.all(band[..., :3] == s, axis=-1); band[m, :3] = d
    a[row*96:(row+1)*96] = band
    return Image.fromarray(a)

def hue_shift(col, solid, src, tol, dst, smul=1.0, vmul=1.0, smin=0.12):
    """Pre-quantize recolour of one frame: pixels of hue within src +- tol (deg) and saturation >= smin get hue
    moved by dst - src, saturation x smul, value x vmul."""
    import colorsys
    c = col.copy(); h, w = solid.shape
    flat = c.reshape(-1, 3) / 255.0
    hsv = np.array([colorsys.rgb_to_hsv(*p) for p in flat])
    hd = hsv[:, 0] * 360; d = (hd - src + 180) % 360 - 180
    m = (np.abs(d) <= tol) & (hsv[:, 1] >= smin) & solid.reshape(-1)
    hsv[m, 0] = ((hd[m] + dst - src) % 360) / 360
    hsv[m, 1] = np.clip(hsv[m, 1] * smul, 0, 1); hsv[m, 2] = np.clip(hsv[m, 2] * vmul, 0, 1)
    out = np.array([colorsys.hsv_to_rgb(*p) for p in hsv]) * 255
    return out.reshape(h, w, 3).astype(np.float32), solid

def build_cells2(rows, shifts=None, colors=16, scale=1.0):
    """build_cells with an optional per-row list of hue shifts {row: [(src, tol, dst, smul, vmul), ...]}."""
    picked, flips = [], []
    for ri, row in enumerate(rows):
        for tag, nrows, idx, mir in row:
            f = frames(tag, nrows, scale)[idx]
            for sh in (shifts or {}).get(ri, []): f = hue_shift(*f, *sh)
            picked.append(f); flips.append(mir)
    q = C.quantize(picked, colors)
    out = Image.new('RGBA', (3 * GW, 3 * GH))
    for i, (f, mir) in enumerate(zip(q, flips)):
        im = C.place(f)
        if mir: im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        out.alpha_composite(im, ((i % 3) * GW, (i // 3) * GH))
    return out
