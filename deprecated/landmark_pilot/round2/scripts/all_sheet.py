import sys, os; sys.path.insert(0, '/tmp/lm-pilot/r2')
import mk2, run_sheet
D = os.path.expanduser('~/Desktop/landmark_pilot/round2')
blocks = []
for n, (note, cands) in run_sheet.SPEC.items():
    blocks.append(mk2.block(n, [mk2.make(n, t, cut=c, pix=p, nobg=nb, post=post) for t, c, p, nb, post in cands], note))
    print(n, flush=True)
print(mk2.stack(blocks, f'{D}/00_round2.png'))
