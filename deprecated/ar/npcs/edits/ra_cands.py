import sys, json
sys.path.insert(0, '/Users/wlmmoor/personal/ff-game/.claude/worktrees/ar-n2/assets-src')
from gen import npc_field_cut as C, npc_field_edit as E
from gen.npc_field_ar import S
from PIL import Image
B = '/Users/wlmmoor/personal/ff-game/assets-src/gen/cache/'
C.B.CACHE = __import__('pathlib').Path(B)   # read the new renders from the main checkout's cache (no copy, no call)
H20 = {"holes": 20}
base = {"s50_1": ["robot_ancient2_s50_1", "b17a82a4b94a637b57ca16de", 3],
        "b50_2": ["robot_ancient2_b50_2_knight_up", "5495bcf0e9c6bde34f0d68bd", 1]}
VG = [120, 30, 165, 0.85, 1.0]
def k(tag): return json.load(open(f'/tmp/ar-n2/out/{tag}.json'))['key']
T1, T3 = 'robot_ancient3_v1_d65_1_knight_side', 'robot_ancient3_v1_d65_3_knight_side'
CANDS = {
 'A_orig': dict(renders=base, cut={"s50_1": H20, "b50_2": H20}, cells=[S("s50_1"), S("b50_2"), S("s50_1", 2)], shifts={1: [VG]}),
 'C1': dict(renders=base | {"d1": [T1, k(T1), 1]}, cut={"s50_1": H20, "b50_2": H20, "d1": {"tol": 34, "holes": 40}},
            cells=[S("s50_1"), S("b50_2"), S("d1")], shifts={1: [VG]}),
 'C2': dict(renders=base | {"d3": [T3, k(T3), 1]}, cut={"s50_1": H20, "b50_2": H20, "d3": {"tol": 34, "holes": 40}},
            cells=[S("s50_1"), S("b50_2"), S("d3")], shifts={1: [VG], 2: [[32, 14, 24, 0.95, 0.62, 0.3]]}),
 'C3': dict(renders=base | {"s55_2": ["robot_ancient_s55_2", "d759f1a2240a785b319ff04a", 3]},
            cut={"s50_1": H20, "b50_2": H20, "s55_2": H20},
            cells=[S("s50_1"), S("b50_2"), S("s55_2", 2, (0, 2, 2), (0, 0, 0))],
            shifts={1: [VG], 2: [[28, 12, 24, 0.9, 0.6, 0.3], [146, 22, 165, 1.0, 1.0]]},
            edits=[{"op": "ramp", "cells": [[2, 0], [2, 1], [2, 2]], "rect": [0, 84, 48, 96],
                    "match": {"hue": [50, 80], "smin": 0.3}, "to": {"cells": [[0, 0]], "hue": [15, 40], "smin": 0.5, "vmin": 0.15},
                    "mode": "nearest"}]),
}
for name, spec in CANDS.items():
    before, out, log = E.build(C, spec)
    out.save(f'/tmp/ar-n2/raw/robot_ancient_{name}.png'); print(name, log)
