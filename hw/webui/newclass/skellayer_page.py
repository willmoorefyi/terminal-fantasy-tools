"""The review page of the staff layer audit (skellayer.py, `checks.py skeleton-layer ... --md`).

Writes under <out>: img/<class>_<frame>_<where>.png, one per frame that is not AGREE (and per rest frame the arm rule
would flip): the cell x4 on magenta three ways, side by side: the bare figure with the skeleton laid over it (orange =
the near arm, blue = the far arm; a ring at the staff's fist in the holding arm's colour), the staff as the game draws
it today, and the staff on the layer the rule expects (composed here from the game's own layers; no sheet is edited).
agree_<n>.png: a sample of AGREE frames (skeleton, today). index.html and LAYER.md: the rule, the count table, the
rows per class, the rest frames in their own section. fixes.md: one `factory add` command per class with a flip.
What the composite cannot show: a staff moved in front of a hand the sheet has no fist patch for lies over the hand
(the fix's re-cut draws the fist over it); the staff only (spear, polearm and harpoon follow the same row); no motion.
"""
from __future__ import annotations

import html
import os
import sys
from pathlib import Path

import yaml
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import skel as K  # noqa: E402
import skeleton as D  # noqa: E402
import skellayer as L  # noqa: E402

S, BAR, MARGIN = 4, 14, 4
MAG = (255, 0, 255, 255)
ARM = {"near": tuple(K.COL["arm_n"]), "far": tuple(K.COL["arm_f"]), "both": (255, 255, 0), None: (255, 255, 255)}
SAMPLE = 3                # AGREE frames sampled per class
FLIPS = ("FLIP-TO-BEHIND", "FLIP-TO-FRONT")


def filed() -> list[dict]:
    return yaml.safe_load((C.HERE / "skellayer_filed.yaml").read_text()) or []


def filed_for(cls: str, frame: str) -> dict | None:
    return next((f for f in filed() if f["class"] == cls and frame.startswith(f["frames"])), None)


def box(G, r: dict) -> tuple[int, int, int, int]:
    """The crop window (native px of the padded canvas) round the body and the staff."""
    P, CELL = G.HP.PAD, G.HP.CELL; im, at = r["weapon"]
    b = r["body"].getchannel("A").getbbox() or (0, 0, CELL, CELL)
    x0, y0, x1, y1 = min(b[0] + P, at[0]), min(b[1] + P, at[1]), max(b[2] + P, at[0] + im.width), max(b[3] + P, at[1] + im.height)
    return max(0, x0 - MARGIN), max(0, y0 - MARGIN), min(CELL + 2 * P, x1 + MARGIN), min(CELL + 2 * P, y1 + MARGIN)


def tile(G, r: dict, z: str | None, bx, text: str, colour=(30, 30, 30)) -> Image.Image:
    """One x4 tile on magenta: the figure with the staff on layer `z` (None: the bare figure and the skeleton)."""
    P, CELL = G.HP.PAD, G.HP.CELL
    im = Image.new("RGBA", (CELL + 2 * P, CELL + 2 * P), MAG)
    if z == "back":
        im.alpha_composite(*r["weapon"])
    im.alpha_composite(r["body"], (P, P))
    if z == "front":
        im.alpha_composite(*r["weapon"]); im.alpha_composite(r["fist"], (P, P))
    im = im.crop(bx); im = im.resize((im.width * S, im.height * S), Image.Resampling.NEAREST).convert("RGB")
    ox, oy = (P - bx[0]) * S, (P - bx[1]) * S
    if z is None:
        sk, fr = r["sk"], r["fr"]
        if sk is not None and fr is not None and fr.ok:
            lay = dict(sk); lay["j"] = {n: fr.image(p) for n, p in sk["j"].items()}; lay["head_r"] = sk["head_r"] * fr.k
            for f in ("float", "drop_rod"):
                if sk.get(f):
                    lay[f] = fr.image(sk[f])
            lay["group"] = lay["group2"] = None           # the arms only: the staff's own line is the white one below
            D.draw(im, lay, ox, oy, S, C.rod_dims(), None, width=2)
        g = r["grip"]; d = ImageDraw.Draw(im); px, py = ox + g["x"] * S, oy + g["y"] * S; u = K.direction(g.get("angle", 90))
        d.line([(px - u[0] * 10 * S, py - u[1] * 10 * S), (px + u[0] * 14 * S, py + u[1] * 14 * S)], fill=(255, 255, 255), width=2)
        d.ellipse([px - 9, py - 9, px + 9, py + 9], outline=(255, 255, 255), width=5)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], outline=ARM[r["arm"]], width=3)
    out = Image.new("RGB", (im.width, im.height + BAR), colour); out.paste(im, (0, BAR))
    ImageDraw.Draw(out).text((3, 1), text, fill=(255, 255, 255))
    return out


def row_image(G, cls: str, r: dict, out: Path) -> str:
    bx = box(G, r); other = "back" if r["drawn"] == "front" else "front"
    arm = ("both arms" if r["arm"] == "both" else f"{r['arm'] or 'no'} arm") + ("" if r["sk"] is not None else " (no skeleton)")
    if r["verdict"] in FLIPS or (r["verdict"] == "RULING" and r["want"] != r["drawn"]):
        third = (r["want"], f"RULE: {L.WORD[r['want']]}", (0, 110, 0))
    elif r["verdict"] == "KEEP-H9":
        third = ("back", "BEHIND: vanishes (kept in front)", (110, 70, 0))
    else:
        third = (other, f"OTHER LAYER: {L.WORD[other]}", (90, 90, 90))
    ts = [tile(G, r, None, bx, f"SKELETON: {arm}"), tile(G, r, r["drawn"], bx, f"TODAY: {L.WORD[r['drawn']]}", (150, 0, 0) if r["verdict"] in FLIPS else (30, 30, 30)),
          tile(G, r, third[0], bx, third[1], third[2])]
    im = Image.new("RGB", (sum(t.width for t in ts) + 8, ts[0].height), (20, 20, 28)); x = 0
    for t in ts:
        im.paste(t, (x, 0)); x += t.width + 4
    n = f"img/{cls}_{r['frame']}_{r['where'].replace(' ', '_')}.png"; im.save(out / n)
    return n


def agree_sheets(G, res: list[dict], out: Path) -> tuple[list[str], int]:
    """Contact sheets of SAMPLE AGREE frames per class (skeleton, today), spread over the class's frames."""
    tiles = []
    for r in res:
        ok = [x for x in r["rows"] if x["verdict"] == "AGREE"]
        for x in ok[::max(1, len(ok) // SAMPLE)][:SAMPLE]:
            bx = box(G, x)
            a, b = tile(G, x, None, bx, f"{r['cls']} {x['frame']}"[:28]), tile(G, x, x["drawn"], bx, f"{x['where']}: {'both arms' if x['arm'] == 'both' else x['arm'] + ' arm'}, {L.WORD[x['drawn']]}")
            t = Image.new("RGB", (a.width + b.width, a.height), (20, 20, 28)); t.paste(a, (0, 0)); t.paste(b, (a.width, 0)); tiles.append(t)
    names = []
    for n in range(0, len(tiles), 12):
        part = tiles[n:n + 12]; w = max(t.width for t in part) + 6; h = max(t.height for t in part) + 6
        im = Image.new("RGB", (4 * w, -(-len(part) // 4) * h), (20, 20, 28))
        for k, t in enumerate(part):
            im.paste(t, (k % 4 * w, k // 4 * h))
        names.append(f"agree_{n // 12 + 1}.png"); im.save(out / names[-1])
    return names, len(tiles)


def handset(recipe: dict, cls: str, frame: str, z: str) -> str:
    """The hand-set of hero_hw.yaml that moves the pole row of one key (hero_hw_types.py)."""
    rec = recipe.get(cls) or {}; was = ((rec.get("types_z") or {}).get("pole") or {}).get(frame)
    if rec.get("base") == "pole":
        return f"`{cls}.grips.{frame}.z: {z}`"
    return f"`{cls}.types_z.pole.{frame}: {z}`" + (f" (it REPLACES the present hand-set `{was}` of that row: this ruling supersedes its reason; rewrite its comment)" if was else "")


READY_HOLD = ("_b1", "cast_gather", "atk_wind1")   # the bridges that leave READY (and the alias of one): they carry READY's hold


def carries_ready(x: dict) -> bool:
    """The frame's layer is tied to READY's: READY itself, a bridge that leaves READY, and every walk frame (ruling R24:
    one layer through the walk, READY included; tests/scenes/battle/weapon/weaponHandsWalk.test.ts)."""
    return x["frame"] == "ready" or x["frame"].endswith(READY_HOLD) or x["where"] in ("walk", "walk4")


GUIDE = "docs/agents/heroes.md"
# A fix changes approved art data, and art merges only on the user's visual sign-off. The task is filed with the
# `signoff` label (`factory add --signoff`, or `signoff: true` on a follow-up of a result); the text below holds the
# rule too, for a factory that files a follow-up without the label.
SIGNOFF = ("SIGN-OFF IS REQUIRED: this change merges only on the user's visual approval of the reference. Look at this bead's labels (`bd show <this bead's id>`). "
           "With the `signoff` label: write the reference and report `done`; the factory asks the user before it merges. WITHOUT the label the factory would merge with no question, so ask yourself: "
           "write the reference, commit, and report `needs-user` with the question 'Sign-off: <this bead's title>' (the reference's option A is 'as built'); report `done` only in a later run, "
           "when the user's approving answer to that question stands under 'The user's answers so far'.")
SIGNOFF_ACC = ("the user has approved the reference: the bead carries the `signoff` label (the factory asks before the merge), or the user's approving answer to this bead's own "
               "'Sign-off' question is on the bead before `done` is reported.")


def fix_bead(G, r: dict, flips: list[dict], filed_rows: list[dict]) -> dict:
    """{class, title, description, acceptance, ...} of one class's fix (fixes.md's command and fixes.json's entry)."""
    cls = r["cls"]; rec = G.recipe.get(cls) or {}; pole_base = rec.get("base") == "pole"
    line = lambda x: f"{x['frame']} ({x['where']}): {L.WORD[x['drawn']]} -> {L.WORD[x['want']]}"   # noqa: E731
    ready = [x for x in flips if carries_ready(x)]; flips = [x for x in flips if not carries_ready(x)]
    keys = [x for x in flips if x["key"] and not x["alone"]]; bridges = [x for x in flips if not x["key"] and not x["alone"]]; left = [x for x in flips if x["alone"]]
    cf = (G.motion.get("classFamilies") or {}).get(cls); fams = [f for f in cf if f in ("spear", "polearm", "harpoon")] if isinstance(cf, list) else []
    stay = [f"{x['frame']} ({x['where']})" for x in ready + left + filed_rows if x["verdict"] in FLIPS]
    was = [x for x in filed_rows if x["verdict"] in FLIPS]; fb = filed_for(cls, was[0]["frame"]) if was else None
    front = any(x["want"] == "front" for x in keys)
    desc = (f"Staff layer fix for the {cls} (step 2 of the staff pass; the user's ruling at gate tf-k33c, 2026-12-26, and the audit of bead tf-iij7, docs/agents/heroes.md 'The staff layer audit'). "
            "The rule: the layer of a staff follows the holding arm (far arm: behind the body; near arm: in front; a far hand drawn clear in front of the body: in front; weapon lint H9 wins: a staff that would vanish stays in front). "
            f"A layer hand-set in the {cls} block of assets-src/gen/hero_hw.yaml and a re-cut only: no redraw, no grip moved. "
            "KEY FRAMES to hand-set, each with its field: " + ("; ".join(f"{line(x)}, {handset(G.recipe, cls, x['frame'], x['want'])}" for x in keys) or "none") + ". "
            + ("OTHER BRIDGES AND ALIASES the audit flips: " + "; ".join(line(x) for x in bridges) + ". A bridge is built from its keys and carries the hold of the key it leaves (assets-src/gen/hero_bridge_rows.py); an alias (attack, atk_*) copies its source key. "
               + ("A bridge may take its own row `grips.<bridge>.z` (hero_bridge_rows.py: angle, z, stow). " if pole_base else "Whether `types_z.pole` takes a bridge's name is not established: try it on the first one; if the cutter refuses it (a SystemExit naming the row), give the bridges no row. ")
               + "After the re-cut each of them reads AGREE in the audit or is listed in the result with the audit's line for it. " if bridges else "")
            + ("FRAMES TIED TO READY'S LAYER, do not hand-set: " + "; ".join(line(x) for x in ready) + ". The walk is on ONE layer with READY (ruling R24, tests/scenes/battle/weapon/weaponHandsWalk.test.ts), and the bridges that leave READY "
               "take READY's row; the rest frames stay as they are (D-HW34, the staff planted in the front hand at rest; decision 2 of tf-iij7). They stay FLIP in the audit. " if ready else "")
            + (f"LEFT TO BEAD {fb['bead']}, do not hand-set: " + "; ".join(line(x) for x in was) + f" ({fb['note']}). " if was else "")
            + ("LEFT AS DRAWN, do not flip: " + "; ".join(line(x) for x in left) + " (each would be alone on its layer between its neighbours in its sequence and would flicker). " if left else "")
            + ("This class's base rod is the pole and one rod stands for every hold group, so `grips.<frame>.z` moves the row of EVERY group on that frame (the comment at the head of hero_hw.yaml's first block): where a short weapon would then vanish (weapon lint H9) "
               f"hold that group on its present layer with `{cls}.types_z.<group>.<frame>`. " if pole_base else
               "`types_z.pole` moves the pole row only (staff, spear, polearm, harpoon); the other groups' rows stay. ")
            + "How: as the warlock's VICTORY_B fix of 2026-12-26 did (docs/agents/heroes.md, the bullet 'A staff on the shoulder passes behind the head'; its commit is titled 'tf-wfgh: the warlock's staff on VICTORY_B passes behind his head'). "
            f"Apart from its own issue-log line that fix changed these six files, and this one changes the same six for {cls}: assets-src/gen/hero_hw.yaml (the hand-set, with a comment naming this bead and the ruling), assets-src/gen/approved/{cls}/hw/battle.json "
            f"(`python3 -I assets-src/gen/hero_hw.py cut {cls}`, then `approve {cls}`), assets/sprites/battle-characters-ai.json (`python3 -I assets-src/build_assets.py battle_ai`; if that stage does not rewrite it, the stage docs/agents/art-pipeline.md 'Runtime wiring' names), assets-src/gen/hero_hw_frames.json "
            f"(`python3 -I assets-src/gen/hero_hw_frames.py reimport {cls} --id <this bead's id>-{cls} --doc docs/agents/heroes.md`), assets-src/gen/hero_hw_frames_pin.py (the pin line `check` asks for, with a comment naming this bead) and docs/agents/heroes.md (one line). "
            + ("A flip to behind changes no PNG. A flip to in front adds the frame's fist to the sheet's over band, so the class's atlas page PNG may change in that band's cells only. " if front else "No PNG changes (a row that goes behind only loses its `over` mark): if the re-cut changes one, stop and report. ")
            + "The audit command below exists once the tools branch of bead tf-iij7 is merged into the tools repo's mainline: if `skeleton-layer` is an unknown command, stop and report `blocked`. "
            + f"Then run the audit from the game worktree: `TF_GAME_REPO=\"$PWD\" python3 -I ~/personal/terminal-fantasy-tools/hw/webui/newclass/checks.py skeleton-layer {cls} --game \"$PWD\" --md --out \"$TF_WIP_DIR/review/hw/<this bead's id>\"`. "
            f"Sign-off reference (`$TF_WIP_DIR/review/factory/refs/<this bead's id>/ref.md`): every changed frame before and after at 4x on magenta with a staff"
            + (f", and with one weapon of each other family of the pole row that this class lists ({', '.join(fams)})" if fams else "")
            + (", and with one weapon of every other hold group of the class on the same frames" if pole_base else "") + ". " + SIGNOFF)
    acc = (f"`checks.py skeleton-layer {cls}` reports every KEY FRAME named in the description as AGREE; its FLIP lines for {cls} name, of all its frames, only "
           + (", ".join(stay) + " (or fewer)" if stay else "NO frame") + (" and any bridge the result lists as not following its key" if bridges else "") + "; "
           "`timeout 300 python3 -I assets-src/gen/hero_weapon_lint.py` still reports 0 errors; `python3 -I assets-src/gen/hero_hw_frames.py check` passes; "
           f"`git diff --stat mainline` names only the six files of the description" + (" and the class's atlas page PNG" if front else " and no PNG") + f", and in hero_hw.yaml and assets/sprites/battle-characters-ai.json only the {cls} block / `{cls}@hw` entry differs; "
           "`timeout 900 npm run play` passes; ref.md shows every changed frame before and after at 4x on magenta as the description says; " + SIGNOFF_ACC)
    n = len(keys)
    return {"class": cls, "title": f"Staff layer fix: {cls}, {n} key frame" + ("s" if n != 1 else "") + " to the layer of the holding arm", "description": desc, "acceptance": acc, "frames": n,
            "areas": ["art-heroes"], "signoff": True, "guide": GUIDE,
            "bridges": len(bridges), "left": len(left), "ready_carried": [line(x) for x in ready]}


def fix_command(b: dict) -> str:
    q = lambda t: "'" + t.replace("'", "'\\''") + "'"   # noqa: E731
    return f"factory add {q(b['title'])} \\\n  --desc {q(b['description'])} \\\n  --acceptance {q(b['acceptance'])} \\\n  --area art-heroes --signoff --guide docs/agents/heroes.md"


def write(res: list[dict], repo: Path, out: Path) -> Path:
    out.mkdir(parents=True, exist_ok=True); (out / "img").mkdir(exist_ok=True)
    G = L.Game(repo) if not res or "G" not in res[0] else res[0]["G"]
    done = [r for r in res if not r["skip"]]; skipped = [r for r in res if r["skip"]]
    H = ["<!doctype html><meta charset='utf-8'><title>Staff layer audit</title>",
         "<style>body{font:14px system-ui;background:#16161c;color:#ddd;margin:20px}table{border-collapse:collapse;margin:8px 0}td,th{border:1px solid #444;padding:3px 8px;vertical-align:top}"
         "img{image-rendering:pixelated;max-width:100%}h2{border-top:2px solid #555;padding-top:12px}code{color:#9cf}.v{font-weight:bold;white-space:nowrap}.small{color:#aaa;font-size:12px}</style>"]
    M = []

    def both(h: str, m: str | None = None) -> None:
        H.append(h); M.append(m if m is not None else h)
    def para(t: str) -> None:
        both(f"<p>{t}</p>", t + "\n")
    def table(head: list[str], rows: list[list[str]]) -> None:
        H.append("<table><tr>" + "".join(f"<th>{c}</th>" for c in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>")
        M.extend(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows] + [""])
    def shot(n: str, alt: str) -> str:
        return f"<img src='{n}' alt='{html.escape(alt)}'>"
    def rows_of(r: dict, pick, with_img=True) -> list[list[str]]:
        o = []
        for x in r["rows"]:
            if pick(x):
                img = row_image(G, r["cls"], x, out) if with_img else ""
                o.append([f"<code>{x['frame']}</code><br><span class='small'>{x['where']}</span>", f"<span class='v'>{x['verdict']}</span>",
                          f"drawn {L.WORD[x['drawn']]}" + (f", the rule {L.WORD[x['want']]}" if x["want"] else ""), f"<span class='small'>{html.escape(x['why'])}</span>", shot(img, L.name(x)) if img else ""])
        return o

    both("<h1>Staff layer audit: every staff frame against the holding arm</h1>", "# Staff layer audit: every staff frame against the holding arm\n")
    para(f"<code>checks.py skeleton-layer</code> over the built atlas of <code>{repo}</code>. Nothing is changed by it: no art, no grip, no layer data.")
    para("<b>The rule</b> (gate tf-k33c): the layer follows the holding arm. Far arm (the arm on the far side of the body from the viewer): the staff is <b>behind</b> the body. Near arm: <b>in front</b>. "
         f"Exception: the far hand drawn clear in front of the body (the fist {L.CLEAR_IN} px or more inside the figure's silhouette with {L.HAND_MIN} or more hand-coloured px within {L.FIST_R:.0f} px): in front. "
         "Weapon lint H9 wins: a staff that would vanish behind the figure stays in front.")
    para("<b>Each picture</b>, x4 on magenta, left to right: the bare figure with the skeleton (orange = the near arm, blue = the far arm; the ring is the staff's fist in the holding arm's colour, the white line the staff's direction; "
         "a classic class and a bridge frame have no skeleton, only the ring); the staff as the game draws it <b>today</b>; the staff on the layer <b>the rule</b> expects. "
         f"A finding is judged with the staff; {L.POLE_ROW}.")
    para("<b>Not shown:</b> the spear, the polearm and the harpoon on the same row; motion; and, where a staff moves in front of a hand that has no fist patch on the sheet, the fist the re-cut will draw over it (here the staff lies over the hand).")
    both("<h2>Counts</h2>", "## Counts\n")
    tot = {v: sum(L.counts(r["rows"])[v] for r in done) for v in L.VERDICTS}
    table(["class", "listed in", "arm from", "held on", "frames"] + list(L.VERDICTS),
          [[r["cls"], r["listed"], "skeleton" if r["arm_by"].startswith("the card") else "weaponHands", f"fallback: {r['group']}" if r["fallback"] else "pole row, D-HW44" if r["classic"] else "pole row", str(len(r["rows"]))] + [str(L.counts(r["rows"])[v]) for v in L.VERDICTS] for r in done]
          + [["<b>total</b>", f"{len(done)} classes", "", "", str(sum(len(r['rows']) for r in done))] + [f"<b>{tot[v]}</b>" for v in L.VERDICTS]])
    if skipped:
        para("<b>Not covered:</b> " + "; ".join(f"<code>{r['cls']}</code> ({r['listed']}): {html.escape(r['skip'])}" for r in skipped) + ".")
    para("Arm from <i>skeleton</i>: the class's newclass card (the fist's side on the frame's skeleton, else the card's declared arm; a bridge takes the arm of the key with the nearest staff grip). "
         "Arm from <i>weaponHands</i>: a classic class has no card; <code>weaponHands.classes.&lt;class&gt;.&lt;animation&gt;.weaponHand</code> (lead = far, rear = near) names its arm.")
    beads, rest_flips, classic = [], {}, {}
    fixes = ["# Staff layer fixes, ready to file", "", "One command per class with a flip (`FLIP-TO-BEHIND`, `FLIP-TO-FRONT`) of the staff layer audit (`checks.py skeleton-layer`), for the classes whose pole row takes a layer hand-set. "
             "Not filed and not applied: for filing after the user's approval of the audit's page. Left out: frames an open bead already covers (`skellayer_filed.yaml`), a flip that would be alone on its layer inside its sequence "
             "(named in its class's command as left as drawn), the classic classes (their pole row's layer is the cutter's rule D-HW44, not a hand-set) and the classes that hold a staff on their fallback group's rows.", ""]
    para("Held on <i>pole row</i>: the staff's own hold rows (shared with the spear, the polearm and the harpoon). <i>fallback</i>: the class's moves list no staff (it can equip one by classes.yaml only), "
         "so the game holds it on the class's fallback group's rows with every other unlisted weapon; those classes are in their own section below, with no fix proposed.")
    both("<h2>Findings per class (the pole row)</h2>", "## Findings per class (the pole row)\n")
    sect = lambda x: 2 if x["fallback"] else 1 if x["classic"] else 0   # noqa: E731
    for part in (0, 1, 2):
      if part == 1:
        both("<h2>The classic classes: the pole row's layer is the cutter's rule (D-HW44); shown, no hand-set fix</h2>", "## The classic classes: the pole row's layer is the cutter's rule (D-HW44); shown, no hand-set fix\n")
        para("A classic recipe has no layer hand-set for its pole row: <code>hero_hw_types.py</code> sets it by D-HW44 (the user's rulings of 2026-12-18): every attack frame, DEFEND and READY_GAUGE in front (the staff is swung in front, the fist over it), "
             "every other frame behind (the staff is carried behind the body). Where the arm rule disagrees, moving the frame is a change of that ruling and of the cutter, not a hand-set, so no command is in fixes.md. "
             "Their arm is the declared one (<code>weaponHands</code>), not read from the drawing.")
      if part == 2:
        both("<h2>Classes that hold a staff on their fallback group's rows: shown, no fix proposed</h2>", "## Classes that hold a staff on their fallback group's rows: shown, no fix proposed\n")
        para("These classes can equip a staff by classes.yaml only: none of their attack moves lists it, so the staff is held like any unlisted weapon, on the fallback group's rows (the rapier's or the knife's hold, not a staff hold). "
             "A layer change on those rows would move every unlisted weapon of the class, so no fix is in fixes.md. The frames are here so that the pattern can be seen; a fix would be a ruling of its own.")
      for r in [x for x in done if sect(x) == part]:
          find = lambda x: x["verdict"] in FLIPS + ("KEEP-H9", "REDRAW", "NOT-JUDGED")   # noqa: E731
          mine = [x for x in r["rows"] if find(x)]
          both(f"<h3 id='{r['cls']}'>{r['cls']}</h3>", f"### {r['cls']}\n")
          n = L.counts(r["rows"])
          para(f"{len(r['rows'])} frames judged with <code>{r['weapon']}</code>: " + ", ".join(f"{v} {n[v]}" for v in L.VERDICTS) + f". Arm: {r['arm_by']}.")
          if not mine:
              para("No finding."); continue
          was = [x for x in mine if filed_for(r["cls"], x["frame"])]; new = [x for x in mine if not filed_for(r["cls"], x["frame"])]
          if new:
              table(["frame", "verdict", "layer", "why", "skeleton / today / the rule"], rows_of(r, lambda x: x in new))
          if was:
              f = filed_for(r["cls"], was[0]["frame"])
              para(f"<b>Already filed</b> ({f['bead']}: {html.escape(f['note'])}); not in fixes.md:")
              table(["frame", "verdict", "layer", "why", "skeleton / today / the rule"], rows_of(r, lambda x: x in was))
          flips = [x for x in new if x["verdict"] in FLIPS]
          if flips and part == 1:
              classic[r["cls"]] = [f"{x['frame']} ({x['where']}): {L.WORD[x['drawn']]} today, the arm rule {L.WORD[x['want']]}" + (" (alone on that layer in its sequence)" if x["alone"] else "") for x in flips]
          if flips and not part:
              beads.append(fix_bead(G, r, flips, was))
              fixes += [f"## {r['cls']} ({beads[-1]['frames']} key frames)", "", "```sh", fix_command(beads[-1]), "```", ""]
          red = [x for x in new if x["verdict"] == "REDRAW"]
          if red and not part:
              fixes += [f"Redraw candidates of {r['cls']} (not a layer fix, listed only): " + ", ".join(f"`{x['frame']}` ({x['why']})" for x in red), ""]
    both("<h2>Rest frames: by ruling, no change proposed</h2>", "## Rest frames: by ruling, no change proposed\n")
    para("D-HW34 (2026-12-12): the staff stands planted in the front hand at rest (\"fine if it blocks his face a bit\"), and the rest frames stay on one layer so the staff does not flicker. "
         "These are the frames of the <code>idle</code> animation and every frame the planted hold stands the staff on (READY, its breathing drop, the kneel). The audit computes the arm rule's answer for them but proposes nothing. "
         "Pictures: only the rest frames the arm rule would draw on the other layer.")
    for r in done:
        rule = [x for x in r["rows"] if x["verdict"] == "RULING"]; flip = [x for x in rule if x["want"] != x["drawn"]]
        both(f"<h3>{r['cls']}</h3>", f"### {r['cls']} (rest)\n")
        para(f"{len(rule)} rest frames; the arm rule agrees on {len(rule) - len(flip)}" + (f" and would flip {len(flip)}: " + ", ".join(f"<code>{x['frame']}</code> ({L.WORD[x['drawn']]} today, the arm rule {L.WORD[x['want']]})" for x in flip) if flip else "") + ".")
        if flip and not r["fallback"] and not r["classic"]:
            rest_flips[r["cls"]] = [f"{x['frame']} ({x['where']}): {L.WORD[x['drawn']]} today, the arm rule {L.WORD[x['want']]}" for x in flip]
        if flip:
            table(["frame", "verdict", "layer", "why", "skeleton / today / the arm rule"], rows_of(r, lambda x: x in flip))
    names, cnt = agree_sheets(G, done, out)
    both("<h2>A sample of AGREE frames</h2>", "## A sample of AGREE frames\n")
    para(f"{cnt} AGREE frames ({SAMPLE} a class, spread over its frames): the skeleton and the staff as drawn today.")
    for n in names:
        both(f"<p>{shot(n, n)}</p>", f"![{n}]({n})\n")
    (out / "index.html").write_text("\n".join(H) + "\n")
    import re
    md = "\n".join(M)
    md = re.sub(r"<img src='([^']+)' alt='([^']*)'>", r"![\2](\1)", md); md = re.sub(r"<br>", " ", md); md = re.sub(r"</?(span|b|i|p|h\d)[^>]*>", "", md); md = re.sub(r"<code>|</code>", "`", md)
    (out / "LAYER.md").write_text(html.unescape(md) + "\n")
    if len(fixes) == 4:
        fixes.append("No class has a flip.")
    (out / "fixes.md").write_text("\n".join(fixes) + "\n")
    import json
    (out / "fixes.json").write_text(json.dumps({"fixes": beads, "rest": rest_flips, "classic": classic, "counts": {r["cls"]: dict(L.counts(r["rows"]), frames=len(r["rows"]), fallback=r["fallback"], classic=r["classic"], group=r["group"],
                                                alone=sum(1 for x in r["rows"] if x.get("alone"))) for r in done}, "not_covered": {r["cls"]: r["skip"] for r in skipped}}, indent=1) + "\n")
    return out / "index.html"
