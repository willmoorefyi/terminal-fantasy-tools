import json, statistics
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # this folder: the sibling modules (python3 -I leaves it off sys.path)
from stepsenv import WORK   # the work folder under $TF_WIP_DIR (was a fixed folder under /tmp), the game repo's files
W = json.load(open(WORK + 'world_pairs.json'))
F = json.load(open(WORK + 'orig_dungeons.json'))
G = json.load(open(WORK + 'game_dungeons.json'))
rows = []
print('| Dungeon | orig floors | game floors | orig cells | game cells | cells g/F | orig chests | game chests | story orig | story game | g/F | story btl orig | game | g/F | clear orig | clear game | g/F | clear btl orig | game | g/F |')
print('|' + '---|' * 20)
tot = dict(fs=0, gs=0, fsb=0, gsb=0, fc=0, gc=0, fcb=0, gcb=0, fcell=0, gcell=0, fch=0, gch=0)
for k in F:
    if k == 'earth_cave_vampire':
        continue
    f, g = F[k], G[k]
    r = lambda a, b: f"{b / a:.2f}" if a else '-'
    print(f"| {k} | {len(f['floors'])} | {len(g['floors'])} | {f['cells']} | {g['cells']} | {r(f['cells'], g['cells'])} | {f['chests']} | {g['chests']} | "
          f"{f['story_steps']} | {g['story_steps']} | {r(f['story_steps'], g['story_steps'])} | {f['story_battles']:.1f} | {g['story_battles']:.1f} | {r(f['story_battles'], g['story_battles'])} | "
          f"{f['clear_steps']} | {g['clear_steps']} | {r(f['clear_steps'], g['clear_steps'])} | {f['clear_battles']:.1f} | {g['clear_battles']:.1f} | {r(f['clear_battles'], g['clear_battles'])} |")
    if k in ('matoya_cave', 'dwarf_cave', 'sardas_cave', 'bahamut_cave'):
        continue
    tot['fs'] += f['story_steps']; tot['gs'] += g['story_steps']; tot['fsb'] += f['story_battles']; tot['gsb'] += g['story_battles']
    tot['fc'] += f['clear_steps']; tot['gc'] += g['clear_steps']; tot['fcb'] += f['clear_battles']; tot['gcb'] += g['clear_battles']
    tot['fcell'] += f['cells']; tot['gcell'] += g['cells']; tot['fch'] += f['chests']; tot['gch'] += g['chests']
print('combat dungeons total', tot)
lw = dict(fs=0, gs=0, fb=0, gb=0)
for l in W['legs']:
    lw['fs'] += l['orig_steps']; lw['gs'] += l['game_steps']; lw['fb'] += l['orig_battles']; lw['gb'] += l['game_battles']
print('legs total', lw, 'ratio steps', lw['gs'] / lw['fs'], 'battles', lw['gb'] / lw['fb'])
ratios = [l['game_steps'] / l['orig_steps'] for l in W['legs']]
print('leg ratio median', statistics.median(ratios), 'min', min(ratios), 'max', max(ratios))
json.dump({'dungeon_totals': tot, 'leg_totals': lw}, open(WORK + 'totals.json', 'w'), indent=1)
