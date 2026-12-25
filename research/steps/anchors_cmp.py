import json, math, yaml
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # this folder: the sibling modules (python3 -I leaves it off sys.path)
from stepsenv import WORK, ANCHORS   # the work folder under $TF_WIP_DIR (was a fixed folder under /tmp), the game repo's files
W = json.load(open(WORK + 'world_pairs.json'))
A = yaml.safe_load(open(ANCHORS))
P = W['places']
name_map = {'cornelia': 'cornelia', 'temple': 'temple', 'matoya': 'matoya', 'pravoka': 'pravoka', 'dwarf': 'dwarf',
            'keep': 'keep', 'elfheim': 'elfheim', 'marsh': 'marsh', 'melmond': 'melmond', 'earth_cave': 'earth_cave',
            'giant': 'giant_east', 'sarda': 'sarda', 'crescent': 'crescent', 'volcano': 'volcano', 'ice': 'ice',
            'citadel': 'citadel', 'bahamut': 'bahamut', 'onrac': 'onrac', 'waterfall': 'waterfall', 'caravan': 'caravan',
            'gaia': 'gaia', 'mirage': 'mirage', 'lufenia': 'lufenia'}
fc = P['cornelia']['orig']; gc = P['cornelia']['game']
def wrapd(a, b):
    d = (b - a) % 256
    return d - 256 if d > 128 else d
out = []
print('| anchor | yaml ref | orig real offset | game offset | orig dist | game dist | game/orig |')
print('|---|---|---|---|---|---|---|')
for a in A['anchors']:
    k = name_map.get(a['name'])
    if not k:
        continue
    f = P[k]['orig']; g = P[k]['game']
    fo = (wrapd(fc[0], f[0]), wrapd(fc[1], f[1])); go = (wrapd(gc[0], g[0]), wrapd(gc[1], g[1]))
    fd = math.hypot(*fo); gd = math.hypot(*go)
    print(f"| {a['name']} | {tuple(a['ref'])} | {fo} | {go} | {fd:.0f} | {gd:.0f} | {gd / fd if fd else 0:.2f} |")
    out.append({'anchor': a['name'], 'ref': a['ref'], 'orig_offset': fo, 'game_offset': go, 'orig_dist': fd, 'game_dist': gd})
json.dump(out, open(WORK + 'anchors_cmp.json', 'w'), indent=1)
