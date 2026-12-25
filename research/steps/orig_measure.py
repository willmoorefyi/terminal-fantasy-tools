"""The original's dungeons: reachable floor, story traverse (entrance -> boss), full clear (every chest + every stair per
section), and the encounter expectation, from the decoded ROM data (scratch only)."""
import json, sys
from collections import deque
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # this folder: the sibling modules (python3 -I leaves it off sys.path)
from stepsenv import WORK   # the work folder under $TF_WIP_DIR (was a fixed folder under /tmp), the game repo's files
from orig_sm import analyse, NAMES, NORM, ENTR, props, tileset, sm
from tour import tour

A = {mid: analyse(mid) for mid in range(61)}
CHESTIDX = {}
for mid, a in A.items():
    pr = props(tileset(mid)); m = a['tiles']
    for (x, y) in a['chests']:
        CHESTIDX[(mid, x, y)] = pr[m[y][x]][1]

def tele_at(mid):
    return {(t['x'], t['y']): t for t in A[mid]['tele']}

def dest_of(mid, x, y):
    pr = props(tileset(mid)); m = A[mid]['tiles']
    p0, p1 = pr[m[y][x]]
    if p0 & 0xC0 == 0x80:
        d = NORM[p1 & 0x3F]
        return (d[2], d[0], d[1])
    return None

def passable(mid, x, y):
    return (x, y) in A[mid]['walk']

def objects_at(mid):
    return {(x, y): oid for oid, x, y in A[mid]['objects']}

def neighbours(mid, x, y):
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        yield mid, (x + dx) & 63, (y + dy) & 63

def multi_bfs(start, maps, use_teleports=True):
    """BFS over (mid, x, y). Teleport tiles end the step there; norm teleports continue at their dest (cost 0)."""
    dist = {start: 0}; par = {start: None}
    arrived = {start}
    q = deque([start])
    while q:
        c = q.popleft()
        mid, x, y = c
        t = tele_at(mid).get((x, y))
        if t and c not in arrived:
            if t['kind'] == 'norm' and use_teleports:
                d = dest_of(mid, x, y)
                if d and d[0] in maps and d not in dist:
                    dist[d] = dist[c]; par[d] = c; arrived.add(d); q.appendleft(d)
            continue
        for n in neighbours(mid, x, y):
            if n in dist:
                continue
            if passable(*n):
                dist[n] = dist[c] + 1; par[n] = c; q.append(n)
    return dist, par

def path_to(par, node):
    out = []
    while node is not None:
        out.append(node); node = par[node]
    return out[::-1]

def battle_exp(path):
    """Expected random battles along a path of nodes (each step onto a random-battle tile rolls rate/256)."""
    e = 0.0; steps = 0
    for prev, n in zip(path, path[1:]):
        if prev[0] != n[0] and (n[1], n[2]) != (prev[1], prev[2]) and abs(n[1] - prev[1]) + abs(n[2] - prev[2]) > 1:
            continue  # teleport hop, not a step
        steps += 1
        if (n[1], n[2]) in A[n[0]]['battle']:
            e += A[n[0]]['rate'] / 256
    return steps, e

def adjacent_goal(mid, cells):
    """Walkable cells next to the given cells (to open a chest / talk to an object)."""
    out = set()
    for (x, y) in cells:
        for _, nx, ny in neighbours(mid, x, y):
            if passable(mid, nx, ny) and (nx, ny) not in tele_at(mid):
                out.add((mid, nx, ny))
    return out

DUNGEONS = {
    'temple_of_fiends': dict(maps=[12], entr=13, goal=('obj', 12, 0x02)),
    'matoya_cave': dict(maps=[20], entr=21, goal=('obj', 20, 0x0A)),
    'northwest_castle': dict(maps=[10], entr=11, goal=('obj', 10, 0x07)),
    'marsh_cave': dict(maps=[22, 27, 28], entr=23, goal=('chest', 28, 0x1C)),
    'dwarf_cave': dict(maps=[19], entr=20, goal=('obj', 19, 0x08)),
    'earth_cave_vampire': dict(maps=[13, 29, 30], entr=14, goal=('obj', 30, 0x0C)),
    'earth_cave_lich': dict(maps=[13, 29, 30, 31, 32], entr=14, goal=('exit', 32)),
    'titans_tunnel': dict(maps=[60], entr=25, goal=('exit_far', 60)),
    'sardas_cave': dict(maps=[21], entr=22, goal=('obj', 21, 0x0D)),
    'gurgu_volcano': dict(maps=[14, 33, 34, 35, 36], entr=15, goal=('exit', 36)),
    'ice_cave': dict(maps=[15, 37, 38], entr=16, goal=('chest', None, 0x72)),
    'castle_of_ordeals': dict(maps=[11, 25, 26], entr=12, goal=('chest', 26, 0x83)),
    'waterfall': dict(maps=[18], entr=19, goal=('obj_far', 18)),
    'sea_shrine': dict(maps=[44, 43, 42, 45, 46], entr=None, start=(44,) , goal=('exit', 42)),
    'mirage_sky': dict(maps=[23, 40, 41, 47, 48, 49, 50, 51], entr=24, goal=('exit', 51)),
    'tof_revisited': dict(maps=[52, 53, 54, 55, 56, 57, 58, 59], entr=None, goal=('obj_far', 59)),
    'bahamut_cave': dict(maps=[17, 39], entr=18, goal=('obj', 39, 0x0E)),
}

def start_of(name, spec):
    if spec.get('entr') is not None:
        x, y, m = ENTR[spec['entr']]
        return (m, x & 63, y & 63)
    if name == 'sea_shrine':   # Onrac's norm teleport to the shrine
        for (x, y), t in tele_at(6).items():
            if t['kind'] == 'norm':
                return dest_of(6, x, y)
    if name == 'tof_revisited':
        for (x, y), t in tele_at(12).items():
            if t['kind'] == 'norm':
                return dest_of(12, x, y)

def goal_nodes(spec, dist):
    g = spec['goal']
    if g[0] == 'obj':
        cells = [(x, y) for (x, y), oid in objects_at(g[1]).items() if oid == g[2]]
        return adjacent_goal(g[1], cells)
    if g[0] == 'obj_far':
        mid = g[1]
        cells = list(objects_at(mid))
        cand = [(c, min((dist.get(n, 1e9) for n in adjacent_goal(mid, [c])), default=1e9)) for c in cells]
        cand = [c for c in cand if c[1] < 1e9]
        if not cand:
            return set()
        best = max(cand, key=lambda c: c[1])[0]
        return adjacent_goal(mid, [best])
    if g[0] == 'chest':
        cells = [(m, x, y) for (m, x, y), i in CHESTIDX.items() if i == g[2] and (g[1] is None or m == g[1])]
        out = set()
        for m, x, y in cells:
            out |= adjacent_goal(m, [(x, y)])
        return out
    if g[0] == 'exit':
        return {(g[1], x, y) for (x, y), t in tele_at(g[1]).items() if t['kind'] == 'exit'}
    if g[0] == 'exit_far':
        cand = [((g[1], x, y)) for (x, y), t in tele_at(g[1]).items() if t['kind'] == 'exit']
        cand = [c for c in cand if c in dist]
        return {max(cand, key=lambda c: dist[c])}

def floor_sections(mid, arrivals):
    """Connected walkable sections of a floor holding an arrival; chests and stairs in each."""
    seen = {}
    secs = []
    for a in arrivals:
        if a in seen or not passable(mid, *a):
            continue
        comp = {a}; q = deque([a]); stairs = set()
        while q:
            x, y = q.popleft()
            for _, nx, ny in neighbours(mid, x, y):
                n = (nx, ny)
                if n in comp:
                    continue
                if n in tele_at(mid):
                    stairs.add(n); continue
                if passable(mid, nx, ny):
                    comp.add(n); q.append(n)
        for c in comp:
            seen[c] = len(secs)
        chests = [c for c in A[mid]['chests'] if any((nx, ny) in comp for _, nx, ny in neighbours(mid, *c))]
        secs.append({'arrival': a, 'cells': comp, 'chests': chests, 'stairs': sorted(stairs)})
    return secs

def floor_dist(mid, src, comp, stairs):
    dist = {src: 0}; par = {src: None}; q = deque([src])
    while q:
        c = q.popleft()
        if c in stairs and c != src:
            continue
        for _, nx, ny in neighbours(mid, *c):
            n = (nx, ny)
            if n in dist:
                continue
            if n in comp or n in stairs:
                dist[n] = dist[c] + 1; par[n] = c; q.append(n)
    return dist, par

def section_tour(mid, sec, extra=()):
    comp = sec['cells']; stairs = set(sec['stairs'])
    pts = [sec['arrival']]
    for c in sec['chests']:
        adj = [(nx, ny) for _, nx, ny in neighbours(mid, *c) if (nx, ny) in comp]
        pts.append(adj[0])
    pts += sorted(stairs)
    pts += [e for e in extra if e in comp]
    pts = list(dict.fromkeys(pts))
    D = []; P = []
    for p in pts:
        d, par = floor_dist(mid, p, comp, stairs)
        D.append(d); P.append(par)
    n = len(pts)
    dm = [[D[i].get(pts[j], 10 ** 6) for j in range(n)] for i in range(n)]
    length, order = tour(list(range(n)), dm, 0)
    btl = 0.0
    for i, j in zip(order, order[1:]):
        node = pts[j]; par = P[i]
        while node is not None and par.get(node) is not None:
            if node in A[mid]['battle']:
                btl += A[mid]['rate'] / 256
            node = par[node]
    return length, btl, len(sec['chests'])

def arrivals_of(mid, maps, start):
    arr = []
    if start[0] == mid:
        arr.append((start[1], start[2]))
    for m in maps:
        for (x, y), t in tele_at(m).items():
            if t['kind'] == 'norm':
                d = dest_of(m, x, y)
                if d and d[0] == mid:
                    arr.append((d[1], d[2]))
    return list(dict.fromkeys(arr))

if __name__ == '__main__':
    out = {}
    for name, spec in DUNGEONS.items():
        start = start_of(name, spec)
        dist, par = multi_bfs(start, set(spec['maps']))
        goals = [g for g in goal_nodes(spec, dist) if g in dist]
        g = min(goals, key=lambda n: dist[n]) if goals else None
        story = battle_exp(path_to(par, g)) if g else (None, None)
        floors = []
        for mid in spec['maps']:
            secs = floor_sections(mid, arrivals_of(mid, spec['maps'], start))
            fl = {'map': NAMES[mid], 'rate': A[mid]['rate'], 'cells': sum(len(s['cells']) for s in secs),
                  'battle_cells': sum(len(s['cells'] & A[mid]['battle']) for s in secs),
                  'chests': sum(len(s['chests']) for s in secs), 'clear_steps': 0, 'clear_battles': 0.0}
            for s in secs:
                l, b, _ = section_tour(mid, s, [(g[1], g[2])] if g and g[0] == mid else [])
                fl['clear_steps'] += l; fl['clear_battles'] += b
            floors.append(fl)
        out[name] = {'story_steps': story[0], 'story_battles': story[1], 'floors': floors,
                     'cells': sum(f['cells'] for f in floors), 'chests': sum(f['chests'] for f in floors),
                     'clear_steps': sum(f['clear_steps'] for f in floors),
                     'clear_battles': sum(f['clear_battles'] for f in floors)}
        o = out[name]
        print(f"{name:20} floors {len(floors)} cells {o['cells']:5} chests {o['chests']:3} story {o['story_steps']} "
              f"({(o['story_battles'] or 0):.2f} btl)  clear {o['clear_steps']} ({o['clear_battles']:.2f} btl)")
        for f in floors:
            print(f"     {f['map']:16} r{f['rate']:2} cells {f['cells']:4} btlcells {f['battle_cells']:4} chests {f['chests']:2} clear {f['clear_steps']:4} ({f['clear_battles']:.2f})")
    json.dump(out, open(WORK + 'orig_dungeons.json', 'w'), indent=1)
