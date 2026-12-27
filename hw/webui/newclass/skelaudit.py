"""The pose-model audit of an imported class, and the selftest (checks.py skeleton-atlas | skeleton-selftest).

skeleton-atlas <class> ... [--game <checkout>] [--md]
    reads the game's built atlas (assets/sprites/battle-characters-ai.json, the `<class>@hw` sheet: its cells and
    its per-frame grips; $TF_GAME_REPO, else the pass's worktree, else tfconfig's checkout) and runs skelcheck's
    place / arm / direction / fist checks on every key frame the card plans, and the sequence check over the walk,
    the victory pair (`one_arm` in skeleton_poses.yaml; the stand, cast and action groups hold READY against separate
    poses, where the hand may differ: ACCEPTANCE.md N1) and each move's frames (assets/data/weapon-motion.yaml `attackMoves.<class>.moves.<id>.sequence`).
    A key is judged against the skeleton its sheet was drawn from (the pack's sticks_<sheet>.json, skelcheck.as_drawn),
    else against the card as it is now; a NOTE says which.
    Per failing sequence it writes $TF_WIP_DIR/review/ra/skeleton/audit_<class>_<sequence>.png: the cells x4 on
    magenta with the skeleton laid over each and the recorded grip drawn (a white ring at the fist, a white line to
    the tip). --md: also $TF_WIP_DIR/review/ra/skeleton/AUDIT.md for the classes named.
    A LOOK line (not a failure) names a frame whose fist is drawn over the body behind its middle on the front layer
    while the class holds its weapon in the far arm: a far hand there would be hidden, so it may be the near arm's.
    The pose model is the card's reading of each pose: a FAIL says the art and the model disagree, and the contact
    sheet shows which is at fault.
skeleton-selftest
    synthetic figures of a card's move drawn from its own skeletons: the clean sheet passes; a rod in the other hand,
    a reversed rod and a rod beside the fist each fail on their own check.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import skel as K  # noqa: E402
import skelcheck as V  # noqa: E402
import skeleton as D  # noqa: E402

WORKTREE = Path("/Users/wlmmoor/personal/terminal-fantasy/.claude/worktrees/agent-a6abbc80e01f80235")
OVER, OVER_R = 0.7, 7     # a fist with this share of figure px in OVER_R px round it lies over the body
STOCK = dict(K.DATA["sequences"], status=D.STATUS)


def game(path: str | None = None) -> Path:
    if path:
        return Path(path).expanduser()
    if os.environ.get("TF_GAME_REPO"):
        return Path(os.environ["TF_GAME_REPO"]).expanduser()
    return WORKTREE if WORKTREE.exists() else C.GAME


def drawn_skeletons(card: dict, cls: str) -> tuple[dict, list[str]]:
    """({key: skeleton}, notes): the skeletons the class's accepted sheets were drawn against, from the sticks files of
    its pack (skelcheck.as_drawn: the card's where it states the key otherwise now). A key of a sheet with no sticks
    file is left out: the audit then builds it from the card as it is now, which for CAST, CHANT_B and ITEM of a class
    whose model swaps hands is the READY stand-in, not what an older sheet was drawn from."""
    c = card["classes"][cls]; by = {}; out, notes, none = {}, [], []
    for k, s in C.key_sheet(C.sheet_plan(c)).items():
        by.setdefault(C.live(c, s), []).append(k)
    for s, ks in by.items():
        got = V.as_drawn(card, cls, ks, str(C.pack(cls) / f"sticks_{s}.json"))
        if got is None:
            none.append(s); continue
        now = {k: K.pose(card, cls, k) for k in ks if k in got[0] and not C.is_move_key(k)}
        diff = [k for k, p in now.items() if V.differs(p, got[0][k])]
        out.update({k: v for k, v in got[0].items() if k in ks})
        if diff:
            notes.append(f"NOTE {cls}: {', '.join(diff)} judged against sticks_{s}.json, the pose model sheet {s} was drawn from (the card as it is now would pose {'it' if len(diff) == 1 else 'them'} otherwise)")
    if none:
        notes.append(f"NOTE {cls}: no sticks file in the pack for sheet {', '.join(none)}: {'its' if len(none) == 1 else 'their'} keys are judged against the card as it is now")
    return out, notes


def audit(cls: str, repo: Path) -> dict:
    """-> {rows: [(sequence, frame, check, ok, text)], seqs: {name: [KEY]}, sheets: [png]} for one class."""
    card, _ = C.load_card(cls); c = card["classes"][cls]; dims = C.rod_dims()
    at = json.loads((repo / "assets/sprites/battle-characters-ai.json").read_text())
    sh = at["sheets"].get(f"{cls}@hw")
    if not sh:
        raise SystemExit(f"{cls}@hw is not in {repo}'s atlas")
    page = Image.open(repo / "assets/sprites" / at["pages"][sh["page"]]["file"]).convert("RGBA")
    cw, ch = sh["cell"]; cols = sh["cols"]; planned = set(C.key_sheet(C.sheet_plan(c)))
    seqs = {s: [k for k in ks if k.lower() in sh["poses"]] for s, ks in STOCK.items()}
    am = (yaml.safe_load((repo / "assets/data/weapon-motion.yaml").read_text()).get("attackMoves") or {}).get(cls, {})
    for mid, mv in (am.get("moves") or {}).items():
        seqs[mid] = list(dict.fromkeys(f"MV_{mid.upper()}_K{st['key']}" for st in mv.get("sequence") or []))
    hands_cols = V.hand_colours(c)
    rows, cells, info = [], {}, {}
    drawn, notes = drawn_skeletons(card, cls)
    for key in dict.fromkeys(k for ks in seqs.values() for k in ks):
        if key not in planned:
            rows.append((None, key, "card", False, "the game plays this frame but the card plans no such key")); continue
        i = sh["poses"].index(key.lower()); x, y = (i % cols) * cw, (sh["row"] + i // cols) * ch
        im = page.crop((x, y, x + cw, y + ch)); a = np.asarray(im)
        sk = drawn.get(key) or K.pose(card, cls, key); fr = V.Frame(a[..., 3] > 128, sk, 1.0); g = sh["grips"].get(key.lower())
        cells[key] = (im, sk, fr, g); res = []
        if not fr.ok:
            res = [("cell", False, "an empty cell")]
        elif g is None:
            if sk["rod"] is not None:
                res = [("grip", False, "no grip is recorded, the pose model holds a rod here")]
        elif sk["rod"] is None and not sk.get("drop_rod") and not g.get("drop"):
            res = [("grip", False, "a grip is recorded, the pose model holds no rod here")]
        else:
            hm = V.hand_mask(a, hands_cols) & (a[..., 3] > 128) if hands_cols else None      # no hand colour on the card: the fist line is not asked
            at = (g["x"], g["y"])
            if sk.get("group") in C.NO_FIST and not g.get("drop"):      # a hovering rod's grip is a point of the rod: judged by its middle
                L, frac = dims[sk["group"]]; u = K.direction(g.get("angle", 90.0)); at = (at[0] + u[0] * (0.5 - frac) * L, at[1] + u[1] * (0.5 - frac) * L)
            res = V.judge(sk, fr, at, g.get("angle"), False, hm, dropped=bool(g.get("drop")), both=V.two_hands(c, key, sk.get("group"), sk))
            info[key] = res[-1][1]; res = res[:-1]
            if sk["arm"] == "far" and g.get("z") == "front" and not g.get("drop") and sk.get("group") not in C.NO_FIST:
                yy, xx = np.mgrid[0:ch, 0:cw]; cov = float((a[..., 3] > 128)[(xx - g["x"]) ** 2 + (yy - g["y"]) ** 2 <= OVER_R ** 2].mean())
                dx = fr.native(at)[0] - fr.mid
                if cov >= OVER and dx >= 2:               # a far hand behind the body's middle is hidden by the body
                    res.append(("look", None, f"the fist is drawn over the body ({cov:.0%} of the {OVER_R} px round it is figure) {dx:.0f} px behind the body's middle, on the front layer: "
                                              "a far hand there is hidden by the body, so this may be the NEAR arm's fist; look at the frame"))
            if g.get("drop"):
                pass
            elif g.get("off") and sk.get("group2"):
                o = g["off"]; res += [("second rod " + n, ok, t) for n, ok, t in V.judge(sk, fr, (o["x"], o["y"]), o.get("angle"), True, hm)[:-1]]
            elif sk.get("group2"):
                res.append(("second rod", False, "the pose model gives the other hand a second rod, the atlas records none"))
        first = next((s for s, ks in seqs.items() if key in ks), None)
        rows += [(first, key, n, ok, t) for n, ok, t in res]
    asked = K.DATA.get("one_arm") or []
    for s, ks in seqs.items():                            # one arm's side per sequence, over the game's own frame lists
        if s in STOCK and s not in asked:                 # separate poses against READY: the hand may differ (ACCEPTANCE.md N1),
            continue                                      # as in the render check (skelcheck.sequence_check)
        got = {k: info[k] for k in ks if info.get(k)}
        if any(k in cells and V.two_hands(c, k, cells[k][1].get("group"), cells[k][1]) for k in ks):
            continue                                      # both hands hold the rod: one recorded fist does not tell the arm (skelcheck.py)
        if len(got) >= 2:
            ok = len(set(got.values())) == 1
            rows.append((s, "(all)", "sequence", ok, f"the weapon is on the {next(iter(got.values()))} arm's side in all {len(got)} frames told" if ok
                         else "the weapon changes arms: " + ", ".join(f"{k} {v}" for k, v in got.items())))
    out = C.tfconfig.wip("review", "ra", "skeleton", mkdir=True); sheets = []
    for s, ks in seqs.items():
        bad = {k for q, k, n, ok, t in rows if not ok and (k in ks or (q == s and k == "(all)"))}       # (a LOOK row is drawn too)
        ks = [k for k in ks if k in cells]
        if not bad or not ks:
            continue
        S = 4; im = Image.new("RGB", (len(ks) * cw * S, ch * S + 14), C.MAG); d = ImageDraw.Draw(im)
        for n, k in enumerate(ks):
            cell, sk, fr, g = cells[k]; ox = n * cw * S
            big = cell.resize((cw * S, ch * S), Image.NEAREST); im.paste(big, (ox, 14), big)
            if fr.ok:
                lay = dict(sk); lay["j"] = {jn: fr.image(p) for jn, p in sk["j"].items()}; lay["head_r"] = sk["head_r"] * fr.k
                for f in ("float", "drop_rod"):
                    if sk.get(f):
                        lay[f] = fr.image(sk[f])
                D.draw(im, lay, ox, 14, S, dims, C.second(c), width=2)
            if g:
                for q in [g] + ([g["off"]] if g.get("off") else []):
                    u = K.direction(q.get("angle", 0)); px, py = ox + q["x"] * S, 14 + q["y"] * S
                    d.ellipse([px - 6, py - 6, px + 6, py + 6], outline=(255, 255, 255), width=2)
                    d.line([(px, py), (px + u[0] * 14 * S, py + u[1] * 14 * S)], fill=(255, 255, 255), width=2)
            d.rectangle([ox, 0, ox + cw * S, 13], fill=(150, 0, 0) if k in bad else (30, 30, 30))
            d.text((ox + 3, 1), k + ("  FAIL" if k in bad else ""), fill=(255, 255, 255))
        p = out / f"audit_{cls}_{s}.png"; im.save(p); sheets.append(str(p))
    return {"rows": rows, "seqs": seqs, "sheets": sheets, "notes": notes}


def run(classes: list[str], repo: Path, md: bool) -> bool:
    good = True; doc = ["# The pose-model audit of the imported classes", "",
                        f"`checks.py skeleton-atlas` over the built atlas of `{repo}`: each key frame's recorded grip against the card's skeleton (skel.py). "
                        "White ring and line on the contact sheets: the recorded grip (the fist, toward the tip); the stick figure: the pose model (orange = the near arm, blue = the far arm). "
                        f"LOOK rows are not failures: a far-arm fist drawn over the body behind its middle, which the point model cannot tell from the near arm's fist. Limits: place {V.PLACE:.0f} px, direction {V.TURN:.0f} degrees, fist {V.FIST_R:.0f} px. A FAIL says the art and the pose model disagree: read the contact sheet to see which is at fault.", ""]
    for cls in classes:
        r = audit(cls, repo); bad = [x for x in r["rows"] if x[3] is False]; look = [x for x in r["rows"] if x[3] is None]; good &= not bad
        print(f"== {cls}: {len(r['rows'])} checks, {len(bad)} FAIL, {len(look)} LOOK")
        print("\n".join(r["notes"]), end="\n" if r["notes"] else "")
        for s, k, n, ok, t in r["rows"]:
            print(f"{'LOOK' if ok is None else 'PASS' if ok else 'FAIL'} {cls} {s or '-'} {k} {n}: {t}")
        doc += [f"## {cls}", "", f"{len(r['rows'])} checks, {len(bad)} fail, {len(look)} to look at. Sequences: {', '.join(f'{s} ({len(ks)})' for s, ks in r['seqs'].items() if ks)}.", ""]
        if bad or look:
            doc += ["| sequence | frame | check | finding |", "|---|---|---|---|"] + [f"| {s or '-'} | {k} | {'FAIL ' + n if ok is False else 'LOOK'} | {t} |" for s, k, n, ok, t in bad + look]
            doc += [""] + [f"Contact sheet: `{p}`" for p in r["sheets"]] + [""]
        else:
            doc += ["No finding.", ""]
    if md:
        p = C.tfconfig.wip("review", "ra", "skeleton", mkdir=True) / "AUDIT.md"; p.write_text("\n".join(doc) + "\n"); print(p)
    return good


# ---------------------------------------------------------------- selftest
def synth(card: dict, cls: str, lay: dict, sks: dict, fault: str | None, key: str) -> tuple[np.ndarray, np.ndarray]:
    """(a rod drawing, its bare copy) of the layout's figures, drawn from their skeletons; `fault` on `key`:
    swap (the rod in the other hand), reverse (the rod turned round), beside (the rod 10 px off the fist: the fist limit is 6)."""
    c = card["classes"][cls]; dims = C.rod_dims(); skin = V.hand_colours(c)[0]; S = lay["scale"]; out = []
    for rods in (True, False):
        im = Image.new("RGB", tuple(lay["canvas"]), C.MAG); d = ImageDraw.Draw(im)
        for k in lay["keys"]:
            sk = sks[k]; j = sk["j"]; x0, y0 = lay["newclass"]["slots"][k]
            P = lambda p: (x0 + C.OX + p[0] * S, y0 + C.OY + p[1] * S)   # noqa: E731
            for names in (["hip_f", "knee_f", "foot_f"], ["sh_f", "el_f", "hand_f"], ["head", "neck", "hip_n", "hip_f", "neck"], ["hip_n", "knee_n", "foot_n"], ["sh_n", "el_n", "hand_n"], ["sh_f", "sh_n"]):
                d.line([P(j[n]) for n in names], fill=(60, 60, 160), width=int(5 * S), joint="curve")
            hx, hy = P(j["head"]); r = sk["head_r"] * S; d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=(60, 60, 160))
            ln = K.rod_line(sk, dims)
            if rods and ln and sk["rod"] is not None:
                (bx, by), (tx, ty) = ln; mh, oh = K.main_hand(sk), K.off_hand(sk)
                if fault and k == key:
                    if fault == "swap":
                        bx, tx, by, ty = bx + oh[0] - mh[0], tx + oh[0] - mh[0], by + oh[1] - mh[1], ty + oh[1] - mh[1]
                    elif fault == "reverse":
                        bx, by, tx, ty = 2 * mh[0] - bx, 2 * mh[1] - by, 2 * mh[0] - tx, 2 * mh[1] - ty
                    elif fault == "beside":
                        L = max(1e-6, ((tx - bx) ** 2 + (ty - by) ** 2) ** 0.5); nx, ny = -(ty - by) / L * 10, (tx - bx) / L * 10
                        bx, tx, by, ty = bx + nx, tx + nx, by + ny, ty + ny
                L = max(1e-6, ((tx - bx) ** 2 + (ty - by) ** 2) ** 0.5); t = 1 - 3 / L
                d.line([P((bx, by)), P((tx, ty))], fill=C.GREEN, width=int(2 * S))
                d.line([P((bx + (tx - bx) * t, by + (ty - by) * t)), P((tx, ty))], fill=C.CYAN, width=int(2 * S))
            for n in ("hand_n", "hand_f"):
                px, py = P(j[n]); r = 2.6 * S; d.ellipse([px - r, py - r, px + r, py + r], fill=skin)
        out.append(np.asarray(im).copy())
    return out[0], out[1]


def selftest() -> bool:
    import contextlib
    import io
    import tempfile
    import guide as G
    cls, sheet, key = "ranger", "C", "MV_CUT_K2"
    card, _ = C.load_card(cls); _, lay, _ = G.compose(cls, sheet)
    sks = {k: K.pose(card, cls, k) for k in lay["keys"]}; tmp = Path(tempfile.mkdtemp())
    (tmp / "layout_T.json").write_text(json.dumps(lay)); (tmp / "sticks_T.json").write_text(json.dumps({"skeletons": sks}))
    good = True
    for fault, want in ((None, None), ("swap", "sequence cut"), ("reverse", "direction:"), ("beside", "fist:")):
        a, b = synth(card, cls, lay, sks, fault, key)
        Image.fromarray(a).save(tmp / "a.png"); Image.fromarray(b).save(tmp / "b.png")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ok = V.render(str(tmp / "a.png"), str(tmp / "layout_T.json"), str(tmp / "b.png"))
        fails = [ln for ln in buf.getvalue().splitlines() if ln.startswith("FAIL")]
        right = ok and not fails if fault is None else (not ok and any(want in ln and (key in ln or fault == "swap") for ln in fails))
        good &= right
        print(f"{'PASS' if right else 'FAIL'} selftest {fault or 'clean'}: the checks {'pass' if ok else 'fail'}" + ("" if not fails else " (" + "; ".join(ln[5:90] for ln in fails[:4]) + ")"))
    # the card refusal: a main-weapon arm that changes inside a sequence
    import copy
    bad = copy.deepcopy(card); bad["classes"][cls]["moves"][1]["skeleton"][1]["arm"] = "near"
    err, _ = K.validate(bad, cls); right = any("changes inside the sequence cut" in e for e in err); good &= right
    print(f"{'PASS' if right else 'FAIL'} selftest card: an arm change inside a move is {'refused' if right else 'NOT refused'}")
    # an upright key on a crouched guide cell is noted; `guide_keys` names the upright cell and sizes the figure from it
    dc, _ = C.load_card("dark_fighter_hero"); low = copy.deepcopy(dc["classes"]["dark_fighter_hero"]); k3 = "MV_DRAG_CUT_K3"
    hts = C.atlas(low["model"])[0]["native_heights"]
    _, dlay, dnote = G.compose("dark_fighter_hero", "C"); seed = dlay["newclass"]["figures"][k3]["seed"]
    low["moves"][0].pop("guide_keys", None)
    right = (bool(K.stands_low(low, k3, C.move_seeds(low["moves"][0])[2])) and not K.stands_low(low, k3, seed) and not any("crouches" in n for n in dnote)
             and dlay["heights"][k3] == hts[seed.lower()] >= K.LOW * hts["ready"])
    good &= right
    print(f"{'PASS' if right else 'FAIL'} selftest guide size: an upright key on a crouched cell is {'noted, and its guide_keys cell sizes the figure' if right else 'NOT handled'} ({k3}: {seed}, {dlay['heights'][k3]} px)")
    # dull rods (a fix drawing's: about 100,175,85) are read as the importer reads them; the plain tolerance finds none
    import checks as X
    a, b = synth(card, cls, lay, sks, None, key); dull = a.copy()
    g, cy = C.rod_masks(a); dull[g] = (100, 175, 85); dull[cy] = (95, 180, 190)
    Image.fromarray(dull).save(tmp / "dull.png"); Image.fromarray(b).save(tmp / "b.png")
    plain = X.Sheet(None, lay, dull.copy(), False); buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ok = X.rods(str(tmp / "dull.png"), str(tmp / "layout_T.json"), None, None, str(tmp / "b.png"))
        blind = X.rods(str(tmp / "dull.png"), str(tmp / "layout_T.json"), None, None)      # 154 off pure green: past the unguarded tolerance
    right = ok and not blind and not plain.rod.any() and "NOTE dull rod colours" in buf.getvalue() and "no bare copy given (--bare)" in buf.getvalue(); good &= right
    print(f"{'PASS' if right else 'FAIL'} selftest dull rods: {'read with the bare copy as the guard; without it the rods are not read whole and the NOTE asks for --bare' if right else 'NOT handled'}")
    # a rod in both hands (a long gun's firing row): the fist read may be either hand's, so no arm line and no sequence line fails
    cls2, key2 = "arquebusier", "MV_FIRE_K2"; card2, _ = C.load_card(cls2); _, lay2, _ = G.compose(cls2, "C")
    sks2 = {k: K.pose(card2, cls2, k) for k in lay2["keys"]}
    (tmp / "layout_U.json").write_text(json.dumps(lay2)); (tmp / "sticks_U.json").write_text(json.dumps({"skeletons": sks2}))
    a, b = synth(card2, cls2, lay2, sks2, "swap", key2); Image.fromarray(a).save(tmp / "a.png"); Image.fromarray(b).save(tmp / "b.png")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        V.render(str(tmp / "a.png"), str(tmp / "layout_U.json"), str(tmp / "b.png"))
    out = buf.getvalue().splitlines(); fails = [ln for ln in out if ln.startswith("FAIL") and (" arm:" in ln or "sequence" in ln)]
    right = V.two_hands(card2["classes"][cls2], key2, sks2[key2]["group"]) and not fails and any(ln.startswith("NOTE sequence fire") for ln in out); good &= right
    print(f"{'PASS' if right else 'FAIL'} selftest two hands: the other fist of a two-hand row is {'not failed on the arm or the sequence (a NOTE)' if right else 'FAILED: ' + '; '.join(ln[5:90] for ln in fails[:3])}")
    import types
    import checks as X                                    # a tip cap longer than a fifth of a short rod is still at the tip; cyan in the rod's middle is not
    sh = types.SimpleNamespace(ks=4.0, newclass=True); dims = C.rod_dims(); t = np.arange(0.0, dims["knife"][0] * 4.0, 0.5)
    rod = lambda a, b: {"len": float(t.max() - t.min()), "t": t, "cyan_t": t[(t >= a * 4) & (t <= b * 4)], "off": [], "rms": 0.0}   # noqa: E731
    cases = (("a 6 px cap at the end", rod(0, 6), True), ("a 6 px cap that starts 3 px in", rod(3, 9), False), ("a cap past the middle", rod(0, 12), False), ("cyan in the middle", rod(8, 12), False))
    for name, r, want in cases:
        ok, text = X.measure(sh, r, "knife", dims); right = ok == want and ("off the tip" in text) != want; good &= right
        print(f"{'PASS' if right else 'FAIL'} selftest tip cap: {name} on a {dims['knife'][0]:.0f} px knife rod reads '{text.rsplit('; ', 1)[1]}'")
    t2 = np.arange(0.0, dims["knife"][0] * 4.0 * 1.6, 0.5)                    # a rod 60 % over its stated length: a NOTE in the line, never a FAIL
    long = {"len": float(t2.max() - t2.min()), "t": t2, "cyan_t": t2[t2 <= 16], "off": [], "rms": 0.0}
    ok, text = X.measure(sh, long, "knife", dims); ok2, text2 = X.measure(sh, {**long, "rms": 2.0 * 4.0}, "knife", dims)
    right = ok and "NOTE: past 15%" in text and not ok2 and "NOTE" not in X.measure(sh, rod(0, 6), "knife", dims)[1]; good &= right
    print(f"{'PASS' if right else 'FAIL'} selftest rod length: a rod 60 % over its stated length is {'a NOTE in its line and passes; the same rod bent still fails' if right else 'NOT handled: ' + text}")
    right = [V.px(v, 16) for v in (16.4, 16.0, 15.6, 12.0, 17.6)] == ["16.4", "16", "15.6", "12", "18"]; good &= right
    print(f"{'PASS' if right else 'FAIL'} selftest display: a value just past its limit is printed with a decimal (16.4 against 16), not as the limit")
    right = all(s in STOCK and s not in (K.DATA.get("one_arm") or []) for s in ("stand", "cast", "action")) and set(K.DATA["one_arm"]) == {"walk", "victory"}; good &= right
    print(f"{'PASS' if right else 'FAIL'} selftest audit sequences: READY against separate poses (stand, cast, action) is not asked one arm; the walk and the victory pair are")
    # both hands on the rod of a separate pose the card poses itself (the arquebusier's READY); never on a one-arm sequence's key
    ac, _ = C.load_card("arquebusier"); a_c = ac["classes"]["arquebusier"]; rdy = K.pose(ac, "arquebusier", "READY")
    mv = copy.deepcopy(rdy); wk = K.pose(ac, "arquebusier", "WALK_A"); wk2 = dict(copy.deepcopy(rdy), key="WALK_A")
    off = copy.deepcopy(rdy); off["j"][f"hand_{K.other(off['arm'])[0]}"] = [K.off_hand(rdy)[0], K.off_hand(rdy)[1] + 6]
    right = (V.two_hands(a_c, "READY", "longgun", rdy) and not V.two_hands(a_c, "READY", "longgun", off) and not V.two_hands(a_c, "READY", "longgun")
             and not V.two_hands(a_c, "WALK_A", "longgun", wk2) and not V.two_hands(a_c, "MV_CUT_K1", "knife", mv) and not V.two_hands(a_c, "WALK_A", "longgun", wk)); good &= right
    print(f"{'PASS' if right else 'FAIL'} selftest hands on the rod: the card's READY with its other hand on the rod's line is {'two-handed; a hand 6 px off the line, a walk key and a move key are not' if right else 'NOT handled'}")
    # a render is judged against the skeleton its sheet was drawn from (the pack's sticks file), the card's where it states the key otherwise now
    was = {k: K.pose(card, cls, k) for k in ("CAST", "KNEEL")}; was["CAST"]["rod"] = 200.0; (tmp / "sticks_S.json").write_text(json.dumps({"skeletons": was}))
    got = V.as_drawn(card, cls, ["CAST", "KNEEL"], str(tmp / "sticks_S.json")); stated = copy.deepcopy(card)
    stated["classes"][cls].setdefault("skeleton_keys", {})["CAST"] = {"main": [30, 50], "other": [47, 8], "rod": 300}
    got2 = V.as_drawn(stated, cls, ["CAST", "KNEEL"], str(tmp / "sticks_S.json"))
    right = (got is not None and got[0]["CAST"]["rod"] == 200.0 and not got[1] and got2[0]["CAST"]["rod"] == 300.0 and len(got2[1]) == 1
             and V.as_drawn(card, cls, ["CAST"], str(tmp / "sticks_none.json")) is None); good &= right
    print(f"{'PASS' if right else 'FAIL'} selftest as drawn: a key is judged against {'its sheet\'s sticks file, and against the card where the card states it otherwise now (a NOTE)' if right else 'the WRONG skeleton'}")
    # a figure the game takes from an accepted fix is not counted on its old sheet; every other key still fails
    X.REPLACED.clear(); X.REPLACED.update({"CHANT_B": "fix.png"}); buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r1, r2, r3 = X.say(False, "CHANT_B", "x"), X.say(False, "ITEM", "x"), X.say(True, "CHANT_B", "x")
    X.REPLACED.clear(); lines = buf.getvalue().splitlines()
    right = (r1, r2, r3) == (True, False, True) and lines[0].startswith("NOTE CHANT_B") and lines[1].startswith("FAIL ITEM") and lines[2].startswith("PASS CHANT_B")
    right = right and X.replaced({"class": cls, "keys": ["CHANT_B"], "fix": {"sheet": "D"}}) == {} and X.replaced({"keys": ["CHANT_B"]}) == {} and X.replaced({"class": "no_such_class", "keys": ["CHANT_B"]}) == {}
    try:
        rec = yaml.safe_load((C.GEN / "hero_hw.yaml").read_text()); fx = [(n, r) for n, v in rec.items() for r in (v or {}).get("renders") or [] if r.get("fixes")]
    except OSError:
        fx = []
    if fx:                                                # a recipe row with a fix in this checkout: its keys are the replaced ones
        n, r = fx[0]; want = {k for f in r["fixes"] for k in f["keys"]}
        right = right and set(X.replaced({"class": n, "keys": list(r["layout"]["keys"])})) == want
    good &= right
    print(f"{'PASS' if right else 'FAIL'} selftest replaced figure: a failing line of a figure an accepted fix replaces is {'a NOTE; another key still fails' if right else 'NOT handled'}" + (f" ({fx[0][0]}: {', '.join(sorted(want))})" if fx else " (no recipe with a fix in this checkout)"))
    import fix as F                                       # ACCEPTANCE.md N1: a fix of separate poses for READY's hand only is refused
    for keys, why, want in ((["CAST"], "the rod is in the other hand than in READY", True), (["CHANT_B", "ITEM"], "the weapon changed hands when the hero cast", True),
                            (["CAST"], "the rod leans on the hip with no fist on it", False), (["ITEM"], "a third hand", False), (["MV_CUT_K1"], "the rod is in the other arm than on K2", False),
                            (["CAST"], "", False)):
        got = F.swap_only(keys, [why]); right = got == want; good &= right
        print(f"{'PASS' if right else 'FAIL'} selftest fix rule: {' '.join(keys)} \"{why}\" is {'refused' if got else 'allowed'}")
    return good
