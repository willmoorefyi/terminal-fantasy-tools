from dreview import *
bl = []
for n in ['dw_miner', 'dw_smith', 'dw_elder', 'dw_guard', 'dw_woman', 'dw_trader', 'dw_foreman']:
    t = f'{n}_s50_1'
    bl.append(block(n + '_r1', 'raw 3x3 rows as drawn', spec({'s': (t, 3)}, [S('s'), S('s', 1), S('s', 2)], cut={'s': {'holes': 20}})))
page('r1_cut', bl)
