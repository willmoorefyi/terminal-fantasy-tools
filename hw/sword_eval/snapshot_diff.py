"""Sword hold pipeline, WP0 and gate G11: the snapshot of every weapon placement and composite tile, and its diff.

  python3 -I -B snapshot_diff.py --worktree W --pre DIR --write      # take the snapshot of W into DIR
  python3 -I -B snapshot_diff.py --worktree W --pre DIR              # re-compute from W, list every difference
        [--sprites DIR]     read the built atlases from DIR instead of W/assets/sprites (a scratch atlas build)
        [--only cls,cls]    compare these classes only
        [--allow FILE]      a JSON list of [class, family, frame]; a difference outside it is "unexpected" (exit 1)
        [--json FILE]       the differences as JSON

One tile = (class, family, weapon art shape's representative, animation row, frame[, whirl tick]); the matrix is the
hw-weapons-v4 review matrix (scratch matrix.py `build`, render.py `rows_for`, copied here unchanged in meaning): every
class x family it can equip x art-shape group x the rows of that family's sheet (idle, the family's own attack, cast,
kneel, hurt, down, victory, walk, run, the ATB poses, any other key). A frame shown twice in a row (READY in the walk)
is one tile.

Per tile the snapshot stores
  placement: {index, x, y, fx, fy, z, patch, patch_px} or null (no weapon drawn)
      index     the weapon frame drawn: 0..31 on the angle grid, or the named frame of a drawn-frame weapon
      x, y      the weapon image's top-left in cell native px as composed (whole px)
      fx, fy    the same before rounding (HoldAtlas.placement), when the twin gives one
      z         front | back (the layer the weapon is composed on)
      patch     a fist / over layer is drawn over the weapon (front only); patch_px its opaque px
  tile:  sha1 of the composite (the frame canvas at native px on magenta: weapon, body, patch as the game layers them)
and DIR/tiles/<sheet>.png holds every tile of a sheet (TILE_COLS a row, slot order), so a difference can be located.

Everything is composed by the worktree's own twin (gen/hero_hw_poses.HoldAtlas over gen/hero_hw_review.Atlas), with
the two runtime behaviours render.py adds (a `drop` grip drawn as recorded with no ground rule; the nunchaku's second
whirl frame). Nothing is written into the worktree (run with -B).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image

AP = argparse.ArgumentParser()
AP.add_argument("--worktree", required=True)
AP.add_argument("--pre", required=True)
AP.add_argument("--write", action="store_true")
AP.add_argument("--sprites")
AP.add_argument("--only")
AP.add_argument("--allow")
AP.add_argument("--json")
ARGS = AP.parse_args()

WT = Path(ARGS.worktree).resolve()
sys.path.insert(0, str(WT / "assets-src"))
import yaml                                   # noqa: E402
from gen import hero_hw_poses as HP           # noqa: E402
from gen import hero_hw_review as HR          # noqa: E402
from gen import weapon_cut as WC              # noqa: E402

# render.py: a wider frame canvas, so a long dropped weapon is not cut at the canvas edge
HR.PAD = HP.PAD = 72
if ARGS.sprites:
    HR.SPR = Path(ARGS.sprites).resolve()     # Atlas.__init__ reads the atlases from this module global
SPR = HR.SPR

CLASSES = ["warrior", "knight", "thief", "ninja", "monk", "master", "white_mage", "white_wizard", "black_mage",
           "black_wizard", "red_mage", "red_wizard"]
TILE_COLS = 8
PROFILE_KEYS = {"slash": ("wind", "strike", "follow"), "heavy": ("raise", "strike", "follow"),
                "thrust": ("draw", "lunge", "recover"), "flail": ("wind", "whirl", "snap"),
                "punch": ("chamber", "jab", "recover"), "bow": ("draw", "hold", "release"),
                "gun": ("aim", "fire", "recover")}
KEYS_FROM = {"bludgeon": "slash"}
ROWS = [
    ("idle", ["ready", "idle_b"], "idle"),
    ("cast", ["ready", "cast_gather", "cast_rise", "cast", "cast_release"], "cast"),
    ("kneel", ["ready", "kneel_in1", "kneel_in2", "kneel", "kneel_b", "kneel_in2", "kneel_in1"], "kneel"),
    ("hurt", ["hurt"], "hurt"),
    ("down", ["down"], "down"),
    ("victory", ["victory", "victory_b"], "victory"),
    ("walk", ["walk_a", "ready", "walk_b", "ready"], "walk"),
    ("run", ["run_a", "run_b"], "run"),
    ("atb", ["ready_gauge", "defend", "offhand", "chant_b", "item", "evade"], None),
]
CORE = ("core", ["ready", "atk_wind1", "atk_wind2", "atk_mid", "attack", "atk_follow"], "attack_core")


# ---- matrix.py (copied): the (class, family) units and one representative weapon per art-shape group ----------------
def signature(entry: dict) -> tuple:
    sig = [tuple(f[2:6]) for f in entry["frames"]]
    for name in sorted(entry.get("named") or {}):
        f = entry["named"][name]
        sig.append((name, json.dumps(f[2:6] if f and not isinstance(f[0], list) else [g[2:6] for g in f])))
    return tuple(sig)


def matrix(classes: list[str]) -> list[dict]:
    items = yaml.safe_load((WT / "assets/data/items.yaml").read_text())
    atlas = json.loads((SPR / "weapons-ai.json").read_text())["weapons"]
    families: dict[str, list[dict]] = {}
    for w in (i for i in items if i.get("type") == "weapon"):
        families.setdefault(w["family"], []).append(w)
    groups: dict[str, list[dict]] = {}
    for fam, ws in families.items():
        gl: list[dict] = []
        for w in ws:
            e = atlas[w["id"]]
            sig = signature(e)
            hit = next((g for g in gl if g["shape"] == e["shape"] and g["sig"] == sig), None)
            if hit:
                hit["weapons"].append(w["id"])
            else:
                gl.append({"shape": e["shape"], "sig": sig, "rep": w["id"], "weapons": [w["id"]]})
        groups[fam] = gl
    units = []
    for cls in classes:
        for fam, gl in groups.items():
            usable = [w["id"] for w in families[fam] if cls in w.get("usableBy", [])]
            if not usable:
                continue
            sheets = []
            for g in gl:
                mine = [w for w in g["weapons"] if w in usable]
                if not mine:
                    continue
                rep = g["rep"] if g["rep"] in mine else mine[0]
                name = f"{cls}__{fam}" if not sheets else f"{cls}__{fam}__{rep}"
                sheets.append({"file": f"{name}.png", "weapon": rep, "shape": g["shape"], "covers": mine})
            units.append({"class": cls, "family": fam, "sheets": sheets})
    return units


# ---- render.py (copied): the runtime behaviours the review Atlas leaves out, and a sheet's rows ---------------------
class GameAtlas(HP.HoldAtlas):
    whirl_tick = 0

    def _layers(self, cls, name, weapon):
        e = self.entry(cls)
        g = e["grips"].get(name)
        orig_nf = WC.named_frame
        if self.whirl_tick:
            WC.named_frame = lambda n, tick=0: orig_nf(n, self.whirl_tick)
        if g and g.get("drop"):
            e["grips"][name] = {**g, "drop": False}       # the runtime draws a drop grip like any other
            self.exempt = True                            # ... with no ground rule
        try:
            return super()._layers(cls, name, weapon)
        finally:
            self.exempt = False
            WC.named_frame = orig_nf
            if g is not None:
                e["grips"][name] = g


def sheet_profiles(poses: list[str]) -> list[str]:
    have = set(poses)
    return [p for p, ks in PROFILE_KEYS.items() if all(f"{p}_{k}" in have for k in ks)
            and all(f"{p}_b{i}" in have for i in (1, 2, 3))]


def resolve(motion: dict, cls: str, fam: str, has: list[str]) -> str:
    want = ((motion["classes"].get(cls) or {}).get("override") or {}).get(fam, motion["families"][fam])
    for step in [*(want if isinstance(want, list) else [want]), *motion["fallback"]]:  # D-HW43: a profile or an ordered list
        if step == "attack":
            return "attack"
        k = KEYS_FROM.get(step, step)
        if k in has:
            return k
    return "attack"


def cells_for(at: GameAtlas, motion: dict, cls: str, fam: str, weapon: str) -> list[tuple[str, str, int, str | None]]:
    """[(row id, frame, whirl tick, animation)] of the sheet, in order, repeats dropped."""
    poses = at.entry(cls)["poses"]
    has = sheet_profiles(poses)
    keys = resolve(motion, cls, fam, has)
    rows = [ROWS[0]]
    if keys == "attack":
        rows.append(CORE)
    else:
        k1, k2, k3 = PROFILE_KEYS[keys]
        rows.append((f"attack_{keys}", ["ready", f"{keys}_b1", f"{keys}_{k1}", f"{keys}_{k2}", f"{keys}_b2",
                                        f"{keys}_{k3}", f"{keys}_b3"], f"attack_{keys}"))
    rows += ROWS[1:]
    played = {n for _, ns, _a in rows for n in ns}
    other = {n for q in has if q != keys for n in ["ready"] + [f"{q}_{s}" for s in (*PROFILE_KEYS[q], "b1", "b2", "b3")]}
    other |= set(CORE[1]) if keys != "attack" else set()
    extra = [p for p in poses if p not in played and p not in other]
    if extra:
        rows.append(("other", extra, None))
    out, seen = [], set()
    for rid, names, anim in rows:
        for n in names:
            if n not in poses:
                continue
            ticks = [0, 3] if n == "flail_whirl" and "named" in at.w["weapons"].get(weapon, {}) else [0]
            for t in ticks:
                if (rid, n, t) not in seen:
                    seen.add((rid, n, t))
                    out.append((rid, n, t, anim))
    return out


# ---- one tile ------------------------------------------------------------------------------------------------------
def tile(at: GameAtlas, cls: str, name: str, weapon: str, tick: int, anim: str | None) -> tuple[dict | None, Image.Image]:
    at.whirl_tick, at.anim = tick, anim
    try:
        _body, fist, g, w = at._layers(cls, name, weapon)
        rec = at.entry(cls)["grips"].get(name)
        named = "named" in at.w["weapons"].get(weapon, {})
        p = None
        if w and not named and not (rec and rec.get("drop")):
            p = at.placement(cls, name, weapon, anim)
        im, _g = at.frame(cls, name, weapon, anim)
    finally:
        at.whirl_tick, at.anim = 0, None
    im = im.resize((im.width // HR.S, im.height // HR.S), Image.Resampling.NEAREST)   # 4x4 blocks: exact
    if not w or not g:
        return None, im
    box = fist.getchannel("A").getbbox() if g["z"] == "front" else None
    px = sum(1 for v in fist.getchannel("A").getdata() if v) if box else 0
    index = WC.named_frame(name, tick) if named else (p[0] if p else g.get("a"))
    pl = {"index": index, "x": w[1][0] - HR.PAD, "y": w[1][1] - HR.PAD,
          "fx": p[1][0] if p else None, "fy": p[1][1] if p else None, "z": g["z"], "patch": bool(box), "patch_px": px}
    return pl, im


def digest(im: Image.Image) -> str:
    return hashlib.sha1(repr(im.size).encode() + im.tobytes()).hexdigest()


def compute(classes: list[str], keep_tiles: bool) -> tuple[dict, dict[str, list[Image.Image]], list[dict]]:
    at = GameAtlas()
    motion = yaml.safe_load((WT / "assets/data/weapon-motion.yaml").read_text())
    units = matrix(classes)
    snap: dict[str, dict] = {}
    sheets: dict[str, list[Image.Image]] = {}
    for u in units:
        cls, fam = u["class"], u["family"]
        for sh in u["sheets"]:
            ims = sheets.setdefault(sh["file"], [])
            for slot, (rid, n, t, anim) in enumerate(cells_for(at, motion, cls, fam, sh["weapon"])):
                pl, im = tile(at, cls, n, sh["weapon"], t, anim)
                key = f"{cls}|{fam}|{sh['weapon']}|{rid}|{n}|{t}"
                snap[key] = {"placement": pl, "tile": digest(im), "sheet": sh["file"], "slot": slot}
                if keep_tiles:
                    ims.append(im)
    return snap, sheets, units


def save_sheet(ims: list[Image.Image], path: Path) -> None:
    tw, th = ims[0].size
    out = Image.new("RGBA", (TILE_COLS * tw, ((len(ims) + TILE_COLS - 1) // TILE_COLS) * th), (0, 0, 0, 0))
    for k, im in enumerate(ims):
        out.paste(im, (k % TILE_COLS * tw, k // TILE_COLS * th))
    out.save(path)


def pre_tile(pre: Path, row: dict, size: tuple[int, int]) -> Image.Image | None:
    p = pre / "tiles" / row["sheet"]
    if not p.exists():
        return None
    with Image.open(p) as sheet:
        tw, th = size
        k = row["slot"]
        return sheet.convert("RGBA").crop((k % TILE_COLS * tw, k // TILE_COLS * th, k % TILE_COLS * tw + tw,
                                           k // TILE_COLS * th + th))


def px_diff(a: Image.Image, b: Image.Image) -> tuple[int, list[int] | None]:
    """(changed px, their box in cell native px [x0, y0, x1, y1] inclusive)."""
    if a.size != b.size:
        return -1, None
    pa, pb = a.load(), b.load()
    pts = [(x, y) for y in range(a.height) for x in range(a.width) if pa[x, y] != pb[x, y]]
    if not pts:
        return 0, None
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return len(pts), [min(xs) - HR.PAD, min(ys) - HR.PAD, max(xs) - HR.PAD, max(ys) - HR.PAD]


def main() -> int:
    pre = Path(ARGS.pre)
    classes = ARGS.only.split(",") if ARGS.only else CLASSES
    if ARGS.write:
        snap, sheets, units = compute(classes, True)
        (pre / "tiles").mkdir(parents=True, exist_ok=True)
        for f, ims in sheets.items():
            save_sheet(ims, pre / "tiles" / f)
        import subprocess
        head = subprocess.run(["git", "-C", str(WT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        (pre / "snapshot.json").write_text(json.dumps(
            {"worktree": str(WT), "head": head, "pad": HR.PAD, "classes": classes,
             "totals": {"units": len(units), "sheets": len(sheets), "tiles": len(snap),
                        "with_weapon": sum(1 for r in snap.values() if r["placement"])},
             "units": units, "tiles": snap}, indent=1) + "\n")
        print(f"snapshot of {WT.name} at {head[:8]}: {len(units)} class x family units, {len(sheets)} sheets "
              f"(class x family x art shape), {len(snap)} tiles ({sum(1 for r in snap.values() if r['placement'])} "
              f"draw a weapon) -> {pre}")
        return 0
    old = json.loads((pre / "snapshot.json").read_text())
    want = {k: v for k, v in old["tiles"].items() if k.split("|")[0] in classes}
    have, sheets, _units = compute(classes, True)
    allow = {tuple(a) for a in json.loads(Path(ARGS.allow).read_text())} if ARGS.allow else None
    diffs = []
    for k in sorted(set(want) | set(have)):
        a, b = want.get(k), have.get(k)
        cls, fam, weapon, rid, frame, tick = k.split("|")
        d = {"key": k, "class": cls, "family": fam, "weapon": weapon, "row": rid, "frame": frame}
        if a is None or b is None:
            diffs.append({**d, "what": "tile " + ("added" if a is None else "removed")})
            continue
        fields = {}
        pa, pb = a["placement"], b["placement"]
        if (pa is None) != (pb is None):
            fields["weapon drawn"] = [pa is not None, pb is not None]
        elif pa:
            fields = {f: [pa[f], pb[f]] for f in pa if pa[f] != pb.get(f)}
        if fields:
            d["placement"] = fields
        if a["tile"] != b["tile"]:
            now = sheets[b["sheet"]][b["slot"]]
            was = pre_tile(pre, a, now.size)
            n, box = px_diff(was, now) if was else (-1, None)
            d["tile"] = {"px": n, "box": box}
        if "placement" in d or "tile" in d:
            diffs.append(d)
    bad = [d for d in diffs if allow is not None and (d["class"], d["family"], d["frame"]) not in allow]
    for d in diffs:
        mark = "UNEXPECTED " if d in bad else ""
        bits = [d.get("what", "")]
        if "placement" in d:
            bits.append("placement " + ", ".join(f"{f} {v[0]} -> {v[1]}" for f, v in d["placement"].items()))
        if "tile" in d:
            bits.append(f"tile {d['tile']['px']} px changed, cell box {d['tile']['box']}")
        print(f"{mark}{d['key']}: " + "; ".join(b for b in bits if b))
    groups: dict[tuple, set] = {}
    for d in diffs:
        groups.setdefault((d["class"], d["family"], d["weapon"]), set()).add(d["frame"])
    for (cls, fam, weapon), frames in sorted(groups.items()):
        print(f"  {cls} / {fam} / {weapon}: {len(frames)} frame(s): {', '.join(sorted(frames))}")
    print(f"snapshot_diff: {len(have)} tiles compared with {pre} (taken at {old['head'][:8]}): {len(diffs)} "
          f"difference(s)" + (f", {len(bad)} outside --allow" if allow is not None else ""))
    if ARGS.json:
        Path(ARGS.json).write_text(json.dumps({"tiles": len(have), "differences": diffs,
                                               "unexpected": [d["key"] for d in bad]}, indent=1) + "\n")
    return 1 if (bad if allow is not None else diffs) else 0


if __name__ == "__main__":
    sys.exit(main())
