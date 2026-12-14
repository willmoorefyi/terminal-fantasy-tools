"""Pass MSR (docs/MONSTER_REGEN_PLAN.md): one ChatGPT Drive job pack per monster sprite.

  python3 -I build_monster_jobs.py keys [sprite ...]          # the key list per sprite (plan 2.1-2.3)
  python3 -I build_monster_jobs.py build <out_dir> sprite ...  # <out_dir>/msr-<sprite>/{prompt.txt, 1_*.png, 2_*.png}
  python3 -I build_monster_jobs.py build <out_dir> --all

Reads the game repo at $FF_REPO, else $TF_GAME_REPO (tfconfig.py). Writes nothing into the repo.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the tools repo root: python3 -I leaves it off sys.path
import tfconfig  # noqa: E402  (TF_GAME_REPO, TF_WIP_DIR)

REPO = tfconfig.game_repo()   # $FF_REPO, else $TF_GAME_REPO
GEN = REPO / "assets-src/gen"
APP = GEN / "approved"
MAG = (255, 0, 255)
CANVAS = (1536, 1024)

MAIN_BOSSES = ["garland", "lich", "ashen_queen", "drowned_sovereign", "hollow_seraph", "astos", "warmech",
               "death_eye", "chaos", "piscodemon", "vampire", "evil_eye", "dragon_zombie"]
SITE_BASES = ["pirate", "mummy", "gr_wolf", "tarantula", "gargoyle", "wraith", "hyenadon", "wight", "dark_wizard",
              "basilisk", "clay_golem"]
STRONG = MAIN_BOSSES + SITE_BASES + ["dragon", "blue_dragon", "green_dragon", "white_dragon", "hydra", "fire_hydra",
                                     "hill_gigas", "fire_gigas", "ice_gigas", "tyrannosaur", "iron_golem", "sand_worm",
                                     "purple_worm"]
ORDER = ["IDLE", "WIND", "RAISE", "SWING", "ATTACK", "FOLLOW", "CAST", "SPECIAL", "CHARGE", "HURT", "KNEEL"]

SPECIAL_POSE = {
    "blaze": "breathing fire", "scorch": "breathing fire", "heat": "breathing fire", "cremate": "breathing fire",
    "inferno": "breathing a great blast of fire", "blizzard": "breathing ice", "frost": "breathing frost",
    "thunder": "breathing lightning", "poison": "breathing poison gas", "toxic": "breathing toxic gas",
    "stone_breath": "breathing a petrifying gas", "ink": "squirting ink",
}
GAZE = {"gaze", "glance", "squint", "stare", "glare", "flash", "dazzle", "trance"}


def load():
    mons = {m["id"]: m for m in yaml.safe_load((GEN / "monsters.yaml").read_text())}
    ens = yaml.safe_load((REPO / "assets/data/enemies.yaml").read_text())
    user = yaml.safe_load((GEN / "monster_user.yaml").read_text()) or {}
    return mons, ens, user


def ids(x):
    return [s if isinstance(s, str) else s.get("id") for s in (x or [])]


def facts(sid, mons, ens, user):
    recs = [e for e in ens if e.get("sprite", e["id"]) == sid]
    spells = sorted({s for e in recs for s in ids(e.get("spells"))})
    specials = sorted({s for e in recs for s in ids(e.get("specials"))})
    return {"spells": spells, "specials": specials, "user": sid in user, "size": mons[sid].get("size"),
            "records": [e["id"] for e in recs], "heavy": any(e.get("attackAnim") == "heavy" for e in recs), "names": sorted({e.get("name", e["id"]) for e in recs})}


def keys_for(sid, f):
    main, base = sid in MAIN_BOSSES, sid in SITE_BASES
    k = {"IDLE", "ATTACK", "HURT", "KNEEL"}
    if not f["user"]:
        k.add("WIND")
    if f["spells"]:
        k.add("CAST")
    if f["specials"]:
        k.add("SPECIAL")
    if sid in STRONG:
        k.add("CHARGE")
    if main or base:
        k |= {"WIND", "SWING", "FOLLOW"}
    if f["heavy"]:
        k.add("RAISE")
    keys = [x for x in ORDER if x in k]
    existing = []
    if f["user"]:
        existing = [x for x in ("IDLE", "ATTACK", "HURT", "KNEEL") if x in keys]
    return keys, existing


# ── the parent's approved keys ────────────────────────────────────────────────────────────────────────────
def parent(sid):
    d = APP / sid
    out, meta = {}, {}
    for jf in sorted(d.glob("*.json")):
        j = json.loads(jf.read_text())
        png = jf.with_suffix(".png")
        if not png.exists():
            continue
        im = Image.open(png).convert("RGBA")
        if jf.stem == "kneel":
            out["kneel"] = im
            continue
        if jf.stem.startswith("boss_"):
            out[jf.stem[5:]] = im
            meta = meta or j
            if jf.stem == "boss_idle":
                meta = j
            continue
        if jf.stem.startswith("monster_"):
            meta = j
            cw, ch = j["grid"]
            for i, p in enumerate(j["poses"]):
                cx, cy = i % j["layout"][0], i // j["layout"][0]
                out[p] = im.crop((cx * cw, cy * ch, cx * cw + cw, cy * ch + ch))
    return out, meta


def crop(im):
    bb = im.getbbox()
    return im.crop(bb) if bb else im


def font(n):
    for p in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        if Path(p).exists():
            return ImageFont.truetype(p, n)
    return ImageFont.load_default()


def reference(keys: dict[str, Image.Image]) -> Image.Image:
    order = [k for k in ("idle", "attack", "attack_raise", "cast", "hurt", "kneel") if k in keys]
    figs = [crop(keys[k]) for k in order]
    gap, top = 24, 44
    lw = {k: int(font(24).getlength(k.upper().replace("_", " "))) + 8 for k in order}
    w0 = sum(f.width for f in figs) + gap * (len(figs) + 1)
    h0 = max(f.height for f in figs)
    s = max(1, min(4, int(1500 // w0), int((1000 - top) // h0)))
    W = w0 * s if w0 * s <= 1536 else 1536
    W = max(W, sum(max(f.width * s, lw[k]) for k, f in zip(order, figs)) + gap * (len(figs) + 1))
    H = h0 * s + top + gap
    out = Image.new("RGB", (W, H), MAG)
    dr = ImageDraw.Draw(out)
    x = gap
    for k, f in zip(order, figs):
        big = f.resize((f.width * s, f.height * s), Image.Resampling.NEAREST)
        out.paste(big, (x, top + h0 * s - big.height), big)
        dr.text((x, 8), k.upper().replace("_", " "), fill=(0, 0, 0), font=font(24))
        x += max(big.width, lw[k]) + gap
    return out


def fit(n, cell, grid=None):
    cw, ch = cell
    lab, gap = 40, 20
    best = None
    for cols, rows in ([grid] if grid else [(n, 1), (-(-n // 2), 2)]):
        s = min((CANVAS[0] - gap * (cols + 1)) / (cols * cw), (CANVAS[1] - rows * (lab + gap) - gap) / (rows * ch))
        if best is None or s > best[0]:
            best = (s, cols, rows)
    return best


ATTACK_KEYS = ["IDLE", "WIND", "RAISE", "SWING", "ATTACK", "FOLLOW"]


def split(keys, cell):
    """Plan 3.1: one job when the keys fit at scale >= 2, else job A (attack keys) + job B (IDLE + the rest)."""
    if fit(len(keys), cell)[0] >= 1.9:
        return [keys]
    a = [k for k in keys if k in ATTACK_KEYS]
    return [a, ["IDLE"] + [k for k in keys if k not in ATTACK_KEYS]]


def guide(keys, existing, cell, foot, parent_keys, floating, grid=None):
    cw, ch = cell
    lab, gap = 40, 20
    s, cols, rows = fit(len(keys), cell, grid)
    bw, bh = int(cw * s), int(ch * s)
    out = Image.new("RGB", CANVAS, MAG)
    dr = ImageDraw.Draw(out)
    boxes = {}
    ox = (CANVAS[0] - (cols * bw + (cols - 1) * gap)) // 2
    oy = (CANVAS[1] - (rows * (bh + lab) + (rows - 1) * gap)) // 2
    for i, k in enumerate(keys):
        c, r = i % cols, i // cols
        x0, y0 = ox + c * (bw + gap), oy + r * (bh + lab + gap) + lab
        boxes[k] = [x0, y0, x0 + bw, y0 + bh]
        dr.rectangle([x0, y0, x0 + bw - 1, y0 + bh - 1], outline=(150, 150, 150), width=2)
        gy = y0 + int((foot + 0.5) * s)
        dr.line([x0 + 4, gy, x0 + bw - 5, gy], fill=(170, 0, 170), width=2)
        tag = k + ("  (keep)" if k in existing else "  NEW" if existing else "")
        dr.text((x0 + 4, y0 - lab + 6), tag, fill=(0, 0, 0), font=font(26))
        src = {"IDLE": "idle", "ATTACK": "attack", "HURT": "hurt", "KNEEL": "kneel"}.get(k)
        if k in existing and src in parent_keys:
            im = parent_keys[src]
            big = im.resize((int(im.width * s), int(im.height * s)), Image.Resampling.NEAREST)
            out.paste(big, (x0, y0), big)
    return out, boxes, s


POSE = {
    "IDLE": "standing at rest, alert, facing right (subtle: it is the loop the monster holds while waiting)",
    "WIND": "the attack wind-up: weight shifted back, {weapon} drawn back, coiled to strike",
    "RAISE": "the big attack's telegraph: {weapon} raised high overhead, body stretched tall, menacing",
    "SWING": "mid-swing: {weapon} halfway down from the raised pose toward the target on the right",
    "ATTACK": "the strike at the moment of impact: {weapon} fully extended to the right, lunging forward",
    "FOLLOW": "the follow-through just after impact: {weapon} carried low past the strike, weight still forward",
    "CAST": "casting a spell: gathering magic, arms / staff / eyes raised; do NOT draw the spell or any glow around it",
    "SPECIAL": "{special}",
    "CHARGE": "charging up a devastating attack: crouched and tensed, gathering strength, clearly threatening (no aura drawn)",
    "HURT": "hit and recoiling away to the LEFT: flinching, head turned down, eyes squeezed",
    "KNEEL": "stunned / asleep (a status effect, not defeat): slumped low, sagging, eyes shut or dazed{kneel_extra}",
}


def special_line(specials):
    if not specials:
        return "performing its signature special attack (boss): a dramatic open-mouthed or arms-wide pose; no effect drawn"
    lines = []
    for s in specials:
        if s in SPECIAL_POSE:
            lines.append(f"mouth wide open and head thrust forward toward the right, as if {SPECIAL_POSE[s]}")
        elif s in GAZE:
            lines.append("its eye(s) flared wide and staring hard at the target on the right (a magic gaze)")
        elif s == "stinger":
            lines.append("its tail stinger raised high and arched over its back, about to sting")
        elif s == "snorting":
            lines.append("rearing up, snorting, nostrils flared")
        elif s == "crack":
            lines.append("rearing up to slam down and split the ground")
        elif s in ("swirl", "tornado"):
            lines.append("spinning / arms swept wide as if whipping up a whirlwind")
        elif s == "nuclear":
            lines.append("its armour panels opened, core exposed, braced to unleash a blast")
    lines = list(dict.fromkeys(lines))
    return "; or ".join(lines[:2]) + "; do NOT draw the breath, beam or effect itself"


def clean_desc(text):
    """The monsters.yaml look text without its Gemini layout clauses (grey box, cell, centred, guide)."""
    import re
    text = " ".join(text.split())
    bad = re.compile(r"\b(box|cell|centred|centered|guide|frame|image|background)\b", re.I)
    out = []
    for part in re.split(r";\s*", text):
        if bad.search(part):
            part = ", ".join(q for q in re.split(r",\s*", part) if not bad.search(q))
            part = re.sub(r"\s+in the hand on the right side of the\s*$", "", part)
        if part.strip():
            out.append(part.strip())
    return "; ".join(out).rstrip(";,. ") + "."


def prompt(sid, f, keys, existing, floating, desc):
    weapon = "its weapon / claws / jaws"
    kx = ", floating lower than its idle height" if floating else ""
    lines = [
        "Pixel-art monster sprite sheet for an SNES-style 16-bit RPG battle screen.",
        "",
        f"Image 1 shows THIS monster ({', '.join(f['names'])}) as it looks today: {desc}",
        "Redraw THIS SAME monster in the poses below. Keep its design exactly: species, silhouette, proportions, colours,"
        " markings, the number of limbs / heads / eyes / wings, its weapon and which hand holds it. It faces RIGHT"
        " (toward the heroes) in every pose.",
        "",
        "Image 2 is the layout guide: draw one figure inside each labelled box, in that box only, with its feet on the"
        " box's thin dark-magenta ground line" + (" (it floats: keep it hovering above the line by the same gap as in"
        " image 1)" if floating else "") + ". Keep every figure the same size as the others (as big as the idle in its"
        " box), and leave clear magenta space between figures; no figure may touch another or cross its box.",
        "",
        "Poses (one per box). Image 1's poses are labelled: a pose from image 1 may be reused ONLY in the box with"
        " the same label (IDLE, ATTACK, HURT, KNEEL). Every other box is a NEW pose that is not in image 1: never"
        " copy an image-1 pose (for example its HURT) into a different box. Each box must show a clearly different"
        " pose from every other box:",
    ]
    for k in keys:
        if k in existing:
            continue
        lines.append(f"- {k}: " + POSE[k].format(weapon=weapon, special=special_line(f["specials"]), kneel_extra=kx))
    if existing:
        lines += ["", "The boxes marked (keep) already hold final art: copy them unchanged. Draw ONLY the boxes marked NEW,"
                      " in exactly the same pixel style, palette, outline and size as the (keep) poses."]
    lines += [
        "",
        "Format rules:",
        "- background: flat pure magenta #FF00FF everywhere outside the figures (no gradient, no texture);",
        "- crisp pixel art, a dark outline, light from the top left, a limited SNES palette matching image 1;",
        "- no text, labels, box outlines, ground, shadows, frames or borders in the output: remove the guide's boxes,"
        " lines and labels, keep only the figures on magenta at the same positions;",
        "- no effects: no fire, beams, sparks, auras, motion lines or spell glows, except a glow the monster itself"
        " has in image 1 (glowing eyes, a crystal);",
        "- output one landscape image of the same size and layout as image 2.",
    ]
    return "\n".join(lines) + "\n"


def build(out_dir: Path, sids):
    mons, ens, user = load()
    for sid in sids:
        f = facts(sid, mons, ens, user)
        keys, existing = keys_for(sid, f)
        if f["user"] and set(keys) <= set(existing):
            print(f"{sid}: nothing to add, skipped")
            continue
        pk, meta = parent(sid)
        floating = bool(meta.get("floating") or mons[sid].get("floating"))
        cell, foot = meta["grid"], meta["bottom_row"]
        parts = split(keys, cell)
        part = parts[0]
        grid = (3, 2) if len(parts) > 1 else None
        d = out_dir / f"msr-{sid.replace('_', '-')}"
        d.mkdir(parents=True, exist_ok=True)
        reference(pk).save(d / "1_this_monster.png")
        all_keys, keys = keys, part
        g, boxes, s = guide(keys, existing, cell, foot, pk, floating, grid)
        g.save(d / "2_layout_guide.png")
        desc = clean_desc(str(mons[sid].get("prompt", "")))
        (d / "prompt.txt").write_text(prompt(sid, f, keys, existing, floating, desc))
        if s < 1.9:
            raise SystemExit(f"{sid}: guide scale {s:.2f} < 1.9")
        (d / "layout.json").write_text(json.dumps({"sprite": sid, "keys": keys, "all_keys": all_keys, "part": "a" if len(parts) > 1 else "", "existing": existing, "boxes": boxes,
                                                   "scale": s, "cell": cell, "foot": foot, "floating": floating,
                                                   "canvas": CANVAS}, indent=1))
        print(f"{sid}: s={s:.2f} parts={len(parts)} {len(keys)} keys {keys} new={[k for k in keys if k not in existing]} -> {d.name}")


def keep_guide(layout, render, keep, extra=None):
    """A guide whose `keep` boxes hold the accepted render's own pixels (same canvas) and the rest empty, labelled."""
    g = Image.new("RGB", tuple(layout["canvas"]), MAG)
    dr = ImageDraw.Draw(g)
    for k, (x0, y0, x1, y1) in (extra or layout["boxes"]).items():
        if k in keep and render is not None:
            g.paste(render.crop((x0, y0, x1, y1)), (x0, y0))
        else:
            dr.rectangle([x0, y0, x1 - 1, y1 - 1], outline=(150, 150, 150), width=2)
            gy = y0 + int((layout["foot"] + 0.5) * layout["scale"])
            dr.line([x0 + 4, gy, x1 - 5, gy], fill=(170, 0, 170), width=2)
        dr.text((x0 + 4, y0 - 34), k + ("  (keep)" if k in keep else "  NEW"), fill=(0, 0, 0), font=font(26))
    return g


def fix(pack: Path, render_path: Path, redo: list[str], note: str, n: int, out_dir: Path):
    """Plan 5: a -fixN job; the accepted boxes of the render stay (keep), `redo` boxes are drawn again."""
    # 2026-12-10: four fix notes sent a monster's attack "forward (to the left)", away from the heroes; refuse that.
    import re
    for sent in re.split(r"(?<=[.;])\s+", note):
        if re.search(r"\b(lung|thrust|chop|swing|swung|strik|slash|stab|attack|forward)", sent, re.I) and \
                re.search(r"\bto(ward)? the left\b|\bleftward", sent, re.I) and not re.search(r"\bwrong\b|\bearlier\b", sent, re.I):
            raise SystemExit(f"fix note sends a strike to the LEFT (monsters face RIGHT): {sent!r}")
    lay = json.loads((pack / "layout.json").read_text())
    render = Image.open(render_path).convert("RGB")
    keep = [k for k in lay["keys"] if k not in redo]
    d = out_dir / f"{pack.name}-fix{n}"
    d.mkdir(parents=True, exist_ok=True)
    (pack / "1_this_monster.png").replace(d / "1_this_monster.png") if False else \
        Image.open(pack / "1_this_monster.png").save(d / "1_this_monster.png")
    keep_guide(lay, render, keep).save(d / "2_layout_guide.png")
    base = (pack / "prompt.txt").read_text()
    head = (f"FIX of an earlier render (image 2 already holds its accepted poses in the boxes marked (keep): copy them"
            f" unchanged). Redraw ONLY the boxes marked NEW: {', '.join(redo)}. Problem with the earlier version: {note}\n\n")
    (d / "prompt.txt").write_text(head + base)
    (d / "layout.json").write_text(json.dumps({**lay, "kept": keep, "fix_of": render_path.name}, indent=1))
    print(f"{d.name}: keep {keep}, redo {redo}")


def part_b(pack: Path, render_a: Path, out_dir: Path):
    """Plan 3.1: job B of a split boss: IDLE kept from A's accepted render, the other keys new, same grid and scale."""
    mons, ens, user = load()
    lay = json.loads((pack / "layout.json").read_text())
    sid = lay["sprite"]
    f = facts(sid, mons, ens, user)
    keys_b = ["IDLE"] + [k for k in lay["all_keys"] if k not in ATTACK_KEYS]
    a = Image.open(render_a).convert("RGB")
    slots = list(lay["boxes"].values())                 # A's boxes, 3 x 2, reading order
    if len(slots) < len(keys_b):                        # A used fewer slots: complete the 3 x 2 grid
        (x0, y0, x1, y1), (x2, _, _, _) = slots[0], slots[1]
        dy = next((b[1] - y0 for b in slots if b[1] != y0), None)
        if dy is None:
            raise SystemExit(f"{sid}: part b needs {len(keys_b)} boxes, A has one row of {len(slots)}")
        slots = [[x0 + c * (x2 - x0), y0 + r * dy, x1 + c * (x2 - x0), y1 + r * dy] for r in range(2) for c in range(3)]
    boxes = {k: slots[i] for i, k in enumerate(keys_b)}
    existing = ["IDLE"] + [k for k in lay.get("existing", []) if k in keys_b and k != "IDLE"]
    d = out_dir / f"{pack.name}-b"
    d.mkdir(parents=True, exist_ok=True)
    Image.open(pack / "1_this_monster.png").save(d / "1_this_monster.png")
    g = keep_guide(lay, None, existing, boxes)
    ix0, iy0, ix1, iy1 = lay["boxes"]["IDLE"]
    g.paste(a.crop((ix0, iy0, ix1, iy1)), tuple(boxes["IDLE"][:2]))
    pk, _ = parent(sid)                                 # G-A: the approved keys of the other (keep) boxes
    for k in existing:
        src = {"HURT": "hurt", "KNEEL": "kneel", "ATTACK": "attack"}.get(k)
        if src in pk:
            im = pk[src]
            big = im.resize((int(im.width * lay["scale"]), int(im.height * lay["scale"])), Image.Resampling.NEAREST)
            g.paste(big, tuple(boxes[k][:2]), big)
    g.save(d / "2_layout_guide.png")
    a.save(d / "3_accepted_attack_poses.png")
    desc = clean_desc(str(mons[sid].get("prompt", "")))
    body = prompt(sid, f, keys_b, existing, lay["floating"], desc)
    body = body.replace("Poses (one per box)", "Image 3 is this monster's accepted attack sheet: match its design,"
                        " size, palette and pixel style exactly.\n\nPoses (one per box)")
    (d / "prompt.txt").write_text(body)
    (d / "layout.json").write_text(json.dumps({**lay, "keys": keys_b, "existing": existing, "boxes": boxes,
                                               "part": "b", "part_a": render_a.name}, indent=1))
    print(f"{d.name}: {keys_b}")


def main(argv):
    mons, ens, user = load()
    if argv[0] == "keys":
        for sid in (argv[1:] or list(mons)):
            f = facts(sid, mons, ens, user)
            k, e = keys_for(sid, f)
            print(sid, len(k), k, ("existing " + str(e)) if e else "")
        return 0
    if argv[0] == "build":
        out = Path(argv[1])
        sids = list(mons) if argv[2:] == ["--all"] else argv[2:]
        build(out, sids)
        return 0
    if argv[0] == "fix":            # fix <pack> <render> <n> <KEY,KEY> <note> <out_dir>
        fix(Path(argv[1]), Path(argv[2]), argv[4].split(","), argv[5], int(argv[3]), Path(argv[6]))
        return 0
    if argv[0] == "b":              # b <pack> <render_a> <out_dir>
        part_b(Path(argv[1]), Path(argv[2]), Path(argv[3]))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
