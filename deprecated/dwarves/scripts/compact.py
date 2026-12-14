import sys; sys.path.insert(0, '/tmp/dw')
from dreview import *
from PIL import ImageDraw
def strip(sh, title):
    r = R.rows_of(sh); war = R.rows_of(R.appr('warrior'))
    cells = [war['down'][0]] + r['down'] + r['up'] + r['left']
    im = Image.new('RGBA', (len(cells) * 50, 112), (60, 90, 60, 255))
    for i, f in enumerate(cells): im.alpha_composite(f, (i * 50 + 1, 15))
    ImageDraw.Draw(im).text((2, 1), title + ' ' + str(R.heights(sh)), fill='white')
    return im.resize((im.width * 2, im.height * 2), Image.NEAREST)
def show(out, specs):
    ims = [strip(build(v), k) for k, v in specs.items()]
    R.vstack(ims).convert('RGB').save(out)
if __name__ == '__main__':
    import importlib; m = importlib.import_module(sys.argv[1])
    ks = sys.argv[3:] or list(m.C)
    show(sys.argv[2], {k: m.C[k] for k in ks})
