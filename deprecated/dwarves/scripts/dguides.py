"""DW guides: approved field sheets squashed to a dwarf's build (height x0.76, width x1.12, feet on row 93) with a
drawn beard hint where the base has none, x6 nearest on white -> 864x1728 (the AR-N guide size)."""
import sys
import numpy as np
from PIL import Image, ImageDraw
A = '/Users/wlmmoor/personal/ff-game/assets-src/gen/approved/'
OUT = '/tmp/dw/guides/'
OL = (20, 16, 24, 255)
HS, WS = 0.76, 1.12


def base(cid):
    return Image.open(f'{A}{cid}/field.png').convert('RGBA')


def cells(im):
    a = np.asarray(im)[..., 3] > 0
    for r in range(3):
        for c in range(3):
            sub = a[r * 96:(r + 1) * 96, c * 48:(c + 1) * 48]
            ys, xs = np.where(sub)
            yield r, c, c * 48, r * 96, ys.min(), int(np.median(xs))


def beard(im, col=(150, 90, 50, 255), long=1.0):
    d = ImageDraw.Draw(im)
    for r, c, X, Y, top, cx in cells(im):
        t = Y + top
        L = round(26 * long)
        if r == 0:
            x = X + cx
            d.polygon([(x - 9, t + 30), (x - 4, t + 33), (x + 4, t + 33), (x + 9, t + 30), (x + 9, t + 30 + L * 0.5), (x + 2, t + 30 + L),
                       (x - 2, t + 30 + L), (x - 9, t + 30 + L * 0.5)], fill=col, outline=OL)
        elif r == 2:
            x = X + cx
            d.polygon([(x + 1, t + 30), (x + 11, t + 30), (x + 9, t + 30 + L * 0.7), (x + 4, t + 30 + L),
                       (x, t + 28 + L * 0.6)], fill=col, outline=OL)
    return im


def squash(im):
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    for r in range(3):
        for c in range(3):
            cell = im.crop((c * 48, r * 96, (c + 1) * 48, (r + 1) * 96))
            bb = cell.getbbox()
            fig = cell.crop(bb)
            w, h = fig.size
            nw, nh = min(48, round(w * WS)), round(h * HS)
            fig = fig.resize((nw, nh), Image.NEAREST)
            cxo = (bb[0] + bb[2]) // 2
            x0 = max(0, min(48 - nw, cxo - nw // 2))
            out.alpha_composite(fig, (c * 48 + x0, r * 96 + 94 - nh))
    return out


def save(name, im):
    w = Image.new('RGBA', im.size, (255, 255, 255, 255)); w.alpha_composite(im)
    w.convert('RGB').resize((864, 1728), Image.NEAREST).save(f'{OUT}{name}.png')
    # strips: back row and side row as 3x1 guides (AR-N's _up / _side)
    rgb = w.convert('RGB')
    rgb.crop((0, 96, 144, 192)).resize((864, 576), Image.NEAREST).save(f'{OUT}{name}_up.png')
    rgb.crop((0, 192, 144, 288)).resize((864, 576), Image.NEAREST).save(f'{OUT}{name}_side.png')


GUIDES = {
    'dw_miner': lambda: squash(beard(base('villager'))),
    'dw_smith': lambda: squash(beard(base('master'), (120, 70, 40, 255), 1.1)),
    'dw_elder': lambda: squash(base('old_man')),
    'dw_guard': lambda: squash(beard(base('guard'), (170, 80, 40, 255))),
    'dw_woman': lambda: squash(base('innkeeper')),
    'dw_guard_k': lambda: squash(beard(base('knight'), (170, 80, 40, 255))),
    'dw_woman2': lambda: squash(base('villager_f')),
    'dw_trader': lambda: squash(base('merchant')),
    'dw_foreman': lambda: squash(beard(base('farmer'), (110, 110, 110, 255))),
}

if __name__ == '__main__':
    for n in (sys.argv[1:] or GUIDES):
        save(n, GUIDES[n]())
    print('ok')
