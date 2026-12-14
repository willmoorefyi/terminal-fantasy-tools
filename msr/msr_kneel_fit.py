"""msr_kneel_fit.py sprite...: try kneel bridge knobs until monster_anim check passes; leaves the first passing set."""
import itertools, pathlib, subprocess, sys, yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # the tools repo root: python3 -I leaves it off sys.path
import tfconfig  # noqa: E402  (TF_GAME_REPO, TF_WIP_DIR)
REPO = tfconfig.game_repo("MSR_REPO")   # $MSR_REPO, $FF_REPO, else $TF_GAME_REPO
G = REPO/"assets-src/gen"
TRIES = [{}] + [{"u": list(u)} for u in [(0.3, 0.3), (0.25, 0.35), (0.35, 0.25), (0.25, 0.25), (0.2, 0.3), (0.3, 0.2), (0.2, 0.2), (0.15, 0.25), (0.15, 0.15)]] \
    + [{"u": list(u), "width": False} for u in [(0.35, 0.35), (0.25, 0.25)]] + [{"u": list(u), "shear": False} for u in [(0.35, 0.35), (0.25, 0.25)]] \
    + [{"u": [0.25, 0.25], "keep_top": 0.4}, {"u": [0.2, 0.2], "keep_bot": 0.2, "width": False}]
_V = [0.35, 0.3, 0.25, 0.2, 0.15, 0.1]
TRIES += [{"u": [a, b], **x} for x in ({}, {"width": False}, {"shear": False}) for a in _V for b in _V]


def run(s, b):
    p = G/f"anim/monsters/{s}.yaml"; t = p.read_text(); d = yaml.safe_load(t)
    d["kneel"] = {"source": "user", **({"bridge": b} if b else {})}
    head = "".join(l for l in t.splitlines(True) if l.startswith("#"))
    p.write_text(head + yaml.safe_dump(d, sort_keys=False))
    subprocess.run([sys.executable, "-I", str(G/"monster_anim.py"), "lock", s], cwd=REPO, capture_output=True)
    r = subprocess.run([sys.executable, "-I", str(G/"monster_anim.py"), "check", s], cwd=REPO, capture_output=True, text=True)
    return (r.stdout + r.stderr).strip().splitlines()[-1]
for s in sys.argv[1:]:
    last = ""
    for b in TRIES:
        last = run(s, b)
        if ": OK" in last:
            print(s, b, last); break
    else:
        print(s, "NONE", last)
