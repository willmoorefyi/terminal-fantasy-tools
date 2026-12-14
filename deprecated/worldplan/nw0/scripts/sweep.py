import sys; sys.path.insert(0, "/tmp/nw0")
import itertools, json, compose, metrics, spec
base = dict(spec.PRESETS["B_classic"])
grid = json.loads(sys.argv[1])
keys = list(grid)
for vals in itertools.product(*[grid[k] for k in keys]):
    p = dict(base); p.update(dict(zip(keys, vals)))
    spec.PRESETS["T"] = p
    g, m = compose.compose("T")
    r = metrics.gates(g, m["exempt"])
    print(dict(zip(keys, vals)), "land", r["land"], "idx", r["G2_index"], "G1", r["G1_fail_runs_gt6"], "G3", r["G3_fail_runs_gt6"], "jogs", m["jogs"])
