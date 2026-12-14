"""DW review: build candidate sheets with the real npc_field_edit.build (the integration path), show 4 facings
(warrior first), puppet walk, and a dwarf-hall mockup."""
import sys, os, json
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/.claude/worktrees/dw/assets-src'); sys.path.insert(0, '/tmp/dw')
import numpy as np
from PIL import Image
from gen import npc_field_cut as C
from gen import npc_field_edit as E
import review as R
R.SITES['dwarf'] = ('dwarf-hall', (21, 20))
D = os.path.expanduser('~/temp/ff-game/dwarves'); NAT = f'{D}/native'
KEYS = {}
for f in os.listdir('/tmp/dw/out'):
    if f.endswith('.json'):
        j = json.load(open(f'/tmp/dw/out/{f}')); KEYS[f[:-5]] = j['key']

def S(alias, row=0, cols=(0, 1, 2), mir=(0, 0, 0)):
    return [[alias, row * 3 + c, bool(m)] for c, m in zip(cols, mir)]

def spec(renders, cells, **kw):
    """renders: {alias: (tag, rows)}."""
    return {"renders": {a: [t, KEYS[t], n] for a, (t, n) in renders.items()}, "cells": cells, **kw}

def build(sp):
    before, out, log = E.build(C, sp)
    return out

def block(cid, note, sp, pick=False):
    sh = build(sp)
    os.makedirs(NAT, exist_ok=True); sh.save(f'{NAT}/{cid}_field.png')
    json.dump(sp, open(f'{NAT}/{cid}_field.json', 'w'), indent=1)
    h = R.heights(sh)
    return R.block(cid, note + f'  (figure px {h})', sh, 'dwarf', pick)

def page(name, blocks):
    R.vstack(blocks).convert('RGB').save(f'{D}/{name}.png'); print('wrote', f'{D}/{name}.png')
