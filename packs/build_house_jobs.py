"""Build ChatGPT "design fresh" jobs for a town's modular houses, four per job (pass BHU).

    python3 -I build_house_jobs.py <repo> <town> <spec.json> <out_dir>

spec.json: {"board": "<docs/art/town_themes path>", "anchor": "<approved style anchor png>", "style": "<town style text>",
            ("anchor" and "format_ref" may start with $TF_WIP_DIR, $TF_GAME_REPO or ~: tfconfig.expand)
            "walls": {<wall style>: <text>}, "roof": "<roof text>", "jobs": {<job>: [<house name>, ...]},
            "desc": {<house name>: <description>}}
Each job folder: current_buildings.png (in-game crops with the tile grid and the door tile), the board, the style
anchor, prompt.txt and layout.json.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the tools repo root: python3 -I leaves it off sys.path
import tfconfig  # noqa: E402  (TF_GAME_REPO, TF_WIP_DIR)

REPO, TOWN, SPEC, OUT = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
spec = json.loads(SPEC.read_text())
src = yaml.safe_load((REPO / f"assets-src/maps/{TOWN}.yaml").read_text())
HOUSES = {o["name"]: o for o in src["objects"] if o.get("type") in ("house", "prefab") and "name" in o}
F = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 22)


def crop(o: dict) -> Image.Image:
    tmp = str(tfconfig.tmp(f"bhu_{TOWN}_{o['name']}.png"))   # the preview is written and read back here
    subprocess.run([sys.executable, "-I", str(REPO / "assets-src/tools/build_map.py"), "--preview", TOWN, str(o["x"]),
                    str(o["y"]), str(o["x"] + o["w"] - 1), str(o["y"] + o["h"] - 1), tmp],   # inclusive corners
                   check=True, capture_output=True, cwd=REPO)
    im = Image.open(tmp).convert("RGB")
    s = im.width // o["w"]
    d = ImageDraw.Draw(im)
    for x in range(o["w"] + 1):
        d.line([(x * s, 0), (x * s, im.height)], fill=(255, 255, 255))
    for y in range(o["h"] + 1):
        d.line([(0, y * s), (im.width, y * s)], fill=(255, 255, 255))
    c = o.get("door")
    if c is None:                     # a shut-up building: no door tile to mark
        return im
    d.rectangle([c * s + 2, (o["h"] - 1) * s + 2, (c + 1) * s - 3, o["h"] * s - 3], outline=(255, 230, 0), width=4)
    return im


def main() -> None:
    for job, names in spec["jobs"].items():
        p = OUT / job
        p.mkdir(parents=True, exist_ok=True)
        tiles = [(crop(HOUSES[n]), n, HOUSES[n]) for n in names]
        G = 36
        W = sum(t[0].width for t in tiles) + G * (len(tiles) + 1)
        H = max(t[0].height for t in tiles) + 80
        col = Image.new("RGB", (W, H), (255, 0, 255))
        dr = ImageDraw.Draw(col)
        x = G
        for i, (im, _, _) in enumerate(tiles):
            col.paste(im, (x, 40 + (H - 80 - im.height)))
            dr.text((x + im.width // 2, 6), str(i + 1), fill=(255, 255, 255), font=F, anchor="mt", stroke_width=4,
                    stroke_fill=(0, 0, 0))
            x += im.width + G
        col.save(p / "current_buildings.png")
        Image.open(REPO / "docs/art/town_themes" / spec["board"]).convert("RGB").save(p / f"board_{TOWN}.png")
        Image.open(tfconfig.expand(spec["anchor"])).save(p / f"style_anchor_{TOWN}.png")
        lines = []
        for i, (_, n, o) in enumerate(tiles, 1):
            water = (" It stands over harbour water: draw its stilts / pilings down to the bottom edge, no ground."
                     if o.get("on_water") else "")
            walls = f"; walls of {spec['walls'][o['wall']]}" if o.get("wall") in spec.get("walls", {}) else ""
            lines.append(f"{i}. {spec['desc'][n]}{walls}, {spec['roof']}. Footprint: "
                         f"{o['w']} tiles wide x {o['h']} tiles tall ({o['w'] * 48} x {o['h'] * 48} px). " + (
                         f"DOOR: the yellow-framed tile, the bottom row, tile {o['door'] + 1} from the left: the "
                         f"building's door exactly there." if o.get("door") is not None else
                         spec.get("no_door", "NO DOOR: it is shut up, its doorway boarded and nailed closed, no way in.")) + water)
        n = len(tiles)
        cw = sum(t[2]["w"] * 48 for t in tiles) + 24 * (n + 1)
        ch = max(t[2]["h"] * 48 for t in tiles) + 48
        prompt = f"""Attached are current_buildings.png (the current versions of {n} houses of {spec['name']} in my 16-bit pixel-art JRPG: screenshots from the game, numbered, with each building's tile grid and its door tile marked in yellow), board_{TOWN}.png ({spec['name']}'s approved concept board) and style_anchor_{TOWN}.png (buildings of this town you already redesigned for me; THIS is the style to match exactly: the same scale, roof angle, outline, palette and level of detail, so the whole town looks like one place).

The current houses are plain placeholders built from shared tiles: DESIGN EACH ONE FRESH as its own characterful building. Use my reference only for each building's footprint and door tile; give each one a distinct silhouette, roofline and details that show who lives or trades there, in {spec['style']}. Keep the footprint and the door tile exact.

The buildings:
""" + "\n".join(lines) + f"""

Layout: ONE canvas of exactly {cw} x {ch} pixels: the {n} buildings in one row, left to right in the order listed, a 24 px empty magenta gap before, between and after them; each building drawn at exactly its footprint's pixel size (no scaling), its bottom edge on the canvas's row {ch - 25}.

Style: match style_anchor_{TOWN}.png: 16-bit SNES JRPG town-map buildings, three-quarter top-down view, light from the top left, a crisp dark outline, cel shading with a limited palette, true single-pixel detail (no blur, no anti-aliasing, no soft gradients, no painted or 3D look). One flat pure magenta #FF00FF background everywhere, no ground, no grass, no water, no cast shadow, no text or letters on the signs (pictures only), no labels, no numbers, no grid lines, no yellow frames, no frame; each building one connected piece; do not use magenta or hot pink in the buildings.
"""
        if spec.get("format_ref"):   # a town with no redesigned building yet: set pieces for the look, another town for the format
            Image.open(tfconfig.expand(spec["format_ref"])).save(p / "format_reference.png")
            prompt = prompt.replace(f"style_anchor_{TOWN}.png (buildings of this town you already redesigned for me; THIS is the style to match exactly: the same scale, roof angle, outline, palette and level of detail, so the whole town looks like one place).",
                f"style_anchor_{TOWN}.png ({spec['name']}'s set pieces you already drew for me: match THEIR palette, materials and feel, so the whole town looks like one place) and format_reference.png (houses you drew for another town: match ONLY their format, scale, roof angle, outline and level of detail; NOT their style or colours).")
            prompt = prompt.replace(f"Style: match style_anchor_{TOWN}.png:", f"Style: {spec['name']}'s look from style_anchor_{TOWN}.png and the board, in the format of format_reference.png:")
            assert "format_reference.png (houses" in prompt
        (p / "prompt.txt").write_text(prompt)
        (p / "layout.json").write_text(json.dumps(
            {"canvas": [cw, ch], "order": [{"id": t[1], "cells": [t[2]["w"], t[2]["h"]], "door": t[2].get("door"),
                                            "on_water": bool(t[2].get("on_water"))} for t in tiles]}, indent=1) + "\n")
        print(job, (cw, ch), names)


if __name__ == "__main__":
    main()
