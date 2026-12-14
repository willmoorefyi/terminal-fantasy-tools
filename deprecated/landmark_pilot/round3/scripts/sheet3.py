import sys, os, json, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '/tmp/lm-pilot/r3'); sys.path.insert(0, '/tmp/lm-pilot/r2'); sys.path.insert(0, '/tmp/lm-pilot')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import pix3, mk2, veh
from crops2 import crop
F = ImageFont.load_default(); T = 48
D = os.path.expanduser('~/Desktop/landmark_pilot/round3'); N = D + '/native'
os.makedirs(N, exist_ok=True)
pal = pix3.palette_of(Image.open(pix3.B7_NATIVE))
CANDS = {
 'back': [('airship_back_sketch4_7', 'design 3/5: cream envelope, solid brown hull like b_7, brass hub; but reads as a round balloon, not an end-on zeppelin; boxy hull. look 4/5'),
          ('airship_back_sketch2_2', 'design 3/5: cream envelope, hub; hull cream and brown bands (b_7 hull is all wood). look 3/5'),
          ('airship_back_sketch3_5', 'design 2/5: lower half of the envelope brown (b_7 is cream); hull wood ok. look 3/5'),
          ('airship_back_sketch4_6', 'design 2/5: brown and cream wedge envelope, unlike b_7. look 3/5')],
 'front': [('airship_front_sketch3_5', 'design 3/5: cream envelope with nose cap, pointed wooden bow with cabin; hull has pale bands. look 4/5'),
           ('airship_front_sketch2_2', 'design 3/5: cream envelope, pointed bow, cabin; pale bands on the hull. look 3/5'),
           ('airship_front_sketch3_3', 'design 3/5: like 3_5, more white on the hull. look 3/5'),
           ('airship_front_sketch4_8', 'design 2/5: wedge envelope, solid brown bow (good hull). look 3/5')],
}
PICK = {'back': 0, 'front': 0}

def col(view, i, tag, note):
    rgb, fg, px, info = pix3.view(tag, 55); rp = pix3.remap(px, pal)
    rp.save(f'{N}/{tag}.png'); px.save(f'{N}/{tag}_ownpalette.png')
    raw = Image.open(f'/tmp/lm-pilot/r3/out/{tag}_raw.png').convert('RGBA'); raw = raw.resize((int(raw.width * 220 / raw.height), 220))
    cut = Image.fromarray(np.dstack([rgb, fg * 255]).astype(np.uint8)).resize(raw.size); cb = mk2.checker(*cut.size); cb.alpha_composite(cut)
    p1 = mk2.checker(96, 96, 4); p1.alpha_composite(rp); p2 = p1.resize((192, 192), Image.NEAREST)
    o1 = mk2.checker(96, 96, 4); o1.alpha_composite(px); o2 = o1.resize((192, 192), Image.NEAREST)
    meta = json.load(open(f'/tmp/lm-pilot/r3/out/{tag}_raw.json'))
    W = raw.width * 2 + 12 + 96 + 6 + 192 * 2 + 12; H = 230
    out = Image.new('RGBA', (W, H + 40), (28, 28, 34, 255)); d = ImageDraw.Draw(out)
    lab = ('PICK ' if i == PICK[view] else f'alt {i} ') + f"{view}: {tag}  ({meta['model']}, seed {meta['seed']}"
    lab += f", control_strength {meta['control_strength']})" if meta.get('control_strength') else ')'
    d.text((3, 2), lab, fill=(255, 230, 80, 255) if i == PICK[view] else (255, 255, 255, 255), font=F)
    d.text((3, 14), note + f"  | drawn {info['fig_px']}", fill=(200, 200, 200, 255), font=F)
    x = 0; y = 30
    for im in (raw, cb, p1, p2, o2):
        out.alpha_composite(im, (x, y)); x += im.width + 6
    d.text((raw.width * 2 + 12, y + 100), 'x1 (b_7 palette)', fill=(255, 255, 255, 255), font=F)
    d.text((x - 192, y + 196), 'x2 own palette', fill=(255, 255, 255, 255), font=F)
    d.text((x - 192 * 2 - 6, y + 196), 'x2 b_7 palette', fill=(255, 255, 255, 255), font=F)
    return out, rp

def lineup(back, front):
    b7 = Image.open('/Users/wlmmoor/Desktop/landmark_pilot/round2/native/airship_ultra_b_7.png').convert('RGBA')
    b7m = b7.transpose(Image.FLIP_LEFT_RIGHT); hero = veh.hero(); herod = veh.hero('warrior', 'down'); herou = veh.hero('warrior', 'up')
    im = crop('overworld', 74, 74, 92, 79)
    def put(img, cx, cy): im.alpha_composite(img, ((cx - 74) * T + (T * 2 - img.width) // 2 if img.width > 48 else (cx - 74) * T + (T - img.width) // 2, (cy - 74) * T + T - img.height))
    put(b7, 76, 77); put(b7m, 81, 77); put(back, 85, 77); put(herou, 87, 77); put(front, 88, 77); put(herod, 90, 77)
    im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    out = Image.new('RGBA', (im.width, im.height + 16), (12, 12, 16, 255)); out.alpha_composite(im, (0, 16))
    ImageDraw.Draw(out).text((4, 2), 'line-up at the game scale (x2): b_7 as rendered | b_7 mirrored | back view (flying away) | hero facing up | front view (flying toward) | hero facing down', fill=(120, 220, 255, 255), font=F)
    return out

if __name__ == '__main__':
    blocks, pick = [], {}
    for v, cs in CANDS.items():
        for i, (t, n) in enumerate(cs):
            b, rp = col(v, i, t, n); blocks.append(b)
            if i == PICK[v]: pick[v] = rp
    blocks.insert(0, lineup(pick['back'], pick['front']))
    W = max(b.width for b in blocks); H = sum(b.height + 8 for b in blocks)
    out = Image.new('RGBA', (W, H), (8, 8, 10, 255)); y = 0
    for b in blocks: out.alpha_composite(b, (0, y)); y += b.height + 8
    out.convert('RGB').save(f'{D}/airship_views.png'); print(out.size)
