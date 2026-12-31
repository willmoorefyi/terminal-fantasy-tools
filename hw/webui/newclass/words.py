"""The words shared by prompt.py, copies.py and fix.py: a card line or its {placeholder}, a figure's place, key names,
how each hold group's rod is held, THE ROD, the hand rule, THE CHARACTER, the style and output rules."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import poses as P   # noqa: E402

MISSING: list[str] = []
COUNT = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}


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
    """Keys in words; a move's keys are named once, as its attack."""
    out = []
    for k in keys:
        m = C.MOVE_KEY.fullmatch(k)
        out.append(f"the attack {m.group(1).replace('_', ' ')}" if m else k.replace("_", " "))
    return ", ".join(dict.fromkeys(out))


CARRIED = ("It is CARRIED in ONE hand, the weapon hand, at the place and the angle each figure says: the fist closes round the rod about a third of the way along from its butt end, "
           "so a third of the rod shows behind the fist and two thirds, with the cyan tip, beyond it. It is NOT raised to the shoulder and NOT aimed at the enemy in these figures; "
           "the other hand is on it only where a figure says so.")


def grip_words(g: str, frac: float, tip: str = "cyan", carried: bool = False) -> str:
    """How a group's rod is held (plan 3). `carried`: a long gun off its firing rows (one hand, not shouldered)."""
    return (CARRIED if carried and g == "longgun" else _grip(g, frac)).replace("cyan tip", f"{tip} tip")


def firing(c: dict, key: str) -> bool:
    """A key of a move drawn with the long-gun group: the only figures where a long gun is shouldered in both hands."""
    m = C.move_of(c, key)
    return bool(m) and C.row_group(c, m) == "longgun"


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


def rod_words(c: dict, lay: dict, std: float, holds: dict | None = None) -> str:
    """THE ROD: its look, and each hold group on this sheet with its stated length and fist place (decision N4).
    `holds` {group: sentence}: how a group's rod is held on this sheet, in place of the group's usual words (a fix)."""
    holds = holds or {}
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
        fire = [k for k in keys if firing(c, k)]; carry = [k for k in keys if k not in fire]
        if t == "longgun" and c["base_group"] == "longgun" and carry and not holds.get(t):      # shouldered on the firing rows only
            how = grip_words(t, frac, carried=True) if not fire else f"In {names(fire)} (the firing figures): {grip_words(t, frac)} In {names(carry)}: {grip_words(t, frac, carried=True)}"
        else:
            how = holds.get(t) or grip_words(t, frac)
        out.append(f"- {who} stands for {C.group_name(c, t)} and is the same length: about {pct} % of the standing hero's height (about {px} pixels in an image the size of image 2){seen}. {how}")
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


ARM = {"far": ("LEFT", "BLUE", "the shoulder turned toward the enemy, farther from the viewer"), "near": ("RIGHT", "ORANGE", "the shoulder nearer the viewer")}


def prop_on(p: dict, key: str | None) -> bool:
    """Whether a painted prop is drawn on a key (`keys: all`, or a list: a prop put away on the other keys, as the
    jester's marotte on its attack rows). None: any key."""
    return key is None or p.get("keys") == "all" or key in (p.get("keys") or [])


def other_arm_holds(c: dict, lay: dict, f: dict, key: str | None = None) -> str:
    """What the arm that is not the weapon arm does with its hand on a key."""
    if f.get("rod2"):
        return f"holds the {second_names(lay)[0]} rod and never the green one"
    p = next((p for p in c.get("props_painted") or [] if (p.get("model_shield") or p.get("walk")) and prop_on(p, key)), None)
    if p:
        return f"carries {p.get('name', 'the prop')} and never holds the rod"
    return "holds NO rod: its hand is empty"


def arm_words(c: dict, lay: dict, key: str) -> str:
    """Which arm holds the rod on a one-hand key of an attack, named by its shoulder and its stick-figure colour, and
    that the other arm does not (the ledger of 2026-12-21: a wind-up was drawn in the rear arm on both providers)."""
    import skel as K
    f = lay["newclass"]["figures"][key]; arm = K.key_arm(c, key); s, col, wh = ARM[arm]; s2, col2, _ = ARM[K.other(arm)]
    t = (f" WHICH ARM: the rod is in the fist of the arm that grows from the {s}-side shoulder ({wh}; the {col} arm of the stick figure): the same arm in every figure of this attack. "
         f"The arm of the {s2}-side shoulder (the {col2} arm) {other_arm_holds(c, lay, f, key)}.")
    e = K.entry(c, key)[0]; sh = 35 + float(K.spec_of(c, key).get("lean") or 0)
    if arm == "far" and C.key_no(key) == 1 and "main" in e and float(e["main"][0]) >= sh - 6:      # a fist at or behind its own shoulder
        t += (f" The rod fist is raised or drawn back in this figure, and it has NOT changed arms: follow it down its forearm and upper arm to the {s}-side shoulder. "
              f"Do NOT draw the rod in the {s2}-side shoulder's arm, the rear arm, even though a rear arm is the usual one to wind up.")
    return t


def lead_words(c: dict, lay: dict, row: list[str]) -> str:
    """The header sentence of a one-hand attack: the weapon arm by its shoulder, the same in every figure."""
    import skel as K
    arm = K.key_arm(c, row[0]); s, col, wh = ARM[arm]; s2, col2, _ = ARM[K.other(arm)]
    sh = shield_of(c, row[0])
    return (f" THE WEAPON ARM of this attack is the arm of the {s}-side shoulder ({wh}; {col} in the stick figures), in all {COUNT[len(row)]} figures: the wind-up is made by that arm, lifting or folding back from its own shoulder, "
            f"and the same arm strikes and follows through. At every moment the arm of the {s2}-side shoulder ({col2}) {other_arm_holds(c, lay, lay['newclass']['figures'][row[0]], row[0])}; the two arms never exchange the rod, "
            "also where a fist is drawn back behind the head or beside the hip"
            + (f", and {sh} never passes to the rod arm, also where the body turns or the rod arm reaches past it." if sh and not lay["newclass"]["figures"][row[0]].get("rod2") else "."))


def shield_of(c: dict, key: str | None = None) -> str | None:
    """The name of the prop the other arm carries (a shield: `model_shield` or `walk`) on a key, or None."""
    p = next((p for p in c.get("props_painted") or [] if (p.get("model_shield") or p.get("walk")) and prop_on(p, key)), None)
    return p.get("name", "the prop") if p else None


TWO_ROD_KEYS = ("KNEEL", "DEFEND")      # (RA-I-303: KNEEL trailed both rods from one fist; DEFEND drew two green rods in one fist)


def one_rod_a_fist(lay: dict, f: dict, key: str, differs: bool) -> str:
    """A two-rod figure of KNEEL or DEFEND: one rod to a fist, counted. `differs`: the card poses the figure itself, so
    image 2's figure there (one rod, one rod fist) is not where the two fists go."""
    if not f.get("rod2") or key not in TWO_ROD_KEYS:
        return ""
    n1, n2 = second_names(lay)
    t = (f" ONE ROD A FIST: this figure has exactly TWO rods, one green rod with a cyan tip and one {n1} rod with a {n2} tip, and TWO closed fists, each round ONE rod: "
         f"the green rod alone in its fist and the {n1} rod alone in the other fist. No fist holds two rods, no rod is drawn twice (never two green rods), neither fist is empty, "
         "and the two rods never start from the same fist or cross inside one.")
    if differs:
        t += (" Image 2's figure in this place shows ONE rod in ONE fist: do not put both rods in that fist or beside it. "
              "The second fist is apart from it, where the stick figure of this place shows the other hand, and its rod starts there.")
    return t


def second_names(lay: dict) -> tuple[str, str]:
    n = (lay["newclass"].get("second_rod") or {}).get("names") or ["orange", "blue"]
    return n[0], n[1]


STYLE = """- Crisp hand-placed pixel art at the SAME pixel size as image 1: every art pixel a clean square block of one colour, no anti-aliasing, no blur, no painterly shading, no noise.
- Light from the upper left: highlights upper-left, shade lower-right.
- Facing LEFT (toward the left edge), body turned a little toward the viewer, as in image 2.
- The same proportions as image 1: about 5 heads tall, a big head, a sturdy body. Every figure the same size as the figures of image 2.

"LEFT-side" always means the hand, arm, leg or foot nearer the LEFT edge of the image; "RIGHT-side" the one nearer the RIGHT edge."""
BACKGROUND = ("A flat pure magenta (#FF00FF) background filling the whole image, the same width-to-height shape as image 2. No text, labels, numbers, box lines, grid lines, ground line, shadows, motion lines, dust or effects: "
              "only the figures and their rods on plain magenta.")


def prop_notes(p: dict, keys: list[str] | None) -> str:
    """A prop's sentences that hold only on some keys: those whose keys this sheet (or fix) draws, each naming them."""
    out = []
    for n in p.get("notes") or []:
        on = [k for k in n["keys"] if keys is None or k in keys]
        if on:
            out.append(f" In {', '.join(k.replace('_', ' ') for k in on)}: {n['text'].rstrip('.')}.")
    return "".join(out)


def carried(c: dict, key: str, text: str) -> str:
    """A carried prop (a shield: `walk` or `model_shield`) named in every figure's own paragraph that does not name it
    yet (the ledger of 2026-12-22: stated once for the sheet, the cleric's buckler was left off four figures)."""
    out = ""
    for p in c.get("props_painted") or []:
        name = p.get("name") or "the prop"
        if not (p.get("walk") or p.get("model_shield")) or not (p["keys"] == "all" or key in p["keys"]):
            continue
        if name.split()[-1].lower() not in text.lower():
            out += f" {name[0].upper() + name[1:]} is drawn in this figure too, on the same arm as in every other figure: it is never left out, even where image 2's figure shows none."
    return out


def corr(c: dict, key: str) -> str:
    """The card's correction for a key (`corrections: {KEY: text}`): what an earlier render got wrong there."""
    t = (c.get("corrections") or {}).get(key)
    return f" CORRECTION, the most important point of this figure: {t.rstrip('.')}." if t else ""


def sheet_notes(c: dict, sheet: str, first: bool = False) -> str:
    """The CORRECTIONS section of a sheet (`sheet_notes: {all | A | W | C | D | E | F | G: [lines]}`), or nothing. `first`: the
    sheet has no accepted render yet, so nothing was got wrong: the lines stand under a neutral heading."""
    n = c.get("sheet_notes") or {}
    lines = list(n.get("all") or []) + list(n.get(sheet) or [])
    if not lines:
        return ""
    head = "POINTS TO GET RIGHT ON THIS SHEET (they come before everything else)" if first else "CORRECTIONS (earlier drawings got these wrong; they come before everything else)"
    return head + "\n\n" + "\n".join("- " + x for x in lines) + "\n\n"


def no_weapon(c: dict) -> bool:
    """The pair sheet paints no weapon (`signature_weapon.what: none`): what the hero holds there is a prop."""
    return str(c["signature_weapon"].get("what")).strip().lower() == "none"


def character(card: dict, cls: str, keys: list[str] | None = None) -> str:
    """THE CHARACTER; `keys`: the keys this image draws (a prop's per-key notes are given for those only)."""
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
        if p.get("away") and keys is not None and not any(prop_on(p, k) for k in keys):
            lines.append("- " + p["away"].rstrip(".") + ".")      # a prop put away on every figure of this image
            continue
        on = p["keys"] if p["keys"] == "all" or keys is None else [k for k in p["keys"] if k in keys]      # (of a listed prop: the keys this image draws)
        where = "in every figure" if on == "all" or (keys is not None and len(on) == len(keys)) else "in " + ", ".join(k.replace("_", " ") for k in on)
        lines.append(f"- {p['prop'].rstrip('.')}. It is part of the hero, drawn {where}, and is never in the rod hand." + prop_notes(p, keys))
    what = val(sig["what"], "signature_weapon.what: the weapon painted on the pair sheet")
    if no_weapon(c):
        lines.append("- Image 1 paints no weapon: what the hero holds there is a prop, drawn only as the lines above say.")
    else:
        lines.append(f"- The weapon painted in image 1 ({what}) is " + ("NOT drawn in any figure: my game draws the equipped weapon over the rod." if not keep
                     else "drawn only where a figure below says so; everywhere else it is left out."))
    if c["role"] == "promoted":
        lines.append("- Promoted class: " + val(c["changes"], "changes: what the promoted class changes beyond the outfit"))
    lines.append("- Use only these colours, plus the rod's marker colours. No new colours, gradients, glows or soft shading.")
    return "\n".join(lines)


def sticks(c: dict, lay: dict, n: int, name: str) -> tuple[str, str]:
    """The stick-figure diagram (skeleton.sheet) in a prompt: its line in the image list and its section."""
    import skel as K
    figs = lay["newclass"]["figures"]; keys = lay["keys"]
    arm = {K.key_arm(c, k) for k in keys if figs[k].get("rod") and figs[k]["rod"] not in C.NO_FIST}
    col = {"far": "BLUE", "near": "ORANGE"}
    hover = any(figs[k].get("rod") == "float" for k in keys); mount = any(figs[k].get("rod") == "mount" for k in keys)
    held = (f" The green line is the rod: it ends in the hand of the {col[next(iter(arm))]} arm." if len(arm) == 1
            else " The green line is the rod: in each row it is in the hand of the arm the diagram gives it." if arm else "")
    two = f" The second line, in the {second_names(lay)[0]} rod's colours, is the other rod: it stays in the other arm's hand in the same way." if any(figs[k].get("rod2") for k in keys) else ""
    img = (f"{n}. `sticks_{name}.png`, THE STICK FIGURES: a diagram, not art. One stick figure per figure of this image, at the same place and the same size as in image 2. "
           "Read from it which arm is which and where each hand and the rod are. Do NOT draw it.")
    sec = (f"THE STICK FIGURES (image {n})\n\n"
           f"Each stick figure shows where the head, the two shoulders, elbows and hands, the hips, the knees and the feet of that figure go, and where the rod goes. It faces left, like the hero. "
           "ORANGE is the arm NEARER the viewer; BLUE is the arm FARTHER from the viewer. BROWN is the near leg; TEAL is the far leg."
           + held + two + (" A green line that touches no hand is a rod that hovers: no hand holds it." if hover else "")
           + (f" The green line along a forearm is the mounted rod: it lies on the forearm of the {col[K.main_arm(c)]} arm in every figure and is in no hand." if mount else "")
           + " The rod stays in the same coloured arm's hand in every figure of this row: it never passes to the other arm, also where the arms cross or the body turns. "
           "Image 2 and the descriptions give the pose; the stick figure settles which arm is which, which hand holds the rod and which way the rod's tip points. "
           "Do not draw the stick figure, its colours, its lines, its frames or its labels: none of it is part of the picture, and the hero's arms and legs keep their own colours.")
    return img, sec


def walk_hem(c: dict, ref: str | None = None) -> str:
    """Sheet W's hem rule: a card's `long_garment` at its stated length (RA-I-304), else the hem above the hip join.
    `ref`: the image a fix attaches in place of `sheetA_bare.png`, in the prompt's words."""
    lg = c.get("long_garment")
    if not lg:
        return P.WALK_HEM
    t = P.WALK_LONG.format(NAME=lg["name"].upper(), name=lg["name"], reaches=lg["reaches"], legs=lg["legs"][0].upper() + lg["legs"][1:].rstrip("."))
    return t.replace("`sheetA_bare.png` (my hero in this view)", ref) if ref else t


def walk_long_fig(c: dict, key: str, ref: str | None = None) -> str:
    """The garment's length again in a walk figure's own paragraph, or nothing."""
    lg = c.get("long_garment")
    if not lg or key not in P.WALK:
        return ""
    t = P.WALK_LONG_FIG.format(Name=lg["name"][0].upper() + lg["name"][1:], reaches=lg["reaches"], legs_lc=lg["legs"].rstrip("."))
    return t.replace("`sheetA_bare.png`", ref) if ref else t
