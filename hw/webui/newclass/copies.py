"""The copy prompts of a rod drawing: the bare copy (every rod removed) and one copy per further hold group."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import poses as P   # noqa: E402
from send import sender  # noqa: E402
from words import firing, grip_words, names, place, second_names  # noqa: E402


def bare(lay: dict, src: str, extras: list[str] | None = None) -> str:
    """The bare copy's text; `extras`: the "Most important" clauses to use in place of the sheet's own (a fix)."""
    sr = lay["newclass"].get("second_rod") if any(f.get("rod2") for f in lay["newclass"]["figures"].values()) else None
    t = P.BARE.format(src=src, second=f" and the whole {second_names(lay)[0]} shaft and its {second_names(lay)[1]} tip" if sr else ""); extra = []
    if "ITEM" in lay["keys"]:
        extra.append(P.BARE_ITEM)
    if {"CAST", "CHANT_B", "OFFHAND"} & set(lay["keys"]):
        extra.append(P.BARE_CAST)
    rods = {f.get("rod") for f in lay["newclass"]["figures"].values() if f.get("rod")}
    if rods and rods <= C.NO_FIST:
        extra.insert(0, "no hand held a rod in this image, so no hand changes: every open hand stays OPEN exactly as drawn, and nothing is closed into a fist.")
    if extras is not None:
        extra = [x for x in extra if x.startswith("no hand held")] + extras
    if extra:
        t += "\n\nMost important: " + " Also: ".join(extra)
    return t + "\n"


def copy_groups(lay: dict) -> list[str]:
    """The hold groups this sheet needs a copy for, in the groups' order."""
    figs = lay["newclass"]["figures"]
    return [g for g in C.GROUPS if any(g in (f.get("copies") or []) for f in figs.values())]


def kept_groups(c: dict, lay: dict, sheet: str, every: bool = False) -> list[str]:
    """The group copies a sheet is given by default (the user's ruling of 2026-12-21, ACCEPTANCE.md J4): none on an
    attack sheet; on A, W and D only the `pole` copy of a class whose families include `staff` and whose base group is
    not pole (a staff is held unlike the base rod), and the `longgun` copy of a class whose base group is not longgun.
    Every other group (knife, sword, fencing, nunchaku, heavy, object, a pole of spears only) is placed from the base
    rod by rule in the game. `every` (--copies): all of copy_groups."""
    groups = copy_groups(lay)
    if every:
        return groups
    if sheet in C.ATTACK_SHEETS:
        return []
    fam = c.get("families") or []; base = c.get("base_group")
    return [g for g in groups if (g == "pole" and "staff" in fam and base != "pole") or (g == "longgun" and base != "longgun")]


def group_copy(c: dict, lay: dict, g: str, src: str, std: float, hold: str | None = None) -> str:
    """A further hold group (spec 0.3, plan 5.3): the same hand and angle, only the rod changes; on an attack sheet
    only in the rows whose move serves the group. `hold`: how the rod is held in this copy, in place of the group's
    usual words; the rod then keeps its line, its angle and its fist whatever the group (a fix of a pose of the
    card's own: a long gun trailing from a limp arm is not raised to the shoulder).
    A fix sheet's copy to a longer rod (the layout's `fix`) states the new length in pixels of the image and against
    the figure that holds it: the standing hero the percentage speaks of is not on a fix sheet, and the pole copies of
    the legionnaire's fixes came back about twice the stated length (RA-I-316)."""
    import skel as K
    dims = C.rod_dims(); L, frac = dims[g]; figs = lay["newclass"]["figures"]
    holders = [k for k in lay["keys"] if figs[k].get("rod")]
    change = [k for k in holders if g in (figs[k].get("copies") or [])]; keep = [k for k in holders if k not in change]
    rows = lambda ks: sorted({place(lay, k).split(",")[0] for k in ks})      # noqa: E731
    was = sorted({figs[k]["rod"] for k in change}, key=C.GROUPS.index)
    ratio = f"about {L / dims[was[0]][0]:.2f} times the rod in the drawing: " if len(was) == 1 else ""
    if keep:
        mv = lambda ks: ", ".join(dict.fromkeys(C.move_of(c, k)["id"].replace("_", " ").upper() for k in ks))   # noqa: E731
        scope = (f"the rod of the figures of {' and '.join(rows(change))} (the attack {mv(change)})" if len(lay["k_groups"]) > 1 else "the rod") \
            if all(C.is_move_key(k) for k in change) else "the rod of " + names(change)
        kept = (f" The rods of {' and '.join(rows(keep))} (the attack {mv(keep)}) are NOT changed: that attack is not played with this weapon, so its figures stay exactly as they are, rods included." if all(C.is_move_key(k) for k in keep)
                else f" The rods of {names(keep)} are NOT changed.")
        which, every = f"In each of those figures", f"Every changed rod is the same length."
    else:
        scope, kept, which, every = "every green rod", "", "In every figure that holds a rod", "Every green rod in the image is the same length."
    carried = False
    if g == "longgun" and not hold and not any(C.is_move_key(k) and "longgun" in C.lst(C.move_of(c, k).get("groups"), C.GROUPS) for k in change):
        # no firing figure on this sheet (A, W, D, a stock key's fix): the long gun is carried, never shouldered
        carried = True
        hold = grip_words(g, frac, carried=True) + (" The pose does not change: an arm that is raised stays raised, an open hand stays open and empty, and a hand that holds a bottle keeps it; "
                                                    "NO second hand is put on the rod, and the rod is not lifted to the shoulder or levelled at the enemy.")
    px = round(L * C.S); short = len(was) == 1 and L / dims[was[0]][0] < 0.6
    much = (f" That is MUCH SHORTER than the drawn rod: in an image the size of the drawing the new rod is only about {px} pixels long from end to end, about {round(100 * L / std)} % of the standing hero's height: "
            "measure it against the figure. Most of the old rod is erased; only a short piece on each side of the fist stays." if short else "")
    longer = ""
    if lay.get("fix") and len(was) == 1 and L > dims[was[0]][0]:
        tall = min((lay.get("model_heights") or lay.get("heights") or {}).get(k, std) for k in change)
        # the "ground to above the head" warning only where the rod is shorter than its figure (the legionnaire's poles):
        # for a rod as long as its figure that reach IS the right length (the ranger's and the hunter's KNEEL copies)
        against = ("it is SHORTER than the figure that holds it is tall. Measure it against that figure and do not draw it longer: "
                   "a rod that reaches from the ground to above the head is about twice too long." if L < tall else
                   "it is about as long as the figure that holds it is tall: measure it against that figure, it reaches no farther than the figure's own height.")
        longer = (f" In this image the new rod is about {px} pixels long from end to end, about {round(100 * px / lay['canvas'][0])} % of the image's width, and {against}")
    if g in ("longgun", "bow", "float", "mount", "object") and not hold:
        how = (f"{which}, the green rod is redrawn to stand for {C.group_name(c, g)}: about {round(100 * L / std)} % of the standing hero's height. {grip_words(g, frac)} "
               "Move only the rod and, where the new hold needs it, the forearms and hands that hold it; the head, the body, the legs, the feet and the outfit do not change.")
        one = "the rod and how it is held"
    else:
        how = (f"{which}, redraw the rod along the same line, at the same angle, through the same fist, which does not move. Its new length is {ratio}about {round(100 * L / std)} % of the standing hero's height. "
               f"{hold or grip_words(g, frac)}{much}{longer} The cyan tip stays on the side where it already is.")
        one = "the length of the rod" if keep else "the length of every rod"
    # "or hands" only where two hands are on the rod in this copy (a heavy rod, a shouldered long gun): on a one-hand
    # copy the words made ChatGPT stop and ask which hands (RA-I-306)
    both = g in C.TWO_HANDS and not carried and not hold
    same = f"The rod stays in exactly the same hand{' or hands' if both else ''} in each figure."
    held2 = lambda k: figs[k]["rod"] in C.TWO_HANDS and (figs[k]["rod"] != "longgun" or firing(c, k))      # noqa: E731  (a carried long gun is in one hand)
    if g not in C.TWO_HANDS and any(held2(k) for k in change) and not hold:
        # the weapon hand of a two-hand row is the hand of READY's arm: the lead (far) arm's is the FRONT fist, the support
        # hand nearer the tip; a near-arm class's is the REAR fist (the ledger's limb trace, 2026-12-21)
        two = [k for k in change if held2(k)]; far = K.main_arm(c) == "far"
        keepf, gof = ("FRONT", "REAR") if far else ("REAR", "FRONT")
        ends = {"FRONT": "the one nearer the cyan tip", "REAR": "the one nearer the rod's butt end"}
        how += (f" In {names(two) if len(two) < len(change) else 'these figures'} the drawing has TWO hands on the long rod. The new rod is held by ONE hand only: the {keepf} fist, {ends[keepf]}. "
                f"That is the hand of the hero's weapon arm, the {'LEFT' if far else 'RIGHT'}-side shoulder's arm, the arm that holds the rod in this attack's one-hand form; it stays closed round the rod exactly where it is, "
                f"and the short rod runs through it. The {gof} hand, {ends[gof]}, lets go and stays where it is as an empty closed fist. The rod is NEVER moved into the {gof.lower()} hand, and the two hands do not swap. "
                f"This sentence settles which fist keeps the rod: do not ask.")
        same = ("In every other figure the rod stays in exactly the same hand." if len(two) < len(change) or keep else "")
    second = f" The {second_names(lay)[0]} rod with the {second_names(lay)[1]} tip, in the other hand, is NOT changed in any figure." if any(figs[k].get("rod2") for k in holders) else ""
    stands = C.group_name(c, g)
    if carried or hold:                                   # a long gun off its firing rows is carried: the intro does not say "at the shoulder"
        stands = stands.replace(" held at the shoulder", "")
    note = (c.get("copy_notes") or {}).get(g); note = f"\n\n{note.rstrip('.')}." if note else ""
    return f"""Make a copy of {src} with ONE change only: {one}. This copy is a placeholder for my game: a weapon will be drawn over each rod later by code, and this copy's rod stands for {stands}. The change applies to {scope}.{kept}{second}

{how} The rod stays perfectly straight, flat pure green (#00FF00), about 3 pixels thick, with no outline, shading or highlight; ONLY the last 3 pixels at its TIP end are pure cyan (#00FFFF). {every}

Where the new rod is shorter, fill in what the old rod covered (the body, the clothes, or flat magenta); no green or cyan may remain where the old rod was. Where it is longer, it runs on along the same line.

A rod lying on the ground (not held) changes to the same new length about its middle, along the same line, with NO hand or fist drawn on it. A figure that holds no rod stays without one.

{same} The fingers stay drawn OVER the rod, so the rod passes through the fist and shows on both sides of it. Do not move it to the other hand, do not bend it.{note}

Change nothing else, pixel for pixel: the same figures in the same places and at the same size, the same poses, the same colours, the same flat pure magenta (#FF00FF) background, no text or lines. Output the image at the same size as the drawing.
"""


def one_copy(pk, cls: str, c: dict, lay: dict, name: str, std: float, only: str, redo: str | None, extras=None, hold=None) -> bool:
    """One copy of an accepted drawing made again, in a new chat with out/<name>.png pasted (--attach --only bare |
    rod_<group> [--redo <suffix>]): only that prompt and sender are written, under the suffix when one is given, so
    the accepted copy's own prompt, sender and render stay."""
    sfx = f"-{redo}" if redo else ""
    pick = [(f"{name}.png", str(pk / "out" / f"{name}.png"))]
    if only == "bare":
        text = bare(lay, "the attached image", extras)
    elif only.startswith("rod_") and only[4:] in copy_groups(lay):
        text = group_copy(c, lay, only[4:], "the attached image", std, hold)
    else:
        raise SystemExit(f"--only {only}: bare" + "".join(f", rod_{g}" for g in copy_groups(lay)))
    (pk / f"PROMPT_{name}_{only}{sfx}.md").write_text(text)
    ok = sender(pk / "js" / f"{name}_{only}{sfx}.js", f"{cls} {name} {only}{sfx}", text, pick, True)
    print(f"  1 request, its own chat: js/{name}_{only}{sfx}.js; the render is filed as out/{name}-{only}{sfx}.png")
    return ok
