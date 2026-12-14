"""LM5 NPC review sheets (fairy.png, mermaid.png): python3 -I npc_sheet.py"""
import sys, os, json
sys.path.insert(0, '/tmp/lm5'); sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/assets-src')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from gen import puppet as PU
from crops import crop
import picks as P
F = ImageFont.load_default()
D = os.path.expanduser('~/temp/ff-game/lm5'); NAT = f'{D}/native'
REPO = '/Users/wlmmoor/personal/ff-game'
APP = f'{REPO}/assets-src/gen/approved'

def approved_rows(cid):
    s = Image.open(f'{APP}/{cid}/field.png').convert('RGBA'); return s

def tinted(cid, hexc):
    s = np.asarray(approved_rows(cid)).astype(np.float32).copy()
    c = np.array([int(hexc[i:i+2], 16) for i in (1, 3, 5)], np.float32) / 255
    s[..., :3] *= c; return Image.fromarray(s.astype(np.uint8), 'RGBA')

def rows_of(sheet):
    """down / up rows as drawn, side row drawn facing right -> {down, up, left, right} 3-frame lists (left faces left)."""
    fr = lambda r: [sheet.crop((i * 48, r * 96, (i + 1) * 48, (r + 1) * 96)) for i in range(3)]
    right = fr(2); left = [f.transpose(Image.FLIP_LEFT_RIGHT) for f in right]
    return {'down': fr(0), 'up': fr(1), 'left': left, 'right': right}

def walk(sheet, cfg=None):
    r = rows_of(sheet)
    out = {d: PU.walk_row(d if d in ('down', 'up') else 'side', r[d if d != 'right' else 'left'], cfg) for d in ('down', 'up', 'left')}
    out['right'] = [f.transpose(Image.FLIP_LEFT_RIGHT) for f in out['left']]
    return out

def grid(rows, bg=(60, 90, 60, 255), s=3):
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

def on_map(mapid, box, sprite, at, hero, hero_at, s=2):
    x0, y0, x1, y1 = box; a = crop(mapid, x0, y0, x1, y1)
    for spr, (x, y) in ((hero, hero_at), (sprite, at)):
        a.alpha_composite(spr, ((x - x0) * 48, (y - 1 - y0) * 48))
    return a.resize((a.width * s, a.height * s), Image.NEAREST)

def hstack(ims, gap=12, bg=(16, 16, 20, 255)):
    out = Image.new('RGBA', (sum(i.width + gap for i in ims), max(i.height for i in ims)), bg); x = 0
    for i in ims: out.alpha_composite(i, (x, 0)); x += i.width + gap
    return out

def vstack(ims, gap=12, bg=(8, 8, 10, 255)):
    out = Image.new('RGBA', (max(i.width for i in ims), sum(i.height + gap for i in ims)), bg); y = 0
    for i in ims: out.alpha_composite(i, (0, y)); y += i.height + gap
    return out

SITE = {'fairy': ('gaia-spring', (6, 5, 17, 13), (12, 9), (10, 9), 'white_mage', '#a8f0ff',
                  'gaia-spring (12,9), showIf FAIRY_FREED (the basin is Water by then; the crop shows the dry basin)'),
        'mermaid': ('sea-shrine-b1', (11, 6, 22, 15), (16, 11), (18, 11), 'villager_f', '#5fb8b0',
                    'sea-shrine-b1 elder (16,11); also tide_hint (10,17), storm_hint (25,12), singer (21,5)')}

def build(name):
    mapid, box, at, hat, donor, tint, where = SITE[name]
    hero = approved_rows('warrior').crop((0, 0, 48, 96))
    blocks = []
    now = tinted(donor, tint)
    blocks.append(hstack([label(grid({'down': [hero] + rows_of(now)['down'], 'up': [approved_rows('warrior').crop((0, 96, 48, 192))] + rows_of(now)['up']}),
                                f'{name}: NOW = {donor} tinted {tint} (left: the approved warrior, same scale x3)'),
                          label(on_map(mapid, box, now.crop((0, 0, 48, 96)), at, hero, hat), f'now on {where} (x2)')]))
    for i, (note, fn) in enumerate(P.CANDS[name]):
        sh = fn(); tag = f'{name}_{note.split()[0]}'
        sh.save(f'{NAT}/{tag}_field.png')
        json.dump({'character': name, 'sheet': 'field', 'grid': [48, 96], 'bottom_row': 93, 'layout': [3, 3],
                   'rows': ['down', 'up', 'left'], 'frames': ['stand', 'step_left', 'step_right'], 'flip_rows': ['left'],
                   'note': f'LM5 candidate {note} (Bedrock control-structure, pixel-art preset; not approved)'},
                  open(f'{NAT}/{tag}_field.json', 'w'), indent=1)
        r = rows_of(sh); w = walk(sh)
        stand = {k: [approved_rows('warrior').crop((0, j * 96, 48, (j + 1) * 96)) if k != 'right' else
                     approved_rows('warrior').crop((0, 192, 48, 288))] + v for j, (k, v) in enumerate(r.items())}
        stand['right'][0] = approved_rows('warrior').crop((0, 192, 48, 288)).transpose(Image.FLIP_LEFT_RIGHT)
        g1 = label(grid(stand), 'the 4 facings (warrior first for scale): stand, step L, step R')
        g2 = label(grid(w), 'puppet.walk_row (default cfg): ' + ' '.join(PU.WALK_COLS))
        m = label(on_map(mapid, box, r['down'][0], at, hero, hat), f'on {where} (x2), the warrior beside')
        head = ('PICK  ' if i == 0 else f'alt {i}  ') + f'{tag}_field.png: {note}'
        blocks.append(label(hstack([g1, g2, m]), head, (255, 230, 80, 255) if i == 0 else (255, 255, 255, 255)))
    out = vstack(blocks); out.convert('RGB').save(f'{D}/{name}.png'); print(name, out.size)

if __name__ == '__main__':
    os.makedirs(NAT, exist_ok=True)
    for n in sys.argv[1:] or ['fairy', 'mermaid']: build(n)
