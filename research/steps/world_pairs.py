"""Overworld legs in the original (decoded ROM map) and in this game (compiled overworld): shortest steps by mode, expected
random battles per leg, landing-to-site hikes and the walkable area. Scratch only."""
import json, sys, heapq, yaml
from collections import deque
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # this folder: the sibling modules (python3 -I leaves it off sys.path)
from stepsenv import WORK, MAPS   # the work folder under $TF_WIP_DIR (was a fixed folder under /tmp), the game repo's files
OW = json.load(open(WORK + 'orig_ow.json'))
FR, FP = OW['rows'], OW['props']
BRIDGE, CANAL = (152, 152), (102, 164)

# ---------------- orig ----------------
def f_tile(x, y):
    return FR[y % 256][x % 256]

def f_p(x, y):
    return FP[f_tile(x, y)]

def f_entrance(x, y):
    return bool(f_p(x, y)[1] & 0x80)

def f_allows(mode, x, y, canal=True):
    p0 = f_p(x, y)[0]
    if (x % 256, y % 256) == BRIDGE and mode == 'walking':
        return True
    if (x % 256, y % 256) == CANAL:
        return mode == 'ship' and canal
    bit = {'walking': 1, 'canoe': 2, 'ship': 4}[mode]
    return not (p0 & bit)

def f_dock(x, y):
    return bool(f_p(x, y)[0] & 0x20)

def f_step_chance(mode, x, y):
    p1 = f_p(x, y)[1]
    if not p1 & 0x40:
        return 0.0
    return (3 if mode == 'ship' else 10) / 256

def orig_route(start, goal, modes, canal=True):
    """Dijkstra on steps (all 1) over (x, y, mode). Entrance tiles end a walk (only the goal is entered)."""
    s = (start[0], start[1], 'walking')
    dist = {s: 0}; par = {s: None}; q = deque([s])
    while q:
        c = q.popleft()
        x, y, m = c
        if (x, y) == goal:
            path = []
            while c:
                path.append(c); c = par[c]
            return path[::-1]
        if f_entrance(x, y) and dist[c] > 0:
            continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = (x + dx) % 256, (y + dy) % 256
            cand = []
            if (nx, ny) == goal and m == 'walking':
                cand.append('walking')
            if m in ('walking', 'canoe'):
                if f_allows('walking', nx, ny):
                    cand.append('walking')
                if 'canoe' in modes and f_allows('canoe', nx, ny):
                    cand.append('canoe')
                if m == 'walking' and 'ship' in modes and f_dock(x, y) and f_allows('ship', nx, ny, canal):
                    cand.append('ship')   # boarding: the ship waits beside the dock the party came from
            elif m == 'ship':
                if f_allows('ship', nx, ny, canal):
                    cand.append('ship')
                if f_dock(nx, ny):
                    cand.append('walking')
            for nm in cand:
                n = (nx, ny, nm)
                if n not in dist:
                    dist[n] = dist[c] + 1; par[n] = c; q.append(n)
    return None

def f_battles(path):
    e = 0.0; by = {}
    for n in path[1:]:
        by[n[2]] = by.get(n[2], 0) + 1
        if f_entrance(n[0], n[1]):
            continue
        e += f_step_chance(n[2], n[0], n[1])
    return e, by

def f_landable(x, y):
    p0 = f_p(x, y)[0]
    return not (p0 & 0x08) and not (p0 & 0x01) and not f_entrance(x, y)

def orig_hike(goal, canoe=False):
    """Fewest foot (+canoe) steps from any landable tile to the goal entrance (reverse BFS)."""
    dist = {goal: 0}; q = deque([goal])
    while q:
        x, y = q.popleft()
        if (x, y) != goal and f_landable(x, y):
            return dist[(x, y)], (x, y)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = ((x + dx) % 256, (y + dy) % 256)
            if n in dist or f_entrance(*n):
                continue
            if f_allows('walking', *n) or (canoe and f_allows('canoe', *n)):
                dist[n] = dist[(x, y)] + 1; q.append(n)
    return None, None

# ---------------- this game ----------------
ROOT = MAPS
G = yaml.load(open(ROOT + 'overworld.yaml'), Loader=yaml.CSafeLoader)
GW, GH = G['width'], G['height']
COL = list(G['collision'])
for p in G.get('patches') or []:
    for x, y in p['cells']:
        COL[y * GW + x] = p['terrain']
WALK = {0, 4, 5, 6, 8, 9, 12, 13}
TR = {(t['x'], t['y']): t for t in G['transitions']}
NPC = {(n['x'], n['y']) for n in G.get('npcs') or [] if not n.get('wander') and not n.get('hideIf')}
DOCKS = {(d['x'], d['y']) for d in G['docks']}
ZONES = G['encounterZones']
MULT = {'walking': 1.0, 'canoe': 0.5, 'ship': 1.0}

def g_t(x, y):
    return COL[(y % GH) * GW + (x % GW)]

def g_allows(mode, x, y):
    if (x, y) in NPC:
        return False
    t = g_t(x, y)
    return {'walking': t in WALK, 'canoe': t in (7, 11), 'ship': t == 2}[mode]

def g_zone(x, y, mode):
    for z in ZONES:
        if mode not in (z.get('modes') or ['walking', 'canoe']):
            continue
        if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in z['rects']):
            return z
    return None

def g_step_chance(mode, x, y):
    z = g_zone(x, y, mode)
    if z is None:
        if mode not in ('walking', 'canoe') or not G.get('encounters'):
            return 0.0, None
        r = G['encounterRate']; zid = '(map default)'
    else:
        if not z.get('encounters'):
            return 0.0, z['id']
        r = z.get('encounterRate') or G['encounterRate']; zid = z['id']
    return MULT[mode] / ((r['min'] + r['max']) / 2), zid

def game_route(start, goal, modes):
    s = (start[0], start[1], 'walking')
    dist = {s: 0}; par = {s: None}; q = deque([s])
    while q:
        c = q.popleft()
        x, y, m = c
        if (x, y) == goal:
            path = []
            while c:
                path.append(c); c = par[c]
            return path[::-1]
        if (x, y) in TR and dist[c] > 0:
            continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = (x + dx) % GW, (y + dy) % GH
            cand = []
            if (nx, ny) == goal and m == 'walking':
                cand.append('walking')
            if m in ('walking', 'canoe'):
                if g_allows('walking', nx, ny):
                    cand.append('walking')
                if 'canoe' in modes and g_allows('canoe', nx, ny):
                    cand.append('canoe')
                if m == 'walking' and 'ship' in modes and (nx, ny) in DOCKS:
                    cand.append('ship')   # the parked ship waits on the dock the party came from
            elif m == 'ship':
                if g_allows('ship', nx, ny):
                    cand.append('ship')
                if (x, y) in DOCKS and g_allows('walking', nx, ny):
                    cand.append('walking')
            for nm in cand:
                n = (nx, ny, nm)
                if n not in dist:
                    dist[n] = dist[c] + 1; par[n] = c; q.append(n)
    return None

def g_battles(path):
    e = 0.0; by = {}; zones = {}
    for n in path[1:]:
        by[n[2]] = by.get(n[2], 0) + 1
        if (n[0], n[1]) in TR:
            continue
        ch, zid = g_step_chance(n[2], n[0], n[1])
        e += ch
        if zid:
            zones[zid] = zones.get(zid, 0) + 1
    return e, by, zones

def g_landable(x, y):
    return g_t(x, y) == 0 and (x, y) not in TR and (x, y) not in NPC

def game_hike(goal, canoe=False):
    dist = {goal: 0}; q = deque([goal])
    while q:
        x, y = q.popleft()
        if (x, y) != goal and g_landable(x, y):
            return dist[(x, y)], (x, y)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = ((x + dx) % GW, (y + dy) % GH)
            if n in dist or n in TR:
                continue
            if g_allows('walking', *n) or (canoe and g_allows('canoe', *n)):
                dist[n] = dist[(x, y)] + 1; q.append(n)
    return None, None

def door(target, entrance=None):
    for (x, y), t in TR.items():
        if t['targetMap'] == target and (entrance is None or t.get('targetEntrance') == entrance):
            return (x, y)

ORIG = json.load(open(WORK + 'origr/default.json'))['OverworldCoordinates']
def fc(name):
    v = ORIG[name]; return (v['X'], v['Y'])
# the orig caravan tile (OWTP_SPEC_CARAVAN)
CARAVAN = next((x, y) for y in range(256) for x in range(256) if (FP[FR[y][x]][0] & 0xC0) == 0x80)

PLACES = {   # name: (orig entrance tile, game door cell)
    'cornelia': (fc('Coneria'), door('cornelia', 'south_gate')),
    'temple': (fc('TempleOfFiends1'), door('temple-of-fiends')),
    'matoya': (fc('MatoyasCave'), door('matoya-cave')),
    'pravoka': (fc('Pravoka'), door('pravoka')),
    'elfheim': (fc('Elfland'), door('elfheim', 'gate')),
    'keep': (fc('NorthwestCastle'), door('western-keep-1f')),
    'marsh': (fc('MarshCave1'), door('marsh-cave-b1')),
    'dwarf': (fc('DwarfCave'), door('dwarf-hall')),
    'melmond': (fc('Melmond'), door('melmond')),
    'earth_cave': (fc('EarthCave1'), door('cavern-earth-b1')),
    'giant_east': (fc('TitansTunnelEast'), door('giant-tunnel', 'arrival')),
    'giant_west': (fc('TitansTunnelWest'), door('giant-tunnel', 'west')),
    'sarda': (fc('SardasCave'), door('sage-cave')),
    'crescent': (fc('CrescentLake'), door('crescent')),
    'volcano': (fc('GurguVolcano1'), door('gurgu-b1')),
    'ice': (fc('IceCave1'), door('ice-cavern-b1')),
    'citadel': (fc('CastleOrdeals1'), door('citadel-1f')),
    'onrac': (fc('Onrac'), door('onrac')),
    'waterfall': (fc('Waterfall'), door('waterfall-cave')),
    'caravan': (CARAVAN, door('caravan-camp')),
    'gaia': (fc('Gaia'), door('gaia')),
    'mirage': (fc('MirageTower1'), door('mirage-1f')),
    'lufenia': (fc('Lefein'), door('lufenia')),
    'bahamut': (fc('BahamutCave1'), door('cardia-deep', 'bahamut_gate')),
}

LEGS = [
    ('cornelia', 'temple', {'walking'}),
    ('cornelia', 'pravoka', {'walking'}),
    ('cornelia', 'matoya', {'walking'}),
    ('pravoka', 'matoya', {'walking'}),
    ('pravoka', 'elfheim', {'walking', 'ship'}),
    ('elfheim', 'marsh', {'walking'}),
    ('elfheim', 'keep', {'walking'}),
    ('elfheim', 'dwarf', {'walking', 'ship'}),
    ('dwarf', 'melmond', {'walking', 'ship'}),
    ('melmond', 'earth_cave', {'walking'}),
    ('melmond', 'giant_east', {'walking'}),
    ('giant_west', 'sarda', {'walking'}),
    ('melmond', 'crescent', {'walking', 'ship'}),
    ('crescent', 'volcano', {'walking', 'canoe', 'ship'}),
    ('crescent', 'ice', {'walking', 'canoe', 'ship'}),
    ('onrac', 'waterfall', {'walking', 'canoe'}),
]
HIKES = [('citadel', False), ('onrac', False), ('waterfall', True), ('caravan', False), ('gaia', False),
         ('mirage', False), ('lufenia', False), ('bahamut', False), ('crescent', False), ('volcano', True), ('ice', True)]

if __name__ == '__main__':
    out = {'legs': [], 'hikes': [], 'places': {k: {'orig': v[0], 'game': v[1]} for k, v in PLACES.items()}}
    print('caravan orig tile', CARAVAN)
    print(f"{'leg':24} {'modes':22} {'orig step':>9} {'game':>6} {'ratio':>6} | {'orig b.':>7} {'game btl':>8} {'ratio':>6} | orig by mode / game by mode")
    for a, b, modes in LEGS:
        fp = orig_route(PLACES[a][0], PLACES[b][0], modes)
        gp = game_route(PLACES[a][1], PLACES[b][1], modes)
        fe, fby = f_battles(fp) if fp else (None, {})
        ge, gby, gz = g_battles(gp) if gp else (None, {}, {})
        fs = len(fp) - 1 if fp else None; gs = len(gp) - 1 if gp else None
        rs = gs / fs if fs and gs else None
        rb = ge / fe if fe and ge else None
        print(f"{a + '->' + b:24} {'+'.join(sorted(modes)):22} {fs!s:>9} {gs!s:>6} {rs and round(rs, 2)!s:>6} | "
              f"{fe and round(fe, 2)!s:>7} {ge and round(ge, 2)!s:>8} {rb and round(rb, 2)!s:>6} | {fby} / {gby} {gz}")
        out['legs'].append({'from': a, 'to': b, 'modes': sorted(modes), 'orig_steps': fs, 'game_steps': gs,
                            'orig_by_mode': fby, 'game_by_mode': gby, 'orig_battles': fe, 'game_battles': ge,
                            'game_zones': gz})
    print('\nairship hikes (nearest landing -> site, foot (+canoe))')
    for name, canoe in HIKES:
        fd, fl = orig_hike(PLACES[name][0], True)
        gd, gl = game_hike(PLACES[name][1], True)
        print(f"  {name:12} orig {fd} (from {fl})  game {gd} (from {gl})")
        out['hikes'].append({'site': name, 'canoe': canoe, 'orig': fd, 'game': gd})
    # walkable area
    f_walk = sum(1 for y in range(256) for x in range(256) if f_allows('walking', x, y) and not f_entrance(x, y))
    f_fight = sum(1 for y in range(256) for x in range(256) if f_allows('walking', x, y) and f_p(x, y)[1] & 0x40)
    f_river = sum(1 for y in range(256) for x in range(256) if f_allows('canoe', x, y) and not f_allows('walking', x, y))
    f_sea = sum(1 for y in range(256) for x in range(256) if f_allows('ship', x, y))
    g_walk = sum(1 for i, t in enumerate(COL) if t in WALK)
    g_river = sum(1 for t in COL if t in (7, 11))
    g_sea = sum(1 for t in COL if t == 2)
    out['area'] = {'orig_walk': f_walk, 'orig_walk_fight': f_fight, 'orig_river': f_river, 'orig_sea': f_sea,
                   'game_walk': g_walk, 'game_river': g_river, 'game_sea': g_sea}
    print('\narea', out['area'])
    json.dump(out, open(WORK + 'world_pairs.json', 'w'), indent=1)
