"""prompt.py <class> <sheet> [--attach]   the prompts and playwright senders of one sheet (A | W | C | D | E) of a new class.

Reads the pair's card and the sheet's layout (guide.py is run first) and writes into $TF_WIP_DIR/packs/chatgpt-<class>/:
  PROMPT_<sheet>.md               the rod drawing (render 1): a new chat opened from the "game" project
  PROMPT_<sheet>_bare.md          the bare copy (render 2), same chat: every rod removed, fists closed
  PROMPT_<sheet>_rod_<group>.md   a copy of the rod drawing per further hold group of the card, same chat: only the rod
                                  changes (length, grip place; for longgun and bow how it is held). Sheets A, W and D:
                                  every group but the base group. Sheets C and E: a group gets a copy only when a row's
                                  move serves it and that row was drawn with another group; the other rows keep their rod
  js/<sheet>_draw.js, js/<sheet>_bare.js, js/<sheet>_rod_<group>.js
                                  one playwright call each (browser_run_code_unsafe): paste the images, send the text,
                                  wait for the image, save every variant as ~/Downloads/cgimg_<N>.png
A sender is written only when every image it attaches exists; sheets W, C, D and E attach sheet A's accepted bare copy
(out/A-bare.png), and without it the prompts are written, the drawing's sender is not, and the exit code is 1.
--attach: the copy senders open a new chat with out/<sheet>.png pasted ("the attached image"), for a drawing that was
picked or fixed after its own chat (spec 0.4).
"""
from __future__ import annotations

import base64
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import guide as G   # noqa: E402
import poses as P   # noqa: E402

MISSING: list[str] = []
COUNT = {3: "three", 4: "four", 6: "six", 9: "nine"}


def what(lay: dict, sheet: str) -> str:
    n = len(lay["keys"]); rows = len(lay["k_groups"])
    if sheet == "A":
        return "a nine-figure battle sheet (3 x 3 grid)"
    if sheet == "W":
        return "a four-figure WALK cycle (2 x 2 grid)"
    if sheet == "D":
        return "a four-figure action sheet (2 x 2 grid)"
    if rows == 1:
        return "a three-figure ATTACK, three moments left to right, in one row"
    return f"a {COUNT[n]}-figure ATTACK sheet (3 x {rows} grid: {COUNT[rows] if rows == 3 else 'two'} attacks, one per row, each row read left to right)"


def val(text, label: str) -> str:
    """A card line; a TODO line becomes a {placeholder} a person must fill."""
    if isinstance(text, str) and text.startswith("TODO"):
        MISSING.append(label); return "{" + label + "}"
    return str(text)


def place(lay: dict, key: str) -> str:
    cols = lay["canvas"][0] // C.SLOT; x, y = lay["newclass"]["slots"][key]
    col, row = x // C.SLOT, y // C.SLOT
    if cols == 2:
        return ["Top", "Bottom"][row] + "-" + ["left", "right"][col]
    if len(lay["k_groups"]) == 1:
        return f"Figure {col + 1} ({['left', 'middle', 'right'][col]})"
    return f"Row {row + 1}, figure {col + 1}"


def names(keys: list[str]) -> str:
    """Keys in words; a move's three keys are named once, as its attack."""
    out = []
    for k in keys:
        m = re.fullmatch(r"MV_(.+)_K[123]", k)
        out.append(f"the attack {m.group(1).replace('_', ' ')}" if m else k.replace("_", " "))
    return ", ".join(dict.fromkeys(out))


def grip_words(g: str, frac: float, tip: str = "cyan") -> str:
    """How a group's rod is held (plan 3)."""
    return _grip(g, frac).replace("cyan tip", f"{tip} tip")


def _grip(g: str, frac: float) -> str:
    if g == "pole":
        return "The fist is NOT at the end of the rod: it holds the rod one third of the way up from its butt end, so one third of the rod shows behind the fist and two thirds, with the cyan tip, beyond it."
    if g == "heavy":
        return "It is gripped in BOTH hands, close together near its butt end: about a fifth of the rod shows behind the lower fist; the long part and the cyan tip are beyond the upper fist."
    if g == "longgun":
        return "It is held at the shoulder in BOTH hands and kept level: the butt end rests against the shoulder, the rear fist closes round the rod about a third of the way along from the butt, the front hand supports it from below near its middle, and the cyan tip points at the enemy."
    if g == "bow":
        return ("It stands UPRIGHT, gripped at its MIDDLE by one fist, the bow hand, held out in front: half of the rod shows above the fist and half below it; the cyan tip is the top end. "
                "The OTHER hand is the string hand: unless a figure says otherwise it rests at the chest; at full draw it is drawn back to the cheek, and at the release it is open beside the cheek. NO string and NO arrow are drawn in any figure.")
    if g == "object":
        return "It is a short rod lying along the long side of the object's place: one hand holds it at its MIDDLE, so half shows on each side of the fist."
    if g == "float":
        return "NO hand touches it: it hovers in the air just in front of the hero's open hands, a few pixels clear of every finger, with nothing joining it to the body."
    if g == "mount":
        return "It lies along the top of the forearm, from near the elbow to past the knuckles, where the cyan tip is; no fingers close round it."
    return f"The fist holds it near its butt end: only a short stub (about {round(100 * frac)} % of the rod) shows behind the fist; the long part and the cyan tip are on the other side."


def rod_words(c: dict, lay: dict, std: float) -> str:
    """THE ROD: its look, and each hold group on this sheet with its stated length and fist place (decision N4)."""
    dims = C.rod_dims(); figs = lay["newclass"]["figures"]
    used = [t for t in C.GROUPS if any(f.get("rod") == t for f in figs.values())]
    held = any(t not in C.NO_FIST for t in used)
    out = [f"Wherever a figure below {'holds' if held else 'has'} the rod, it is a perfectly straight, flat pure green (#00FF00) rod about 3 pixels thick, one flat colour, with no outline, shading or highlight. The last 3 pixels at its TIP end are pure cyan (#00FFFF); the rest is green. "
           "It is a plain marker, not a weapon: no blade, guard, head or decoration. " + ("The fingers are drawn OVER the rod, so it passes through the closed fist and shows on both sides of it. A rod is never bent and never changes hands inside one row. " if held else "A rod is never bent. ")
           + "Pure green and pure cyan appear nowhere else in the image."]
    for t in used:
        L, frac = dims[t]; pct = round(100 * L / std); px = round(L * C.S)
        keys = [k for k in lay["keys"] if figs[k].get("rod") == t]
        who = "Every green rod in this image" if len(used) == 1 else "The green rod of " + names(keys)
        seen = "" if not all(figs[k].get("guide_rod", True) for k in keys) else ", as the rods of image 2"
        out.append(f"- {who} stands for {C.group_name(c, t)} and is the same length: about {pct} % of the standing hero's height (about {px} pixels in an image the size of image 2){seen}. {grip_words(t, frac)}")
    two = [k for k in lay["keys"] if figs[k].get("rod2")]
    if two:
        sr = lay["newclass"]["second_rod"]; n1, n2 = sr.get("names", ["orange", "blue"]); g2 = sorted({figs[k]["rod2"] for k in two}, key=C.GROUPS.index)
        out.append(f"- A SECOND ROD, in the hero's other hand, in " + ("every figure that holds a rod" if len(two) == sum(1 for k in lay["keys"] if figs[k].get("rod")) else names(two))
                   + f": the same kind of plain straight marker, about 3 pixels thick, but flat pure {n1.upper()} ({sr['shaft']}) with its last 3 pixels at the TIP end pure {n2.upper()} ({sr['tip']}). Image 2 does not show it. "
                   f"One hand holds the green rod and the other hand holds the {n1} rod; they never share a hand, never touch or cross each other's fists, and never swap hands. Pure {n1} and pure {n2} appear nowhere else in the image. "
                   + " ".join(f"The {n1} rod{'' if len(g2) == 1 else ' of ' + names([k for k in two if figs[k]['rod2'] == g])} stands for {C.group_name(c, g)}: about {round(100 * dims[g][0] / std)} % of the standing hero's height (about {round(dims[g][0] * C.S)} pixels). {grip_words(g, dims[g][1], n2)}" for g in g2))
    for p in c.get("props_painted") or []:
        if p.get("rod_rule"):
            out.append("- " + p["rod_rule"])
    out += ["- " + n for n in c.get("rod_notes") or []]
    return "\n".join(out)


def hand_rule(c: dict, lay: dict, keys: list[str]) -> str:
    if c.get("hand_rule"):
        return c["hand_rule"]
    figs = lay["newclass"]["figures"]
    held = {k: figs[k]["hand"] for k in keys if figs[k].get("rod") and figs[k].get("hand") in ("LEFT", "RIGHT")}
    if not held:
        return ""
    main = max(("LEFT", "RIGHT"), key=lambda s: list(held.values()).count(s)); other = "RIGHT" if main == "LEFT" else "LEFT"
    ex = [k.replace("_", " ") for k, h in held.items() if h != main]
    return (f"The rod is in the {main}-side hand in every figure that holds it in one hand" + (f", except {', '.join(ex)}, where it is in the {other}-side hand as image 2 shows" if ex else "")
            + "." + ("" if any(figs[k].get("rod2") for k in keys) else f" The {other}-side hand holds no rod there."))


def second_names(lay: dict) -> tuple[str, str]:
    n = (lay["newclass"].get("second_rod") or {}).get("names") or ["orange", "blue"]
    return n[0], n[1]


STEP = {"1": "WIND-UP", "2": "CONTACT", "3": "FOLLOW-THROUGH"}


def both_hands(m: dict) -> bool:
    g = [x for x in C.lst(m.get("groups"), C.GROUPS) if x != "fist"]
    return m.get("hands") == "both" or (m.get("hands") is None and bool(g) and all(x in C.TWO_HANDS for x in g))


def figure(c: dict, lay: dict, key: str, redraw: bool) -> str:
    f = lay["newclass"]["figures"][key]; m = C.move_of(c, key)
    name = P.WALK_NAMES.get(key) or (f"{m['id'].replace('_', ' ').upper()}, {STEP[key[-1]]}" if m else key.replace("_", " "))
    over = (c.get("pose_overrides") or {}).get(key)
    head = f"- {place(lay, key)}, {name}: "
    if redraw and f["source"].startswith("drawing:") and not over:
        t = head + "the same figure as in the same place of image 2, redrawn as this hero: the same pose, the same limbs, the same rod in the same hand at the same length and angle" + ("" if f.get("rod") else " (no rod in this figure)") + "."
        if key == "READY" and c.get("personality", {}).get("READY"):
            t += " " + val(c["personality"]["READY"], "personality.READY: how this hero stands ready")
        return t
    prop = next((p for p in c.get("props_painted") or [] if p.get("walk")), None)
    if m:
        body = val(m.get(f"k{key[-1]}"), f"moves.{m['id']}.k{key[-1]}: the pose in words").rstrip(". ")
        if not f.get("rod"):
            body += ". NO rod in this figure" + ("" if C.row_group(c, m) is None else ": the hand that held it is empty")
    elif key in P.WALK:
        body = P.WALK[key][0] if prop or f.get("rod2") or f.get("rod") in C.NO_FIST else ". ".join(P.WALK[key])
    else:
        body = over or P.BODY[key]
    t = head + body + "."
    if c.get("hand_rule") or key in P.WALK or f.get("rod") in C.NO_FIST or f["grip"] == "drop":
        pass                                    # the hand is named once for the sheet, or no hand is on the rod
    elif m and f.get("rod") and m.get("place") in ("float", "mount"):
        pass                                    # no hand on the rod: THE ROD says where it is
    elif m and f.get("rod"):
        t += " Both fists are on the rod." if both_hands(m) else f" The rod is in the {f.get('hand') if f.get('hand') in ('LEFT', 'RIGHT') else c['rod_hand']}-side hand."
    elif over and f.get("rod"):
        t += f" The rod is in the {c['rod_hand']}-side hand."
    elif f.get("rod") and f["grip"] == "two_hand":
        t += f" Both fists on the rod, the lower fist {f['fist']}; the rod points {f['points']}, as image 2."
    elif f.get("rod") and f["grip"] != "drop":
        t += f" The rod is in the {f['hand']}-side hand, the fist {f['fist']}; the rod points {f['points']}, as image 2."
    if c.get("hand_rule") and f.get("rod") and f.get("guide_rod", True) and not m and not over and f["grip"] not in ("drop", "two_hand") and key not in P.WALK:
        t += f" The rod fist is {f['fist']}; the rod points {f['points']}, as image 2."
    if over and not m:
        t += " This figure differs from image 2's figure in the same place: keep that figure's place and size, and follow this description for the pose."
    if f.get("rod2") and key not in P.WALK and f["grip"] != "drop" and not (over and not m):
        t += f" The other hand holds the {second_names(lay)[0]} rod."
    if key == "READY" and not over:
        t += " " + val(c["personality"]["READY"], "personality.READY: how this hero stands ready")
    keep = c["signature_weapon"].get("keep_on") or []
    if key in keep:
        t += f" In this figure the hero also carries the painted {val(c['signature_weapon']['what'], 'signature_weapon.what')} of image 1 as a prop, away from the rod hand."
    return t


def move_row(c: dict, lay: dict, row: list[str], redraw: bool) -> str:
    """The header of an attack row: which move, how image 2 is to be read for it, and the hand."""
    figs = lay["newclass"]["figures"]; m = C.move_of(c, row[0]); where = place(lay, row[0]).split(",")[0]
    where = "This row" if len(lay["k_groups"]) == 1 else where
    t = f"{where} is the attack {m['id'].replace('_', ' ').upper()}, three moments left to right: the wind-up, the contact and the follow-through."
    if redraw and all(figs[k]["source"].startswith("drawing:") for k in row):
        return t
    if all(figs[k].get("seed") for k in row):
        t += " Image 2's three figures in this row give the stance, the size and the feet to start from; the three descriptions below are the poses to draw, and where a description differs from image 2 the description wins."
    else:
        t += " Image 2 shows a plain standing figure in each of these three places ONLY to mark the place and the size: do NOT copy its pose. Draw the three poses described below, each a different drawing."
    if not any(figs[k].get("guide_rod", True) for k in row) and figs[row[0]].get("rod"):
        t += " Image 2 shows no rod in this row: place the rod as the descriptions and THE ROD say."
    if not any(figs[k].get("rod") for k in row):
        return t + " NO rod in this row: both hands are empty in all three figures."
    if m.get("place") in ("float", "mount"):
        return t
    if c.get("hand_rule"):
        return t + " " + (c["hand_rule"] if row == lay["k_groups"][0] else "The rod is in the same hand as in row 1.")
    if both_hands(m):
        return t + " Both fists stay on the rod in all three figures, the same fist nearer the tip throughout."
    two = f" The other hand holds the {second_names(lay)[0]} rod in all three figures." if figs[row[0]].get("rod2") else ""
    return t + " " + (hand_rule(c, lay, row) or f"The rod is in the {c['rod_hand']}-side hand in all three figures.") + two + " Follow the arm that holds the rod back to its shoulder: it is the same shoulder in all three figures, even where the arms cross in front of the body."


def character(card: dict, cls: str) -> str:
    c = card["classes"][cls]
    outfit = [val(x, "outfit: one line per part with its hex colours") for x in c["outfit"]]
    cols = [x for x in c["palette"] if x["hue"] != "outline" and x["px"] >= 10]
    outline = next((x["hex"] for x in c["palette"] if x["hue"] == "outline"), None) or min(c["palette"], key=lambda x: sum(C.hex_rgb(x["hex"])))["hex"]   # else the darkest colour
    cols = [x for x in cols if x["hex"] != outline]
    sig = c["signature_weapon"]; keep = sig.get("keep_on") or []
    lines = [f"Draw my {c['name'].upper()} ({val(c['age'], 'age and build')}) exactly as in image 1, in every figure. Check each item:", ""]
    lines += [x if x.startswith(("- ", "{")) else "- " + x for x in outfit]
    lines.append("- The hero's colours, all of them: " + ", ".join(x["hex"] for x in cols) + ".")
    lines.append(f"- Outline: a 1-pixel near-black outline ({outline}) round every shape, as in image 1.")
    for p in c.get("props_painted") or []:
        where = "in every figure" if p["keys"] == "all" else "in " + ", ".join(k.replace("_", " ") for k in p["keys"])
        lines.append(f"- {p['prop'].rstrip('.')}. It is part of the hero, drawn {where}, and is never in the rod hand.")
    what = val(sig["what"], "signature_weapon.what: the weapon painted on the pair sheet")
    lines.append(f"- The weapon painted in image 1 ({what}) is " + ("NOT drawn in any figure: my game draws the equipped weapon over the rod." if not keep
                 else "drawn only where a figure below says so; everywhere else it is left out."))
    if c["role"] == "promoted":
        lines.append("- Promoted class: " + val(c["changes"], "changes: what the promoted class changes beyond the outfit"))
    lines.append("- Use only these colours, plus the rod's marker colours. No new colours, gradients, glows or soft shading.")
    return "\n".join(lines)


def drawing(card: dict, cls: str, sheet: str, lay: dict) -> tuple[str, list[tuple[str, str]]]:
    c = card["classes"][cls]; base = card["pair"]; noun = c["name"].upper(); pk = C.pack(cls)
    figs = lay["newclass"]["figures"]; keys = lay["keys"]
    src = {figs[k]["source"].split(":")[0] for k in keys}
    redraw = c["role"] == "promoted" and "drawing" in src
    models = sorted({figs[k]["source"].split(":")[1] for k in keys if figs[k]["source"].startswith("model:")})
    std = C.atlas(c["model"])[0]["native_heights"]["ready"]
    files = [("look.png", str(pk / "look.png")), (f"guide_{sheet}.png", str(pk / f"guide_{sheet}.png"))]
    imgs = [f"1. `look.png`, THE CHARACTER: my {noun} in seven poses, enlarged. It is the only authority for how the hero looks: identity, outfit and colours. Ignore the weapon painted in it."]
    who = " and ".join(P.WHO[m] for m in models)
    sr2 = any(figs[k].get("rod2") for k in keys)
    own = next((p for p in c.get("props_painted") or [] if p.get("model_shield")), None)
    shield = "" if not set(models) & P.SHIELD else (
        f" That character carries a small shield: my hero carries {own.get('name', 'its own shield')} (described below) on that SAME arm in its place, never image 2's shield." if own
        else " That character carries a shield: my hero has NO shield, and where its shield arm is, my hero's arm is in the same place ending in an empty closed fist"
             + (", or holding the second rod where this prompt gives the figure one." if sr2 else "."))
    copy = "Copy from it ONLY the layout, where each figure stands, the body positions, the arms, the legs, the feet, the lean, which hand holds the green rod and how the rod points. Copy NOTHING of its look: not its hair, face, clothes, armour or colours."
    if redraw and not models:
        bn = card["classes"][base]["name"].upper()
        imgs.append(f"2. `guide_{sheet}.png`, THE SHEET TO REDRAW: my {bn}, the same person before promotion, already drawn on this sheet with the rods. Redraw the SAME figures in the SAME places and the SAME poses, each rod in the same hand at the same length and angle, as my {noun}: only the look changes, to image 1's.")
    elif redraw:
        bn = card["classes"][base]["name"].upper()
        rows = [", ".join(k.replace("_", " ") for k in keys if figs[k]["source"].startswith(p)) for p in ("drawing:", "model:")]
        imgs.append(f"2. `guide_{sheet}.png`, THE POSES, from two sources. {rows[0]}: my {bn}, the same person before promotion, already drawn: redraw these figures in the same places and poses, each rod as drawn, as my {noun}. {rows[1]}: a DIFFERENT character ({who}). {copy}{shield}")
    else:
        norods = not any(figs[k].get("guide_rod", True) and figs[k].get("rod") and figs[k]["grip"] != "drop" for k in keys)
        if norods:
            copy = copy.replace(", which hand holds the green rod and how the rod points", "") + " It shows no held rod: place each rod as THE ROD and the figures below say."
        imgs.append(f"2. `guide_{sheet}.png`, THE POSES: this sheet already finished for a DIFFERENT character ({who}){'' if norods else ', with the green rods in place'}. {copy}{shield}")
    if sheet == "W":
        files.append(("skeleton.png", str(C.SKEL / "walk_near.png")))
        imgs.append(f"{len(files)}. `skeleton.png`, THE SKELETON: a grey stick mannequin in the same four moments. Copy from it ONLY the joints of each figure: where each hip, knee, ankle, shoulder, elbow and fist is. Its light and dark limbs only label its two sides; do NOT colour the hero's legs or arms that way. Ignore the staff it holds and its labels.")
    if sheet != "A":
        files.append(("sheetA_bare.png", str(pk / "out" / "A-bare.png")))
        imgs.append(f"{len(files)}. `sheetA_bare.png`, MY {noun} IN THIS VIEW: the hero already drawn in this style, without a rod. Use it for the angle, the size and how the outfit looks from this side.")
    wh = what(lay, sheet)
    if sheet == "W":
        f0 = figs["WALK_A"]; prop = next((p for p in c.get("props_painted") or [] if p.get("walk")), None)
        hover = f0.get("rod") in C.NO_FIST
        hand = c.get("hand_rule") or f"The rod is carried in the {f0.get('hand', c['rod_hand'])}-side hand."
        other = (f"The other hand carries the {second_names(lay)[0]} rod the same way: low, pointing forward and down, at the same angle in all four figures." if sr2
                 else prop["walk"] if prop else "The other hand holds nothing: a closed fist that swings opposite to the legs.")
        arms = P.WALK_ARMS_FLOAT if hover else P.WALK_ARMS_DUAL if sr2 else P.WALK_ARMS_PROP.format(name=prop.get("name", "the prop"), walk=prop["walk"]) if prop else P.WALK_ARMS
        check = P.WALK_CHECK_FLOAT if hover else P.WALK_CHECK_DUAL if sr2 else P.WALK_CHECK_PROP.format(name=prop.get("name", "the prop")) if prop else P.WALK_CHECK
        figtext = (f"THE FOUR FIGURES of a walk cycle in a 2 x 2 grid, at the places of image 2 (top-left CONTACT 1, top-right PASS 1, bottom-left CONTACT 2, bottom-right PASS 2). Image 2 shows the places and the size; the legs and arms below are what to draw, figure by figure.\n\n"
                   f"- In all four the hero walks toward the LEFT. {val(c['personality']['walk'], 'personality.walk: how this hero walks')}\n"
                   + ("- No hand touches the rod: it hovers upright just ahead of the chest, at the same place and the same angle in all four figures. Both hands are open and empty, held forward at waist height with the palms toward the rod.\n" if hover else
                      f"- {hand} The rod fist is {f0.get('fist', 'at waist height')}, the rod pointing {f0.get('points', 'to the lower left')}, and it stays in that hand, at the same angle, in all four figures. Follow the rod arm from the hand back to its shoulder: it is the same shoulder in every figure. {other}\n") +
                   f"- {P.WALK_LEGS}\n" + "\n".join(figure(c, lay, k, False) for k in keys) + f"\n- {arms}\n- {P.WALK_HEM}\n\n{check}")
    else:
        parts = [f"THE {len(keys)} FIGURES, in reading order. " + ("Each figure is the one in the same place of image 2." if redraw and not models else "Each figure stands in the same place as image 2's figure." if sheet in C.ATTACK_SHEETS else "Copy each figure's body, legs, feet, lean and arms from the same place in image 2.")]
        for row in lay["k_groups"]:
            if C.is_move_key(row[0]):
                parts.append(move_row(c, lay, row, redraw))
            elif row[0] in C.A_KEYS[:1] + C.ACTION_KEYS[:1]:
                parts.append(hand_rule(c, lay, [k for k in keys if not C.is_move_key(k)]))
            parts.append("\n".join(figure(c, lay, k, redraw) for k in row))
        figtext = "\n\n".join(p for p in parts if p)
    n = len(files); words = {2: "Two", 3: "Three", 4: "Four"}[n]
    t = f"""I am making sprites for a 16-bit pixel-art RPG. Draw ONE image: {wh} of my {noun}. In place of a weapon the hero holds a plain marker ROD (described below): my game draws the equipped weapon over the rod later. {words} images are attached, numbered 1 to {n} in the order of their file names below; read every rule before drawing.

ATTACHED IMAGES

""" + "\n".join(imgs) + f"""

THE CHARACTER, WHICH MUST NOT CHANGE

{character(card, cls)}

THE STYLE, WHICH MUST NOT CHANGE

- Crisp hand-placed pixel art at the SAME pixel size as image 1: every art pixel a clean square block of one colour, no anti-aliasing, no blur, no painterly shading, no noise.
- Light from the upper left: highlights upper-left, shade lower-right.
- Facing LEFT (toward the left edge), body turned a little toward the viewer, as in image 2.
- The same proportions as image 1: about 5 heads tall, a big head, a sturdy body. Every figure the same size as the figures of image 2.

"LEFT-side" always means the hand, arm, leg or foot nearer the LEFT edge of the image; "RIGHT-side" the one nearer the RIGHT edge.

THE LAYOUT

{wh[0].upper() + wh[1:]}, each figure exactly where it stands in image 2, the same size, every foot on its own row's ground line.

THE ROD

{rod_words(c, lay, std)}

{figtext}

ANATOMY CHECK (do this for every figure before you finish)

- Exactly two arms, each coming out of its own shoulder; exactly two hands; exactly two legs and two feet, both visible.
- The rod is where this prompt says for that figure (in the hand or hands it names, or hovering where it says), at the stated length, with its cyan tip at the far end; a figure this prompt gives no rod has none.{"" if not sr2 else chr(10) + f"- Where a figure holds two rods, count them: one green rod with a cyan tip and one {second_names(lay)[0]} rod with a {second_names(lay)[1]} tip, one in each hand."}
- Every outfit part matches image 1 and the colour list above.
- Every figure is a different drawing; none is a copy of another.

BACKGROUND AND OUTPUT

A flat pure magenta (#FF00FF) background filling the whole image, the same width-to-height shape as image 2. No text, labels, numbers, box lines, grid lines, ground line, shadows, motion lines, dust or effects: only the figures and their rods on plain magenta.
"""
    return t, files


def bare(lay: dict, src: str) -> str:
    sr = lay["newclass"].get("second_rod") if any(f.get("rod2") for f in lay["newclass"]["figures"].values()) else None
    t = P.BARE.format(src=src, second=f" and the whole {second_names(lay)[0]} shaft and its {second_names(lay)[1]} tip" if sr else ""); extra = []
    if "ITEM" in lay["keys"]:
        extra.append(P.BARE_ITEM)
    if {"CAST", "CHANT_B", "OFFHAND"} & set(lay["keys"]):
        extra.append(P.BARE_CAST)
    rods = {f.get("rod") for f in lay["newclass"]["figures"].values() if f.get("rod")}
    if rods and rods <= C.NO_FIST:
        extra.insert(0, "no hand held a rod in this image, so no hand changes: every open hand stays OPEN exactly as drawn, and nothing is closed into a fist.")
    if extra:
        t += "\n\nMost important: " + " Also: ".join(extra)
    return t + "\n"


def copy_groups(lay: dict) -> list[str]:
    """The hold groups this sheet needs a copy for, in the groups' order."""
    figs = lay["newclass"]["figures"]
    return [g for g in C.GROUPS if any(g in (f.get("copies") or []) for f in figs.values())]


def group_copy(c: dict, lay: dict, g: str, src: str, std: float) -> str:
    """A further hold group (spec 0.3, plan 5.3): the same hand and angle, only the rod changes; on an attack sheet
    only in the rows whose move serves the group."""
    dims = C.rod_dims(); L, frac = dims[g]; figs = lay["newclass"]["figures"]
    holders = [k for k in lay["keys"] if figs[k].get("rod")]
    change = [k for k in holders if g in (figs[k].get("copies") or [])]; keep = [k for k in holders if k not in change]
    rows = lambda ks: sorted({place(lay, k).split(",")[0] for k in ks})      # noqa: E731
    was = sorted({figs[k]["rod"] for k in change}, key=C.GROUPS.index)
    ratio = f"about {L / dims[was[0]][0]:.2f} times the rod in the drawing: " if len(was) == 1 else ""
    if keep:
        mv = lambda ks: ", ".join(dict.fromkeys(C.move_of(c, k)["id"].replace("_", " ").upper() for k in ks))   # noqa: E731
        scope = (f"the rod of the three figures of {' and '.join(rows(change))} (the attack {mv(change)})" if len(lay["k_groups"]) > 1 else "the rod") \
            if all(C.is_move_key(k) for k in change) else "the rod of " + names(change)
        kept = (f" The rods of {' and '.join(rows(keep))} (the attack {mv(keep)}) are NOT changed: that attack is not played with this weapon, so its three figures stay exactly as they are, rods included." if all(C.is_move_key(k) for k in keep)
                else f" The rods of {names(keep)} are NOT changed.")
        which, every = f"In each of those figures", f"Every changed rod is the same length."
    else:
        scope, kept, which, every = "every green rod", "", "In every figure that holds a rod", "Every green rod in the image is the same length."
    if g in ("longgun", "bow", "float", "mount", "object"):
        how = (f"{which}, the green rod is redrawn to stand for {C.group_name(c, g)}: about {round(100 * L / std)} % of the standing hero's height. {grip_words(g, frac)} "
               "Move only the rod and, where the new hold needs it, the forearms and hands that hold it; the head, the body, the legs, the feet and the outfit do not change.")
        one = "the rod and how it is held"
    else:
        how = (f"{which}, redraw the rod along the same line, at the same angle, through the same fist, which does not move. Its new length is {ratio}about {round(100 * L / std)} % of the standing hero's height. "
               f"{grip_words(g, frac)} The cyan tip stays on the side where it already is.")
        one = "the length of the rod" if keep else "the length of every rod"
    second = f" The {second_names(lay)[0]} rod with the {second_names(lay)[1]} tip, in the other hand, is NOT changed in any figure." if any(figs[k].get("rod2") for k in holders) else ""
    return f"""Make a copy of {src} with ONE change only: {one}. This copy is a placeholder for my game: a weapon will be drawn over each rod later by code, and this copy's rod stands for {C.group_name(c, g)}. The change applies to {scope}.{kept}{second}

{how} The rod stays perfectly straight, flat pure green (#00FF00), about 3 pixels thick, with no outline, shading or highlight; ONLY the last 3 pixels at its TIP end are pure cyan (#00FFFF). {every}

Where the new rod is shorter, fill in what the old rod covered (the body, the clothes, or flat magenta); no green or cyan may remain where the old rod was. Where it is longer, it runs on along the same line.

A rod lying on the ground (not held) changes to the same new length about its middle, along the same line, with NO hand or fist drawn on it. A figure that holds no rod stays without one.

The rod stays in exactly the same hand or hands in each figure. The fingers stay drawn OVER the rod, so the rod passes through the fist and shows on both sides of it. Do not move it to the other hand, do not bend it.

Change nothing else, pixel for pixel: the same figures in the same places and at the same size, the same poses, the same colours, the same flat pure magenta (#FF00FF) background, no text or lines. Output the image at the same size as the drawing.
"""


# ---------------------------------------------------------------- senders (cg_classes.SEND + mkjob.py's wait and save)
SEND = """async (page) => { const p = page.context().pages().find(x=>x.url().includes('chatgpt.com'));
if (!p) return 'no chatgpt tab';
%(nav)s
const items = %(items)s;
if (items.length) { await p.evaluate(async (items) => { const dt = new DataTransfer();
 for (const it of items) { const bin = atob(it.b64); const u = new Uint8Array(bin.length); for (let i=0;i<bin.length;i++) u[i]=bin.charCodeAt(i); dt.items.add(new File([u], it.name, {type: it.type})); }
 const tb = document.querySelector('#prompt-textarea, [contenteditable=true]'); tb.focus();
 tb.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true})); }, items);
 await p.waitForTimeout(9000); }
await p.evaluate((t)=>{ const e=document.querySelector('#prompt-textarea, [contenteditable=true]'); e.focus(); document.execCommand('selectAll'); document.execCommand('delete'); document.execCommand('insertText', false, t); }, %(text)s);
await p.waitForTimeout(2500);
await p.locator('button[data-testid="send-button"], button[aria-label="Send"]').first().click();
await p.waitForTimeout(4000); await p.evaluate(()=>{document.title='ChatGPT (sent)'}); return 'sent %(name)s'; }"""
NAV = f"await p.goto('{C.PROJECT_URL}', {{waitUntil: 'domcontentloaded'}}); await p.waitForTimeout(6000);"
WAIT = """async (page) => { const p = page.context().pages().find(x=>x.url().includes('chatgpt.com'));
 const cnt = () => p.evaluate(() => [...document.querySelectorAll('main img[alt^="Generated image"]')].filter(i=>i.naturalWidth>300 && i.complete).length);
 const base = await cnt(); await p.waitForTimeout(15000);
 for (let i=0;i<26;i++){ await p.waitForTimeout(10000);
  const busy = await p.evaluate(()=>!!document.querySelector('button[aria-label*="Stop"], button[data-testid="stop-button"]'));
  const n = await cnt();
  const t = await p.evaluate(()=>(document.querySelector('main')||document.body).innerText.slice(-700));
  if (/guardrails|violate|limit reached|usage limit|try again later|reached your|too many requests/i.test(t)) return {n, stop:true, msg:t.slice(-400)};
  if (n>base && !busy) { await p.waitForTimeout(12000); return {n, url:p.url()}; }
  if (!busy && i>5 && n==base) return {n, stop:true, msg:t.slice(-400), url:p.url()}; }
 return {n:'timeout', stop:true, url:p.url()}; }"""


def sender(out, name: str, text: str, files: list[tuple[str, str]], new_chat: bool) -> bool:
    gone = [p for _, p in files if not os.path.exists(p)]
    if gone:
        print(f"  sender {out.name} NOT written: missing {', '.join(gone)}")
        if out.exists():
            out.unlink()      # a sender of an earlier run must not be sent with the wrong images
        return False
    items = [{"name": n, "type": "image/png", "b64": base64.b64encode(open(p, "rb").read()).decode()} for n, p in files]
    send = SEND % dict(nav=NAV if new_chat else "", items=json.dumps(items), text=json.dumps(text), name=name)
    save = (C.HERE.parent / "classes/js/save_imgs.js").read_text().strip()
    out.write_text(f"async (page) => {{ const a = await ({send})(page); if (a === 'no chatgpt tab') return {{a}};\n const b = await ({WAIT})(page);\n"
                   f" if (b.stop) return {{a, b}}; const c = await ({save})(page); return {{a, b, c}}; }}\n")
    print(f"  sender {out}")
    return True


def build(cls: str, sheet: str, attach: bool = False) -> bool:
    card, base = C.load_card(cls); c = card["classes"][cls]; pk = C.pack(cls, mkdir=True)
    if not C.classes()[cls].get("copyOf"):
        raise SystemExit(f"{cls} is a classic class: its pack is not written by this tool")
    lay = G.build(cls, sheet)                 # always from the card as it is now (and a promoted class's from its base's newest drawing)
    (pk / "js").mkdir(exist_ok=True); (pk / "out").mkdir(exist_ok=True); MISSING.clear()
    std = C.atlas(c["model"])[0]["native_heights"]["ready"]
    text, files = drawing(card, cls, sheet, lay)
    (pk / f"PROMPT_{sheet}.md").write_text(text)
    print(f"{cls} {sheet}: {pk / f'PROMPT_{sheet}.md'} ({len(text.split())} words, {len(files)} images)")
    ok = sender(pk / "js" / f"{sheet}_draw.js", f"{cls} {sheet}", text, files, True)
    src = "the attached image" if attach else "the image you just drew"
    pick = [(f"{sheet}.png", str(pk / "out" / f"{sheet}.png"))] if attach else []
    b = bare(lay, src); (pk / f"PROMPT_{sheet}_bare.md").write_text(b)
    ok &= sender(pk / "js" / f"{sheet}_bare.js", f"{cls} {sheet} bare", b, pick, attach)
    src = "the attached image" if attach else "the FIRST image you drew in this chat (the sheet with the green rods)"
    groups = copy_groups(lay)
    for old in list(pk.glob(f"PROMPT_{sheet}_rod_*.md")) + list((pk / "js").glob(f"{sheet}_rod_*.js")):
        if old.stem.split("_rod_")[1] not in groups:
            old.unlink(); print(f"  removed {old.name} (not a copy of this card)")
    for g in groups:
        r = group_copy(c, lay, g, src, std); (pk / f"PROMPT_{sheet}_rod_{g}.md").write_text(r)
        ok &= sender(pk / "js" / f"{sheet}_rod_{g}.js", f"{cls} {sheet} rod {g}", r, pick, attach)
    print(f"  group copies of this sheet: {', '.join(groups) or 'none'}")
    figs = lay["newclass"]["figures"]
    bkeys = C.key_sheet(C.sheet_plan(card["classes"][base]))
    if c["role"] == "promoted" and any(k in bkeys and figs[k]["source"].startswith("model:") and k not in (c.get("own_pose") or []) for k in lay["keys"]):
        print(f"  WARNING decision N2: {base}'s accepted drawing is not in its pack yet, so this prompt copies the poses of a classic model. Accept {base}'s sheet, then run prompt.py again for the 'same figures, redrawn' form.")
    for m in dict.fromkeys(MISSING):
        print(f"  TODO in the card -> placeholder {{{m}}}")
    if not (pk / "js" / f"{sheet}_draw.js").exists() and not attach:      # no drawing chat: its follow-ups cannot be sent
        for f in (pk / "js").glob(f"{sheet}_*.js"):
            f.unlink()
    if not ok:
        need = [p for _, p in files + pick if not os.path.exists(p)]
        print(f"FAIL {cls} {sheet}: the prompts are written, but a sender is not: missing {', '.join(need)}."
              + (f" Sheet {sheet} attaches sheet A's accepted bare copy: file it as {pk / 'out' / 'A-bare.png'} (checks.py bare passes), then run this command again." if any(p.endswith("A-bare.png") for p in need) else ""))
    return ok


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--attach"]
    if len(a) != 2:
        raise SystemExit(__doc__)
    sys.exit(0 if build(a[0], a[1], "--attach" in sys.argv) else 1)
