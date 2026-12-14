"""Check a sprite-sheet render against its pack's layout.json (scratch tool, ~/temp/ff-game/cs_art_fix).

  python3 -I check_sheet.py <pack_dir> <render.png> [<out_dir>]

Per box: the non-magenta blobs that overlap it (CS-2 rule: a blob goes to the box it overlaps most), spill outside
the box, magenta-ish px inside the figure, the native cut (majority colour per native px at the box's scale), its
colour count, and the block purity (share of render px equal to their native px's majority: a clean hand-pixelled
render on an integer grid scores high). Pairs (`pair_of`): the ON native realigned to the OFF by the best whole-px
shift (+-4), then the share of px that differ and the bbox of the change. Writes <out_dir>/<piece>.png natives.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

KEY = np.array((255, 0, 255))
TOL = 60


sys.path.insert(0, str(Path.home() / "personal/ff-game/.claude/worktrees/cs-2-fix2/assets-src"))
from gen.cs2_art_sheets import label8 as label  # noqa: E402  (8-connected, numpy only; read-only use)


def main(pack: str, render: str, out: str | None) -> None:
    L = json.loads((Path(pack) / "layout.json").read_text())
    im = np.asarray(Image.open(render).convert("RGB")).astype(np.int32)
    sx, sy = im.shape[1] / L["size"][0], im.shape[0] / L["size"][1]
    print(f"render {im.shape[1]}x{im.shape[0]} (scale {sx:.3f} x {sy:.3f} of the guide)")
    bg = np.all(np.abs(im - KEY) <= TOL, axis=2)
    fg = ~bg
    lab, n = label(fg)
    inbox = np.zeros(fg.shape, np.int32)
    boxes = L["boxes"]
    for b in boxes:
        x, y, w, h = b["box"]
        inbox[int(y * sy):int((y + h) * sy), int(x * sx):int((x + w) * sx)] = b["n"]
    owner = {}
    for l in range(1, n + 1):
        m = lab == l
        v, c = np.unique(inbox[m], return_counts=True)
        if (v > 0).any():
            k = c.copy()
            k[v == 0] = 0
            if k.max() > 0:
                owner[l] = int(v[k.argmax()])
    natives = {}
    T = L.get("tile", 48)
    od = Path(out) if out else None
    if od:
        od.mkdir(parents=True, exist_ok=True)
    for b in boxes:
        x, y, w, h = b["box"]
        cw, ch = b["cells"]
        ls = [l for l, o in owner.items() if o == b["n"]]
        mask = np.isin(lab, ls) if ls else np.zeros_like(fg)
        if not mask.any():
            print(f"{b['n']} {b['piece']}: EMPTY")
            continue
        ys, xs = np.nonzero(mask)
        bx0, by0, bx1, by1 = x * sx, y * sy, (x + w) * sx, (y + h) * sy
        spill = max(0, bx0 - xs.min(), xs.max() + 1 - bx1, by0 - ys.min(), ys.max() + 1 - by1)
        fill = ((xs.max() - xs.min() + 1) / (bx1 - bx0), (ys.max() - ys.min() + 1) / (by1 - by0))
        s = (bx1 - bx0) / (cw * T)
        nat = np.zeros((ch * T, cw * T, 4), np.uint8)
        pure = tot = 0
        for ny in range(ch * T):
            r0, r1 = int(by0 + ny * s), max(int(by0 + (ny + 1) * s), int(by0 + ny * s) + 1)
            for nx in range(cw * T):
                c0, c1 = int(bx0 + nx * s), max(int(bx0 + (nx + 1) * s), int(bx0 + nx * s) + 1)
                mm = mask[r0:r1, c0:c1].reshape(-1)
                if mm.mean() < 0.5:
                    continue
                px = im[r0:r1, c0:c1].reshape(-1, 3)[mm]
                v, c = np.unique(px, axis=0, return_counts=True)
                nat[ny, nx, :3] = v[c.argmax()]
                nat[ny, nx, 3] = 255
                pure += c.max()
                tot += c.sum()
        cols = len(np.unique(nat[nat[..., 3] > 0][:, :3], axis=0))
        pink = int((np.abs(nat[..., :3].astype(int) - KEY).max(-1) < 90)[nat[..., 3] > 0].sum())
        natives[b["n"]] = nat
        if od:
            Image.fromarray(nat).save(od / f"{b['piece']}.png")
        print(f"{b['n']} {b['piece']}: {len(ls)} blob(s), fill {fill[0]:.2f} x {fill[1]:.2f} of the box, spill "
              f"{spill:.0f} px, native {cw * T}x{ch * T} {cols} colours, purity {pure / max(tot, 1):.2f}, "
              f"pinkish native px {pink}")
    for b in boxes:
        if "pair_of" in b and b["n"] in natives and b["pair_of"] in natives:
            off, on = natives[b["pair_of"]].astype(int), natives[b["n"]].astype(int)
            best = None
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    sh = np.roll(np.roll(on, dy, 0), dx, 1)
                    both = (off[..., 3] > 0) | (sh[..., 3] > 0)
                    diff = ((np.abs(off - sh)[..., :3].max(-1) > 40) | ((off[..., 3] > 0) != (sh[..., 3] > 0))) & both
                    sc = diff.sum() / max(both.sum(), 1)
                    if best is None or sc < best[0]:
                        best = (sc, dx, dy, diff)
            sc, dx, dy, diff = best
            ys, xs = np.nonzero(diff)
            bb = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None
            print(f"pair {b['pair_of']}->{b['n']}: best shift ({dx}, {dy}), differing px {sc * 100:.1f} % "
                  f"(bbox {bb})")
            if od:
                d = np.zeros(diff.shape + (3,), np.uint8)
                d[off[..., 3] > 0] = 60
                d[diff] = (255, 60, 60)
                Image.fromarray(d).resize((d.shape[1] * 2, d.shape[0] * 2), Image.NEAREST).save(
                    od / f"diff_{b['piece']}.png")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
