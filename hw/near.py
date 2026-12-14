import sys, json; sys.path.insert(0, 'assets-src')
import numpy as np; from PIL import Image
from gen import hero_hand as HH
a = json.load(open('assets/sprites/battle-characters-ai.json'))
cls = sys.argv[1]; e = a['sheets'][cls+'@hw']; pg = np.asarray(Image.open('assets/sprites/'+a['pages'][e['page']]['file']).convert('RGBA'))
cols = json.load(open(f'assets-src/gen/approved/{cls}/hw/battle.json'))['hand_colours']
for n in sys.argv[2:]:
    i = e['poses'].index(n); r = e['row'] + i // e['cols']; c = i % e['cols']
    cell = pg[r*80:r*80+80, c*80:c*80+80]; g = e['grips'][n]
    ys, xs = np.nonzero(HH._mask(cell, cols)); d = (xs+.5-g['x'])**2 + (ys+.5-g['y'])**2; j = d.argmin()
    print(n, 'grip', g['x'], g['y'], g['angle'], g.get('align'), 'nearest hand px', xs[j]+.5, ys[j]+.5, round(float(d[j])**.5,1))
