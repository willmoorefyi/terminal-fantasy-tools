"""Scratch generator: the classic pass's texture-set Drive jobs (~/temp/ff-game/classic_pass/packs/jobs/<job>/).

  python3 -I ~/temp/ff-game/classic_pass/packs/tools/gen_tex.py

Each job: prompt.txt, 1_layout_guide.png, 2_assembled_mockup.png, 3_style_reference.png (Drive) and layout.json,
README.md (local: the cutter's table, cs2_tex_cut.py --pack <pack> --add). Format of the cs2_texture_pack (rev 2:
the big pieces only; every edge, corner, transition and bank is made in code, L19) and the ice-cavern-tex job.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops

HOME = Path.home()
OUT = HOME / "temp/ff-game/classic_pass/packs"
JOBS = OUT / "jobs"
REPO = HOME / "personal/ff-game/.claude/worktrees/classic-t0"
MAG = (255, 0, 255)
W, H = 1536, 1024
sys.path.insert(0, str(Path(__file__).resolve().parent))
from tex_specs import SETS  # noqa: E402


def load_gen_pack():
    spec = importlib.util.spec_from_file_location("gen_pack", HOME / "temp/ff-game/cs2_texture_pack/tools/gen_pack.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def ref_image(key: str) -> Image.Image:
    if key == "ref:drg":                      # the dragon village's own wall and floor (theme_dragon materials)
        sheet = Image.open(REPO / "assets-src/gen/approved/town/theme_dragon.png").convert("RGB")
        meta = json.loads((REPO / "assets-src/gen/approved/town/theme_dragon.json").read_text())["materials"]
        parts = [sheet.crop((x, y, x + w, y + h)) for x, y, w, h in (meta["drg_wall"], meta["drg_floor"])]
        tiles = []
        for p in parts:                       # 2 x 2 repeats so the texture reads as a surface
            t = Image.new("RGB", (p.width * 2, p.height * 2))
            for i in range(4):
                t.paste(p, ((i % 2) * p.width, (i // 2) * p.height))
            tiles.append(t)
        out = Image.new("RGB", (sum(t.width for t in tiles) + 60, max(t.height for t in tiles) + 40), MAG)
        x = 20
        for t in tiles:
            out.paste(t, (x, 20))
            x += t.width + 20
        return out
    im = Image.open(REPO / key).convert("RGB")
    diff = ImageChops.difference(im, Image.new("RGB", im.size, MAG)).convert("L").point(lambda v: 255 if v > 60 else 0)
    box = diff.getbbox()
    return im.crop(box) if box else im


def main() -> None:
    gp = load_gen_pack()
    JOBS.mkdir(parents=True, exist_ok=True)
    index = {}
    for t in SETS:
        folder = JOBS / t["job"]
        folder.mkdir(parents=True, exist_ok=True)
        water = bool(t["water"])
        pieces = gp.layout(water)
        nums = {p[1]: p[0] for p in pieces}
        gp.guide(pieces, f"{t['job']}: layout guide").save(folder / "1_layout_guide.png")
        gp.mockup(water, nums, f"{t['id']}: how the pieces lie").save(folder / "2_assembled_mockup.png")
        ref = Image.new("RGB", (W, H), MAG)
        for i, k in enumerate(t["refs"]):
            im = ref_image(k)
            sc = min((W - 40) / im.width, 480 / im.height)
            w, h = int(im.width * sc), int(im.height * sc)
            ref.paste(im.resize((w, h), Image.NEAREST), ((W - w) // 2, 20 + i * 512))
        ref.save(folder / "3_style_reference.png")
        base = gp.prompt({**t, "rim": "", "edge2": "", "bank": "", "face_water": ""}, pieces)
        base = base.replace(
            "3. 3_style_reference.png: props already drawn for this place. Match their palette, outline weight and "
            "pixel scale.",
            "3. 3_style_reference.png: approved texture sets of OTHER places in this game (top and bottom). Match "
            "their pixel scale, outline weight and how their pieces fit. " + t["distinct"] + " Take this place's "
            "colours and materials from the text.")
        if t["id"] in ("mirage", "sky_tech"):     # the `water` slot is a void / the sky, not water
            base = base.replace("and the water reflects the same colours", "and piece 5 is lit the same way")
        if t["id"] == "volcano":
            base = base.replace("and the water reflects the same colours",
                                "and the lava lights the rock with the same orange")
        lab = {"volcano": "lava", "mirage": "shaft (the void)", "sky_tech": "open sky (seen through the deck)"}.get(t["id"])
        if lab:
            base = base.replace(f"- {nums['water']} water: ", f"- {nums['water']} {lab}: ")
        assert "props already drawn" not in base, t["job"]
        (folder / "prompt.txt").write_text(base)
        recs = [{"n": n_, "piece": name, "material": f"clt_{t['id']}_{name}", "native": [x, y, w, h],
                 "guide": [gp.g(x), gp.g(y), gp.g(x + w) - gp.g(x), gp.g(y + h) - gp.g(y)], "size": [w, h],
                 "tiling": tiling, "role": role,
                 **({"cap": [0, 8], "foot": [88, 96], "repeat": 48, "one_row": [[0, 8], [56, 96]]} if name == "face" else {})}
                for n_, name, (x, y, w, h), tiling, role in pieces]
        doc = {"job": t["job"], "pack": t["job"], "tex_pack": t["pack"], "place": t["id"], "maps": t["maps"],
               "render_size": [W, H], "guide_px_per_native_px": gp.S, "cell": 48,
               "water": t["water"] or False, "ground2_char": t["g2_char"], "edges": t["edges"], "pieces": recs}
        (folder / "layout.json").write_text(json.dumps(doc, indent=1) + "\n")
        (folder / "README.md").write_text(
            f"# {t['job']}: the `{t['id']}` matched texture set ({len(pieces)} pieces)\n\nMaps: {t['maps']}. Pack "
            f"`{t['pack']}` (`cs2_tex_cut.py --pack {t['pack']}`). Drive job folder: `prompt.txt` and the three "
            "PNGs; `layout.json` stays local. Edges are made in code (L19).\n")
        index[t["job"]] = {"pack": t["pack"], "place": t["id"], "pieces": len(pieces), "water": water}
        print(t["job"], len(pieces))
    (OUT / "jobs.json").write_text(json.dumps(index, indent=1) + "\n")


if __name__ == "__main__":
    main()
