"""Check a prop-sheet render against its job's layout.json and write a contact sheet.

  python3 -I check_props.py <job_dir> <render.png> [out_dir]

Per box: the opaque share (non-magenta) inside the box, the art falling outside every box (stray), near-magenta
fringe px, the colour count of the native cut. Per OFF/ON pair: the share of native px that differ after the best
whole-px shift (an ON should change only its described part). The contact sheet shows each piece's native cut
(majority colour per native px, the CS-2 cutter's rule) at 2x on grey, pairs side by side, with the figures.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"


def magenta(a):
    return (a[..., 0] > 200) & (a[..., 1] < 90) & (a[..., 2] > 200)


def native(a, box, cells, k):
    x, y, w, h = box
    nw, nh = cells[0] * 48, cells[1] * 48
    out = np.zeros((nh, nw, 4), np.uint8)
    for j in range(nh):
        for i in range(nw):
            blk = a[int(y + j * k):max(int(y + (j + 1) * k), int(y + j * k) + 1),
                    int(x + i * k):max(int(x + (i + 1) * k), int(x + i * k) + 1)].reshape(-1, 3)
            m = magenta(blk[None])[0]
            if m.sum() * 2 >= len(blk):
                continue
            vals, cnt = np.unique((blk[~m] >> 3) << 3, axis=0, return_counts=True)
            out[j, i, :3] = vals[cnt.argmax()]
            out[j, i, 3] = 255
    return out


def pair_diff(off, on):
    best = 1.0
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            s = np.roll(np.roll(on, dy, 0), dx, 1)
            both = (off[..., 3] > 0) | (s[..., 3] > 0)
            if both.sum() == 0:
                continue
            diff = both & ((off[..., 3] != s[..., 3]) | (np.abs(off[..., :3].astype(int) - s[..., :3]).sum(-1) > 40))
            best = min(best, diff.sum() / both.sum())
    return best


def main(job_dir, render, out_dir=None):
    L = json.load(open(Path(job_dir) / "layout.json"))
    im = Image.open(render).convert("RGB")
    sx, sy = im.width / L["render_size"][0], im.height / L["render_size"][1]
    a = np.asarray(im).astype(np.uint8)
    inbox = np.zeros(a.shape[:2], bool)
    rows, cuts = [], {}
    for p in L["pieces"]:
        x, y, w, h = p["box"]
        X, Y, Wd, Ht = int(x * sx), int(y * sy), int(w * sx), int(h * sy)
        inbox[Y:Y + Ht, X:X + Wd] = True
        reg = a[Y:Y + Ht, X:X + Wd]
        opaque = 1 - magenta(reg).mean()
        fringe = int(((reg[..., 0] > 150) & (reg[..., 2] > 150) & (reg[..., 1] < 120) & ~magenta(reg)).sum())
        k = Wd / (p["cells"][0] * 48)
        cut = native(a, (X, Y, Wd, Ht), p["cells"], k)
        cuts[p["piece"]] = cut
        ncol = len({tuple(c) for c in cut[cut[..., 3] > 0][:, :3]})
        rows.append({"n": p["n"], "piece": p["piece"], "state": p.get("state"), "opaque": round(float(opaque), 3),
                     "fringe": fringe, "colours": ncol})
    stray = float((~magenta(a) & ~inbox).mean())
    for r, p in zip(rows, L["pieces"]):
        if p.get("state") == "on" and p.get("pair_of") in cuts:
            r["pair_diff"] = round(pair_diff(cuts[p["pair_of"]], cuts[p["piece"]]), 3)
    # contact sheet
    out_dir = Path(out_dir or Path(render).parent)
    f = ImageFont.truetype(FONT, 14)
    tiles = []
    for r, p in zip(rows, L["pieces"]):
        c = Image.fromarray(cuts[p["piece"]], "RGBA").resize((p["cells"][0] * 96, p["cells"][1] * 96), Image.NEAREST)
        t = Image.new("RGB", (max(c.width, 190) + 8, c.height + 46), (88, 88, 96))
        t.paste(c, (4, 4), c)
        d = ImageDraw.Draw(t)
        lab = f"{r['n']} {r['piece']}" + (f" [{r['state']}]" if r["state"] else "")
        d.text((4, c.height + 6), lab, font=f, fill=(255, 255, 255))
        info = f"fill {r['opaque']:.2f} col {r['colours']}" + (f" diff {r['pair_diff']:.2f}" if "pair_diff" in r else "")
        d.text((4, c.height + 24), info, font=f, fill=(255, 230, 150))
        tiles.append(t)
    Wd = 1800
    x = y = rowh = 0
    pos = []
    for t in tiles:
        if x + t.width > Wd:
            x, y, rowh = 0, y + rowh + 8, 0
        pos.append((x, y)); x += t.width + 8; rowh = max(rowh, t.height)
    sheet = Image.new("RGB", (Wd, y + rowh + 40), (40, 40, 48))
    for t, q in zip(tiles, pos):
        sheet.paste(t, q)
    ImageDraw.Draw(sheet).text((4, y + rowh + 12), f"{L['job']}: stray art outside the boxes {stray:.4f} of the render",
                               font=f, fill=(255, 255, 255))
    sheet.save(out_dir / f"{L['job']}_contact.png")
    json.dump({"job": L["job"], "render": str(render), "size": [im.width, im.height], "stray": round(stray, 4),
               "pieces": rows}, open(out_dir / f"{L['job']}_check.json", "w"), indent=1)
    for r in rows:
        print(r)
    print("stray", round(stray, 4), "size", im.size)


if __name__ == "__main__":
    main(*sys.argv[1:])
