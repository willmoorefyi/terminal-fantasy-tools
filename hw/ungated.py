import sys, json; sys.path.insert(0, 'assets-src')
from gen import hero_hw as H
for cls in sys.argv[1:]:
    f, i = H.cut(cls)
    d = H.HERE / "approved" / cls / "hw"; d.mkdir(parents=True, exist_ok=True)
    H.sheet(f, i["poses"]).save(d / "battle.png", optimize=False)
    (d / "battle.json").write_text(json.dumps(H.meta(i), indent=1) + "\n")
    print(cls, "written ungated")
