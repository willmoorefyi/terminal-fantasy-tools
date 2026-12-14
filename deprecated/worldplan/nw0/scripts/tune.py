import sys; sys.path.insert(0, "/tmp/nw0")
import json, compose, metrics, render, spec
for pr in sys.argv[1:]:
    g, m = compose.compose(pr)
    r = metrics.gates(g, m["exempt"])
    print(pr, "gen", round(m["gen_s"], 1), {k: v for k, v in r.items() if "list" not in k}, "exempt", int(m["exempt"].sum()), "sealed", m["sealed"], "jogs", m["jogs"])
    print("  shares", metrics.shares(g), "G1 fails", r["G1_fail_list"][:6], "G3", r["G3_fail_list"][:4])
    render.flat(g, m, px=4).save(f"/tmp/nw0/q_{pr}.png")
    import checks
    res = checks.run_all(g, m)
    for k, v in res.items():
        print("  ", k, "OK" if v["ok"] else "FAIL", {a: b for a, b in v.items() if a != "ok" and (not isinstance(b, dict) or b.get("missing") or k == "walks")})
