"""Wire a town's bespoke-house renders into setpiece_user.py and town_theme.py (pass town-houses).
    python3 -I import_town_houses.py <repo> <town> <prefix> <jobs_dir> <spec.json>
Copies <jobs_dir>/<job>/result/*.png to user_art/setpieces/<job>.png, adds PACKS / NATIVE / NEW_IN / SIZES, the
town's swaps (sign dropped where the house had one) and inn_no_sign, and archives the theme sheet as the next _vN."""
import hashlib, json, re, shutil, sys
from pathlib import Path
import yaml
REPO, TOWN, PFX, JOBS, SPEC = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4]), json.loads(Path(sys.argv[5]).read_text())
src = {o["name"]: o for o in yaml.safe_load((REPO / f"assets-src/maps/{TOWN}.yaml").read_text())["objects"] if "name" in o}
T = REPO / "assets-src/gen/approved"
theme = yaml.safe_load(json.dumps(json.loads((T / f"town/theme_{TOWN}.json").read_text())))["theme"]
v = 1
while (T / f"_retired/theme_{TOWN}_v{v}").exists(): v += 1
(T / f"_retired/theme_{TOWN}_v{v}").mkdir(parents=True)
for e in ("png", "json"): shutil.copy(T / f"town/theme_{TOWN}.{e}", T / f"_retired/theme_{TOWN}_v{v}/")
cid = lambda n: f"inn_{theme}" if n == "inn" else f"{PFX}_h_{n.removeprefix('house_')}"
packs, new, sizes, swaps = [], [], [], []
for job, names in SPEC["jobs"].items():
    f = REPO / f"assets-src/gen/user_art/setpieces/{job}.png"
    shutil.copy(next((JOBS / job / "result").glob("*.png")), f)
    packs.append(f'    "{job}": ("{hashlib.sha256(f.read_bytes()).hexdigest()}", 1, {[cid(n) for n in names]!r}),\n')
    for n in names:
        o = src[n]; sizes.append(f'    "{cid(n)}": ({o["w"]}, {o["h"]}),\n')
        if n != "inn":
            new.append(cid(n))
            swaps.append(f'"{n}": ("{cid(n)}", {o["w"]}, {o["h"]}, {o.get("door")}' + (', "no_sign"' if o.get("sign") else "") + ")")
p = REPO / "assets-src/gen/setpiece_user.py"; s = p.read_text()
i = s.index("\n}\nNATIVE"); s = s[:i + 1] + f"    # town-houses (2026-12-08): every {TOWN.capitalize()} house bespoke\n" + "".join(packs) + s[i + 1:]
s = re.sub(r'(NATIVE = \{[^}]*)\}', lambda m: m.group(1) + ", " + ", ".join(f'"{j}"' for j in SPEC["jobs"]) + "}", s, count=1)
i = s.index("NEW_IN = {"); j = s.index("}", s.index("]", s.rindex('"cornelia": [', i) if '"cornelia": [' in s else i))
s = s[:j] + f',\n          "{TOWN}": {new!r}' + s[j:]
i = s.index("SIZES: dict"); i = s.index("\n", i) + 1; s = s[:i] + "".join(sizes) + s[i:]
p.write_text(s)
p = REPO / "assets-src/tools/layouts/town_theme.py"; s = p.read_text()
i = s.index(f'    "{TOWN}": dict(')
ends = [x for x in (s.find("\n    \"", i + 5), s.find("\n}", i)) if x >= 0]
j = min(ends)                            # the next town's row, or the table's end (the last town)
row = s[i:j]; assert "swaps=" not in row, f"{TOWN} already has swaps: merge by hand"
k = row.rindex(")")
row = row[:k] + ",\n                     # town-houses (2026-12-08): every house bespoke, signs drawn in the art\n                     swaps={" + ",\n                            ".join(swaps) + "},\n                     inn_no_sign=True" + row[k:]
p.write_text(s[:i] + row + s[j:])
print(TOWN, len(packs), "packs,", len(new), "houses + inn; archived", f"theme_{TOWN}_v{v}")
