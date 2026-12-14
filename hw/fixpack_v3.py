"""P2 fix pack (v3 copy: adds the optional notes key _pose {KEY: [text, grip]}): python3 -I fixpack.py <cls> <job> <notes.json>   (image 5 = the current cut of each key)"""
import sys, json, os
from pathlib import Path
_TOOLS = Path(__file__).resolve().parents[1]   # the tools repo root: python3 -I leaves it off sys.path
sys.path.insert(0, str(_TOOLS)); sys.path.insert(0, str(_TOOLS / 'packs'))   # tfconfig.py; packs/build_hero_jobs.py
import tfconfig
import build_hero_jobs as B
from PIL import Image
REPO = B.REPO; sys.path.insert(0, str(REPO / 'assets-src'))
from gen import hero_hw as H
cls, job, notes = sys.argv[1], sys.argv[2], json.loads(Path(sys.argv[3]).read_text())
refs = notes.pop("_refs", []); _po = notes.pop("_pose", {}); keys = list(notes)
# v3 (2026-12-13 hand ruling D-HW38): per-key pose text / grip-tag overrides, e.g. a walk hand BEHIND the body
for _k, (_t, _g) in _po.items(): B.KEYS[_k] = (_t, _g)
out = tfconfig.packs('hw') / f'hw-{cls}-{job}'; out.mkdir(parents=True, exist_ok=True)   # $TF_WIP_DIR/packs/hw/hw-<cls>-<job>
me, partner = B.sheet_keys(cls), B.sheet_keys(B.PAIRS[cls])
B.labelled(me, f"IMAGE 1: THIS HERO ({cls.upper()}) TODAY").save(out / '1_this_hero.png')
B.labelled(partner, f"IMAGE 2: PARTNER ({B.PAIRS[cls].upper()}), reference only").save(out / '2_partner.png')
style = Image.open(B.APP / 'barbarian/battle.png').convert('RGBA')
B.labelled({k: style.crop((i*80, 0, (i+1)*80, 80)) for i, k in enumerate(B.CORE)}, "IMAGE 3: STYLE REFERENCE ONLY (another hero)").save(out / '3_style.png')
grips = {k: B.pose(cls, k)[1] for k in keys}
g, boxes, s = B.guide(keys, grips); g.save(out / '4_layout_guide.png')
figs, _ = H.cut(cls)
prev = {}
for k in keys:
    f = figs[k.lower()]; t = Image.new('RGBA', (80, 80)); im = Image.fromarray(f)
    t.alpha_composite(im, ((80 - im.width) // 2, 76 - im.height + 1 if im.height < 77 else 0)); prev[k] = t
_core = B.CORE; B.CORE = list(prev); B.labelled(prev, "IMAGE 5: YOUR PREVIOUS DRAWINGS OF THESE POSES (correct them)").save(out / '5_previous.png'); B.CORE = _core
extra = ""
if refs:
    tiles = {}
    for r in refs:
        rc, rk = r.split("/")
        rm = json.loads((B.APP / rc / 'hw/battle.json').read_text()); ri = Image.open(B.APP / rc / 'hw/battle.png').convert('RGBA')
        j = rm['poses'].index(rk); cc = rm['layout'][0]
        tiles[f"{rc} {rk}"] = ri.crop(((j % cc)*80, (j//cc)*80, (j % cc + 1)*80, (j//cc + 1)*80))
    _core = B.CORE; B.CORE = list(tiles); B.labelled(tiles, "IMAGE 6: POSE REFERENCE (another hero): copy the body pose, not the look").save(out / '6_pose_ref.png'); B.CORE = _core
    extra = "\nImage 6 shows another hero drawn correctly in " + ", ".join(refs) + ": copy that body pose and arm placement, but draw THIS hero's face, hair, outfit and proportions."
fix = "\n".join(f"- {k.replace('_',' ')}: {v}" for k, v in notes.items())
p = B.prompt(cls, job, keys, B.palette_hex(me["READY"])) + f"""

THIS IS A CORRECTION JOB. Image 5 shows how you drew these poses last time. Redraw each one in the same pose, fixing exactly this:
{fix}
{extra}
All the poses above are one animation: draw them with exactly the same colours as each other and as image 1.
Every fist that holds a weapon is an EMPTY closed fist: never draw any blade, hilt, pommel or weapon pixel; only the cyan / yellow marker stick described above. NEVER draw any part of the marker stick over the body, hat, coat or hair: where it would cross the figure, leave that part out."""
(out / 'prompt.txt').write_text(p + "\n")
(out / 'layout.json').write_text(json.dumps({"class": cls, "job": job, "keys": keys, "boxes": boxes, "grips": grips,
    "scale": s, "cell": [80, 80], "foot": 76, "canvas": list(B.CANVAS)}, indent=1))
print(out)
