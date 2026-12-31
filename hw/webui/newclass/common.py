"""Shared by card.py, guide.py, prompt.py and checks.py: locations, the game data read (never written), the sheet plan
of a new class from its card's moves, the hold groups and the pixel masks. Plans: terminal-fantasy/docs/REMIX_ATTACK_PLAN.md
(sections 3, 5.1, 5.3) over docs/HERO_NEW_CLASS_ART_PLAN.md (its section 0)."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
import tfconfig  # noqa: E402

GAME = tfconfig.GAME_REPO          # the main checkout (TF_GAME_REPO); read only
GEN = GAME / "assets-src/gen"
CARDS = HERE / "cards"
SKEL = HERE.parent / "classes/skel"
PROJECT_URL = "https://chatgpt.com/g/g-p-6b16321cdbf081919d3c48c15cd14b06/project"   # the "game" project (mkfix.py)
MAG = (255, 0, 255)
GREEN, CYAN = (0, 255, 0), (0, 255, 255)

# ---------------------------------------------------------------- hold groups (REMIX_ATTACK_PLAN.md 3)
# A rod copy is made per hold group. The first six are the rod types of spec 0.2 under the same names and lengths.
GROUPS = ["sword", "knife", "fencing", "heavy", "pole", "nunchaku", "longgun", "bow", "object", "float", "mount", "fist"]
FAMILY_GROUP = {  # each family's default group; a card's `regroup` names another for a family
    "sword": "sword", "katana": "sword", "mace": "sword", "rapier": "fencing",
    "knife": "knife", "pistol": "knife", "fan": "knife", "chakram": "knife", "tool": "knife", "flask": "knife",
    "great_sword": "heavy", "hammer": "heavy", "axe": "heavy", "scythe": "heavy",
    "staff": "pole", "spear": "pole", "polearm": "pole", "harpoon": "pole",
    "nunchaku": "nunchaku", "flail": "nunchaku", "whip": "nunchaku", "kusarigama": "nunchaku",
    "claw": "fist", "gun": "longgun", "crossbow": "longgun", "bow": "bow", "tome": "object", "orb": "object", "instrument": "object"}
FAMILIES = list(FAMILY_GROUP)
GROUP_NAME = {"sword": "a SWORD (the slashing blade)", "knife": "a KNIFE (a short dagger)",
              "fencing": "a RAPIER (a long thin thrusting sword)",
              "heavy": "a HEAVY weapon (a great sword, war axe or war hammer with a long grip)",
              "pole": "a POLE weapon (a staff or a spear)", "nunchaku": "the held stick of a NUNCHAKU",
              "longgun": "a LONG weapon held at the shoulder (a crossbow or a musket)", "bow": "the stave of a BOW",
              "object": "a held OBJECT (a book, an orb or an instrument)", "float": "a weapon that FLOATS in the air (no hand holds it)",
              "mount": "a weapon MOUNTED on the forearm"}
# the weapon whose atlas frame gives a group's length; (length, fist place from the butt 0..1) when the atlas is absent.
# The five new groups have no atlas weapon yet: longgun is pole length; bow, object, float and mount are provisional
# (heavy, knife, sword and knife length) until their line's pilot states them.
GROUP_WEAPON = {"sword": "long_sword", "knife": "large_dagger", "fencing": "rapier", "heavy": "giant_sword", "pole": "staff", "longgun": "staff"}
GROUP_FALLBACK = {"sword": (34, 0.15), "knife": (21, 0.24), "fencing": (37, 0.22), "heavy": (46, 0.2),
                  "pole": (57, 1 / 3), "nunchaku": (16, 0.25),
                  "longgun": (57, 0.3), "bow": (46, 0.5), "object": (21, 0.5), "float": (34, 0.0), "mount": (21, 0.0)}
FIXED_FRAC = {"pole", "longgun", "bow", "object", "float", "mount"}     # the fist place is stated, not read from the atlas
NO_FIST = {"float", "mount"}                                             # a rod with no hand on it
NO_STUB = {"longgun", "bow", "object", "float", "mount"}                # the butt never ends inside a fist
TWO_HANDS = {"heavy", "longgun"}
PATHS, PLACES = ["lunge", "dash", "leap", "place"], ["held", "dual", "float", "mount"]
PROFILE_KEYS = {"slash": ["SLASH_WIND", "SLASH_STRIKE", "SLASH_FOLLOW"], "heavy": ["HEAVY_RAISE", "HEAVY_STRIKE", "HEAVY_FOLLOW"],
                "thrust": ["THRUST_DRAW", "THRUST_LUNGE", "THRUST_RECOVER"], "punch": ["PUNCH_CHAMBER", "PUNCH_JAB", "PUNCH_RECOVER"],
                "flail": ["FLAIL_WIND", "FLAIL_WHIRL", "FLAIL_SNAP"]}       # the classic profiles: a move's `guide_from`
A_KEYS = ["READY", "CAST", "HURT", "DOWN", "VICTORY", "KNEEL", "READY_GAUGE", "VICTORY_B", "DEFEND"]
W_KEYS = ["WALK_A", "WALK_B", "WALK_C", "WALK_D"]
ACTION_KEYS = ["OFFHAND", "CHANT_B", "ITEM", "EVADE"]
NO_ROD = {"HURT"}                                     # plan 4: no rod on HURT
SHEETS = ["A", "W", "C", "D", "E", "F", "G"]
ATTACK_SHEETS = ("C", "E", "F", "G")             # three rows each: C the first moves, E the next, F the rest; G only by a move's `sheet: G`
SHEET_ROWS = 3
S, SLOT, OX, OY = 4, 512, 150, 150                    # guide px per native px; a figure's slot; the cell's place in it
# the second rod of a `place: dual` class (one rod per hand): shaft and tip, a card's `second_rod` may override them;
# the non-attack keys that carry it unless the card lists others (the keys whose free hand has something else to do
# keep one rod: CAST, CHANT_B, ITEM, OFFHAND, KNEEL, DOWN)
SECOND = ((255, 128, 0), (0, 0, 255))
SECOND_KEYS = ["READY", "VICTORY", "READY_GAUGE", "VICTORY_B", "DEFEND", "EVADE"] + W_KEYS
TOL2 = 90.0                                           # RGB distance that still reads as a second-rod colour
MARK_FAR = 120.0                                      # RGB distance every outfit colour keeps from every marker colour


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def todo(v) -> bool:
    return isinstance(v, str) and v.startswith("TODO")


def group_of(c: dict, family: str) -> str | None:
    return (c.get("regroup") or {}).get(family) or FAMILY_GROUP.get(family)


def rod_dims() -> dict[str, tuple[float, float]]:
    """group -> (length in native px, the fist's place along it from the butt): the weapon atlas's level frame."""
    out = dict(GROUP_FALLBACK)
    p = GAME / "assets/sprites/weapons-ai.json"
    if p.exists():
        d = json.loads(p.read_text())["weapons"]
        for t, wid in GROUP_WEAPON.items():
            if wid in d:
                x, y, w, h, gx, gy = d[wid]["frames"][0][:6]
                out[t] = (float(w), GROUP_FALLBACK[t][1] if t in FIXED_FRAC else round((w - gx) / w, 2))
    return out


# ---------------------------------------------------------------- game data
def classes() -> dict[str, dict]:
    d = yaml.safe_load((GAME / "assets/data/classes.yaml").read_text())
    rows = d if isinstance(d, list) else d.get("classes", d)
    return {r["id"]: r for r in rows}


def hero_profiles() -> dict[str, dict]:
    """`npm run -s hero-profiles` in the main checkout: class -> {draw: [...], families: [...]}."""
    t = subprocess.run(["npm", "run", "-s", "hero-profiles"], cwd=GAME, capture_output=True, text=True, check=True).stdout
    out = {}
    for ln in t.splitlines():
        m = re.match(r"^(\w+)\s+draw ([a-z, ]+?)(?: \(optional [a-z]+\))?\s+reach .*\(([a-z_, ]+)\)\s*$", ln)
        if m:
            out[m.group(1)] = {"draw": m.group(2).split(", "), "families": m.group(3).split(", ")}
    return out


def recipe_base(model: str) -> str:
    """sword or pole: the model class's recipe `base` (hero_hw.yaml; no `base` row = sword)."""
    r = yaml.safe_load((GEN / "hero_hw.yaml").read_text())[model]
    return r.get("base", "sword")       # the knight's recipe has no `scheme` row (per-type copies): sword


_ATLAS: dict[str, tuple[dict, Image.Image]] = {}


def atlas(model: str) -> tuple[dict, Image.Image]:
    if model not in _ATLAS:
        d = GEN / "approved" / model / "hw"
        _ATLAS[model] = (json.loads((d / "battle.json").read_text()), Image.open(d / "battle.png").convert("RGBA"))
    return _ATLAS[model]


def cell(model: str, key: str) -> Image.Image:
    m, im = atlas(model)
    i = m["poses"].index(key.lower()); cols = m["layout"][0]; cw, ch = m["cell"]
    return im.crop(((i % cols) * cw, (i // cols) * ch, (i % cols + 1) * cw, (i // cols + 1) * ch))


def pair_sheet(base: str) -> Path:
    fs = sorted((GEN / "user_art" / base).glob("battle_*.png"))
    if not fs:
        raise SystemExit(f"no pair sheet assets-src/gen/user_art/{base}/battle_<date>.png")
    return fs[-1]


def pack(cls: str, mkdir: bool = False) -> Path:
    return tfconfig.packs(f"chatgpt-{cls}", mkdir=mkdir)


def view_file(pk: Path, name: str) -> Path:
    """The file of a sheet that shows the hero without a rod (what the other sheets attach as "my hero in this view"):
    its bare copy out/<name>-bare.png, or, for a sheet drawn with no rod (its layout plans none, so it has no bare
    copy), the drawing itself out/<name>.png."""
    lay = pk / f"layout_{name}.json"
    if lay.exists() and not any(f.get("rod") for f in json.loads(lay.read_text())["newclass"]["figures"].values()):
        return pk / "out" / f"{name}.png"
    return pk / "out" / f"{name}-bare.png"


# ---------------------------------------------------------------- the card
OWN: dict[str, list] = {}       # class -> the keys it poses itself in place of its base's drawing (ladder_view.py)
MODEL: dict[str, str] = {}      # class -> classic model used in place of the card's (ladder.py, a refused request)


def load_card(name: str) -> tuple[dict, str]:
    """The card that holds class `name` (its base's card), and the base id."""
    for p in sorted(CARDS.glob("*.yaml")):
        c = yaml.safe_load(p.read_text())
        if name in c["classes"]:
            for k, v in MODEL.items():            # ladder.py: another pose model for one run
                if k in c["classes"]:
                    c["classes"][k]["model"] = v
            for k, v in OWN.items():              # ladder_view.py: a promoted class posed from the classic model for one run
                if k in c["classes"]:
                    c["classes"][k]["own_pose"] = v
            for x in c["classes"].values():       # `prompt_name`: the class's name in the prompts, where its own name reads as a known character's
                x["name"] = x.get("prompt_name") or x["name"]
            return c, p.stem
    raise SystemExit(f"no card holds {name}: python3 -I card.py new <base class>")


def live(c: dict, sheet: str) -> str:
    """The name a sheet's accepted files carry in the class's pack: the card's `live: {C: C7}`, else the letter."""
    return (c.get("live") or {}).get(sheet, sheet)


def moves(c: dict) -> list[dict]:
    """The class's moves that have an id (a draft's TODO move is not planned)."""
    return [m for m in c.get("moves") or [] if isinstance(m, dict) and re.fullmatch(r"[a-z][a-z0-9_]*", str(m.get("id", "")))]


def lst(v, every: list[str]) -> list[str]:
    """A card list; the word `any` stands for all of `every`; TODO entries are left out."""
    if v == "any":
        return list(every)
    return [x for x in (v or []) if isinstance(x, str) and not todo(x)] if isinstance(v, list) else []


def families(c: dict) -> list[str]:
    return lst(c.get("families"), FAMILIES)


def rodless(c: dict) -> bool:
    """A class with no rest rod (`base_group: fist`, the jester pair): it holds no weapon of its own, so every key
    off the attack sheets is planned, drawn and checked with nothing in the hand, and sheets A, W and D are one
    render each (no rod, so no bare copy). A move's row still has its own rod."""
    return c.get("base_group") == "fist"


def move_paras(m: dict) -> list:
    """A move's key paragraphs in order: `keys: [...]` (3 to 6), or the three of `k1`, `k2`, `k3`."""
    if isinstance(m.get("keys"), list):
        return list(m["keys"])
    return [m.get("k1"), m.get("k2"), m.get("k3")]


def move_keys(m: dict) -> list[str]:
    return [f"MV_{m['id'].upper()}_K{i + 1}" for i in range(len(move_paras(m)))]


def move_cells(m: dict) -> list[int]:
    """Per key, which of the three cells (1..3) of the move's `guide_from` profile seeds its guide figure: the card's
    `guide_cells`, else 1, 2, 3 and the third for every later key."""
    n = len(move_paras(m)); g = m.get("guide_cells")
    return list(g) if isinstance(g, list) and len(g) == n else [min(i, 2) + 1 for i in range(n)]


def move_seeds(m: dict) -> list[str] | None:
    """Per key, the model cell that seeds its guide figure: the card's `guide_keys` entry where it names one (a key the
    card poses more upright than the profile's crouched frame: the figure's size comes from that cell), else the cell
    of the move's `guide_from` profile (`guide_cells`). None: `guide_from` is null (the pose is the card's own)."""
    gf = m.get("guide_from")
    if gf not in PROFILE_KEYS:
        return None
    n = len(move_paras(m)); gk = m.get("guide_keys"); gk = gk if isinstance(gk, list) and len(gk) == n else [None] * n
    return [str(k).upper() if k else PROFILE_KEYS[gf][i - 1] for k, i in zip(gk, move_cells(m))]


MOVE_KEY = re.compile(r"MV_(.+)_K([1-6])")


def move_of(c: dict, key: str) -> dict | None:
    m = MOVE_KEY.fullmatch(key)
    return next((x for x in moves(c) if m and x["id"].upper() == m.group(1)), None)


def is_move_key(key: str) -> bool:
    return bool(MOVE_KEY.fullmatch(key))


def key_no(key: str) -> int:
    """1..6: which key of its move."""
    return int(MOVE_KEY.fullmatch(key).group(2))


def move_rows(m: dict) -> list[list[str]]:
    """A move's keys in rows of three: one row for three keys, two for four to six (3 x 2, top row first)."""
    ks = move_keys(m)
    return [ks[i:i + 3] for i in range(0, len(ks), 3)]


def sheet_plan(c: dict) -> dict[str, dict]:
    """The sheets of a class (REMIX_ATTACK_PLAN.md 5.3; no run sheet): A static, W walk, D the four action keys,
    C one row of three keys per move, or two rows (3 x 2) for a move of four to six keys (three moves and three rows
    at most), E the moves that do not fit, while its three rows have room, and F the moves after those (a class of
    seven to nine moves: the jester pair).
    sheet -> {grid: [cols, rows], cells: [[KEY, col, row], ...], rows: [[KEY, ...], ...], moves: [id, ...]}"""
    def grid(rows, cols):
        return {"grid": [cols, len(rows)], "rows": [r for r in rows if r],
                "cells": [[k, c, r] for r, row in enumerate(rows) for c, k in enumerate(row)]}
    out = {"A": grid([A_KEYS[0:3], A_KEYS[3:6], A_KEYS[6:9]], 3), "W": grid([W_KEYS[0:2], W_KEYS[2:4]], 2)}
    part: dict[str, list[dict]] = {"C": [], "E": [], "F": [], "G": []}; used = 0; used_e = 0
    for i, m in enumerate(moves(c)):        # sheet C: the first three moves while they fit its three rows; E the next
        if m.get("sheet") == "G":           # `sheet: G`: a move added to a class whose sheets E and F are accepted (the necromancer's `lash`)
            part["G"].append(m)
        elif m.get("sheet") not in ("E", "F") and not part["E"] and not part["F"] and i < 3 and used + len(move_rows(m)) <= SHEET_ROWS:      # `sheet: E` on a move: a move added to a class whose sheet C is accepted
            part["C"].append(m); used += len(move_rows(m))
        elif m.get("sheet") != "F" and not part["F"] and used_e + len(move_rows(m)) <= SHEET_ROWS:      # `sheet: F`: a move added to a class whose sheet E is accepted too (the summoner's `command`)
            part["E"].append(m); used_e += len(move_rows(m))
        else:                               # sheet F: what sheet E's three rows do not hold
            part["F"].append(m)
    for s in ("C", "D", "E", "F", "G"):
        if s == "D":
            out["D"] = grid([ACTION_KEYS[0:2], ACTION_KEYS[2:4]], 2)
        elif part[s]:
            out[s] = grid([r for m in part[s] for r in move_rows(m)], 3); out[s]["moves"] = [m["id"] for m in part[s]]
    return out


def key_sheet(plan: dict[str, dict]) -> dict[str, str]:
    return {k: s for s, p in plan.items() for k, _, _ in p["cells"]}


def row_group(c: dict, m: dict) -> str | None:
    """The group a move's row is first drawn with: the class's base group when the move serves it, else the move's
    first rod group; None for a bare-hand move (fist only)."""
    g = [x for x in lst(m.get("groups"), GROUPS) if x != "fist"]
    return c["base_group"] if c["base_group"] in g else (g[0] if g else None)


def key_rod(c: dict, key: str) -> str | None:
    """The group a key's rod is drawn with: none on HURT, the row's own group on an attack row, else the base group
    (none for a class with no rest rod: `rodless`)."""
    if key in NO_ROD:
        return None
    m = move_of(c, key)
    if m and f"k{key[-1]}" in (m.get("no_rod") or []):
        return None                                   # the rod is gone on this key (thrown, vanished)
    return row_group(c, m) if m else (None if rodless(c) else c["base_group"])


def group_name(c: dict, g: str) -> str:
    """What a group's rod stands for in the prompts; a card's `group_names` may say it for its class."""
    return (c.get("group_names") or {}).get(g) or GROUP_NAME[g]


def key_copies(c: dict, key: str) -> list[str]:
    """The groups whose copy changes this key's rod: on an attack row the move's other groups, else every other group
    of the class."""
    own = key_rod(c, key); m = move_of(c, key)
    if own is None:
        return []
    return [g for g in lst(m["groups"] if m else c.get("groups"), GROUPS) if g not in ("fist", own)]


def second(c: dict) -> dict | None:
    """The second rod of a class with a `place: dual` move: its colours, its group and keys off the attack sheets."""
    if not any(m.get("place") == "dual" for m in moves(c)):
        return None
    d = c.get("second_rod") or {}
    return {"shaft": hex_rgb(d["shaft"]) if d.get("shaft") else SECOND[0], "tip": hex_rgb(d["tip"]) if d.get("tip") else SECOND[1],
            "group": d.get("group") or c["base_group"], "keys": d["keys"] if "keys" in d else SECOND_KEYS,
            "names": d.get("names") or ["orange", "blue"]}


def key_rod2(c: dict, key: str) -> str | None:
    """The group of a key's second rod (the other hand's), or None."""
    sr = second(c)
    if not sr or key in NO_ROD:
        return None
    m = move_of(c, key)
    if m:
        return (m.get("off_group") or row_group(c, m)) if m.get("place") == "dual" else None
    return sr["group"] if key in sr["keys"] else None


# ---------------------------------------------------------------- pixels
def rgb_of(path) -> np.ndarray:
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P", "PA"):
        bg = Image.new("RGBA", im.size, MAG + (255,)); bg.alpha_composite(im.convert("RGBA")); im = bg
    return np.asarray(im.convert("RGB")).copy()


def rod_masks(rgb: np.ndarray, tol: float = 90.0, pair=(GREEN, CYAN)) -> tuple[np.ndarray, np.ndarray]:
    """(shaft, tip) px of a marker rod: green and cyan (the importer's rule, hero_grip_rod.masks), or a second pair."""
    c = rgb.astype(np.float32)
    dg = np.sqrt(((c - pair[0]) ** 2).sum(-1)); dc = np.sqrt(((c - pair[1]) ** 2).sum(-1))
    return (dg <= tol) & (dg < dc), (dc <= tol) & (dc <= dg)


# A dull marker: the importer's rule (the game repo's assets-src/gen/hero_hw_newcopy.py `marker_tol`, `snap`), kept the same here
# so that a check reads the rods the importer will read. Fix drawings and their same-chat copies come back with rods
# of about (100, 175, 85), 155 to 175 off pure green.
TOL = 90.0                                            # hero_grip_rod.TOL: the plain reading
TOLS = (115.0, 125.0, 140.0, 160.0, 175.0, 190.0)     # the wider tolerances tried, smallest first
TOL_GAIN, TOL_FULL, TOL_GUARD = 1.3, 0.92, 15.0       # px within 125 over px within TOL; the share of the widest; the bare copy's margin
TOL_BLIND = 140.0                                     # the widest tolerance taken when no bare copy guards it


def marker_dist(rgb: np.ndarray) -> np.ndarray:
    c = rgb[..., :3].astype(np.float32)
    return np.minimum(np.sqrt(((c - GREEN) ** 2).sum(-1)), np.sqrt(((c - CYAN) ** 2).sum(-1)))


def marker_tol(rgb: np.ndarray, bare: np.ndarray | None = None) -> float | None:
    """The tolerance a drawing's rod colours need, or None (TOL reads them, or no wider one is safe): the smallest safe
    one that holds TOL_FULL of the px within the widest safe one. Dull: 125 reads TOL_GAIN times the px TOL reads
    (the importer's test), or TOL reads under half of what the widest safe tolerance reads. Safe: the bare copy has no px within it plus
    TOL_GUARD; with no bare copy, up to TOL_BLIND (the bare copies of the arquebusier, ronin and legionnaire packs have
    nothing within 171 of a marker colour, which leaves 140 safe on every one of them)."""
    d = marker_dist(rgb); n = {t: int((d <= t).sum()) for t in (TOL, *TOLS)}
    near = float(marker_dist(bare).min()) - TOL_GUARD if bare is not None else TOL_BLIND + 0.5
    safe = [t for t in TOLS if t < near]
    if not safe or (n[125.0] <= TOL_GAIN * max(1, n[TOL]) and n[TOL] >= 0.5 * n[safe[-1]]):
        return None                                   # (the second test: rods so evenly dull that 125 gains nothing on TOL)
    return next(t for t in safe if n[t] >= TOL_FULL * n[safe[-1]])


def snap(rgb: np.ndarray, tol: float) -> np.ndarray:
    """The drawing with every px within `tol` of a marker colour made that colour (the nearer of the two)."""
    c = rgb[..., :3].astype(np.float32)
    dg, dc = np.sqrt(((c - GREEN) ** 2).sum(-1)), np.sqrt(((c - CYAN) ** 2).sum(-1))
    out = rgb.copy()
    out[(dg <= tol) & (dg < dc)] = GREEN
    out[(dc <= tol) & (dc <= dg)] = CYAN
    return out


def fg_mask(rgb: np.ndarray, tol: float = 110.0) -> np.ndarray:
    return np.sqrt(((rgb.astype(np.float32) - MAG) ** 2).sum(-1)) > tol


def grow(m: np.ndarray, n: int) -> np.ndarray:
    """The mask grown by n px each way (a square of side 2n + 1), by running sums."""
    if n <= 0:
        return m
    out = m
    for ax in (0, 1):
        pad = [(0, 0), (0, 0)]; pad[ax] = (n + 1, n)
        cs = np.cumsum(np.pad(out.astype(np.int32), pad), axis=ax)
        hi = [slice(None), slice(None)]; lo = [slice(None), slice(None)]
        hi[ax] = slice(2 * n + 1, None); lo[ax] = slice(None, -(2 * n + 1))
        out = (cs[tuple(hi)] - cs[tuple(lo)]) > 0
    return out


def label8(m: np.ndarray) -> tuple[np.ndarray, int]:
    """8-connected labels (1..n) by row runs and union-find."""
    h, w = m.shape
    lab = np.zeros((h, w), np.int32); parent = [0]

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    prev = []
    for y in range(h):
        d = np.diff(np.concatenate([[0], m[y].astype(np.int8), [0]]))
        cur = []
        for x0, x1 in zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]):
            i = None
            for p0, p1, pi in prev:
                if p0 <= x1 and p1 >= x0:
                    r = find(pi)
                    if i is None:
                        i = r
                    elif r != i:
                        parent[max(r, i)] = min(r, i); i = min(r, i)
            if i is None:
                i = len(parent); parent.append(i)
            lab[y, x0:x1] = i; cur.append((x0, x1, i))
        prev = cur
    roots = np.array([find(i) for i in range(len(parent))])
    uniq = np.unique(roots[1:]) if len(parent) > 1 else np.array([], int)
    remap = np.zeros(len(parent), np.int32); remap[uniq] = np.arange(1, len(uniq) + 1)
    return remap[roots][lab], len(uniq)


def scaled_boxes(lay: dict, size: tuple[int, int]) -> tuple[dict[str, list[float]], float]:
    """The layout's boxes on an image of `size` (a render may come back on another canvas), and that ratio."""
    kx, ky = size[0] / lay["canvas"][0], size[1] / lay["canvas"][1]
    return {k: [b[0] * kx, b[1] * ky, b[2] * kx, b[3] * ky] for k, b in lay["boxes"].items()}, (kx + ky) / 2
