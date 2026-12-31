"""prompt.py <class> <sheet> [--attach | --same-chat] [--as <name>] [--force] [--via gemini] [--copies] [--both]   the prompts and playwright senders of one sheet
(A | W | C | D | E | F | G) of a new class. [--request <job>]: see below.

Reads the pair's card and the sheet's layout (guide.py is run first) and writes into $TF_WIP_DIR/packs/chatgpt-<class>/:
  PROMPT_<sheet>.md               the rod drawing (render 1): a new chat opened from the "game" project
  PROMPT_<sheet>_bare.md          the bare copy (render 2), same chat: every rod removed, fists closed
  A sheet costs TWO images, the drawing and its bare copy (the user's ruling of 2026-12-21: the game places a weapon
  from the one base rod by a per-family rule; on sheets C, E, F and G each move's row keeps its own rod and no copy is made),
  plus, on sheets A, W and D only, a copy for `pole` when the class's families include staff and its base group is not
  pole, and for `longgun` when its base group is not longgun (copies.kept_groups). --copies writes every group's copy:
  PROMPT_<sheet>_rod_<group>.md   a copy of the rod drawing per further hold group of the card, same chat: only the rod
                                  changes (length, grip place; for longgun and bow how it is held). Sheets A, W and D:
                                  every group but the base group. Sheets C and E: a group gets a copy only when a row's
                                  move serves it and that row was drawn with another group; the other rows keep their rod
  js/<sheet>_draw.js, js/<sheet>_bare.js, js/<sheet>_rod_<group>.js (the kept copies)
                                  one playwright call each (browser_run_code_unsafe): paste the images, send the text,
                                  wait for the image, save every variant as ~/Downloads/cgimg_<N>.png
A sheet on which no figure holds a rod (sheets A, W and D of a class with no rest rod, `base_group: fist`: the jester
pair; a sheet of bare-hand moves only) costs ONE image: there is nothing to remove, so no bare copy and no group copy is
written, and the drawing out/<sheet>.png is its own bare copy (README.md "A class with no rest rod").
A sender is written only when every image it attaches exists; sheets W, C, D, E, F and G attach sheet A's accepted bare copy
(out/A-bare.png; out/A.png where sheet A holds no rod), and without it the prompts are written, the drawing's sender is
not, and the exit code is 1.
--attach: the copy senders open a new chat with out/<sheet>.png pasted ("the attached image"), for a drawing that was
picked or fixed after its own chat (spec 0.4). With --via gemini this form is the DEFAULT, no flag needed: a follow-up
in the drawing's own chat fails on Gemini ("unavailable in this turn", RA-I-307). Before out/<sheet>.png is filed the
copy prompts are written and the copy senders wait (run the command again once the drawing is accepted).
--same-chat (with --via gemini): the copy senders as follow-ups in the drawing's own chat, for a class whose drawn
figure Gemini refuses as an attachment (REFUSALS.md).
--as <name>: every file is named <name> in place of the sheet's letter (PROMPT_<name>.md, js/<name>_draw.js; the
renders are filed as out/<name>.png, out/<name>-bare.png), for a second version of a sheet whose first render is
accepted: the first version's guide, layout, prompts and renders stay as they are.
An accepted drawing keeps its files: when out/<name>.png exists the script stops before writing anything, unless
--attach (the copy senders only; the drawing's prompt and sender are left as they are) or --force.
--attach --only bare | rod_<group> [--redo <suffix>]: one copy of an accepted drawing made again in its own chat; only
that prompt and sender are written, as PROMPT_<name>_<copy>-<suffix>.md and js/<name>_<copy>-<suffix>.js, and the
render is filed as out/<name>-<copy>-<suffix>.png: the accepted copy's files stay.
--view <name>: sheets W, C, D and E attach out/<name>-bare.png as "my hero in this view" in place of sheet A's (a
redrawn sheet A, e.g. --view A2; else the card's `live` name of sheet A).
--look none | <file>: a second drawing sender without look.png, or with another file of the pack in its place (altlook.py).
--both: ONE request for the rod drawing and its bare copy on a double-width canvas (both.py; an option for a four-figure sheet, README.md "One image
for both"): PROMPT_<name>_both.md, guide_<name>_both.png and js/<name>_both.js are written beside the guide and layout; the
render is filed as out/<name>_both.png and `both.py <class> <name>` splits it into out/<name>.png and out/<name>-bare.png.
--via gemini: the senders are written for the Gemini web UI, as js/<name>_draw.gem.js, js/<name>_bare.gem.js,
js/<name>_rod_<group>.gem.js (and the --attach / --only forms likewise) beside the ChatGPT ones, which are not touched;
they save ~/Downloads/Gemini_Generated_Image*.jpeg (the page's own download name; converted and filed by hand or by hw/webui/gemini/grab.sh) and return {stop: true, msg} on a quota or limit message (send.py). The prompts
are the same files.
Every drawing prompt attaches sticks_<name>.png, the stick-figure diagram of the sheet (guide.py, skeleton.py).
--request <job>: after the prompts, the drawing's request is also laid out as an art-request pack for the factory's
art director, $TF_WIP_DIR/packs/hw-newclass/<job>/: the message as PROMPT.md, each attached image under the name the
prompt calls it by, the sheet's layout.json and a README.md (what to file where, which checks follow). Images that do
not exist yet (sheet A's accepted render) are named in the README, and the pack is then not ready to request.
One figure or two of an accepted sheet are redrawn with fix.py, not with this script.
ACCEPTANCE.md (beside this script) says what is and is not a defect in the render: read it before rejecting one or
sending a sheet again (the weapon in another hand than READY's on a separate pose is NOT a defect).
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import guide as G   # noqa: E402
import poses as P   # noqa: E402
import skel as K    # noqa: E402
from copies import bare, copy_groups, group_copy, kept_groups, one_copy  # noqa: E402
import send  # noqa: E402
from send import copy_sender, kept, sender  # noqa: E402
from words import BACKGROUND, COUNT, MISSING, STYLE, arm_words, carried, lead_words, no_weapon, one_rod_a_fist, prop_on, shield_of, sticks, character, corr, hand_rule, names, place, rod_words, second_names, sheet_notes, val, walk_hem, walk_long_fig  # noqa: E402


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
    mv = list(lay["newclass"]["moves"].values())
    if len(mv) == 1:
        return (f"a {COUNT[n]}-figure ATTACK: ONE attack in {COUNT[n]} moments, in a 3 x {rows} grid read left to right, the top row first and then the bottom row")
    if all(len(m["keys"]) == 3 for m in mv):
        return f"a {COUNT[n]}-figure ATTACK sheet (3 x {rows} grid: {COUNT[rows] if rows == 3 else 'two'} attacks, one per row, each row read left to right)"
    return (f"a {COUNT[n]}-figure ATTACK sheet (a grid 3 figures wide and {rows} rows tall: {COUNT[len(mv)]} attacks; an attack of three moments is one row, "
            "an attack of more moments is two rows, read left to right, its upper row first)")


STEP = {1: "WIND-UP", 2: "CONTACT", 3: "FOLLOW-THROUGH"}


def step(m: dict, key: str) -> str:
    n = len(C.move_keys(m)); i = C.key_no(key)
    return STEP[i] if n == 3 else f"MOMENT {i} OF {n}"


def both_hands(m: dict) -> bool:
    g = [x for x in C.lst(m.get("groups"), C.GROUPS) if x != "fist"]
    return m.get("hands") == "both" or (m.get("hands") is None and bool(g) and all(x in C.TWO_HANDS for x in g))


def walk_props(c: dict) -> list[dict]:
    """The props a hero carries on the walk (`walk` on a `props_painted` entry that is drawn on the walk keys)."""
    return [p for p in c.get("props_painted") or [] if p.get("walk") and prop_on(p, "WALK_A")]


def walk_bare(c: dict) -> tuple[str, str, str]:
    """Sheet W of a class with no rest rod: (the hands' line, the ARMS paragraph, the check). One carried prop takes the
    rod arm's part and the other arm swings; two props leave no arm to swing; with none the far fist is carried still."""
    wp = walk_props(c); name = " and ".join(p.get("name", "the prop") for p in wp); walk = " ".join(p["walk"].rstrip(".") + "." for p in wp)
    if len(wp) >= 2:
        return P.WALK_BARE_PROPS.format(walk=walk), P.WALK_ARMS_BARE_PROPS.format(name=name), P.WALK_CHECK_BARE_PROPS.format(name=name)
    if wp:
        return P.WALK_BARE_PROP.format(walk=walk), P.WALK_ARMS_BARE_PROP.format(name=name), P.WALK_CHECK_BARE_PROP.format(name=name)
    return P.WALK_BARE_NONE, P.WALK_ARMS_BARE_NONE, P.WALK_CHECK_BARE_NONE


VIEW = None      # --view <name>: the version of sheet A whose bare copy the other sheets attach (a redrawn sheet A, e.g. A2)
TIP = " The cyan tip is the rod's end away from that fist, in full view; only that one fist holds the rod, and the other hand does not touch it."      # (a tip at the other fist was drawn held there, reversed)


def figure(c: dict, lay: dict, key: str, redraw: bool) -> str:
    f = lay["newclass"]["figures"][key]; m = C.move_of(c, key)
    name = P.WALK_NAMES.get(key) or (f"{m['id'].replace('_', ' ').upper()}, {step(m, key)}" if m else key.replace("_", " "))
    over = (c.get("pose_overrides") or {}).get(key) or P.keep_hand(c, f, key)
    head = f"- {place(lay, key)}, {name}: "
    if redraw and f["source"].startswith("drawing:") and not over:
        rodw = "" if C.rodless(c) and not f.get("rod") else ", the same rod in the same hand at the same length and angle" + ("" if f.get("rod") else " (no rod in this figure)")
        t = head + "the same figure as in the same place of image 2, redrawn as this hero: the same pose, the same limbs" + rodw + "."
        if key == "READY" and c.get("personality", {}).get("READY"):
            t += " " + val(c["personality"]["READY"], "personality.READY: how this hero stands ready")
        if m and f.get("rod") and shield_of(c, key) and not f.get("rod2") and f.get("rod") not in C.NO_FIST and m.get("place") not in ("float", "mount") and not both_hands(m):
            t += arm_words(c, lay, key)         # a shield class: every key of a one-hand attack names the rod arm and the shield arm, on a redraw too
        return t + one_rod_a_fist(lay, f, key, False) + carried(c, key, t) + corr(c, key)
    prop = next((p for p in c.get("props_painted") or [] if p.get("walk")), None)
    if m:
        body = val(C.move_paras(m)[C.key_no(key) - 1], f"moves.{m['id']}.k{C.key_no(key)}: the pose in words").rstrip(". ")
        if not f.get("rod"):
            body += ". NO rod in this figure" + ("" if C.row_group(c, m) is None else ": the hand that held it is empty")
    elif key in P.WALK:
        busy = len(walk_props(c)) >= 2 if C.rodless(c) else bool(prop or f.get("rod2") or f.get("rod") == "float")      # no arm is left to swing
        body = P.WALK[key][0] if busy else ". ".join(P.WALK[key])
    else:
        body = over or (P.BODY_BARE if C.rodless(c) else P.BODY)[key]
    t = head + body + "."
    one_hand = bool(m) and bool(f.get("rod")) and m.get("place") not in ("float", "mount") and f.get("rod") not in C.NO_FIST and not both_hands(m)
    if one_hand and not (f.get("rod2") and len(C.move_keys(m)) > 3):
        t += arm_words(c, lay, key)             # every key of an attack names the arm that holds the rod, and the empty one
    elif c.get("hand_rule") or key in P.WALK or f.get("rod") in C.NO_FIST or f["grip"] == "drop":
        pass                                    # the hand is named once for the sheet, or no hand is on the rod
    elif m and f.get("rod") and m.get("place") in ("float", "mount"):
        pass                                    # no hand on the rod: THE ROD says where it is
    elif m and f.get("rod") and f.get("rod2") and len(C.move_keys(m)) > 3:
        pass                                    # two swings, one per hand: the header names each rod's fist once
    elif m and f.get("rod"):
        t += " Both fists are on the rod."
    elif over and f.get("rod"):
        t += f" The rod is in the {c['rod_hand']}-side hand."
    elif f.get("rod") and f["grip"] == "two_hand":
        t += f" Both fists on the rod, the lower fist {f['fist']}; the rod points {f['points']}, as image 2."
    elif f.get("rod") and f["grip"] != "drop":
        t += f" The rod is in the {f['hand']}-side hand, the fist {f['fist']}; the rod points {f['points']}, as image 2." + TIP
    if c.get("hand_rule") and f.get("rod") and f.get("guide_rod", True) and not m and not over and f["grip"] not in ("drop", "two_hand") and key not in P.WALK:
        t += f" The rod fist is {f['fist']}; the rod points {f['points']}, as image 2." + TIP
    if over and not m and not f.get("stand_in"):
        t += " This figure differs from image 2's figure in the same place: keep that figure's place and size, and follow this description for the pose."
        if f.get("rod") and f.get("guide_rod", True) and not f.get("rod2") and f["grip"] != "drop" and f.get("rod") not in C.NO_FIST:
            t += " Exactly ONE green rod in this figure, held in a closed fist: where image 2's rod and this description differ, draw the described rod only, never both, and no loose piece of rod anywhere."
    if f.get("rod2") and key not in P.WALK and f["grip"] != "drop" and not (over and not m) and not m:
        t += f" The other hand holds the {second_names(lay)[0]} rod."
    t += one_rod_a_fist(lay, f, key, bool(over))
    if key == "READY" and not over:
        t += " " + val(c["personality"]["READY"], "personality.READY: how this hero stands ready")
    keep = c["signature_weapon"].get("keep_on") or []
    if key in keep:
        t += f" In this figure the hero also carries the painted {val(c['signature_weapon']['what'], 'signature_weapon.what')} of image 1 as a prop, away from the rod hand."
    t += walk_long_fig(c, key)      # the garment's length in every walk figure's own paragraph
    return t + carried(c, key, t) + corr(c, key)


def move_row(c: dict, lay: dict, row: list[str], redraw: bool) -> str:
    """The header of an attack: which move, how image 2 is to be read for it, and the hand. `row`: every key of the
    move (one row of three, or the two rows of a move with more keys)."""
    figs = lay["newclass"]["figures"]; m = C.move_of(c, row[0]); n = len(row); cnt = COUNT[n]
    r0 = place(lay, row[0]).split(",")[0]; r1 = place(lay, row[-1]).split(",")[0]
    one = len(lay["newclass"]["moves"]) == 1
    if n == 3:
        where = "This row" if len(lay["k_groups"]) == 1 else r0
        t = f"{where} is the attack {m['id'].replace('_', ' ').upper()}, three moments left to right: the wind-up, the contact and the follow-through."
    else:
        where = "This sheet" if one else f"{r0} and {r1.lower()} together"
        t = (f"{where} {'is' if one else 'are'} the attack {m['id'].replace('_', ' ').upper()}, ONE attack in {cnt} moments, in order: the upper row left to right, then the lower row left to right. "
             f"The {cnt} figures are {cnt} different moments of the same movement; none repeats another.")
    if redraw and all(figs[k]["source"].startswith("drawing:") for k in row):
        return t
    these = "this row" if n == 3 else "these places"
    if all(figs[k].get("seed") for k in row):
        t += f" Image 2's {cnt} figures in {these} give the stance, the size and the feet to start from; the {cnt} descriptions below are the poses to draw, and where a description differs from image 2 the description wins."
        if len({figs[k]["seed"] for k in row}) < n:
            t += " Image 2 shows the same stand-in figure in more than one of these places: that marks the place and the size only, and your figures there are still different drawings."
    else:
        t += f" Image 2 shows a plain standing figure in each of these {cnt} places ONLY to mark the place and the size: do NOT copy its pose. Draw the {cnt} poses described below, each a different drawing."
    if not any(figs[k].get("guide_rod", True) for k in row) and figs[row[0]].get("rod"):
        t += f" Image 2 shows no rod in {these}: place the rod as the descriptions and THE ROD say."
    if not any(figs[k].get("rod") for k in row):
        return t + f" NO rod in {these}: both hands are empty in all {cnt} figures."
    if m.get("place") in ("float", "mount"):
        return t
    if both_hands(m):
        return t + f" Both fists stay on the rod in all {cnt} figures, the same fist nearer the tip throughout."
    if c.get("hand_rule"):
        return t + " " + (c["hand_rule"] if row[0] == next((r[0] for r in lay["k_groups"] if C.is_move_key(r[0]) and C.key_no(r[0]) == 1 and not both_hands(C.move_of(c, r[0]))), None)
                          else "The rod is in the same hand as in the one-hand attack above.") + ("" if figs[row[0]].get("rod2") and n > 3 else lead_words(c, lay, row))
    n1 = second_names(lay)[0]
    two = f" The other hand holds the {n1} rod in all {cnt} figures." if figs[row[0]].get("rod2") else ""
    if two and n > 3:
        h = figs[row[0]].get("hand") if figs[row[0]].get("hand") in ("LEFT", "RIGHT") else c["rod_hand"]
        return t + (f" In the first figure the green rod is in the {h}-side fist and the {n1} rod is in the other fist. Neither rod changes hands at any moment: each stays in that same fist in all {cnt} figures, "
                    "while one arm swings and the other waits, and also when a swinging arm carries its fist across to the other side of the body. "
                    f"Follow each arm from its rod back to its shoulder: the green rod's arm comes from the same shoulder in all {cnt} figures, and so does the {n1} rod's arm.")
    return t + " " + (hand_rule(c, lay, row) or f"The rod is in the {c['rod_hand']}-side hand in all {cnt} figures.") + two + lead_words(c, lay, row)


def drawing(card: dict, cls: str, sheet: str, lay: dict, name: str | None = None) -> tuple[str, list[tuple[str, str]]]:
    name = name or sheet
    c = card["classes"][cls]; base = card["pair"]; noun = c["name"].upper(); pk = C.pack(cls)
    figs = lay["newclass"]["figures"]; keys = lay["keys"]
    src = {figs[k]["source"].split(":")[0] for k in keys}
    redraw = c["role"] == "promoted" and "drawing" in src
    models = sorted({figs[k]["source"].split(":")[1] for k in keys if figs[k]["source"].startswith("model:")})
    std = C.atlas(c["model"])[0]["native_heights"]["ready"]
    files = [("look.png", str(pk / "look.png")), (f"guide_{name}.png", str(pk / f"guide_{name}.png"))]
    imgs = [f"1. `look.png`, THE CHARACTER: my {noun} in seven poses, enlarged. It is the only authority for how the hero looks: identity, outfit and colours. {'It paints no weapon; the props in its hands are drawn only where this prompt says.' if no_weapon(c) else 'Ignore the weapon painted in it.'}"]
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
        imgs.append(f"2. `guide_{name}.png`, THE SHEET TO REDRAW: my {bn}, the same person before promotion, already drawn on this sheet with the rods. Redraw the SAME figures in the SAME places and the SAME poses, each rod in the same hand at the same length and angle, as my {noun}: only the look changes, to image 1's.")
    elif redraw:
        bn = card["classes"][base]["name"].upper()
        rows = [", ".join(k.replace("_", " ") for k in keys if figs[k]["source"].startswith(p)) for p in ("drawing:", "model:")]
        imgs.append(f"2. `guide_{name}.png`, THE POSES, from two sources. {rows[0]}: my {bn}, the same person before promotion, already drawn: redraw these figures in the same places and poses, each rod as drawn, as my {noun}. {rows[1]}: a DIFFERENT character ({who}). {copy}{shield}")
    else:
        norods = not any(figs[k].get("guide_rod", True) and figs[k].get("rod") and figs[k]["grip"] != "drop" for k in keys)
        if norods:
            copy = copy.replace(", which hand holds the green rod and how the rod points", "") + " It shows no held rod: place each rod as THE ROD and the figures below say."
        imgs.append(f"2. `guide_{name}.png`, THE POSES: this sheet already finished for a DIFFERENT character ({who}){'' if norods else ', with the green rods in place'}. {copy}{shield}")
    if sheet == "W":
        files.append(("skeleton.png", str(C.SKEL / "walk_near.png")))
        imgs.append(f"{len(files)}. `skeleton.png`, THE SKELETON: a grey stick mannequin in the same four moments. Copy from it ONLY the joints of each figure: where each hip, knee, ankle, shoulder, elbow and fist is. Its light and dark limbs only label its two sides; do NOT colour the hero's legs or arms that way. Ignore the staff it holds and its labels.")
    if sheet != "A":
        files.append(("sheetA_bare.png", str(C.view_file(pk, VIEW or C.live(c, 'A')))))      # (sheet A's own drawing where it holds no rod)
        imgs.append(f"{len(files)}. `sheetA_bare.png`, MY {noun} IN THIS VIEW: the hero already drawn in this style, without a rod. Use it for the angle, the size and how the outfit looks from this side.")
    files.append((f"sticks_{name}.png", str(pk / f"sticks_{name}.png")))
    stick_img, stick_sec = sticks(c, lay, len(files), name); imgs.append(stick_img)
    if sheet == "W":
        stick_sec += " For the legs, image 3's mannequin is the finer guide; the two agree on which leg is forward."
    wh = what(lay, sheet)
    if sheet == "W":
        f0 = figs["WALK_A"]; prop = next((p for p in c.get("props_painted") or [] if p.get("walk")), None)
        mount = f0.get("rod") == "mount"; hover = f0.get("rod") in C.NO_FIST and not mount
        far = "the arm farther from the viewer" if K.main_arm(c) == "far" else "the arm nearer the viewer"
        hand = c.get("hand_rule") or f"The rod is carried in the {f0.get('hand', c['rod_hand'])}-side hand."
        other = (f"The other hand carries the {second_names(lay)[0]} rod the same way: low, pointing forward and down, at the same angle in all four figures." if sr2
                 else prop["walk"] if prop else "The other hand holds nothing: a closed fist that swings opposite to the legs.")
        arms = P.WALK_ARMS_MOUNT if mount else P.WALK_ARMS_FLOAT if hover else P.WALK_ARMS_DUAL if sr2 else P.WALK_ARMS_PROP.format(name=prop.get("name", "the prop"), walk=prop["walk"]) if prop else P.WALK_ARMS
        check = P.WALK_CHECK_MOUNT if mount else P.WALK_CHECK_FLOAT if hover else P.WALK_CHECK_DUAL if sr2 else P.WALK_CHECK_PROP.format(name=prop.get("name", "the prop")) if prop else P.WALK_CHECK
        hem = walk_hem(c)
        if C.rodless(c):                                 # no rest rod: the props' hands, or empty fists
            bare_line, arms, check = walk_bare(c)
        figtext = (f"THE FOUR FIGURES of a walk cycle in a 2 x 2 grid, at the places of image 2 (top-left CONTACT 1, top-right PASS 1, bottom-left CONTACT 2, bottom-right PASS 2). Image 2 shows the places and the size; the legs and arms below are what to draw, figure by figure.\n\n"
                   f"- In all four the hero walks toward the LEFT. {val(c['personality']['walk'], 'personality.walk: how this hero walks')}\n"
                   + (f"- {bare_line}\n" if C.rodless(c) else
                      "- No hand touches the rod: it hovers upright just ahead of the chest, at the same place and the same angle in all four figures. Both hands are open and empty, held forward at waist height with the palms toward the rod.\n" if hover else
                      f"- The rod is MOUNTED on the weapon arm, {far}: it lies along the top of that forearm, from near the elbow to past the knuckles, where the cyan tip is. That arm is bent at the elbow with its forearm level at waist height, pointing LEFT, "
                      "its hand a closed fist under the rod, and it is held still at the same height and the same angle in all four figures. The rod is never in a hand, never in the air and never on the other arm. "
                      "The other hand holds nothing: a closed fist that swings opposite to the legs.\n" if mount else
                      f"- {hand} The rod fist is {f0.get('fist', 'at waist height')}, the rod pointing {f0.get('points', 'to the lower left')}, and it stays in that hand, at the same angle, in all four figures. Follow the rod arm from the hand back to its shoulder: it is the same shoulder in every figure. {other}\n") +
                   f"- {P.WALK_LEGS}\n" + "\n".join(figure(c, lay, k, False) for k in keys) + f"\n- {arms}\n- {hem}\n\n{check}")
    else:
        parts = [f"THE {len(keys)} FIGURES, in reading order. " + ("Each figure is the one in the same place of image 2." if redraw and not models else "Each figure stands in the same place as image 2's figure." if sheet in C.ATTACK_SHEETS else "Copy each figure's body, legs, feet, lean and arms from the same place in image 2.")]
        for row in lay["k_groups"]:
            if C.is_move_key(row[0]) and C.key_no(row[0]) == 1:
                parts.append(move_row(c, lay, lay["newclass"]["moves"][C.move_of(c, row[0])["id"]]["keys"], redraw))
            elif C.is_move_key(row[0]):
                pass                                    # the lower row of a move of more than three keys: its header is above
            elif row[0] in C.A_KEYS[:1] + C.ACTION_KEYS[:1]:
                parts.append(hand_rule(c, lay, [k for k in keys if not C.is_move_key(k)]))
            parts.append("\n".join(figure(c, lay, k, redraw) for k in row))
        figtext = "\n\n".join(p for p in parts if p)
    n = len(files); words = {2: "Two", 3: "Three", 4: "Four", 5: "Five"}[n]
    bare_hands = not any(figs[k].get("rod") for k in keys)      # a sheet of bare-hand moves only: no rod is spoken of
    rodsec = "There is NO rod in this image: no figure holds a marker rod, and pure green and pure cyan appear nowhere in it." if bare_hands else rod_words(c, lay, std)
    t = f"""I am making sprites for a 16-bit pixel-art RPG. Draw ONE image: {wh} of my {noun}. In place of a weapon the hero holds a plain marker ROD (described below): my game draws the equipped weapon over the rod later. {words} images are attached, numbered 1 to {n} in the order of their file names below; read every rule before drawing.

ATTACHED IMAGES

""" + "\n".join(imgs) + f"""

THE CHARACTER, WHICH MUST NOT CHANGE

{character(card, cls, keys)}

THE STYLE, WHICH MUST NOT CHANGE

{STYLE}

THE LAYOUT

{wh[0].upper() + wh[1:]}, each figure exactly where it stands in image 2, the same size, every foot on its own row's ground line.

THE ROD

{rodsec}

{stick_sec}

{figtext}

{sheet_notes(c, sheet, not (pk / "out" / (C.live(c, sheet) + ".png")).exists())}ANATOMY CHECK (do this for every figure before you finish)

- Exactly two arms, each coming out of its own shoulder; exactly two hands; exactly two legs and two feet, both visible.
- The rod is where this prompt says for that figure (in the hand or hands it names, or hovering where it says), at the stated length, with its cyan tip at the far end; a figure this prompt gives no rod has none.{"" if not sr2 else chr(10) + f"- Where a figure holds two rods, count them: one green rod with a cyan tip and one {second_names(lay)[0]} rod with a {second_names(lay)[1]} tip, one in each hand."}
- Every outfit part matches image 1 and the colour list above.
- Every figure is a different drawing; none is a copy of another.

BACKGROUND AND OUTPUT

{BACKGROUND}
"""
    if bare_hands:
        empty = ("No figure of this image holds a weapon or a marker rod: the attack is made with the hero's own arm." if sheet in C.ATTACK_SHEETS
                 else "No figure of this image holds a weapon or a marker rod: this hero carries no weapon of its own, and my game draws one in the hand only during an attack.")
        for x, y in (("In place of a weapon the hero holds a plain marker ROD (described below): my game draws the equipped weapon over the rod later.", empty),
                     (" It shows no held rod: place each rod as THE ROD and the figures below say.", " It shows no rod, and none is drawn in this image."),
                     (" already drawn on this sheet with the rods.", " already drawn on this sheet."), (" and the SAME poses, each rod in the same hand at the same length and angle,", " and the SAME poses,"),
                     (" in the same places and poses, each rod as drawn,", " in the same places and poses,"),
                     (", and is never in the rod hand.", "."), ("where each hand and the rod are", "where each hand is"),
                     (" The rod stays in the same coloured arm's hand in every figure of this row: it never passes to the other arm, also where the arms cross or the body turns.", ""),
                     ("which arm is which, which hand holds the rod and which way the rod's tip points", "which arm is which and where each hand goes"),
                     ("NOT drawn in any figure: my game draws the equipped weapon over the rod.", "NOT drawn, except where a point of this sheet says so."),
                     (", plus the rod's marker colours", ""), (", and where the rod goes", ""), (" and the rod are", " are"),
                     ("- The rod is where this prompt says for that figure (in the hand or hands it names, or hovering where it says), at the stated length, with its cyan tip at the far end; a figure this prompt gives no rod has none.", "- No figure holds a rod: there is no pure green and no pure cyan in the image."),
                     ("only the figures and their rods on plain magenta", "only the figures on plain magenta")):
            t = t.replace(x, y)
    return t, files


def request_pack(cls: str, name: str, job: str, text: str, files: list[tuple[str, str]], lay: dict) -> None:
    """The drawing's request as an art-request pack (packs/hw-newclass/<job>/): PROMPT.md, the attached images under
    the prompt's own names, layout.json and a README.md."""
    import shutil
    import tfconfig
    d = tfconfig.packs("hw-newclass", mkdir=True) / job; d.mkdir(exist_ok=True); pk = C.pack(cls)
    (d / "PROMPT.md").write_text(text); (d / "layout.json").write_text(json.dumps(lay, indent=1) + "\n")
    gone = []
    for n, p in files:
        if os.path.exists(p):
            shutil.copyfile(p, d / n)
        else:
            gone.append(n)
            if (d / n).exists():
                (d / n).unlink()                         # an older copy must not be sent in its place
    rods = any(f.get("rod") for f in lay["newclass"]["figures"].values())
    readme = [f"# {cls} sheet {name}: the drawing", "",
              f"Built by `hw/webui/newclass/prompt.py {cls} {lay['sheet']} --request {job}` from the card `cards/{C.load_card(cls)[1]}.yaml`.", "",
              "Attach the images in this order, then send `PROMPT.md` as the message:", ""]
    readme += [f"{i}. `{n}`" + (" (MISSING: see below)" if n in gone else "") for i, (n, _) in enumerate(files, 1)]
    readme += ["", f"The render is filed as `{pk / 'out' / (name + '.png')}`, then checked with `checks.py layout` and `checks.py rods` against `layout.json`"
               + ("; its bare copy is the next request (`PROMPT_" + name + "_bare.md` in the class's pack)." if rods else
                  ". No figure of this sheet holds a rod: this is the sheet's ONE render, there is no bare copy to ask for, and the render is its own bare copy.")]
    if gone:
        readme += ["", f"NOT READY TO REQUEST: {', '.join('`' + n + '`' for n in gone)} does not exist yet"
                   + (" (sheet A's accepted render: this sheet is requested after sheet A is accepted; run the command again then)." if "sheetA_bare.png" in gone else ".")]
    readme += ["", "What is and is not a defect in the render: `hw/webui/newclass/ACCEPTANCE.md` in the tools repo."]
    (d / "README.md").write_text("\n".join(readme) + "\n")
    print(f"  art-request pack: {d}" + (f" (NOT ready: missing {', '.join(gone)})" if gone else f" ({len(files)} images, PROMPT.md, layout.json)"))


REQUEST = None   # --request <job>: also lay the drawing's request out under packs/hw-newclass/<job>/


def build(cls: str, sheet: str, attach: bool = False, name: str | None = None, force: bool = False, only: str | None = None, redo: str | None = None, copies: bool = False, look: str | None = None, both: bool = False) -> bool:
    name = name or sheet
    card, base = C.load_card(cls); c = card["classes"][cls]; pk = C.pack(cls, mkdir=True)
    if not C.classes()[cls].get("copyOf"):
        raise SystemExit(f"{cls} is a classic class: its pack is not written by this tool")
    done = (pk / "out" / f"{name}.png").exists() and not force      # an accepted drawing: its guide and prompt are kept
    if done and not attach:
        raise SystemExit(f"{pk / 'out' / (name + '.png')} is an accepted drawing: its guide, layout and prompts are kept, and nothing is written. "
                         f"Its copy senders for a new chat: --attach. Another version of the sheet: --as <name>. One figure or two of it: fix.py. To rewrite it: --force.")
    if done:
        lay = json.loads((pk / f"layout_{name}.json").read_text())      # the layout the accepted drawing was made from
    else:
        lay = G.build(cls, sheet, name, force)    # from the card as it is now (and a promoted class's from its base's newest drawing)
    (pk / "js").mkdir(exist_ok=True); (pk / "out").mkdir(exist_ok=True); MISSING.clear(); send.WAITS.clear()
    std = C.atlas(c["model"])[0]["native_heights"]["ready"]
    if only:
        if not (done and attach):
            raise SystemExit("--only <copy>: one copy of an accepted drawing, made again in its own chat: give --attach, and out/<name>.png must be there")
        return one_copy(pk, cls, c, lay, name, std, only, redo)
    text, files = drawing(card, cls, sheet, lay, name)
    if both:                                             # one request for the drawing and its bare copy (both.py; RA-I-404)
        import both as B
        if done or not any(f.get("rod") for f in lay["newclass"]["figures"].values()):
            raise SystemExit("--both: a sheet that is not drawn yet (--as <name> for another version of an accepted one) and that holds a rod")
        g2 = B.guide2(pk, name)
        t2 = B.text(text, bare(lay, "the LEFT half, drawn again on the RIGHT half of the same image,"), lay, name, what(lay, sheet))
        (pk / f"PROMPT_{name}_both.md").write_text(t2)
        print(f"{cls} {name}: {pk / f'PROMPT_{name}_both.md'} ({len(t2.split())} words, {len(files)} images): ONE request for the rod drawing and the bare copy; "
              f"the render is filed as out/{name}_both.png and split by `both.py {cls} {name}` into out/{name}.png and out/{name}-bare.png")
        return sender(pk / "js" / f"{name}_both.js", f"{cls} {name} both", t2, [(g2, str(pk / g2)) if n == f"guide_{name}.png" else (n, p) for n, p in files], True)
    if look:                                             # a second form of the drawing for a refused attachment (altlook.py)
        import altlook
        tag = "nolook" if look == "none" else os.path.splitext(look)[0]
        text, files = altlook.without(text, files) if look == "none" else altlook.swapped(text, files, pk, look)
        (pk / f"PROMPT_{name}-{tag}.md").write_text(text)
        print(f"{cls} {name}: {pk / f'PROMPT_{name}-{tag}.md'} ({len(text.split())} words, {len(files)} images); the render is filed as out/{name}.png")
        return sender(pk / "js" / f"{name}_draw-{tag}.js", f"{cls} {name} {tag}", text, files, True)
    if done:
        print(f"{cls} {name}: out/{name}.png is accepted: PROMPT_{name}.md and js/{name}_draw.js are kept as they are"); ok = True
    else:
        (pk / f"PROMPT_{name}.md").write_text(text)
        print(f"{cls} {name}: {pk / f'PROMPT_{name}.md'} ({len(text.split())} words, {len(files)} images)")
        ok = sender(pk / "js" / f"{name}_draw.js", f"{cls} {name}", text, files, True)
        if REQUEST:
            request_pack(cls, name, REQUEST, text, files, lay)
    if not any(f.get("rod") for f in lay["newclass"]["figures"].values()):      # no rod on the sheet: one render, its own bare copy
        for old in ([] if done else list(pk.glob(f"PROMPT_{name}_bare*.md")) + list(pk.glob(f"PROMPT_{name}_rod_*.md")) + list((pk / "js").glob(f"{name}_bare*.js")) + list((pk / "js").glob(f"{name}_rod_*.js"))):
            old.unlink(); print(f"  removed {old.name} (a sheet with no rod has no copies)")
        print(f"  ONE render: no figure of this sheet holds a rod, so there is no bare copy and no group copy to make. The render is filed as out/{name}.png and is its own bare copy "
              f"(checks.py bare out/{name}.png out/{name}.png layout_{name}.json; the other sheets attach it as the view). "
              f"For the game's importer file the same render as out/{name}-bare.png too (README.md, 'A class with no rest rod')")
        for m in dict.fromkeys(MISSING):
            print(f"  TODO in the card -> placeholder {{{m}}}")
        if not ok:
            need = [p for _, p in files if not os.path.exists(p)]
            print(f"FAIL {cls} {name}: the prompt is written, but its sender is not: missing {', '.join(need)}."
                  + (f" Sheet {sheet} attaches sheet A's accepted render: file it as {need[0]}, then run this command again." if any("/out/" in p for p in need) else ""))
        return ok
    src = "the attached image" if attach else "the image you just drew"
    pick = [(f"{name}.png", str(pk / "out" / f"{name}.png"))] if attach else []
    b = bare(lay, src); (pk / f"PROMPT_{name}_bare.md").write_text(b)
    ok &= copy_sender(pk / "js" / f"{name}_bare.js", f"{cls} {name} bare", b, pick, attach, done)
    src = "the attached image" if attach else "the FIRST image you drew in this chat (the sheet with the green rods)"
    groups = kept_groups(c, lay, sheet, copies)          # the user's ruling of 2026-12-21: no weapon-group copies by default
    for old in ([] if done else list(pk.glob(f"PROMPT_{name}_rod_*.md")) + list((pk / "js").glob(f"{name}_rod_*.js"))):      # (an accepted sheet's files stay)
        if old.stem.split("_rod_")[1].split("-")[0].split(".")[0] not in groups:      # (a redo's suffix follows a hyphen)
            old.unlink(); print(f"  removed {old.name} (not a copy this run writes)")
    for g in groups:
        r = group_copy(c, lay, g, src, std); (pk / f"PROMPT_{name}_rod_{g}.md").write_text(r)
        ok &= copy_sender(pk / "js" / f"{name}_rod_{g}.js", f"{cls} {name} rod {g}", r, pick, attach, done)
    print(f"  group copies of this sheet: {', '.join(groups) or 'none'}" + ("" if copies or groups == copy_groups(lay) else f" (not written, placed by rule in the game: {', '.join(g for g in copy_groups(lay) if g not in groups)}; --copies writes them)") + f"")
    figs = lay["newclass"]["figures"]
    bkeys = C.key_sheet(C.sheet_plan(card["classes"][base]))
    if c["role"] == "promoted" and any(k in bkeys and figs[k]["source"].startswith("model:") and not figs[k].get("stand_in") and k not in (c.get("own_pose") or []) for k in lay["keys"]):
        print(f"  WARNING decision N2: {base}'s accepted drawing is not in its pack yet, so this prompt copies the poses of a classic model. Accept {base}'s sheet, then run prompt.py again for the 'same figures, redrawn' form.")
    for m in dict.fromkeys(MISSING):
        print(f"  TODO in the card -> placeholder {{{m}}}")
    if not attach:                                       # no drawing chat: its follow-ups cannot be sent
        kept(pk, name)
    if not ok:
        need = [p for _, p in files + pick if not os.path.exists(p)]
        print(f"FAIL {cls} {name}: the prompts are written, but a sender is not: missing {', '.join(need)}."
              + (f" Sheet {sheet} attaches sheet A's accepted bare copy: file it as {C.view_file(pk, VIEW or C.live(c, 'A'))} (checks.py bare passes), then run this command again." if str(C.view_file(pk, VIEW or C.live(c, 'A'))) in need else ""))
    else:
        if send.WAITS:                                   # the attach form before its drawing is accepted: only the drawing is sent now
            print(f"  send the drawing only; file the accepted render as out/{name}.png, then run this command again (without --force) for the copy senders: {', '.join(send.WAITS)}")
        else:
            print(f"  renders are filed as out/{name}.png, out/{name}-bare.png" + "".join(f", out/{name}-rod_{g}.png" for g in groups))
    return ok


if __name__ == "__main__":
    pos, opt, flags = G.args(sys.argv[1:])
    if len(pos) != 2 or opt.get("--via", "chatgpt") not in ("chatgpt", "gemini"):
        raise SystemExit(__doc__)
    send.VIA = opt.get("--via", "chatgpt")
    VIEW = opt.get("--view"); REQUEST = opt.get("--request")
    sys.exit(0 if build(pos[0], pos[1], send.attach_form(flags), opt.get("--as"), "--force" in flags, opt.get("--only"), opt.get("--redo"), "--copies" in flags, opt.get("--look"), "--both" in flags) else 1)
