import sys, os, shutil; sys.path.insert(0,'/tmp/pa')
import numpy as np
from PIL import Image, ImageDraw, ImageOps
import pixtool as T, mock as M
D = os.path.expanduser('~/temp/ff-game/airship_views'); os.makedirs(f'{D}/native', exist_ok=True); os.makedirs(f'{D}/raw', exist_ok=True); os.makedirs(f'{D}/proxy', exist_ok=True)
b7 = Image.open(T.B7).convert('RGBA'); b7 = b7.crop(b7.getbbox())
N = lambda t: Image.open(f'/tmp/pa/out/{t}_native.png')
mir = ImageOps.mirror
PICK_B, PICK_F = 'back25y30_st0.6_5', 'front25y30_st0.6_3'
IB_B, IB_F = 'back30y55_st0.6_7', 'front30y125_st0.6_7'
back, front, ibb, ibf = N(PICK_B), N(PICK_F), N(IB_B), N(IB_F)
for t in [PICK_B, PICK_F, IB_B, IB_F, 'back25y30_st0.6_3', 'front25y30_st0.6_7', 'back30_st_7', 'front30_st_7', 'back30y20_st0.7_11', 'front30y20_st_7']:
    shutil.copy(f'/tmp/pa/out/{t}_native.png', f'{D}/native/{t}.png'); shutil.copy(f'/tmp/pa/out/{t}.png', f'{D}/raw/{t}.png')
    shutil.copy(f'/tmp/pa/out/{t}.json', f'{D}/raw/{t}.json')
for f in os.listdir('/tmp/pa/in'): shutil.copy(f'/tmp/pa/in/{f}', f'{D}/proxy/{f}')
def lab(im, text, w=None):
    c = Image.new('RGB', (w or im.width, im.height + 26), (20, 20, 26)); c.paste(im, (0, 26)); ImageDraw.Draw(c).text((6, 7), text, fill=(255, 230, 120)); return c
# 1. the four headings at game scale (x2) in the top-down field, facing right then left
td = M.topdown_mock([b7, back, front, mir(b7), mir(back), mir(front)], gap=1)
lab(td, 'TOP-DOWN x2 | facing right: side (b_7) / UP = back 3/4 (%s) / DOWN = front 3/4 (%s) | facing left: the same mirrored' % (PICK_B, PICK_F)).save(f'{D}/1_topdown_headings.png')
# 2. turn strip: side -> in-between -> back, side -> in-between -> front
td2 = M.topdown_mock([b7, ibb, back, b7, ibf, front], gap=1)
lab(td2, 'TURN IN-BETWEENS (optional, x2): side -> 55 deg -> back 3/4 | side -> 125 deg -> front 3/4').save(f'{D}/2_turn_inbetweens.png')
# 3. Mode 7 crops
crops = []
for im, ax, t in [(b7, 0.4167, 'today: b_7 every heading'), (back, 0.5, 'UP: back 3/4 pick'), (front, 0.5, 'DOWN: front 3/4 pick'),
                  (mir(back), 0.5, 'UP after facing left (mirror)'), (N('back30_st_7'), 0.5, 'alt UP: straight end-on (yaw 0)'),
                  (N('front30_st_7'), 0.5, 'alt DOWN: straight end-on (yaw 0)')]:
    full = M.mode7_mock(im, anchor_x=ax)
    crops.append(lab(full.crop((610, 380, 1310, 880)), t))
W = 3 * 700 + 16; Hh = 2 * crops[0].height + 8
s = Image.new('RGB', (W, Hh), (10, 10, 14))
for i, c in enumerate(crops): s.paste(c, ((i % 3) * 708, (i // 3) * (c.height + 8)))
s.save(f'{D}/3_mode7_views.png')
M.mode7_mock(back, label='Mode 7 flying north: back 3/4').save(f'{D}/3a_mode7_full_back.png')
M.mode7_mock(front, label='Mode 7 flying south: front 3/4').save(f'{D}/3b_mode7_full_front.png')
# 4. pipeline: b_7 | proxy | Bedrock style transfer | native x4
rows = []
for t, v in [(PICK_B, 'back25y30'), (PICK_F, 'front25y30')]:
    p = Image.open(f'/tmp/pa/in/{v}.png').convert('RGB'); r = Image.open(f'/tmp/pa/out/{t}.png').convert('RGB')
    h = 520; p = p.resize((int(p.width * h / p.height), h)); r = r.resize((int(r.width * h / r.height), h))
    n = T.x(N(t), 4); bgn = Image.new('RGBA', n.size, (70, 120, 70, 255)); bgn.alpha_composite(n)
    bgb = Image.new('RGBA', (b7.width * 3, b7.height * 3), (70, 120, 70, 255)); bgb.alpha_composite(T.x(b7, 3))
    parts = [lab(bgb.convert('RGB'), 'b_7 (approved side) x3'), lab(p, '1. pseudo-3D proxy of b_7 (code)'), lab(r, '2. Bedrock style_transfer (style = b_7 raw)'), lab(bgn.convert('RGB'), '3. native (b_7 palette) x4')]
    hh = max(q.height for q in parts); row = Image.new('RGB', (sum(q.width for q in parts) + 30, hh), (10, 10, 14)); x = 0
    for q in parts: row.paste(q, (x, 0)); x += q.width + 10
    rows.append(row)
s = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows) + 10), (10, 10, 14)); y = 0
for r in rows: s.paste(r, (0, y)); y += r.height + 10
s.save(f'{D}/4_pipeline.png')
# 5. all Bedrock results
allr = ['back30_st_7', 'back30_cs_7', 'back30_i2i_7', 'front30_st_7', 'front30_cs_7', 'front30_i2i_7', 'back30y20_st_7', 'back30y20_st0.7_11',
        'front30y20_st_7', 'front30y20_st0.7_11', 'back25y30_st0.6_7', 'back25y30_st0.6_3', 'back25y30_st0.5_21', 'back25y30_st0.6_5',
        'front25y30_st0.6_7', 'front25y30_st0.6_3', 'back30y55_st0.6_7', 'front30y125_st0.6_7']
th = 300; ims = []
for t in allr:
    im = Image.open(f'/tmp/pa/out/{t}.png').convert('RGB'); im = im.resize((int(im.width * th / im.height), th)); ims.append(lab(im, t))
cols = 6; cw = max(i.width for i in ims)
s = Image.new('RGB', (cols * (cw + 6), 3 * (ims[0].height + 6)), (10, 10, 14))
for i, im in enumerate(ims): s.paste(im, ((i % cols) * (cw + 6), (i // cols) * (im.height + 6)))
s.save(f'{D}/5_all_bedrock_results.png')
print('ok')
