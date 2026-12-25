"""The words of fix.py: the rod drawing of one figure, or two side by side, that replace figures of an accepted sheet."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import poses as P   # noqa: E402
from words import BACKGROUND, STYLE, sticks, character, corr, one_rod_a_fist, rod_words, second_names, sheet_notes, val, walk_hem, walk_long_fig  # noqa: E402

_REF = "the other figures of image 3 (the sheet already drawn)"      # where a fix shows the hero's garment at its length (a sheet's prompt names sheetA_bare.png)

# how a group's rod is held on a key of the card's own pose, where the group's usual hold (upright in front, at the
# shoulder) is exactly what the pose must not show; the description says where the rod lies
HOLD = {
    "bow": ("It is gripped at its MIDDLE by one closed fist: half of the rod shows on each side of the fist. Here it is NOT upright and NOT held out in front: "
            "it lies where the description below says, and the cyan tip is the end the description names. NO string and NO arrow are drawn."),
    "longgun": ("It is carried in ONE hand, which closes round it about a third of the way along from its butt end: a third of the rod shows on the butt side of the fist and two thirds, with the cyan tip, on the other side. "
                "Here it is NOT raised to the shoulder and NOT aimed: it lies where the description says."),
}


HOLD_COPY = {g: t.replace("it lies where the description below says, and the cyan tip is the end the description names", "it stays on the line where the rod already lies")
             .replace("it lies where the description says", "it stays on the line where the rod already lies") for g, t in HOLD.items()}     # the same, for a copy of the drawing


def spot(plan: dict, key: str) -> str:
    """Where a key stands on its whole sheet, in words."""
    cols, rows = plan["grid"]; _, col, row = next(x for x in plan["cells"] if x[0] == key)
    if cols == 2:
        return ["top", "bottom"][row] + "-" + ["left", "right"][col]
    return f"figure {col + 1}" if rows == 1 else f"row {row + 1}, figure {col + 1}"


def contact(c: dict, lay: dict, key: str, head: str, plan: dict) -> str:
    """A walk contact as the opposite step of the sheet's other contact, which image 3 shows (the legs are named by
    that figure, not by near and far: a render that repeated the first contact is corrected against it)."""
    f = lay["newclass"]["figures"][key]; other = "WALK_A" if key == "WALK_C" else "WALK_C"
    that = f"the {spot(plan, other)} figure of image 3"; prop = next((p for p in c.get("props_painted") or [] if p.get("walk")), None)
    t = (f"- {head}{P.WALK_NAMES[key]} of the walk cycle: the same wide stride as {P.WALK_NAMES[other]}, which is {that}, taken on the OTHER foot. Find the leg that is stepped forward in that figure. "
         "In the new figure THAT leg is the one stretched BACK, only its toe on the ground, and the OTHER leg is the one stepped FORWARD (to the left), straight, its heel just touching the ground. "
         "The legs are told apart at the hips, not by colour: the thigh that is drawn in FRONT of the other at the hips in that figure is drawn BEHIND the other in the new figure, and the thigh that is partly hidden there is the one in front here; "
         "the knees and the boots follow their thighs. The two figures look alike at a glance, so check the overlap of the thighs: the new figure is NOT a copy of that figure. Both legs keep the hero's normal colours.")
    if f.get("rod") in C.NO_FIST:
        t += " Both open hands are held forward as in that figure, and the rod hovers where it hovers there, at the same angle."
    elif f.get("rod2"):
        t += f" Neither arm swings: each fist holds the same rod as in that figure (the green rod and the {second_names(lay)[0]} rod stay in their own fists), at the same height and the same angle."
    elif prop:
        t += f" The rod is in the same fist as in that figure, at the same height and the same angle. {prop['walk']}"
    else:
        t += (" The rod is in the same fist as in that figure, at the same height and the same angle. The free arm is at the other end of its swing: if its empty fist is in front of the body in that figure it is behind the hip here, "
              "and if it is behind the hip there it is in front of the stomach here. Exactly two arms.")
    t += walk_long_fig(c, key, _REF)
    return t + corr(c, key) + f"\n- The hero walks toward the LEFT. {val(c['personality']['walk'], 'personality.walk: how this hero walks')}\n- {walk_hem(c, _REF)}"


def _arm(c: dict, lay: dict, key: str, m: dict) -> str:
    """A one-hand attack key's arm sentence (words.arm_words), or nothing."""
    from words import arm_words
    g = [x for x in C.lst(m.get("groups"), C.GROUPS) if x != "fist"]
    both = m.get("hands") == "both" or (m.get("hands") is None and bool(g) and all(x in C.TWO_HANDS for x in g))
    f = lay["newclass"]["figures"][key]
    return "" if both or m.get("place") in ("float", "mount") or (f.get("rod2") and len(C.move_keys(m)) > 3) else arm_words(c, lay, key)


def figure(c: dict, lay: dict, key: str, head: str, plan: dict) -> str:
    f = lay["newclass"]["figures"][key]; over = (c.get("pose_overrides") or {}).get(key) or P.keep_hand(c, f, key); m = C.move_of(c, key)
    if key in ("WALK_A", "WALK_C") and not over:
        return contact(c, lay, key, head, plan)
    if key in P.WALK and not over:
        return f"- {head}{P.WALK_NAMES[key]} of the walk cycle: {P.WALK[key][0]}. The rod and the arms are as image 2 shows." + walk_long_fig(c, key, _REF) + corr(c, key)
    body = (val(C.move_paras(m)[C.key_no(key) - 1], f"moves.{m['id']}.k{C.key_no(key)}: the pose in words") if m else over or P.BODY[key]).rstrip(". ")
    t = f"- {head}{key.replace('_', ' ')}: {body}."
    if not f.get("rod"):
        return t + ("" if "NO rod" in body else " NO rod in this figure.") + corr(c, key)
    if f["grip"] == "drop" or f["rod"] in C.NO_FIST:
        pass                                    # no hand is on the rod
    elif m and f.get("guide_rod", True):
        t += " Image 2's figure gives the stance, the size and the rod's hand to start from; where this description differs from it, the description wins." + _arm(c, lay, key, m)
    elif f.get("own_pose") or m:
        t += " Place the rod as this description says; image 2 shows none."
        if m and _arm(c, lay, key, m):
            t += _arm(c, lay, key, m)
        elif not c.get("hand_rule"):
            t += " The rod is in the same hand that holds it in the hero's other poses: it does not change hands."
    elif f["grip"] == "two_hand":
        t += f" Both fists on the rod, the lower fist {f['fist']}; the rod points {f['points']}, as image 2."
    else:
        t += (f" The rod fist is {f['fist']}" if c.get("hand_rule") else f" The rod is in the {f['hand']}-side hand, the fist {f['fist']}") + f"; the rod points {f['points']}, as image 2."
    if f.get("rod2") and f["grip"] != "drop":
        t += f" The other hand holds the {second_names(lay)[0]} rod."
    return t + one_rod_a_fist(lay, f, key, bool(over)) + corr(c, key)


def drawing(card: dict, cls: str, sheet: str, lay: dict) -> str:
    c = card["classes"][cls]; noun = c["name"].upper(); keys = lay["keys"]; figs = lay["newclass"]["figures"]; n = len(keys)
    plan = C.sheet_plan(c)[sheet]; std = C.atlas(c["model"])[0]["native_heights"]["ready"]
    own = [k for k in keys if figs[k].get("own_pose")]; drawn = lay["fix"].get("shows") == "drawing"; kn = lambda ks: " and ".join(k.replace("_", " ") for k in ks)   # noqa: E731
    one = n == 1; fig = "figure" if one else "figures"; it = "it" if one else "each of them"
    what = "ONE figure" if one else "TWO figures side by side"
    shield = next((p for p in c.get("props_painted") or [] if p.get("model_shield")), None)
    carried = "" if c["model"] not in P.SHIELD else (
        f" That character carries a small shield: my hero carries {shield.get('name', 'its own shield')} (described below) on that SAME arm in its place, never image 2's shield." if shield
        else " That character carries a shield: my hero has NO shield.")
    if len(own) == n:
        guide = (f"Copy from it ONLY where {it} stands, how big it is and where its feet touch the ground. Do NOT copy its pose and copy NOTHING of its look: not its hair, face, clothes, armour or colours. "
                 "It shows no rod: place the rod as THE ROD and the description below say.")
    else:
        guide = ("Copy from it ONLY where each figure stands, its size, the body positions, the arms, the legs, the feet, which hand holds the green rod and how the rod points. Copy NOTHING of its look: not its hair, face, clothes, armour or colours."
                 + (f" For {kn(own)} copy only the place and the size: the pose is the description's, and image 2 shows no rod there." if own else ""))
    imgs = [f"1. `look.png`, THE CHARACTER: my {noun} in seven poses, enlarged. It is the only authority for how the hero looks: identity, outfit and colours. Ignore the weapon painted in it.",
            f"2. `guide_{lay['name']}.png`, THE PLACE AND THE SIZE: {'one figure' if one else 'two figures'} of a DIFFERENT character ({P.WHO[c['model']]}) on the canvas to draw. {guide}{carried}",
            f"3. `sheet{sheet}{'' if drawn else '_bare'}.png`, MY {noun} ALREADY DRAWN IN THIS STYLE: the finished sheet the new {fig} will join, drawn {'with its rods' if drawn else 'without rods'}. Draw the new {fig} in exactly its style, pixel size, proportions, outfit and colours, "
            f"so that {'it' if one else 'they'} could stand among its figures. Its {fig} of {' and '.join(f"{k.replace('_', ' ')} ({spot(plan, k)})" for k in keys)} {'is' if one else 'are'} the {'one' if one else 'ones'} being replaced: "
            f"{'that figure has' if one else 'those two figures have'} a fault that the description below corrects, so do NOT copy {'it' if one else 'them'}: draw what is described."]
    heads = [""] if one else ["LEFT figure, ", "RIGHT figure, "]
    lines = [figure(c, lay, k, h, plan) for k, h in zip(keys, heads)]
    rule = c.get("hand_rule", "").replace("the same arm that holds the green rod in image 2", "the same arm that holds the rod in the hero's other poses") \
        .replace("the same arm that carries the shield in image 2", "the same arm that carries the shield in image 3")
    holds = {g: HOLD[g] for g in HOLD if all(figs[k].get("own_pose") for k in keys if figs[k].get("rod") == g)}
    sr2 = any(figs[k].get("rod2") for k in keys)
    stick_img, stick_sec = sticks(c, lay, 4, lay["name"]); imgs.append(stick_img)
    return f"""I am making sprites for a 16-bit pixel-art RPG. Draw ONE image: {what} of my {noun}, to replace {'a figure' if one else 'two figures'} of a sheet that is already drawn (image 3). In place of a weapon the hero holds a plain marker ROD (described below): my game draws the equipped weapon over the rod later. Four images are attached, numbered 1 to 4 in the order of their file names below; read every rule before drawing.

ATTACHED IMAGES

{chr(10).join(imgs)}

THE CHARACTER, WHICH MUST NOT CHANGE

{character(card, cls, keys)}

THE STYLE, WHICH MUST NOT CHANGE

{STYLE.replace("Every figure the same size as the figures of image 2.", f"The {fig} the same size as in image 2, which is the size of the hero in image 3's sheet.")}

THE LAYOUT

{what[0] + what[1:].lower() if not one else 'One figure'}{' in the middle of the image' if one else ''}, exactly where image 2's {'figure stands' if one else 'figures stand'}, the same size, the feet on image 2's ground line{'' if one else ' (one line for both)'}. The rest of the image is empty magenta.

{stick_sec}

THE ROD

{rod_words(c, lay, std, holds)}

THE {'FIGURE' if one else 'TWO FIGURES, left to right'}

{rule + chr(10) + chr(10) if rule else ''}{chr(10).join(lines)}

{sheet_notes(c, sheet)}ANATOMY CHECK (do this for {'the figure' if one else 'each figure'} before you finish)

- Exactly two arms, each coming out of its own shoulder; exactly two legs and two feet; two hands, each at the end of its own arm, except a hand the description says is hidden.
- The rod is where this prompt says (in the hand it names, or where the description places it), at the stated length, with its cyan tip at the far end; a figure this prompt gives no rod has none.{"" if not sr2 else chr(10) + f"- Where a figure holds two rods, count them: one green rod with a cyan tip and one {second_names(lay)[0]} rod with a {second_names(lay)[1]} tip, one in each hand."}
- Every outfit part matches image 1 and the colour list above, and looks as it does in image 3.
- The pose is the one described here, not the pose of the replaced figure in image 3.{'' if one else chr(10) + '- The two figures are different drawings; neither is a copy of the other.'}

BACKGROUND AND OUTPUT

{BACKGROUND.replace('only the figures and their rods', 'only the ' + fig + ' and ' + ('its rod' if one else 'their rods'))}
"""


def bare_extras(c: dict, lay: dict) -> list[str]:
    """The bare copy's "Most important" clauses for a fix."""
    keys = lay["keys"]; figs = lay["newclass"]["figures"]; out = []
    if "ITEM" in keys:
        out.append(P.BARE_ITEM)
    if any(k in ("CAST", "CHANT_B", "OFFHAND") and not figs[k].get("own_pose") for k in keys):
        out.append(P.BARE_CAST)
    for p in c.get("props_painted") or []:
        if any(set(n["keys"]) & set(keys) for n in p.get("notes") or []):
            out.append(f"{p.get('name', 'the painted prop')} is not removed, moved or changed, and a hand that grips it keeps its grip exactly as drawn.")
    if any(figs[k].get("own_pose") for k in keys):
        out.append("a hand that held no rod stays exactly as drawn, in the same place and the same pose: it is not opened, closed or moved.")
    return out
