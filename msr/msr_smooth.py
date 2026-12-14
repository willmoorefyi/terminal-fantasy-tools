"""msr_smooth.py sprite...: P8 EF smoothing entries in monster_scale.yaml for MSR sheets (text edit, comments kept)."""
import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # the tools repo root: python3 -I leaves it off sys.path
import tfconfig  # noqa: E402  (TF_GAME_REPO, TF_WIP_DIR)
p = tfconfig.game_repo("MSR_REPO")/"assets-src/gen/monster_scale.yaml"   # $MSR_REPO, $FF_REPO, else $TF_GAME_REPO
t = p.read_text()
for s in sys.argv[1:]:
    m = re.search(rf"^{s}:\s*(.*?)\s*(#.*)?$", t, re.M)
    if not m:
        t = t.rstrip("\n") + f"\n{s}: {{scale: 2, tex: 2, smooth: [despur, edges]}}\n"; print(s, "added"); continue
    v, c = m.group(1), m.group(2) or ""
    if re.fullmatch(r"[0-9.]+", v):
        new = f"{{scale: {v}, tex: {v}, smooth: [despur, edges]}}"
    elif "smooth" in v:
        print(s, "kept", v); continue
    else:
        new = v.rstrip("}") + ", smooth: [despur, edges]}"
        if "tex" not in v:
            sc = re.search(r"scale:\s*([0-9.]+)", v).group(1); new = new.replace("{", f"{{tex: {sc}, ", 1)
    t = t[:m.start()] + f"{s}: {new}" + (f"   {c}" if c else "") + t[m.end():]
    print(s, v, "->", new)
p.write_text(t)
