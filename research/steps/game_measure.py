"""This game's dungeons: reachable floor, story traverse, full clear (every chest + every stair per section, + boss),
expected random battles, from the compiled maps (assets/maps/ai). Scratch only."""
import json, sys, yaml
from collections import deque
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # this folder: the sibling modules (python3 -I leaves it off sys.path)
from stepsenv import WORK, MAPS   # the work folder under $TF_WIP_DIR (was a fixed folder under /tmp), the game repo's files
from tour import tour
ROOT = MAPS
WALK = {0, 4, 5, 6, 8, 9, 12, 13}
MAPS = {}

def load(mid):
    if mid not in MAPS:
        d = yaml.load(open(ROOT + mid + '.yaml'), Loader=yaml.CSafeLoader)
        W, H = d['width'], d['height']
        npc = {(n['x'], n['y']): n for n in d.get('npcs') or [] if not n.get('wander') and not n.get('hideIf')}
        tr = {(t['x'], t['y']): t for t in d.get('transitions') or []}
        d['_npc'] = npc; d['_tr'] = tr
        if isinstance(d.get('patches'), list):   # every patch flag assumed set (the late, opened state)
            col = list(d['collision'])
            for p in d['patches']:
                if 'terrain' in p:
                    for x, y in p['cells']:
                        col[y * W + x] = p['terrain']
            d['collision'] = col
        MAPS[mid] = d
    return MAPS[mid]

def terrain(d, x, y):
    return d['collision'][y * d['width'] + x]

def passable(d, x, y):
    if not (0 <= x < d['width'] and 0 <= y < d['height']):
        return False
    return terrain(d, x, y) in WALK and (x, y) not in d['_npc']

def rate_mean(d, x, y):
    """Mean steps per battle at the cell on foot, or None (no table)."""
    for z in d.get('encounterZones') or []:
        if 'walking' not in (z.get('modes') or ['walking', 'canoe']):
            continue
        if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in z['rects']):
            r = z.get('encounterRate') or d.get('encounterRate')
            return (r['min'] + r['max']) / 2 if z.get('encounters') else None
    if d.get('encounters'):
        r = d['encounterRate']
        return (r['min'] + r['max']) / 2
    return None

def nb(d, x, y):
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        yield x + dx, y + dy

def entrance(mid, name):
    d = load(mid)
    e = d['entrances'].get(name)
    return (mid, e[0], e[1]) if e else None

def multi_bfs(start, maps):
    dist = {start: 0}; par = {start: None}; arrived = {start}
    q = deque([start])
    while q:
        c = q.popleft()
        mid, x, y = c
        d = load(mid)
        t = d['_tr'].get((x, y))
        if t and c not in arrived:
            if t['targetMap'] in maps:
                n = entrance(t['targetMap'], t.get('targetEntrance')) if t.get('targetEntrance') else (t['targetMap'], t['targetX'], t['targetY'])
                if n and n not in dist:
                    dist[n] = dist[c]; par[n] = c; arrived.add(n); q.appendleft(n)
            continue
        for nx, ny in nb(d, x, y):
            n = (mid, nx, ny)
            if n in dist:
                continue
            if passable(d, nx, ny) or (nx, ny) in d['_tr']:
                dist[n] = dist[c] + 1; par[n] = c; q.append(n)
    return dist, par

def path_to(par, node):
    out = []
    while node is not None:
        out.append(node); node = par[node]
    return out[::-1]

def battle_exp(path):
    e = 0.0; steps = 0
    for prev, n in zip(path, path[1:]):
        if prev[0] != n[0] or abs(n[1] - prev[1]) + abs(n[2] - prev[2]) > 1:
            continue
        steps += 1
        d = load(n[0])
        if (n[1], n[2]) in d['_tr']:
            continue
        r = rate_mean(d, n[1], n[2])
        if r:
            e += 1 / r
    return steps, e

def adjacent(mid, cells):
    d = load(mid); out = set()
    for (x, y) in cells:
        if passable(d, x, y):
            out.add((mid, x, y))
        for nx, ny in nb(d, x, y):
            if passable(d, nx, ny) and (nx, ny) not in d['_tr']:
                out.add((mid, nx, ny))
    return out

def boss_cells(mid):
    d = load(mid)
    return [(s['x'], s['y']) for s in d.get('scriptedEncounters') or [] if s.get('isBoss')]

def sections(mid, arrivals):
    d = load(mid); seen = set(); secs = []
    for a in arrivals:
        if a in seen:
            continue
        comp = {a}; q = deque([a]); stairs = set()
        while q:
            x, y = q.popleft()
            for nx, ny in nb(d, x, y):
                n = (nx, ny)
                if n in comp:
                    continue
                if n in d['_tr']:
                    stairs.add(n); continue
                if passable(d, nx, ny):
                    comp.add(n); q.append(n)
        seen |= comp
        chests = [(n['x'], n['y']) for n in d.get('npcs') or [] if n.get('chestItem')
                  and any(c in comp for c in nb(d, n['x'], n['y']))]
        secs.append({'arrival': a, 'cells': comp, 'chests': chests, 'stairs': sorted(stairs)})
    return secs

def floor_dist(d, src, comp, stairs):
    dist = {src: 0}; par = {src: None}; q = deque([src])
    while q:
        c = q.popleft()
        if c in stairs and c != src:
            continue
        for n in nb(d, *c):
            if n in dist:
                continue
            if n in comp or n in stairs:
                dist[n] = dist[c] + 1; par[n] = c; q.append(n)
    return dist, par

def section_tour(mid, sec, extra=()):
    d = load(mid); comp = sec['cells']; stairs = set(sec['stairs'])
    pts = [sec['arrival']]
    for c in sec['chests']:
        pts.append([n for n in nb(d, *c) if n in comp][0])
    pts += sorted(stairs)
    pts += [e for e in extra if e in comp]
    pts = list(dict.fromkeys(pts))
    D, P = [], []
    for p in pts:
        a, b = floor_dist(d, p, comp, stairs); D.append(a); P.append(b)
    n = len(pts)
    dm = [[D[i].get(pts[j], 10 ** 6) for j in range(n)] for i in range(n)]
    length, order = tour(list(range(n)), dm, 0)
    btl = 0.0
    for i, j in zip(order, order[1:]):
        node = pts[j]; par = P[i]
        while node is not None and par.get(node) is not None:
            r = rate_mean(d, *node) if node not in d['_tr'] else None
            if r:
                btl += 1 / r
            node = par[node]
    return length, btl

def arrivals(mid, maps, start):
    arr = []
    if start[0] == mid:
        arr.append((start[1], start[2]))
    for m in maps:
        for t in load(m)['_tr'].values():
            if t['targetMap'] == mid and t.get('targetEntrance'):
                e = load(mid)['entrances'].get(t['targetEntrance'])
                if e:
                    arr.append(tuple(e))
    return list(dict.fromkeys(arr))

DUNGEONS = {
    'temple_of_fiends': dict(maps=['temple-of-fiends'], start=('temple-of-fiends', 'entry'), goal=('boss', 'temple-of-fiends')),
    'matoya_cave': dict(maps=['matoya-cave'], start=('matoya-cave', 'arrival'), goal=('npc_far', 'matoya-cave')),
    'northwest_castle': dict(maps=['western-keep-1f', 'western-keep-2f'], start=('western-keep-1f', 'arrival'), goal=('boss', 'western-keep-2f')),
    'marsh_cave': dict(maps=['marsh-cave-b1', 'marsh-cave-b2', 'marsh-cave-b3'], start=('marsh-cave-b1', 'arrival'), goal=('boss', 'marsh-cave-b3')),
    'dwarf_cave': dict(maps=['dwarf-hall'], start=('dwarf-hall', 'arrival'), goal=('npc', 'dwarf-hall', 'ert_nerrick')),
    'earth_cave_vampire': dict(maps=['cavern-earth-b1', 'cavern-earth-b2', 'cavern-earth-b3'], start=('cavern-earth-b1', 'arrival'), goal=('boss', 'cavern-earth-b3')),
    'earth_cave_lich': dict(maps=['cavern-earth-b%d' % i for i in range(1, 6)], start=('cavern-earth-b1', 'arrival'), goal=('boss', 'cavern-earth-b5')),
    'titans_tunnel': dict(maps=['giant-tunnel'], start=('giant-tunnel', 'arrival'), goal=('exit_far', 'giant-tunnel')),
    'sardas_cave': dict(maps=['sage-cave'], start=('sage-cave', 'arrival'), goal=('npc_far', 'sage-cave')),
    'gurgu_volcano': dict(maps=['gurgu-b%d' % i for i in range(1, 6)], start=('gurgu-b1', 'arrival'), goal=('boss', 'gurgu-b5')),
    'ice_cave': dict(maps=['ice-cavern-b%d' % i for i in range(1, 4)], start=('ice-cavern-b1', 'arrival'), goal=('boss', 'ice-cavern-b3')),
    'castle_of_ordeals': dict(maps=['citadel-1f', 'citadel-2f', 'citadel-3f'], start=('citadel-1f', 'arrival'), goal=('boss', 'citadel-3f')),
    'waterfall': dict(maps=['waterfall-cave'], start=('waterfall-cave', 'arrival'), goal=('npc_far', 'waterfall-cave')),
    'sea_shrine': dict(maps=['sea-shrine-b%d' % i for i in range(1, 6)], start=None, goal=('boss', 'sea-shrine-b5')),
    'mirage_sky': dict(maps=['mirage-1f', 'mirage-2f', 'mirage-3f'] + ['sky-castle-%df' % i for i in range(1, 6)], start=('mirage-1f', 'arrival'), goal=('boss', 'sky-castle-5f')),
    'tof_revisited': dict(maps=['past-temple-%d' % i for i in range(1, 6)] + ['past-chaos'], start=None, goal=('boss', 'past-chaos')),
    'bahamut_cave': dict(maps=['cardia-deep'], start=('cardia-deep', 'bahamut_gate'), goal=('npc_name', 'cardia-deep', 'bahamut')),
}

def find_start(name, spec):
    if spec['start']:
        return entrance(*spec['start'])
    first = spec['maps'][0]
    import glob, os
    for p in glob.glob(ROOT + '*.yaml'):
        mid = os.path.basename(p)[:-5]
        if mid in spec['maps'] or mid == 'index':
            continue
        try:
            d = load(mid)
        except Exception:
            continue
        if not isinstance(d, dict) or '_tr' not in d:
            continue
        for t in d['_tr'].values():
            if t['targetMap'] in spec['maps'] and t.get('targetEntrance'):
                e = entrance(t['targetMap'], t['targetEntrance'])
                if e:
                    return e

def goals(spec, dist):
    g = spec['goal']; mid = g[1]; d = load(mid)
    if g[0] == 'boss':
        return adjacent(mid, boss_cells(mid))
    if g[0] == 'npc':
        n = [(n['x'], n['y']) for n in d['npcs'] if n['id'] == g[2]]
        return adjacent(mid, n)
    if g[0] == 'npc_name':
        n = [(n['x'], n['y']) for n in d['npcs'] if g[2] in n['id'] or g[2] in str(n.get('sprite'))]
        return adjacent(mid, n)
    if g[0] == 'npc_far':
        best = None
        for n in d['npcs']:
            if n.get('chestItem'):
                continue
            adj = [a for a in adjacent(mid, [(n['x'], n['y'])]) if a in dist]
            if adj:
                m = min(dist[a] for a in adj)
                if best is None or m > best[0]:
                    best = (m, adj)
        return set(best[1]) if best else set()
    if g[0] == 'exit_far':
        c = [(mid, x, y) for (x, y), t in d['_tr'].items() if t['targetMap'] not in spec['maps'] and (mid, x, y) in dist]
        far = max(dist[n] for n in c)
        return {n for n in c if dist[n] == far}

if __name__ == '__main__':
    out = {}
    for name, spec in DUNGEONS.items():
        start = find_start(name, spec)
        dist, par = multi_bfs(start, set(spec['maps']))
        gs = [n for n in goals(spec, dist) if n in dist]
        g = min(gs, key=lambda n: dist[n]) if gs else None
        st = battle_exp(path_to(par, g)) if g else (None, 0)
        floors = []
        for mid in spec['maps']:
            d = load(mid)
            secs = sections(mid, arrivals(mid, spec['maps'], start))
            fl = {'map': mid, 'rate': d.get('encounterRate'), 'cells': sum(len(s['cells']) for s in secs),
                  'chests': sum(len(s['chests']) for s in secs), 'clear_steps': 0, 'clear_battles': 0.0,
                  'enc_cells': sum(1 for s in secs for c in s['cells'] if rate_mean(d, *c))}
            for s in secs:
                l, b = section_tour(mid, s, [(g[1], g[2])] if g and g[0] == mid else [])
                fl['clear_steps'] += l; fl['clear_battles'] += b
            floors.append(fl)
        o = out[name] = {'start': start, 'story_steps': st[0], 'story_battles': st[1], 'floors': floors,
                         'cells': sum(f['cells'] for f in floors), 'chests': sum(f['chests'] for f in floors),
                         'clear_steps': sum(f['clear_steps'] for f in floors),
                         'clear_battles': sum(f['clear_battles'] for f in floors)}
        print(f"{name:20} floors {len(floors)} cells {o['cells']:5} chests {o['chests']:3} story {o['story_steps']} "
              f"({o['story_battles']:.2f} btl)  clear {o['clear_steps']} ({o['clear_battles']:.2f} btl)")
        for f in floors:
            print(f"     {f['map']:18} rate {f['rate']} cells {f['cells']:4} enc {f['enc_cells']:4} chests {f['chests']:2} clear {f['clear_steps']:4} ({f['clear_battles']:.2f})")
    json.dump(out, open(WORK + 'game_dungeons.json', 'w'), indent=1, default=str)
