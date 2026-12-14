import json, collections
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # this folder: the sibling modules (python3 -I leaves it off sys.path)
from stepsenv import WORK   # the work folder under $TF_WIP_DIR (was a fixed folder under /tmp), the game repo's files
d = json.load(open(WORK + 'curve.json'))
st = collections.OrderedDict()
for s in d['segs']:
    e = s.get('extra')
    if not e:
        continue
    k = s['stage']
    a = st.setdefault(k, dict(world=0, ship=0, canoe=0, air=0, maps=0, rf=0, rfw=0, ef=0, tot=0, grind=e['grind'], evs=0))
    a['evs'] += 1
    for key, n in e['steps'].items():
        m, mode = key.split('|')
        if m == 'overworld':
            a[{'walking': 'world', 'ship': 'ship', 'canoe': 'canoe', 'airship': 'air'}[mode]] += n
        else:
            a['maps'] += n
    a['rf'] += sum(e['rf'].values())
    a['rfw'] += sum(v for k2, v in e['rf'].items() if k2.startswith('overworld|'))
    a['ef'] += sum(e['ef'].values())
    a['tot'] += s['fights']
print('stage grind worldFoot ship canoe air mapSteps | routeF(worldF) exploreF totalF(model)')
for k, a in st.items():
    print(f"{k:5} {a['grind']:4} {a['world']:6} {a['ship']:5} {a['canoe']:5} {a['air']:5} {a['maps']:6} | {a['rf']:6.1f} ({a['rfw']:5.1f}) {a['ef']:6.1f} {a['tot']:7.1f}")
T = {k: round(sum(a[k] for a in st.values()), 1) for k in ['world', 'ship', 'canoe', 'air', 'maps', 'rf', 'rfw', 'ef', 'tot']}
print(T)
for p in d['points']:
    print(p)
json.dump(st, open(WORK + 'curve_by_stage.json', 'w'), indent=1)
