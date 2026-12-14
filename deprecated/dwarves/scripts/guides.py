"""AR-N guides: approved field sheets (native 144x288) + drawn shape hints, x6 nearest on white -> 864x1728."""
import numpy as np
from PIL import Image, ImageDraw
A = '/Users/wlmmoor/personal/ff-game/assets-src/gen/approved/'
OUT = '/tmp/ar-n/guides/'
OL = (20, 16, 24, 255)

def base(cid):
    return Image.open(f'{A}{cid}/field.png').convert('RGBA')

def cells(im):
    a = np.asarray(im)[..., 3] > 0
    for r in range(3):
        for c in range(3):
            sub = a[r*96:(r+1)*96, c*48:(c+1)*48]
            ys, xs = np.where(sub)
            yield r, c, c*48, r*96, ys.min(), int(np.median(xs))

def poly(d, pts, fill):
    d.polygon(pts, fill=fill, outline=OL)

def horns(im, col=(200, 190, 160, 255), big=1.0):
    d = ImageDraw.Draw(im)
    for r, c, X, Y, top, cx in cells(im):
        t = Y + top
        h = round(10 * big); w = round(4 * big)
        if r == 2:   # side view facing right: one swept-back horn
            x = X + cx - 2
            poly(d, [(x, t + 7), (x + w, t + 5), (x - 6, t - h + 3)], col)
        else:
            for s in (-1, 1):
                x = X + cx + s * 7
                poly(d, [(x - w // 2, t + 7), (x + w // 2, t + 6), (x + s * 6, t - h + 4)], col)
    return im

def tail(im, col=(70, 140, 90, 255)):
    d = ImageDraw.Draw(im)
    for r, c, X, Y, top, cx in cells(im):
        x = X + cx; y = Y
        if r == 0:   # front: tail tip peeking out at the lower right
            poly(d, [(x + 9, y + 70), (x + 13, y + 72), (x + 21, y + 86), (x + 17, y + 92), (x + 15, y + 84)], col)
        elif r == 1:  # back: tail hanging down the middle to the ground, curling right
            poly(d, [(x - 5, y + 58), (x + 5, y + 58), (x + 6, y + 80), (x + 18, y + 90), (x + 4, y + 92), (x - 3, y + 82)], col)
        else:         # side facing right: tail out behind to the left
            poly(d, [(x - 6, y + 58), (x - 2, y + 66), (x - 14, y + 86), (x - 22, y + 92), (x - 18, y + 82)], col)
    return im

def antenna(im):
    d = ImageDraw.Draw(im)
    for r, c, X, Y, top, cx in cells(im):
        t = Y + top; x = X + cx
        d.line([(x, t + 2), (x, t - 7)], fill=OL, width=1)
        d.ellipse([x - 2, t - 10, x + 2, t - 6], fill=(255, 200, 60, 255), outline=OL)
    return im

def save(name, im):
    w = Image.new('RGBA', im.size, (255, 255, 255, 255)); w.alpha_composite(im)
    w.convert('RGB').resize((864, 1728), Image.NEAREST).save(f'{OUT}{name}.png')

if __name__ == '__main__':
    for n in ['villager', 'villager_f', 'old_man', 'white_wizard', 'mage', 'burgher', 'knight', 'master', 'guard']:
        save(n, base(n))
    save('dragon_guard', tail(horns(base('guard'))))
    save('dragon_elder', tail(horns(base('old_man'), big=1.2)))
    save('dragon_youth', tail(horns(base('villager'), big=0.7)))
    save('robot_knight', antenna(base('knight')))
    print('ok')
