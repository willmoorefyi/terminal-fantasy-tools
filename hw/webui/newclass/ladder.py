"""ladder.py [<class> <name>]   the Gemini sender variants of a request its content filter refused (REFUSALS.md).

A refused request costs no image, so each refused drawing or copy gets a ladder: rung 1 changes one thing, rung 2
adds a second change to it, and so on; the first rung that draws names the cause. Nothing accepted is touched and
the standard prompt and senders stay. For a drawing, rung n is PROMPT_<name>-g<n>.md and js/<name>_draw-g<n>.gem.js,
and its render is filed as out/<name>.png (the bare copy and the kept copies follow in the same chat with the
standard senders). A rung with another pose model has its own guide and layout under the name <name>-g<n> and is
filed as out/<name>-g<n>.png. For a copy, rung n is PROMPT_<name>_rod_<group>-g<n>.md and
js/<name>_rod_<group>-g<n>.gem.js, a new chat with the accepted drawing attached, filed as out/<name>-rod_<group>.png.
The rungs are the data below (LADDERS); with no arguments every ladder is written.
"""
from __future__ import annotations

import json
import os
import re
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import altlook  # noqa: E402
import common as C  # noqa: E402
import guide as G  # noqa: E402
import prompt as P  # noqa: E402
import send  # noqa: E402
from copies import group_copy  # noqa: E402

GUIDE_WORDS = [("a black mage in", "a mage in"), ("a black wizard in", "a mage in"), ("a white mage in", "a healer in"), ("a white wizard in", "a healer in"),
               ("a red mage in", "a swordsman in"), ("a red wizard in", "a swordsman in")]
PLAIN_DARK = """- Head: a smooth rounded helmet that covers the whole head, dark blue-grey (#292D40, #1E202E, highlights #373D55, #49516D). Its front has a narrow level opening at eye height and a narrow upright opening below it, both dark inside (#0C0C15, #141521): no face and no eyes show.
- Body: a long shirt of small dark blue-grey rings that reaches the middle of the thigh (#1E202E, #292D40, a regular pattern of #373D55), with a narrow plate on the chest and one rounded plate on each shoulder (#292D40, #373D55, edge highlights #49516D, #5E6888, #7B85A2).
- Arms: sleeves of the same rings, a small round plate on each elbow (#292D40, #373D55) and dark gloves (#1E202E, #141521).
- Waist: a black belt (#141521) and a muted violet-grey sash knotted at the hip with one short trailing end (#625271, light #837297, shade #41334E, #2B2337).
- Legs and feet: leggings of the same rings (#1E202E, #292D40), a small plate on each knee and dark boots with plated toes (#141521, #292D40, highlight #373D55).
- Never: nothing on top of the helmet, no cape, no bare skin, no face; no glow anywhere; no red, brown, green or cyan in the outfit."""

# request -> rungs, each (step, note[, data]); steps add up from the first rung to the last
LADDERS = {
    ("dark_fighter_hero", "A"): [
        ("nolook", "look.png is not attached; the outfit list carries the design"),
        ("name", "the class is called MAIL-CLAD FIGHTER in the prompt", {"NIGHT FIGHTER": "MAIL-CLAD FIGHTER"}),
        ("words", "no 'ancient Greek' helm, 'blackened mail' or 'hauberk'; the guide's character is 'a fighter'", [
            (", of the ancient Greek kind: its face opening is", ". Its face opening is"), ("a dark close helm", "a dark helmet"), ("a long hauberk of blackened mail", "a long shirt of dark grey mail"),
            ("a red-and-silver warrior with spiky brown hair and a round shield", "a fighter in red and silver with a round shield")]),
        ("outfit", "the outfit list in plain shapes and colours only (no helm, hauberk, cops or breastplate words)", PLAIN_DARK),
        ("model", "another pose model as the guide (the thief in place of the warrior); its own guide and layout", "thief"),
    ],
    ("chronomancer", "W2"): [
        ("nolook", "look.png is not attached; the outfit list carries the design"),
        ("name", "the class is called CLOCK MAGE in the prompt", {"CHRONOMANCER": "CLOCK MAGE"}),
        ("words", "no mention of the concept's floating clock faces or its clock-topped staff; the guide's character is 'a healer'", [
            (r"re:- Never: no clock face, gear or other thing floating in the air \([^)]*\), no glow", "- Never: nothing floating in the air, no glow"),
            (r"re:; the tall ring-topped staff of [^;]*is not drawn", ""), (r"re:\n- The weapon painted in [^\n]*", ""), (r"re: None of [^.]*floating clock faces and gears\.", "")]),
        ("crop", "the view image is one figure cut from sheet A's bare copy, not the whole sheet", "READY"),
    ],
    ("necromancer", "C2"): [
        ("nolook", "look.png is not attached; the outfit list carries the design"),
        ("name", "the class is called GREY-ROBED MAGE and its base class COAT MAGE in the prompt", {"NECROMANCER": "GREY-ROBED MAGE", "WARLOCK": "COAT MAGE"}),
        ("words", "the rows are SHORT THRUST and CALL, not DAGGER STAB and INVOKE; 'thin' and 'ivory-coloured' for 'gaunt' and 'bone-coloured'", [
            ("DAGGER STAB", "SHORT THRUST"), ("a KNIFE (a short dagger)", "a SHORT BLADE"), ("INVOKE", "CALL"), ("bone-coloured", "ivory-coloured"), ("never a bony mask", "never a mask"), ("gaunt", "thin"), ("hollow cheeks", "sunken cheeks"),
            ("hollow-cheeked", "thin-cheeked"), (r"re:\n- The weapon painted in [^\n]*", ""), (r"re:; the horned staff of [^;]*is not drawn", "")]),
        ("crop", "the view image is one figure cut from the new sheet A's bare copy, not the whole sheet", "READY"),
    ],
}
COPY_STEPS = [("plain", "the text names no class, no weapon and no game: 'make every green bar this long, change nothing else'"),
              ("grey", "the attached drawing's figures are turned grey (the bars and the background keep their colours); the copy is then read for the bars only")]
COPIES = [("warlock", "A", "pole"), ("warlock", "W", "pole"), ("warlock", "D", "pole"), ("chronomancer", "D", "pole")]
VIEWS = {("necromancer", "C2"): "A2"}


def swap(text: str, pairs) -> str:
    for a, b in pairs:
        text = re.sub(a[3:], b, text) if a.startswith("re:") else text.replace(a, b)
    return text


def crop_view(pk, view: str, key: str) -> str:
    """One figure of sheet A's bare copy, cut by that sheet's layout; the file's path."""
    lay = json.loads((pk / f"layout_{view}.json").read_text()); im = Image.open(pk / "out" / f"{view}-bare.png").convert("RGB")
    k = im.width / lay["canvas"][0]; x0, y0 = lay["newclass"]["slots"][key]
    out = pk / f"view_{view}_{key.lower()}.png"
    im.crop((round(x0 * k), round(y0 * k), round((x0 + C.SLOT) * k), round((y0 + C.SLOT) * k))).save(out)
    return str(out)


def grey(pk, name: str) -> str:
    """The drawing with its figures in grey; the rod colours and the magenta background are kept."""
    a = np.asarray(Image.open(pk / "out" / f"{name}.png").convert("RGB")).astype(np.float64)
    keep = ~C.fg_mask(a.astype(np.uint8)) | C.rod_masks(a.astype(np.uint8))[0] | C.rod_masks(a.astype(np.uint8))[1]
    g = np.repeat((0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2])[..., None], 3, axis=2)
    out = pk / f"grey_{name}.png"
    Image.fromarray(np.where(keep[..., None], a, g).astype(np.uint8)).save(out)
    return str(out)


def drawing_ladder(cls: str, name: str, rungs: list) -> list[str]:
    card, _ = C.load_card(cls); c = card["classes"][cls]; pk = C.pack(cls); sheet = name[0]
    P.VIEW = VIEWS.get((cls, name)); view = P.VIEW or C.live(c, "A"); out = []
    for n in range(1, len(rungs) + 1):
        steps = rungs[:n]; tag = f"g{n}"; nm = name; lay = None
        model = next((s[2] for s in steps if s[0] == "model"), None)
        if model:                                   # another pose model: its own guide, layout and file name
            nm = f"{name}-{tag}"; old = c["model"]; c["model"] = model
            C.MODEL = {cls: model}; lay = G.build(cls, sheet, nm, True); text, files = P.drawing(card, cls, sheet, lay, nm); c["model"] = old; C.MODEL = {}
        else:
            lay = json.loads((pk / f"layout_{name}.json").read_text()); text, files = P.drawing(card, cls, sheet, lay, name)
        for s in steps:
            if s[0] == "nolook":
                text, files = altlook.without(text, files)
            elif s[0] == "name":
                text = swap(text, s[2].items())
            elif s[0] == "words":
                text = swap(text, list(s[2]) + GUIDE_WORDS)
            elif s[0] == "outfit":
                a = text.index("Check each item:\n\n") + len("Check each item:\n\n"); b = text.index("\n- The hero's colours")
                text = text[:a] + s[2] + text[b:]
            elif s[0] == "crop":
                files = [(f, crop_view(pk, view, s[2]) if f == "sheetA_bare.png" else p) for f, p in files]
                text = text.replace("the hero already drawn in this style, without a rod.", "one figure of the hero already drawn in this style, without a rod.")
        stem = f"{nm}" if model else f"{name}-{tag}"
        (pk / f"PROMPT_{stem}.md").write_text(text)
        ok = send.sender(pk / "js" / (f"{nm}_draw.js" if model else f"{name}_draw-{tag}.js"), f"{cls} {stem}", text, files, True)
        out.append(f"{tag}  {'js/' + (nm + '_draw' if model else name + '_draw-' + tag) + '.gem.js':34s} {'' if ok else '(NOT written: an attachment is missing) '}+ {steps[-1][1]}")
    return out


def copy_ladder(cls: str, name: str, group: str) -> list[str]:
    card, _ = C.load_card(cls); c = card["classes"][cls]; pk = C.pack(cls); out = []
    lay = json.loads((pk / f"layout_{name}.json").read_text()); std = C.atlas(c["model"])[0]["native_heights"]["ready"]
    text = group_copy(c, lay, group, "the attached image", std)
    text = swap(text, [(r"re:This copy is a placeholder for my game:[^.]*\.", "It is a diagram: small figures on magenta, each with a straight green bar that ends in a few cyan pixels."),
                       (r"re:\brods\b", "bars"), (r"re:\brod\b", "bar"), ("standing hero's height", "standing figure's height")])
    for n, (step, note) in enumerate(COPY_STEPS, 1):
        t = text; pick = [(f"{name}.png", str(pk / "out" / f"{name}.png"))]
        if step == "grey":
            pick = [(f"{name}.png", grey(pk, name))]
            t = "The figures of the attached image are grey on purpose: keep them grey.\n\n" + t
        stem = f"{name}_rod_{group}-g{n}"
        (pk / f"PROMPT_{stem}.md").write_text(t)
        ok = send.sender(pk / "js" / f"{stem}.js", f"{cls} {stem}", t, pick, True)
        out.append(f"g{n}  {'js/' + stem + '.gem.js':34s} {'' if ok else '(NOT written: an attachment is missing) '}{'+ ' if n > 1 else ''}{note}")
    return out


if __name__ == "__main__":
    send.VIA = "gemini"; a = sys.argv[1:]
    for (cls, name), rungs in LADDERS.items():
        if not a or a == [cls, name]:
            print(f"{cls} {name} (drawing)"); print("\n".join("  " + x for x in drawing_ladder(cls, name, rungs)))
    for cls, name, group in COPIES:
        if not a or a == [cls, name]:
            print(f"{cls} {name} rod_{group} (copy)"); print("\n".join("  " + x for x in copy_ladder(cls, name, group)))
