"""Final per-job contact sheets: every piece cut (native, the CS-2 majority rule) from the render it was approved in,
at 2x on grey, with its verdict. Writes contact/<job>.png and selection.json (piece -> render, verdict)."""
import glob, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import sys; sys.path.insert(0, str(Path(__file__).parent))
from check_props import native
H = Path.home() / "temp/ff-game/cs3_art_pack"
F = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 14)
R = lambda j: sorted(glob.glob(str(H / "renders" / j / f"{j}-*.png")))[0]   # noqa: E731
CODE = "code (redrawn twice, still wrong: made in code at import)"
SEL = {  # job: (base render, {piece: (render job, verdict)})
 "cs3-deepmine-pairs": ("cs3-deepmine-pairs", {"points_right": ("cs3-deepmine-pairs-fix2", "pass (fix2)"),
                                               "points_left": ("cs3-deepmine-pairs-fix2", "pass (fix2)")}),
 "cs3-deepmine-rails": ("cs3-deepmine-rails", {"rail_ew": ("cs3-deepmine-rails-fix2", "pass (fix2)"),
     **{p: ("cs3-deepmine-rails-fix2", CODE) for p in ("rail_curve_se", "rail_curve_sw", "rail_curve_ne", "rail_curve_nw",
        "cart_ride_ew_back", "cart_ride_ew_front", "cart_ride_ns_back", "cart_ride_ns_front")}}),
 "cs3-millrace-pairs": ("cs3-millrace-pairs", {p: ("cs3-millrace-pairs-fix1", "pass (fix1)") for p in ("pontoon_grounded", "pontoon_afloat")}),
 "cs3-earth-props": ("cs3-earth-props", {p: ("cs3-earth-props-fix1", "pass (fix1)") for p in
     ("sunken_barge", "golem_mould", "ore_seam", "basin_rail_ew", "basin_rail_ns", "miners_lanterns")}),
 "cs3-undercroft": ("cs3-undercroft", {p: ("cs3-undercroft-fix1", "pass (fix1)") for p in
     ("font_dry", "font_flowing", "mist_bank", "burial_shelves", "wine_rack", "gutter_ns_dry", "gutter_ns_wet",
      "gutter_ew_dry", "gutter_ew_wet")}),
 "cs3-mire": ("cs3-mire", {p: ("cs3-mire-fix1", "pass (fix1)") for p in ("mire_reed_gap", "warden_wall_shut", "warden_wall_open")}),
}
NOTE = {"pump_wheel": "pass (its pit is drawn in: accepted)", "cellar_hatch": "pass (small; reads as an open hatch)",
        "coal_heap": "pass (its chute patch accepted)", "drowned_cart": "pass (its own water patch: lies on water)",
        "temple_stair_down": "pass (a set piece, fills its cells)", "ossuary_pit": "pass (its stone rim fills its cells)",
        "points_lever_right": "pass", "lock_gate_open_b": "pass (close to frame a; the foam moves)"}
(H / "contact").mkdir(exist_ok=True)
selection = {}
for job, (base, over) in SEL.items():
    L = json.load(open(H / "jobs" / job / "layout.json"))
    tiles, rows = [], []
    for p in L["pieces"]:
        src, verdict = over.get(p["piece"], (base, NOTE.get(p["piece"], "pass")))
        a = np.asarray(Image.open(R(src)).convert("RGB")).astype(np.uint8)
        x, y, w, h = p["box"]
        cut = native(a, (x, y, w, h), p["cells"], w / (p["cells"][0] * 48))
        c = Image.fromarray(cut).resize((p["cells"][0] * 96, p["cells"][1] * 96), Image.NEAREST)
        t = Image.new("RGB", (max(c.width, 210) + 8, c.height + 46), (150, 40, 40) if verdict.startswith("code") else (88, 88, 96))
        t.paste(c, (4, 4), c)
        d = ImageDraw.Draw(t)
        d.text((4, c.height + 6), f"{p['n']} {p['piece']}" + (f" [{p['state']}]" if p.get("state") else ""), font=F, fill=(255, 255, 255))
        d.text((4, c.height + 24), verdict[:34], font=F, fill=(255, 230, 150))
        tiles.append(t); rows.append({"n": p["n"], "piece": p["piece"], "render": Path(R(src)).name, "verdict": verdict})
    W, x, y, rh, pos = 1800, 0, 0, 0, []
    for t in tiles:
        if x + t.width > W: x, y, rh = 0, y + rh + 8, 0
        pos.append((x, y)); x += t.width + 8; rh = max(rh, t.height)
    s = Image.new("RGB", (W, y + rh), (40, 40, 48))
    for t, q in zip(tiles, pos): s.paste(t, q)
    s.save(H / "contact" / f"{job}.png"); selection[job] = rows; print(job, len(rows))
for t in ("mine", "millrace", "undercroft", "fen", "temple"):
    j = f"cs3-tex-{t}" + ("-fix1" if t == "fen" else "")
    tc = sorted(glob.glob(str(H / "renders" / j / "*TILED_CHECK.png")))[0]
    src = Image.open(R(j)).convert("RGB"); til = Image.open(tc).convert("RGB")
    til = til.resize((int(til.width * 1400 / til.height), 1400))
    s = Image.new("RGB", (src.width // 2 + til.width + 20, max(768, 1400)), (40, 40, 48))
    s.paste(src.resize((src.width // 2, src.height // 2)), (0, 0)); s.paste(til, (src.width // 2 + 20, 0))
    s.save(H / "contact" / f"cs3-tex-{t}.png"); selection[f"cs3-tex-{t}"] = [{"render": Path(R(j)).name, "verdict": "pass"}]
json.dump(selection, open(H / "selection.json", "w"), indent=1)
