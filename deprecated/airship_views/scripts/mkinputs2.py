import sys; sys.path.insert(0,'/tmp/pa')
import numpy as np
from PIL import Image, ImageFilter, ImageOps
import proxy3d as P
pts = P.build(1.4)
for name, yaw, el in [('back25y30', 30, 25), ('front25y30', 150, 25), ('back30y55', 55, 30), ('front30y125', 125, 30)]:
    (rgba, dz), m = P.render(yaw, el, ss=8, pts=pts)
    im = Image.fromarray(rgba)
    im = im.crop(im.getbbox())
    W, H = 832, 1216
    s = min((W * 0.8) / im.width, (H * 0.86) / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    bg = Image.new('RGBA', (W, H), (255, 255, 255, 255)); bg.alpha_composite(im, ((W - im.width) // 2, (H - im.height) // 2))
    bg.convert('RGB').save(f'/tmp/pa/in/{name}.png')
    # a line sketch: edges of the colour render
    g = ImageOps.grayscale(bg.convert('RGB'))
    e = g.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 28 else 0)
    ImageOps.invert(e).save(f'/tmp/pa/in/{name}_sketch.png')
    print(name, im.size)
