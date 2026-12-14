import os
from PIL import Image
R = '/Users/wlmmoor/personal/ff-game/assets/maps/ai/'
T = 48
def crop(mapid, x0, y0, x1, y1):
    out = Image.new('RGBA', ((x1 - x0) * T, (y1 - y0) * T), (0, 0, 0, 255))
    for layer in ('below', 'above'):
        for cy in range(max(0, y0) // 16, (y1 - 1) // 16 + 1):
            for cx in range(max(0, x0) // 16, (x1 - 1) // 16 + 1):
                p = f'{R}{mapid}/{layer}_{cy}_{cx}.png'
                if not os.path.exists(p): continue
                ch = Image.open(p).convert('RGBA')
                out.alpha_composite(ch, (cx * 16 * T - x0 * T, cy * 16 * T - y0 * T)) if (cx * 16 * T - x0 * T) >= 0 and (cy * 16 * T - y0 * T) >= 0 else out.paste(ch, (cx * 16 * T - x0 * T, cy * 16 * T - y0 * T), ch)
    return out
