"""A second form of a drawing prompt for a provider that refuses an attachment (Gemini, 2026-12-22: "can't help with
that image. Try uploading another image" on the sage's sheet A, twice): `prompt.py <class> <sheet> --look none` leaves
`look.png` out (the outfit list and the other images carry the design), `--look <file>` attaches another file of the
pack in its place (a crop of the pair sheet). Only the drawing's prompt and sender are written, as
PROMPT_<name>-<tag>.md and js/<name>_draw-<tag>.js; the render is filed as out/<name>.png like any drawing."""
import re

NUM = ["zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven"]
ART = "the concept art (a picture that is not attached)"


def without(text: str, files: list) -> tuple[str, list]:
    """The prompt with image 1 (`look.png`) left out: the list line dropped, every other image one number lower."""
    files = files[1:]; n = len(files)
    lines = [x for x in text.split("\n") if not x.startswith("1. `look.png`")]
    t = "\n".join(lines).replace("image 1", "{LOOK}")
    t = re.sub(r"^(\d)\. `", lambda m: f"{int(m.group(1)) - 1}. `", t, flags=re.M)
    t = re.sub(r"\bimage (\d)\b", lambda m: f"image {int(m.group(1)) - 1}", t)
    t = re.sub(r"\b(%s) images are attached, numbered 1 to \d" % "|".join(NUM[1:]), f"{NUM[n]} images are attached, numbered 1 to {n}", t)
    t = t.replace("exactly as in {LOOK}, in every figure", "exactly as the list below describes, in every figure")
    t = t.replace("pixel size as {LOOK}", "pixel size as image 1").replace("as in {LOOK}", "as in image 1")
    t = t.replace("only the look changes, to {LOOK}'s", "only the look changes, to the one described under THE CHARACTER")
    t = t.replace("{LOOK}'s", "the concept art's").replace("{LOOK}", ART)
    note = ("NO PICTURE OF THE HERO'S LOOK IS ATTACHED: the list under THE CHARACTER is the only authority for the outfit and the colours; follow it item by item, with exactly the colours it names.\n\n")
    return t.replace("THE CHARACTER, WHICH MUST NOT CHANGE", note + "THE CHARACTER, WHICH MUST NOT CHANGE", 1), files


def swapped(text: str, files: list, pk, look: str) -> tuple[str, list]:
    """The prompt with another file of the pack attached in place of `look.png`."""
    p = pk / look
    if not p.exists():
        raise SystemExit(f"--look {look}: {p} is not there")
    return text.replace("`look.png`", f"`{look}`").replace("in seven poses, enlarged", "enlarged"), [(look, str(p))] + files[1:]
