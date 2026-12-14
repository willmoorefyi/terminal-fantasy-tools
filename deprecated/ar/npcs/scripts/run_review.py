import sys, os; sys.path.insert(0, '/tmp/ar-n')
import review as R
from cands import CANDS
picks = dict(a.split('=') for a in sys.argv[2:]) if len(sys.argv) > 2 else {}
for cid in sys.argv[1].split(','):
    site, cl = CANDS[cid]
    blocks = []
    for letter, note, fn in cl:
        spec = fn(); sh = R.build_cells2(*spec) if isinstance(spec, tuple) else R.build_cells(spec)
        blocks.append(R.block(f'{cid}_{letter}', note + f'  (figure px {R.heights(sh)[0]})', sh, site, pick=(picks.get(cid) == letter)))
    R.vstack(blocks).convert('RGB').save(f'{R.D}/{cid}.png'); print(cid, 'ok')
