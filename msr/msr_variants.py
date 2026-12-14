"""Pass MSR P7: re-derive a site boss's palette `variant` map on its redrawn base.

  python3 -I msr_variants.py report              # map coverage per variant
  python3 -I msr_variants.py write [id ...]      # rewrite the stale maps in gen/monsters.yaml (text edit, comments kept)
  python3 -I msr_variants.py preview out.png     # old variant on the retired base beside the new variant on the new base

Rule: each colour c of the new base is matched to the nearest colour o of the retired base (CIELAB, lightness at half
weight, the L3 metric); if o was a map source and the distance is under MATCH, c takes o's shift: the target's hue,
saturation scaled by t/o, value scaled by t/o, snapped to 15 bits. So each ramp keeps its step count on the new art.
"""
from __future__ import annotations

import colorsys
import glob
import re
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

import os
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the tools repo root: python3 -I leaves it off sys.path
import tfconfig  # noqa: E402  (TF_GAME_REPO, TF_WIP_DIR)
REPO = tfconfig.game_repo("MSR_REPO")   # $MSR_REPO, $FF_REPO, else $TF_GAME_REPO
GEN = REPO / "assets-src/gen"
MATCH = 22.0
sys.path.insert(0, str(REPO / "assets-src"))
from gen.monster_sheet_review import lab  # noqa: E402


def hx(c):
    return "#%02x%02x%02x" % tuple(int(v) for v in c)


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def snap(v):
    k = int(round(max(0.0, min(255.0, v)) / 255 * 31))
    return k * 8 + k // 4


def palette(d: Path) -> list[tuple[int, int, int]]:
    cols = set()
    for f in sorted(glob.glob(str(d / "*.png"))):
        a = np.array(Image.open(f).convert("RGBA"))
        cols |= {tuple(int(x) for x in c) for c in np.unique(a[a[..., 3] > 0][:, :3], axis=0)}
    return sorted(cols)


def retired(sid: str) -> Path | None:
    """The base's previous sheet: MSR_OLD_BASE/<sid> when set (e.g. the sheets exported from git HEAD before a fix
    round), else the oldest archive (the pre-MSR sheet, which the first MSR pass mapped from)."""
    ob = os.environ.get("MSR_OLD_BASE")
    if ob and (Path(ob) / sid).is_dir():
        return Path(ob) / sid
    ds = sorted(GEN.glob(f"approved/_retired/{sid}_v*"), key=lambda p: int(p.name.rsplit("_v", 1)[1]))
    return ds[0] if ds else None


def remap(old_map: dict[str, str], old_pal, new_pal) -> dict[str, str]:
    w = np.array([0.5, 1, 1])
    src = {rgb(k): rgb(v) for k, v in old_map.items()}
    ol = lab(np.array(old_pal, np.uint8)) * w
    out = {}
    for c in new_pal:
        if c in src:
            out[hx(c)] = hx(src[c])
            continue
        d = np.sqrt(((ol - lab(np.array([c], np.uint8)) * w) ** 2).sum(1))
        i = int(d.argmin())
        o = old_pal[i]
        if o not in src or d[i] > MATCH:
            continue
        t = src[o]
        ho, so, vo = colorsys.rgb_to_hsv(*[x / 255 for x in o])
        ht, st, vt = colorsys.rgb_to_hsv(*[x / 255 for x in t])
        hc, sc, vc = colorsys.rgb_to_hsv(*[x / 255 for x in c])
        s = min(1.0, sc * (st / so)) if so > 0.02 else st
        v = min(1.0, vc * (vt / vo)) if vo > 0.02 else vt
        r, g, b = colorsys.hsv_to_rgb(ht, s, v)
        out[hx(c)] = hx((snap(r * 255), snap(g * 255), snap(b * 255)))
    return out


def variants():
    for m in yaml.safe_load((GEN / "monsters.yaml").read_text()):
        for v in m.get("variants") or []:
            if v.get("map"):
                yield m["id"], v


def main(argv):
    if argv[0] == "report":
        for base, v in variants():
            new = {hx(c) for c in palette(GEN / "approved" / base)}
            hit = sum(1 for k in v["map"] if k.lower() in new)
            print(f"{base} -> {v['id']}: {hit}/{len(v['map'])}")
        return 0
    if argv[0] == "write":
        text = (GEN / "monsters.yaml").read_text()
        for base, v in variants():
            if argv[1:] and v["id"] not in argv[1:]:
                continue
            new_pal = palette(GEN / "approved" / base)
            if all(k.lower() in {hx(c) for c in new_pal} for k in v["map"]):
                continue
            old = retired(base)
            if old is None:
                print(f"{v['id']}: no retired base, skipped")
                continue
            nm = remap({k.lower(): t.lower() for k, t in v["map"].items()}, palette(old), new_pal)
            line = "map: {" + ", ".join(f'"{k}": "{t}"' for k, t in nm.items()) + "}"
            pat = re.compile(r"(- id: " + re.escape(v["id"]) + r"\n(?:\s+#[^\n]*\n)*\s+)map: \{[^}]*\}")
            text, n = pat.subn(lambda m: m.group(1) + line, text)
            print(f"{v['id']}: {len(v['map'])} -> {len(nm)} colours (from {old.name})" if n else f"{v['id']}: NOT FOUND")
        (GEN / "monsters.yaml").write_text(text)
        return 0
    if argv[0] == "preview":
        rows = []
        for base, v in variants():
            old, cur = retired(base), GEN / "approved" / base
            if old is None:
                continue
            def idle(d):
                for f in ("monster_large", "monster_small", "monster_boss", "monster_huge", "boss_idle"):
                    p = d / f"{f}.png"
                    if p.exists():
                        im = Image.open(p).convert("RGBA")
                        try:
                            import json
                            cw = json.loads((d / f"{f}.json").read_text())["grid"][0]
                        except Exception as e:  # noqa: BLE001
                            print(f"{d.name}: {e}")
                            cw = im.width
                        return im.crop((0, 0, cw, im.height))
                return None
            def apply(im, mp):
                a = np.array(im)
                m = {rgb(k): rgb(t) for k, t in mp.items()}
                for s, t in m.items():
                    sel = (a[..., :3] == s).all(-1) & (a[..., 3] > 0)
                    a[sel, :3] = t
                return Image.fromarray(a)
            cur_map = next(vv["map"] for b, vv in variants() if vv["id"] == v["id"])
            o, n = idle(old), idle(cur)
            if o is None or n is None:
                continue
            row = [o, apply(o, _old_maps.get(v["id"], {})), n, apply(n, cur_map)]
            rows.append(row)
        if not rows:
            return 0
        s = 3
        W = sum(max(r[i].width for r in rows) for i in range(4)) * s + 50
        H = sum(max(im.height for im in r) for r in rows) * s + 10 * len(rows)
        out = Image.new("RGBA", (W, H), (255, 0, 255, 255))
        y = 0
        for r in rows:
            x = 0
            for i, im in enumerate(r):
                out.paste(im.resize((im.width * s, im.height * s), Image.Resampling.NEAREST), (x, y), im.resize((im.width * s, im.height * s), Image.Resampling.NEAREST))
                x += max(rr[i].width for rr in rows) * s + 10
            y += max(im.height for im in r) * s + 10
        out.save(argv[1])
        print(argv[1])
        return 0
    print(__doc__)
    return 2


_old_maps: dict[str, dict[str, str]] = {}

if __name__ == "__main__":
    import subprocess
    old_text = subprocess.run(["git", "-C", str(REPO), "show", "HEAD:assets-src/gen/monsters.yaml"],
                              capture_output=True, text=True, check=True).stdout
    for m in yaml.safe_load(old_text):
        for v in m.get("variants") or []:
            if v.get("map"):
                _old_maps[v["id"]] = v["map"]
    sys.exit(main(sys.argv[1:]))
