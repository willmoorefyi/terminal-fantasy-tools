import sys, os, json, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '/tmp/lm-pilot')
from PIL import Image
import lmpix, sheet
O = '/tmp/lm-pilot/out/'
def cand(name, tag, **kw):
    raw = O + tag + '_raw.png'; nb = O + tag + '_nobg.png'
    flood = kw.pop('flood', False)
    has = os.path.exists(nb) and not flood
    rgb, m = lmpix.cutout(raw, nb if has else None)
    px, info = lmpix.pix(name, rgb, m, **kw)
    cut = Image.open(nb).convert('RGBA') if has else None
    meta = json.load(open(O + tag + '_raw.json'))
    px.save(f'/tmp/lm-pilot/pix/{tag}_{"_".join(f"{k}{v}" for k,v in kw.items())}.png')
    return (f"{tag} seed {meta['seed']} {'nobg' if has else 'flood'} {kw} fig {info['fig_px']}", raw, cut, px)
os.makedirs('/tmp/lm-pilot/pix', exist_ok=True)
if __name__ == '__main__':
    spec = json.loads(sys.argv[2])     # [[name, tag, kw], ...]
    rows = [(n, sheet.row(n, [cand(n, t, **kw)], '')) for n, t, kw in spec]
    print(sheet.build(rows, sys.argv[1], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0))
