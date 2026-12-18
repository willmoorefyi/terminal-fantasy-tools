"""Family eval harness: render the judge rubric of one weapon family from the template rubric.md.

  python3 -I -B rubric.py --family hammer --out FILE        one family's rubric (what a judge is given)
  python3 -I -B rubric.py --all DIR                         DIR/rubric_<family>.md for every family
  python3 -I -B rubric.py --selftest [--sword tools/rubric.md]

The template is the frozen sword rubric (tools/rubric.md, revision 4) with its sword-specific lines opened up as the
design's section 5 says. A judge gets ONE rendered file: its own family's nouns and notes, nothing about the others.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "rubric.md"
SWORD = HERE.parent / "sword_eval" / "rubric.md"   # the sword harness (scratch name: tools/)
# family -> (the weapon noun, what the hand grips, the far end's name); design section 5: {part} = hilt for blades,
# lower haft for hammer and axe, pole for staff, handle for nunchaku, base for claw
WORDS = {
    "hammer": ("hammer", "lower haft", "head"), "axe": ("axe", "lower haft", "head"),
    "great_sword": ("great sword", "hilt", "blade"), "rapier": ("rapier", "hilt", "blade"),
    "knife": ("knife", "hilt", "blade"), "staff": ("staff", "pole", "head"),
    "claw": ("claw", "base of the claw", "tines"), "nunchaku": ("nunchaku", "handle", "free handle"),
    "sword": ("sword", "hilt", "blade"), "katana": ("sword", "hilt", "blade"),
}
MARK = re.compile(r"^\[\[(only|not|end|#)([^\]]*)\]\]")


def render(family: str, template: str | None = None) -> str:
    if family not in WORDS:
        raise SystemExit(f"rubric: unknown family {family!r} (known: {sorted(WORDS)})")
    w, part, far = WORDS[family]
    out, keep, open_at = [], True, None
    for n, line in enumerate((template if template is not None else TEMPLATE.read_text()).splitlines(), 1):
        m = MARK.match(line)
        if m:
            kind, names = m.group(1), m.group(2).split()
            if kind == "#":
                continue                                    # a template comment
            if kind == "end":
                if open_at is None:
                    raise SystemExit(f"rubric.md:{n}: [[end]] without a block")
                keep, open_at = True, None
            else:
                if open_at is not None:
                    raise SystemExit(f"rubric.md:{n}: a block inside the block opened at line {open_at}")
                unknown = [x for x in names if x not in WORDS]
                if unknown or not names:
                    raise SystemExit(f"rubric.md:{n}: unknown families {unknown}")
                keep, open_at = ((family in names) if kind == "only" else (family not in names)), n
            continue
        if keep:
            out.append(line)
    if open_at is not None:
        raise SystemExit(f"rubric.md:{open_at}: block never closed")
    text = "\n".join(out) + "\n"
    # plain replaces, not str.format: the JSON example is full of braces
    for k, v in (("{w}", w), ("{part}", part), ("{Part}", part[0].upper() + part[1:]), ("{far}", far)):
        text = text.replace(k, v)
    return text


def squash(s: str) -> str:
    return " ".join(s.split())


def json_block(text: str) -> str:
    m = re.search(r"```json\n(.*?)```", text, re.S)
    return m.group(1) if m else ""


# Standards of the frozen sword rubric that every family's rubric must still state, word for word (whitespace aside).
KEEP = [
    "Open and look at EVERY image in the packet: every `fNN.png` and every `s_*.png`. Do not skip or sample.",
    "Judge only what is drawn.",
    "Be strict. An unknown share of the frames are deliberately wrong. Passing a wrong frame is a worse mistake than "
    "failing a doubtful one, but every `no` needs a reason you can point to in the picture.",
    "Judge each frame on its own first (all frames), then the strips.",
    "dips at most 2 pixel squares under it is fine",
    "The knocked-out frame is the only exception (see below).",
    "Do not try to guess which frames are the deliberately wrong ones from anything other than the drawing.",
    "sits in a hand that is drawn closed in a way that could grip it. Not floating in the air, not pasted over an "
    "open hand, an arm or the body, not beside the hand.",
    "is physically possible for that hand, wrist and forearm as drawn.",
    "position and direction make sense for the action in `packet.json`, with the enemy to the left (and rule 5: not "
    "through the ground).",
    "If you would call the pose odd or unnatural for the action, answer `no`, not `unclear`.",
    "**Q4 depth.** The overlaps are right:",
    "`unclear` is only for when there are too few pixels to tell. If you can point to a concrete inconsistency in the "
    "picture, the answer is `no`.",
    "is clearly visible: not a sliver, not mostly hidden, not missing.",
    "(a) trace every limb from the body to its end",
    "(b) no enclosed magenta holes inside the figure; (c) no facial feature missing",
    "(e) no part re-shaded or restyled compared with the other frames.",
    "`FAIL`: any of Q1 to Q6 is `no`.",
    "`PASS`: all six are `yes` and you saw nothing wrong.",
    "(not in a hand, not hovering, not standing on end), and Q2 is `yes` when it lies flat. Q3 to Q6 as usual.",
    "moves along a believable path: no jump to another place, no change of hand, no flicker between in front of the "
    "body and behind it, no tile where it vanishes.",
    "Do not fail that change; judge hand changes only among the animation's own tiles.",
    "A frame with any `no` must have the verdict `FAIL`.",
]
# Paragraphs of tools/rubric.md that the `sword` render may word differently (their first words): the lines the
# design's section 5 generalises. Every other paragraph of the frozen rubric must be in the sword render verbatim.
SWORD_CHANGED = ["You are checking pixel-art frames", "- `packet.json`:", "5. The ground is solid.",
                 "- **Q2 wrist.**", "- **Q4 depth.**"]


def selftest(sword_path: Path) -> int:
    bad = []
    tpl = TEMPLATE.read_text()
    frozen = sword_path.read_text() if sword_path.exists() else None
    for fam in WORDS:
        text = render(fam, tpl)
        if "[[" in text or re.search(r"\{(w|part|Part|far)\}", text):
            bad.append(f"{fam}: a marker or placeholder is left in the render")
        flat = squash(text)
        bad += [f"{fam}: a kept standard is missing: {k[:60]}..." for k in KEEP if squash(k) not in flat]
        if frozen is not None and json_block(text) != json_block(frozen):
            bad.append(f"{fam}: the JSON schema differs from the frozen sword rubric's")
        if "## This weapon" not in text or f"The hero holds a {WORDS[fam][0]}. Read \"This weapon\" first." not in flat:
            bad.append(f"{fam}: no `This weapon` section / opening line")
    if frozen is None:
        print(f"selftest: {sword_path} not found, the sword comparison is skipped")
    else:
        flat = squash(render("sword", tpl))
        paras = [squash(p) for p in re.split(r"\n\s*\n|\n(?=- |\d\. )", frozen) if p.strip()]
        diff = [p for p in paras if p not in flat]
        extra = [p[:50] for p in diff if not any(p.startswith(s) for s in SWORD_CHANGED)]
        if extra:
            bad.append(f"sword: paragraphs of the frozen rubric changed beyond the design's list: {extra}")
        print(f"selftest: sword render keeps {len(paras) - len(diff)} of the frozen rubric's {len(paras)} paragraphs "
              f"verbatim; reworded (design section 5): {[p[:24] for p in diff]}")
    for b in bad:
        print("SELFTEST FAIL:", b)
    print(f"selftest: {len(WORDS)} families rendered, {len(KEEP)} kept standards each, {len(bad)} problems")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--family")
    ap.add_argument("--out")
    ap.add_argument("--all", metavar="DIR")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--sword", default=str(SWORD), help="the frozen sword rubric to compare with")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest(Path(a.sword))
    if a.all:
        d = Path(a.all)
        d.mkdir(parents=True, exist_ok=True)
        for fam in WORDS:
            (d / f"rubric_{fam}.md").write_text(render(fam))
        print(f"{len(WORDS)} rubrics -> {d}")
        return 0
    if not (a.family and a.out):
        ap.error("--family and --out, or --all DIR, or --selftest")
    Path(a.out).write_text(render(a.family))
    print(a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
