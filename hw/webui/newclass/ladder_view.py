"""ladder_view.py   the Gemini senders of a class whose own drawn figure is refused as an attachment (REFUSALS.md).

dark_fighter_hero (2026-12-23): sheet A drew without look.png, but every new chat that attaches its drawn figure
(out/A.png, out/A-bare.png) is refused. Sheets W, D and C normally attach sheet A's bare copy as the view, and the
promoted class's sheet A normally attaches the base class's drawing as the sheet to redraw. Four rungs each, all
without look.png, each a different way to show the hero (unlike ladder.py's, they do not add up):
  s1  the request is a follow-up in sheet A's own chat: nothing of the hero is attached, "the sheet you drew above"
  s2  a new chat with ONE figure cut from sheet A's bare copy (READY)
  s3  that figure as a flat one-colour silhouette, and the outfit list in plain shapes and colours
  s4  no figure at all: an image of the outfit's colour swatches, and the plain outfit list
Sheets W, D, C of both classes: PROMPT_<sheet>-s<n>.md, js/<sheet>_draw-s<n>.gem.js, filed as out/<sheet>.png; the bare
copy follows in the same chat with the standard js/<sheet>_bare.gem.js. The promoted class poses W and D from the
classic model (its card's `own_pose`): the base class's drawn sheets cannot be attached either.
death_knight_hero A: s1 is PROMPT_A-s1.md / js/A_draw-s1.gem.js (the base's sheet above is redrawn; filed as out/A.png);
s2 to s4 pose the sheet from the classic model, with their own guide and layout under the name A-s
(PROMPT_A-s-s<n>.md, js/A-s_draw-s<n>.gem.js, filed as out/A-s.png; the card then needs `live: {A: A-s}`).
"""
from __future__ import annotations

import json
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import altlook  # noqa: E402
import common as C  # noqa: E402
import guide as G  # noqa: E402
import prompt as P  # noqa: E402
import send  # noqa: E402
from ladder import PLAIN_DARK, crop_view  # noqa: E402

BASE, PROMOTED = "dark_fighter_hero", "death_knight_hero"
PLAIN_DEATH = """- Head: a large smooth helmet that covers the whole head, black-blue (#1C1F30, #262B42, highlights #343C57, #465172), with one short curved crest rising from each temple (#262B42, #343C57, tips #616E91) and a narrow level opening at eye height; inside the opening only two small violet dots (#B465E4, #ECADFF), drawn in every figure.
- Body: smooth black-blue plates over the whole body (#1C1F30, #262B42, #131421, edge highlights #343C57, #465172, #616E91, #828CB0): a large layered plate with a few short studs on each shoulder, a shaped chest plate with a violet crescent in its middle (#823CA9, #B465E4, shade #613280), plated arms and gloves.
- Cape: a long cape from the shoulders to the ankles, black outside (#131421, #1C1F30) with a deep purple lining (#251734, #342046, #482962, light #613280), its lower edge cut into uneven points.
- Legs and feet: plated legs and pointed boots in the same black-blue (#1C1F30, #262B42, highlight #343C57).
- Never: no shield, no bare skin, no face; the two dots and the crescent are flat colours with no glow, halo or rays; no red, brown, grey-white, green or cyan in the outfit."""
ABOVE = ("This request continues this chat. Draw the SAME character as on the sheet you drew above in this chat (sheet A): the same outfit, colours, proportions, pixel size and style. "
         "Nothing of that character is attached again: look at your own drawing above.\n\n")
NUM = altlook.NUM


def recount(t: str, n: int) -> str:
    if n == 1:
        return re.sub(r"\b(%s) images are attached, numbered 1 to \d in the order of their file names below" % "|".join(NUM[1:]), "One image is attached (image 1)", t)
    return re.sub(r"\b(%s) images are attached, numbered 1 to \d" % "|".join(NUM[1:]), f"{NUM[n]} images are attached, numbered 1 to {n}", t)


def drop(text: str, files: list, fname: str, phrase: str) -> tuple[str, list]:
    """The prompt without the attachment `fname`: its list line goes, `image k` becomes `phrase`, later images move up."""
    k = [f for f, _ in files].index(fname) + 1
    t = "\n".join(x for x in text.split("\n") if not x.startswith(f"{k}. `{fname}`"))
    t = re.sub(r"^(\d)\. `", lambda m: f"{int(m.group(1)) - (int(m.group(1)) > k)}. `", t, flags=re.M)
    t = re.sub(r"\bimage (\d)\b", lambda m: "{GONE}" if int(m.group(1)) == k else f"image {int(m.group(1)) - (int(m.group(1)) > k)}", t)
    files = [x for x in files if x[0] != fname]
    return recount(t.replace("{GONE}", phrase), len(files)), files


def add(text: str, files: list, fname: str, path: str, line: str) -> tuple[str, list]:
    """One more attachment at the end of the list."""
    n = len(files) + 1; last = max(i for i, x in enumerate(text.split("\n")) if re.match(r"^\d\. `", x))
    rows = text.split("\n"); rows.insert(last + 1, f"{n}. `{fname}`, {line}")
    return recount("\n".join(rows), n), files + [(fname, path)]


def plain(text: str, outfit: str) -> str:
    a = text.index("Check each item:\n\n") + len("Check each item:\n\n"); b = text.index("\n- The hero's colours")
    return text[:a] + outfit + text[b:]


def silhouette(src: str, colour: str) -> str:
    a = np.asarray(Image.open(src).convert("RGB")).copy(); a[C.fg_mask(a)] = C.hex_rgb(colour)
    out = src.replace(".png", "_flat.png"); Image.fromarray(a).save(out)
    return out


def swatches(pk, c: dict) -> str:
    cols = [x["hex"] for x in c["palette"]]; s = 96; im = Image.new("RGB", (s * 8, s * ((len(cols) + 7) // 8)), (255, 0, 255)); d = ImageDraw.Draw(im)
    for i, h in enumerate(cols):
        d.rectangle([i % 8 * s + 6, i // 8 * s + 6, i % 8 * s + s - 7, i // 8 * s + s - 7], fill=C.hex_rgb(h))
    out = pk / "swatches.png"; im.save(out)
    return str(out)


FIG = "one figure of {who} already drawn in this style, without a rod. Use it for the size, the proportions and how the outfit looks from this side."
FLAT = "a flat silhouette of {who}: its size, proportions and outline only. The outfit and the colours are those of the list under THE CHARACTER."
SWATCH = "not a figure but colour swatches: one square of each colour of the hero's outfit. Use exactly these colours; the outfit is the list under THE CHARACTER."


def view_rungs(text: str, files: list, pk, c: dict, outfit: str, crop: str, who: str, label: str) -> dict:
    """s2..s4 of a prompt whose list has (or gets) the line of file `label`, the view of the hero."""
    def put(path, line, t=text):
        if label in [f for f, _ in files]:
            k = [f for f, _ in files].index(label) + 1
            rows = [re.sub(r"^(%d\. `%s`, [^:]*: ).*" % (k, re.escape(label)), lambda m: m.group(1) + line, x) for x in t.split("\n")]
            return "\n".join(rows), [(f, path if f == label else p) for f, p in files]
        return add(t, files, label, path, "THE HERO BEFORE PROMOTION: " + line)
    flat = silhouette(crop, c["palette"][0]["hex"])
    return {"s2": put(crop, FIG.format(who=who)), "s3": put(flat, FLAT.format(who=who), plain(text, outfit)),
            "s4": put(swatches(pk, c), SWATCH, plain(text, outfit))}


def write(pk, cls: str, stem: str, sender: str, text: str, files: list, new_chat: bool, note: str) -> str:
    (pk / f"PROMPT_{stem}.md").write_text(text)
    ok = send.sender(pk / "js" / f"{sender}.js", f"{cls} {stem}", text, files, new_chat)
    return f"  js/{sender + '.gem.js':26s} {'' if ok else '(NOT written: an attachment is missing) '}{note}"


NOTES = {"s1": "a follow-up in sheet A's chat: nothing of the hero attached", "s2": "a new chat, one figure cut from sheet A's bare copy",
         "s3": "that figure as a flat silhouette, the outfit list in plain shapes and colours", "s4": "no figure: colour swatches and the plain outfit list"}


def sheets(cls: str, outfit: str) -> None:
    """Sheets W, D and C of a class whose sheet A is accepted: four rungs each; an accepted sheet is left alone."""
    card, _ = C.load_card(cls); c = card["classes"][cls]; pk = C.pack(cls); crop = crop_view(pk, C.live(c, "A"), "READY")
    for sheet in "WDC":
        if (pk / "out" / f"{C.live(c, sheet)}.png").exists():
            print(f"{cls} {sheet}: accepted, nothing written"); continue
        lay = G.build(cls, sheet, sheet, False); text, files = altlook.without(*P.drawing(card, cls, sheet, lay, sheet))
        print(f"{cls} {sheet}")
        t1, f1 = drop(text, files, "sheetA_bare.png", "the sheet you drew above in this chat")
        print(write(pk, cls, f"{sheet}-s1", f"{sheet}_draw-s1", ABOVE + t1, f1, False, NOTES["s1"]))
        for tag, (t, f) in view_rungs(text, files, pk, c, outfit, crop, "the hero", "sheetA_bare.png").items():
            print(write(pk, cls, f"{sheet}-{tag}", f"{sheet}_draw-{tag}", t, f, True, NOTES[tag]))


def promoted_a() -> None:
    card, _ = C.load_card(PROMOTED); c = card["classes"][PROMOTED]; pk = C.pack(PROMOTED); bpk = C.pack(BASE)
    if (pk / "out" / f"{C.live(c, 'A')}.png").exists():
        print(f"{PROMOTED} A: accepted, nothing written"); return
    print(f"{PROMOTED} A")
    lay = G.build(PROMOTED, "A", "A", False); text, files = altlook.without(*P.drawing(card, PROMOTED, "A", lay, "A"))      # the redraw of the base's sheet
    if "THE SHEET TO REDRAW" in text:
        t1, f1 = drop(text, files, "guide_A.png", "the sheet you drew above in this chat")
        head = ABOVE.replace("Draw the SAME character as on", "Redraw, figure for figure, in the same places and poses,").replace(
            ": the same outfit, colours, proportions, pixel size and style.", " as the promoted class described below: the same pixel size and style, the new outfit and colours.")
        print(write(pk, PROMOTED, "A-s1", "A_draw-s1", head + t1, f1, False, "a follow-up in the base class's sheet A chat: that sheet, redrawn; only the stick figures attached"))
    else:
        print("  s1 NOT written: the base class's sheet A is not accepted yet")
    C.OWN = {PROMOTED: list(C.A_KEYS)}                 # s2..s4: the classic model poses the sheet, not the base's drawing
    card, _ = C.load_card(PROMOTED); c = card["classes"][PROMOTED]
    lay = G.build(PROMOTED, "A", "A-s", True); text, files = altlook.without(*P.drawing(card, PROMOTED, "A", lay, "A-s")); C.OWN = {}
    import shutil
    crop = str(pk / "view_base_ready.png"); shutil.copy(crop_view(bpk, "A", "READY"), crop)
    for tag, (t, f) in view_rungs(text, files, pk, c, PLAIN_DEATH, crop, "the hero before promotion (the same person, in the earlier outfit)", "before.png").items():
        print(write(pk, PROMOTED, f"A-s-{tag}", f"A-s_draw-{tag}", t, f, True, NOTES[tag].replace("sheet A's bare copy", "the base class's sheet A bare copy") + "; classic-model poses, filed as out/A-s.png"))


if __name__ == "__main__":
    send.VIA = "gemini"
    sheets(BASE, PLAIN_DARK); promoted_a(); sheets(PROMOTED, PLAIN_DEATH)
