"""Shared by card.py, guide.py, prompt.py and checks.py: locations, the game data read (never written), the sheet plan
of a new class, the rod types and the pixel masks. Plan: ff-game/docs/HERO_NEW_CLASS_ART_PLAN.md (section 0 wins)."""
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

# ---------------------------------------------------------------- rod types (spec 0.2)
TYPES = ["sword", "knife", "fencing", "heavy", "pole", "nunchaku"]     # sword = the slashing blade
FAMILY_TYPE = {"sword": "sword", "katana": "sword", "rapier": "fencing", "knife": "knife", "great_sword": "heavy",
               "axe": "heavy", "hammer": "heavy", "staff": "pole", "nunchaku": "nunchaku", "claw": None}
TYPE_NAME = {"sword": "a SWORD (the slashing blade)", "knife": "a KNIFE (a short dagger)",
             "fencing": "a RAPIER (a long thin thrusting sword)",
             "heavy": "a HEAVY weapon (a great sword, war axe or war hammer with a long grip)",
             "pole": "a STAFF (a long pole)", "nunchaku": "the held stick of a NUNCHAKU"}
# the weapon whose atlas frame gives a type's length; (length, fist place from the butt 0..1) when the atlas is absent
TYPE_WEAPON = {"sword": "long_sword", "knife": "large_dagger", "fencing": "rapier", "heavy": "giant_sword", "pole": "staff"}
TYPE_FALLBACK = {"sword": (34, 0.15), "knife": (21, 0.24), "fencing": (37, 0.22), "heavy": (46, 0.2),
                 "pole": (57, 1 / 3), "nunchaku": (16, 0.25)}
PROFILE_KEYS = {"slash": ["SLASH_WIND", "SLASH_STRIKE", "SLASH_FOLLOW"], "heavy": ["HEAVY_RAISE", "HEAVY_STRIKE", "HEAVY_FOLLOW"],
                "thrust": ["THRUST_DRAW", "THRUST_LUNGE", "THRUST_RECOVER"], "punch": ["PUNCH_CHAMBER", "PUNCH_JAB", "PUNCH_RECOVER"],
                "flail": ["FLAIL_WIND", "FLAIL_WHIRL", "FLAIL_SNAP"]}
A_KEYS = ["READY", "CAST", "HURT", "DOWN", "VICTORY", "KNEEL", "READY_GAUGE", "VICTORY_B", "DEFEND"]
W_KEYS = ["WALK_A", "WALK_B", "WALK_C", "WALK_D"]
ACTION_KEYS = ["OFFHAND", "CHANT_B", "ITEM", "EVADE"]
NO_ROD = {"HURT"} | set(PROFILE_KEYS["punch"])       # plan 4: no rod on HURT and the punch keys
SHEETS = ["A", "W", "C", "D", "E"]
S, SLOT, OX, OY = 4, 512, 150, 150                    # guide px per native px; a figure's slot; the cell's place in it


def rod_types(families: list[str]) -> list[str]:
    got = {FAMILY_TYPE.get(f) for f in families}
    return [t for t in TYPES if t in got]


def rod_dims() -> dict[str, tuple[float, float]]:
    """type -> (length in native px, the fist's place along it from the butt): the weapon atlas's level frame."""
    out = dict(TYPE_FALLBACK)
    p = GAME / "assets/sprites/weapons-ai.json"
    if p.exists():
        d = json.loads(p.read_text())["weapons"]
        for t, wid in TYPE_WEAPON.items():
            if wid in d:
                x, y, w, h, gx, gy = d[wid]["frames"][0][:6]
                out[t] = (float(w), 1 / 3 if t == "pole" else round((w - gx) / w, 2))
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


# ---------------------------------------------------------------- the card
def load_card(name: str) -> tuple[dict, str]:
    """The card that holds class `name` (its base's card), and the base id."""
    for p in sorted(CARDS.glob("*.yaml")):
        c = yaml.safe_load(p.read_text())
        if name in c["classes"]:
            return c, p.stem
    raise SystemExit(f"no card holds {name}: python3 -I card.py new <base class>")


def sheet_plan(profiles: list[str]) -> dict[str, dict]:
    """The sheets of a class from its drawn profiles (plan 2, with section 0: no run sheet).
    sheet -> {grid: [cols, rows], cells: [[KEY, col, row], ...], rows: [[KEY, ...], ...], profiles: [...]}"""
    weapons = [p for p in profiles if p != "punch"]
    def grid(rows, cols):
        return {"grid": [cols, len(rows)], "rows": [r for r in rows if r],
                "cells": [[k, c, r] for r, row in enumerate(rows) for c, k in enumerate(row)]}
    out = {"A": grid([A_KEYS[0:3], A_KEYS[3:6], A_KEYS[6:9]], 3), "W": grid([W_KEYS[0:2], W_KEYS[2:4]], 2)}
    if len(profiles) <= 3:
        c, d, e = profiles, None, []
    else:
        c, d, e = weapons[:3], "punch", weapons[3:]
    out["C"] = grid([PROFILE_KEYS[p] for p in c], 3); out["C"]["profiles"] = c
    if d:
        out["D"] = grid([ACTION_KEYS[0:3], ACTION_KEYS[3:4], PROFILE_KEYS[d]], 3); out["D"]["profiles"] = [d]
    else:
        out["D"] = grid([ACTION_KEYS[0:2], ACTION_KEYS[2:4]], 2)
    if e:
        out["E"] = grid([PROFILE_KEYS[p] for p in e], 3); out["E"]["profiles"] = e
    return out


def key_sheet(plan: dict[str, dict]) -> dict[str, str]:
    return {k: s for s, p in plan.items() for k, _, _ in p["cells"]}


def profile_of(key: str) -> str | None:
    return next((p for p, ks in PROFILE_KEYS.items() if key in ks), None)


def key_rod(c: dict, key: str) -> str | None:
    """The rod type a key is drawn with: none on HURT / punch, the row's own type on an attack row, else the base."""
    if key in NO_ROD:
        return None
    p = profile_of(key)
    return c["attack_rods"][p] if p else c["base_rod"]


# ---------------------------------------------------------------- pixels
def rgb_of(path) -> np.ndarray:
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P", "PA"):
        bg = Image.new("RGBA", im.size, MAG + (255,)); bg.alpha_composite(im.convert("RGBA")); im = bg
    return np.asarray(im.convert("RGB")).copy()


def rod_masks(rgb: np.ndarray, tol: float = 90.0) -> tuple[np.ndarray, np.ndarray]:
    """(green, cyan) px of the marker rod (the importer's rule: hero_grip_rod.masks)."""
    c = rgb.astype(np.float32)
    dg = np.sqrt(((c - GREEN) ** 2).sum(-1)); dc = np.sqrt(((c - CYAN) ** 2).sum(-1))
    return (dg <= tol) & (dg < dc), (dc <= tol) & (dc <= dg)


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
