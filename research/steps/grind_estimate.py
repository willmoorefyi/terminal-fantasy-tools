"""Rough feasibility: per stage, the grind that keeps today's modelled fights once routes reach the original's length and the
rates are the original's (geometry scaled by the measured ratios; a first estimate, not the re-fit)."""
import json
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # this folder: the sibling modules (python3 -I leaves it off sys.path)
from stepsenv import WORK   # the work folder under $TF_WIP_DIR (was a fixed folder under /tmp), the game repo's files
d = json.load(open(WORK + 'curve.json'))
gm = json.load(open(WORK + 'game_maps.json'))
P = {'walking': 10 / 256, 'canoe': 10 / 256, 'ship': 3 / 256, 'airship': 0}
WS, MS, CS = 1 / 0.73, 1 / 0.61, 1 / 0.60       # world steps, dungeon steps, dungeon cells (measured game/orig)
NO_BATTLE = {'western-keep-1f', 'western-keep-2f'}
st = {}
for s in d['segs']:
    e = s.get('extra')
    if not e:
        continue
    a = st.setdefault(s['stage'], dict(T=0.0, R=0.0, E=0.0, Rn=0.0, En=0.0, g=e['grind']))
    a['T'] += s['fights']
    a['R'] += sum(e['rf'].values()); a['E'] += sum(e['ef'].values())
    for k, n in e['ecells'].items():
        m, mode = k.split('|')
        if m == 'overworld':
            a['Rn'] += n * P[mode] * WS
        elif m not in NO_BATTLE:
            a['Rn'] += n * (8 / 256) * MS
    for m, f in e['ef'].items():
        r = gm.get(m, {}).get('rate') or {'min': 20, 'max': 30}
        cells = f * (r['min'] + r['max']) / 2
        if m not in NO_BATTLE:
            a['En'] += cells * CS * 8 / 256
K = 7497 / 28259
print('needB stage grind  today(T R E)          new(R E)   needA')
for k, a in st.items():
    need = (a['T'] - a['En']) / a['Rn'] if a['Rn'] else float('nan')
    needB = (a['T'] - a['En'] * K) / a['Rn'] if a['Rn'] else float('nan')
    print(f"{needB:5.2f} {k:4} {a['g']:4}  T {a['T']:6.1f} R {a['R']:5.1f} E {a['E']:5.1f} | R' {a['Rn']:5.1f} E' {a['En']:6.1f} | {need:5.2f}")
