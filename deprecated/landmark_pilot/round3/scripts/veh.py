"""Vehicle review sheets: airship, ship (cut and wake), canoe ideas. Native map px: 48 per cell (the game draws 2x)."""
import sys, os, json, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '/tmp/lm-pilot/r2'); sys.path.insert(0, '/tmp/lm-pilot')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import lmpix, lmpix2, mk2
from crops2 import crop
R = '/Users/wlmmoor/personal/ff-game/'
T = 48; F = ImageFont.load_default()
D = os.path.expanduser('~/Desktop/landmark_pilot/round2')

def hero(cls='warrior', row='right'):
    d = json.load(open(R + 'assets/sprites/characters-ai.json')); im = Image.open(R + 'assets/sprites/characters-ai.png').convert('RGBA')
    s = d['sheets'][cls]; cw, ch = d['cell']; r = d['rowNames'].index(row)
    fs = d['fieldScale']; fw, fh = cw * fs, ch * fs                                    # the png is the 2x art
    fr = im.crop((s['x'] * fs, s['y'] * fs + r * fh, s['x'] * fs + fw, s['y'] * fs + (r + 1) * fh))
    return fr.resize((cw, ch), Image.NEAREST)                                        # 48x96 map-native px

def current(kind):
    m = json.load(open(R + 'assets/sprites/vehicles.json')); im = Image.open(R + 'assets/sprites/vehicles.png').convert('RGBA')
    x, y = m['frames'][kind]; c = m['cell'][0]
    return im.crop((x, y, x + c, y + c)).resize((T, T), Image.NEAREST)                # one tile, as FieldVehicleSprites

def scene(mapid, box, items):
    """items: (img, cell_x, cell_y, anchor): 'tile' = centred on the cell; 'foot' = bottom centre on the cell's bottom edge;
    'hero' = the 48x96 hero cell with its bottom on the cell's bottom."""
    x0, y0, x1, y1 = box; im = crop(mapid, x0, y0, x1, y1)
    for img, cx, cy, how in items:
        px, py = (cx - x0) * T, (cy - y0) * T
        if how == 'tile': im.alpha_composite(img, (px + (T - img.width) // 2, py + (T - img.height) // 2))
        elif how == 'foot': im.alpha_composite(img, (px + (T - img.width) // 2, py + T - img.height))
        elif how == 'hero': im.alpha_composite(img, (px, py + T - img.height))
    return im.resize((im.width * 2, im.height * 2), Image.NEAREST)

def cand_col(c, scenes):
    r = c['raw']; r = r.resize((int(r.width * 170 / r.height), 170))
    ct = c['cut'].resize(r.size); cb = mk2.checker(*ct.size); cb.alpha_composite(ct)
    px = c['px']; p1 = mk2.checker(*px.size, 4); p1.alpha_composite(px); p2 = p1.resize((px.width * 2, px.height * 2), Image.NEAREST)
    left = Image.new('RGBA', (max(r.width, p2.width), r.height * 2 + p1.height + p2.height + 18), (28, 28, 34, 255))
    y = 0
    for i in (r, cb, p1, p2): left.alpha_composite(i, (0, y)); y += i.height + 6
    W = left.width + 8 + sum(s.width + 8 for s in scenes); H = max(left.height, max(s.height for s in scenes))
    out = Image.new('RGBA', (W, H), (28, 28, 34, 255)); out.alpha_composite(left, (0, 0)); x = left.width + 8
    for s in scenes: out.alpha_composite(s, (x, 0)); x += s.width + 8
    return out

def sheet(title, cols, dst):
    W = max(c.width for _, c in cols); H = sum(c.height + 22 for _, c in cols) + 20
    out = Image.new('RGBA', (W, H), (12, 12, 16, 255)); d = ImageDraw.Draw(out); d.text((4, 4), title, fill=(120, 220, 255, 255), font=F)
    y = 20
    for lab, c in cols:
        d.text((4, y + 4), lab, fill=(255, 230, 80, 255) if lab.startswith('PICK') else (255, 255, 255, 255), font=F)
        out.alpha_composite(c, (0, y + 18)); y += c.height + 22
    out.convert('RGB').save(dst); return out.size

def drawn(px):
    a = np.asarray(px)[..., 3] > 0; ys, xs = np.where(a); return xs.max() - xs.min() + 1, ys.max() - ys.min() + 1

def airship():
    H = hero(); cur = current('airship'); cols = []
    for i, (tag, cut, pix) in enumerate([('airship_ultra_b_7', dict(rim=4, pocket=5), {}), ('airship_ultra_b_6', dict(rim=4, pocket=5), {}),
                                         ('airship_ultra_b_8', dict(rim=4, pocket=5), {})]):
        c = mk2.make('airship', tag, cut=cut, pix=dict(fill=0.98, **pix))
        s = scene('overworld', (77, 75, 88, 79), [(c['px'], 80, 77, 'foot'), (H, 83, 77, 'hero'), (cur, 85, 77, 'tile')])
        w, h = drawn(c['px'])
        cols.append(((f'PICK ' if i == 0 else f'alt {i} ') + f"{c['note']}   native box 192x96, drawn {w}x{h} (hero 92 tall); "
                     "grass crop: new airship (bottom-centre on its cell) | warrior | current airship (one tile)", cand_col(c, [s])))
    return sheet('AIRSHIP: original steampunk design; the game would draw each native px at 2x', cols, f'{D}/airship.png')

def ship():
    H = hero(); cur = current('ship'); cols = []
    for i, (tag, cut, lab) in enumerate([('ship_ultra_b_7', dict(rim=4, pocket=5, water_y=0.80), 'waterline cut'),
                                          ('ship_ultra_b_7', dict(rim=4, pocket=5), 'thin wake kept'),
                                          ('ship_ultra_b_5', dict(rim=4, pocket=5, water_y=0.80), 'waterline cut'),
                                          ('ship_ultra_b_6', dict(rim=4, pocket=5, water_y=0.80, flip=True), 'waterline cut, mirrored to face right')]):
        c = mk2.make('ship', tag, cut=cut, pix=dict(fill=0.98, apron=0.06) if 'wake' in lab else dict(fill=0.98))
        c['px'].save(f"{mk2.NATIVE}/{tag}_{'wake' if 'wake' in lab else 'cut'}.png")
        s = scene('overworld', (128, 98, 139, 104), [(c['px'], 134, 101, 'foot'), (H, 129, 102, 'hero'), (cur, 137, 101, 'tile')])
        w, h = drawn(c['px'])
        cols.append(((f'PICK ' if i == 0 else f'alt {i} ') + f"{lab}: {c['note']}   native box 192x96, drawn {w}x{h}; "
                     "sea crop near Pravoka's dock: new ship | warrior | current ship", cand_col(c, [s])))
    return sheet('SHIP: sleek frigate, single gun deck; facing right', cols, f'{D}/ship.png')

if __name__ == '__main__':
    print(airship()); print(ship())

def canoe():
    H = hero(); cur = current('canoe'); cols = []
    river = ('overworld', (157, 151, 167, 156))
    def mock(px, waist=56, sink=0, front=True):
        """The hero sits in the canoe: cut at the waist (rows >= waist dropped), its cut line `sink` px under the gunwale,
        and the hull's near side (rows from the gunwale down) drawn over it."""
        a = np.asarray(px)[..., 3] > 0; cx = px.width // 2
        g = int(np.where(a[:, cx])[0].min())                     # the gunwale at mid-hull
        top = H.crop((0, 0, 48, waist))
        W, Hh = max(48, px.width), 96
        out = Image.new('RGBA', (W, Hh)); hx = (W - 48) // 2; cy = Hh - px.height
        out.alpha_composite(px, ((W - px.width) // 2, cy))                     # back layer: the whole hull
        out.alpha_composite(top, (hx, cy + g + sink - waist))                    # the hero, cut at the waist
        if front:
            fr = px.copy(); fa = np.asarray(fr).copy(); fa[:g + 2, :, 3] = 0       # near side: gunwale and below
            out.alpha_composite(Image.fromarray(fa), ((W - px.width) // 2, cy))
        return out
    variants = [('canoe', 'canoe_ultra_b_4', dict(rim=4, water_y=0.62), 'b_4, 1 tile (48x24)'),
                ('canoe_l', 'canoe_ultra_b_4', dict(rim=4, water_y=0.62), 'b_4, 1.5 tiles (72x24)'),
                ('canoe', 'canoe_ultra_a_3', dict(rim=4), 'a_3 (photo render), 1 tile'),
                ('canoe_l', 'canoe_ultra_a_2', dict(rim=4), 'a_2 (photo render), 1.5 tiles')]
    for i, (sz, tag, cut, lab) in enumerate(variants):
        c = mk2.make(sz, tag, cut=cut, pix=dict(fill=0.98)); c['px'].save(f'{mk2.NATIVE}/{tag}_{sz}.png')
        m1 = mock(c['px']); m2 = mock(c['px'], waist=50, sink=3)
        s = scene(river[0], river[1], [(m1, 160, 153, 'foot'), (m2, 162, 153, 'foot'), (c['px'], 164, 153, 'foot')])
        today = Image.new('RGBA', (48, 96)); today.alpha_composite(cur, (0, 96 - 48 + 12)); today.alpha_composite(H, (0, 0))
        s2 = scene(river[0], river[1], [(today, 160, 153, 'foot')])
        cols.append((f"idea {i + 1}: {lab}   {c['note']}   river crop: waist-cut hero in two-layer hull (waist 56) | deeper sit (waist 50, sink 3) | empty hull;  right: today (hero drawn whole over the 24 px canoe)", cand_col(c, [s, s2])))
    return sheet('CANOE IDEAS (not final): the hero hidden below the waist by the hull', cols, f'{D}/canoe_ideas.png')
