import sys, json; sys.path.insert(0, 'assets-src')
import numpy as np; from PIL import Image
from gen import hero_hand as HH; from gen.monster_sheet_cut import label8
cls = sys.argv[1]; d = f'assets-src/gen/approved/{cls}/hw/'; m = json.load(open(d+'battle.json')); im = np.asarray(Image.open(d+'battle.png').convert('RGBA'))
cols = m['layout'][0]
for n in sys.argv[2:]:
    i = m['poses'].index(n); cell = im[i//cols*80:i//cols*80+80, i%cols*80:i%cols*80+80]
    lab, k = label8(HH._mask(cell, m['hand_colours'])); g = m['grips'].get(n, {})
    bl = []
    for c in range(1, k+1):
        ys, xs = np.nonzero(lab == c)
        if len(xs) >= 6: bl.append((len(xs), round(xs.mean()+.5,1), round(ys.mean()+.5,1)))
    print(n, 'grip', g.get('at'), g.get('angle'), 'blobs', sorted(bl, reverse=True)[:5])
