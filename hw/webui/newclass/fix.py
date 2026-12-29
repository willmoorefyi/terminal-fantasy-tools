"""fix.py <class> <sheet> <KEY> [<KEY>] [--tag <t>] [--drawing] [--attach | --same-chat [--only <copy> [--redo <s>]]] [--force] [--via gemini]   a fix pack: one figure, or two side by side, of an accepted sheet.

A sheet is not rendered again for one or two wrong figures (terminal-fantasy docs/REMIX_ATTACK_PLAN.md, the first feedback
round, 3.3). This writes a small sheet that holds only the named keys, in the class's own pack, under names of its
own: nothing of the accepted sheet (its guide, layout, prompts, senders and renders) is read for writing or changed.
With <tag> = <sheet>-fix_<key>[-<key>] (keys in lower case, in the order given = left to right):
  guide_<tag>.png        the model's figure of each key on a 1536 x 1024 canvas, to mark the place and the size; a key
                         with a `pose_overrides` line on the card is shown without a rod (the pose is the card's own)
  layout_<tag>.json      the whole sheet's layout fields for these keys (canvas, keys, boxes, grips, scale, heights,
                         k_groups, cell, newclass) plus `model_heights` (the heights the figures are meant to stand
                         at, native px: with `scale` the importer sizes a fix to the sheet's class height) and
                         `fix: {sheet, keys}`
  PROMPT_<tag>.md, PROMPT_<tag>_bare.md, PROMPT_<tag>_rod_<group>.md
                         the same three request kinds as a whole sheet: the rod drawing (a new chat; it attaches
                         look.png, the guide and the sheet's accepted bare copy out/<sheet>-bare.png, "the hero
                         already drawn in this style"), its bare copy, one copy per further hold group of the keys
  js/<tag>_draw.js, js/<tag>_bare.js, js/<tag>_rod_<group>.js
                         the senders, in the form and run order of prompt.py's
The renders are filed as out/<tag>.png, out/<tag>-bare.png, out/<tag>-rod_<group>.png and checked with checks.py
(layout, rods, bare) against layout_<tag>.json.
--tag <t>: <tag> ends in -<t> (D-fix_chant_b-offhand-v2): a second fix of the same keys; the first one's files stay.
--drawing: image 3 is the sheet's accepted ROD DRAWING (out/<sheet>.png) in place of its bare copy, for a correction
that speaks of another figure's rods ("the rods on the same sides as READY"). A fix on the walk sheet always does
this, and a contact key (WALK_A, WALK_C) is described as the opposite step of the sheet's other contact.
A sheet whose accepted files carry another name (the card's `live: {C: C7}`) is read under that name.
--attach --only bare | rod_<group> [--redo <s>]: one copy of the accepted fix drawing made again in its own chat;
only that prompt and sender are written (PROMPT_<tag>_<copy>-<s>.md, js/<tag>_<copy>-<s>.js, out/<tag>-<copy>-<s>.png).
A fix pack is an exception (ACCEPTANCE.md J4, the user's ruling of 2026-12-21): no single-figure fix render unless
the defect breaks play, and then batched; nothing prepares fix packs by default. It writes the drawing, its bare
copy and the copies a whole sheet keeps (copies.kept_groups: a staff's pole, a long gun, on A, W and D); --copies adds
every weapon-group copy (PROMPT_<tag>_rod_<group>.md, js/<tag>_rod_<group>.js).
--reason "<words>": why the figure is wrong, in a sentence. ACCEPTANCE.md (beside this script) is the authority for
what is a defect. A fix of separate poses only (CAST, CHANT, CHANT_B, ITEM, VICTORY, VICTORY_B) whose stated reason
(--reason and the card's `corrections` for those keys) is only that the weapon is in another hand than in READY is
REFUSED: that is not a defect (rule N1; first ruling 2026-12-16, restated 2026-12-21). --force overrides.
--via gemini: the senders are written for the Gemini web UI as js/<tag>_draw.gem.js etc. (prompt.py, send.py).
The drawing also attaches sticks_<tag>.png, the stick-figure diagram of its figures (skeleton.py), as image 4.
--attach: the copy senders open a new chat with out/<tag>.png pasted. An accepted fix drawing (out/<tag>.png) is not
written over without --force. With --via gemini the attach form is the default (a follow-up in the drawing's own chat
fails there, RA-I-307): the copy senders wait until out/<tag>.png is filed, and also when --force writes the drawing again over a filed one
(the file in out/ is then the old drawing); --same-chat asks for the follow-up form.
"""
from __future__ import annotations

import json
import os
import re
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import skel as K  # noqa: E402
import fixtext as T  # noqa: E402
import guide as G   # noqa: E402
from copies import bare, copy_groups, group_copy, kept_groups, one_copy  # noqa: E402
import send  # noqa: E402
from send import kept, sender  # noqa: E402
from words import MISSING  # noqa: E402

CANVAS = [3 * C.SLOT, 2 * C.SLOT]             # 3:2, a slot a third of the width as on sheets A and C


def tag(sheet: str, keys: list[str], sfx: str | None = None) -> str:
    return f"{sheet}-fix_{'-'.join(k.lower() for k in keys)}" + (f"-{sfx}" if sfx else "")


def compose(cls: str, sheet: str, keys: list[str], sfx: str | None = None, drawn: bool = False) -> tuple[Image.Image, dict, list[str]]:
    """The guide image, the layout and the notes of a fix; nothing is written."""
    card, base = C.load_card(cls); c = card["classes"][cls]; pk = C.pack(cls)
    plan = C.sheet_plan(c)
    if sheet not in plan or any(k not in [x[0] for x in plan[sheet]["cells"]] for k in keys) or len(set(keys)) != len(keys):
        raise SystemExit(f"{cls} sheet {sheet} draws {', '.join(x[0] for x in plan.get(sheet, {'cells': []})['cells']) or 'nothing'}: name one or two of those keys")
    wholep = pk / f"layout_{C.live(c, sheet)}.json"
    if not wholep.exists():
        raise SystemExit(f"{wholep} is missing: a fix is made for a sheet that has been drawn (prompt.py {cls} {sheet})")
    whole = json.loads(wholep.read_text()); over = c.get("pose_overrides") or {}
    dims = C.rod_dims(); sr = C.second(c); note: list[str] = []
    im = Image.new("RGBA", tuple(CANVAS), C.MAG + (255,))
    xs = [C.SLOT] if len(keys) == 1 else [C.SLOT // 2, C.SLOT // 2 + C.SLOT]; y = C.SLOT // 2
    lay = {"class": cls, "sheet": sheet, "name": tag(sheet, keys, sfx), "fix": {"sheet": sheet, "keys": list(keys), "of": C.live(c, sheet), "shows": "drawing" if drawn else "bare"},
           "canvas": list(CANVAS), "keys": [], "boxes": {}, "grips": {}, "scale": float(C.S), "heights": {}, "model_heights": {},
           "k_groups": [list(keys)], "cell": card["cell"],
           "newclass": {"base_group": c["base_group"], "feet": {}, "slots": {}, "figures": {},
                        "rod_px": {t: round(v[0] * C.S, 1) for t, v in dims.items()}, "moves": {}}}
    if sr:
        lay["newclass"]["second_rod"] = {"shaft": "#%02X%02X%02X" % sr["shaft"], "tip": "#%02X%02X%02X" % sr["tip"], "names": sr["names"]}
    for key, x in zip(keys, xs):
        group = C.key_rod(c, key); src, seeded = G.seed_of(c, key); keep = K.swapped(c, c["model"], key); own = key in over or key in ("WALK_A", "WALK_C")
        slot, info = G.from_cell(c["model"], "READY" if keep else src, key, None if own else group, dims, note, keep or (seeded and not own))
        if keep and not own:                          # READY's figure stands in, its rod in READY's fist (guide.cellfig)
            info.update({"keep_hand": True, "stand_in": "READY"}); info.setdefault("hand", c.get("rod_hand", "LEFT"))
        wf = whole["newclass"]["figures"].get(key, {})
        if own and group:                 # the card's own pose: no rod in the guide, the prompt places it in words
            info.update({"rod": group, "guide_rod": False, "rod_px": round(dims[group][0] * C.S, 1), "grip": whole["grips"].get(key, "front")})
            if wf.get("hand"):
                info["hand"] = wf["hand"]
        im.alpha_composite(slot, (x, y))
        lay["keys"].append(key); lay["boxes"][key] = [x + 6, y + 6, x + C.SLOT - 6, y + C.SLOT - 6]
        lay["grips"][key] = whole["grips"].get(key, info["grip"]) if info.get("rod") else info["grip"]
        if info.get("height"):
            lay["heights"][key] = lay["model_heights"][key] = info["height"]
        nc = lay["newclass"]; nc["slots"][key] = [x, y]
        if info.get("feet") is not None:
            nc["feet"][key] = y + info.pop("feet")
        info["copies"] = C.key_copies(c, key) if info.get("rod") else []
        info["rod2"] = C.key_rod2(c, key) if info.get("rod") else None
        info["own_pose"] = own
        nc["figures"][key] = {k: v for k, v in info.items() if k != "height"}
    return im, lay, note


POSE_KEYS = ("CAST", "CHANT", "CHANT_B", "ITEM", "VICTORY", "VICTORY_B")
_SWAP = re.compile(r"other (hand|arm|fist)|chang\w* (hands|arms)|swap|(hand|arm|fist|side) as (in )?READY|as in READY|READY's (hand|arm|fist)|than in READY", re.I)
_REAL = re.compile(r"no fist|no hand|in no|unheld|not held|floats|loose|lean|third|three (hands|arms)|two arms from|extra|missing|both rods|second rod|only one rod|bent|face|feet|foot|shoulder(ed|ing)", re.I)
RULES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ACCEPTANCE.md")


def swap_only(keys: list[str], reasons: list[str]) -> bool:
    """A fix of separate poses whose only stated reason is a hand that differs from READY's (ACCEPTANCE.md N1)."""
    text = " ".join(r for r in reasons if r)
    return all(k in POSE_KEYS for k in keys) and bool(_SWAP.search(text)) and not _REAL.search(text)


def build(cls: str, sheet: str, keys: list[str], attach: bool = False, force: bool = False, sfx: str | None = None,
          drawn: bool = False, only: str | None = None, redo: str | None = None, reason: str | None = None, copies: bool = False) -> bool:
    card, base = C.load_card(cls); c = card["classes"][cls]; pk = C.pack(cls); name = tag(sheet, keys, sfx)
    if not only and swap_only(keys, [reason or ""] + [(c.get("corrections") or {}).get(k, "") for k in keys]):
        why = (f"{cls} {name}: the only stated reason for this fix is that the weapon is in another hand than in READY. That is NOT a defect between READY and a separate pose "
               f"(CAST, CHANT, CHANT_B, ITEM, victory): rule N1 of {RULES} (first ruling 2026-12-16, restated 2026-12-21). Do not spend a render on it.")
        if not force:
            raise SystemExit("REFUSED " + why + " If the figure has a real defect (a rod in no fist, a third hand), say so with --reason; --force overrides.")
        print("WARNING (--force) " + why)
    print(f"  what is and is not a defect: {RULES}")
    drawn = drawn or sheet == "W"
    if not C.classes()[cls].get("copyOf"):
        raise SystemExit(f"{cls} is a classic class: its pack is not written by this tool")
    done = (pk / "out" / f"{name}.png").exists() and not force
    if done and not attach:
        raise SystemExit(f"{pk / 'out' / (name + '.png')} is an accepted fix drawing: nothing is written. Its copy senders for a new chat: --attach; to rewrite it: --force.")
    sheet_bare = pk / "out" / f"{C.live(c, sheet)}.png" if drawn else C.view_file(pk, C.live(c, sheet))      # (a sheet with no rod is its own bare copy)
    if done:
        lay = json.loads((pk / f"layout_{name}.json").read_text())
    else:
        im, lay, note = compose(cls, sheet, keys, sfx, drawn)
        im.convert("RGB").save(pk / f"guide_{name}.png")
        import skeleton                                  # the stick-figure diagram of the same figures
        skeleton.sheet(card, cls, lay, pk / f"sticks_{name}.png", pk / f"sticks_{name}.json")
        (pk / f"layout_{name}.json").write_text(json.dumps(lay, indent=1) + "\n")
        print(f"{cls} {name}: {pk / f'guide_{name}.png'} {CANVAS[0]} x {CANVAS[1]}, {len(keys)} figure{'s' if len(keys) > 1 else ''}; {pk / f'layout_{name}.json'}")
        for n in note:
            print("  NOTE", n)
    (pk / "js").mkdir(exist_ok=True); (pk / "out").mkdir(exist_ok=True); MISSING.clear(); send.WAITS.clear()
    std = C.atlas(c["model"])[0]["native_heights"]["ready"]; figs = lay["newclass"]["figures"]
    files = [("look.png", str(pk / "look.png")), (f"guide_{name}.png", str(pk / f"guide_{name}.png")), (f"sheet{sheet}.png" if drawn else f"sheet{sheet}_bare.png", str(sheet_bare)),
             (f"sticks_{name}.png", str(pk / f"sticks_{name}.png"))]
    ok = True
    hold_of = lambda g: T.HOLD_COPY.get(g) if all(figs[k].get("own_pose") for k in lay["keys"] if g in (figs[k].get("copies") or [])) else None   # noqa: E731
    if only:
        if not (done and attach):
            raise SystemExit("--only <copy>: one copy of an accepted fix drawing, made again in its own chat: give --attach, and out/<tag>.png must be there")
        return one_copy(pk, cls, c, lay, name, std, only, redo, T.bare_extras(c, lay), hold_of(only[4:]) if only.startswith("rod_") else None)
    if not done:
        text = T.drawing(card, cls, sheet, lay)
        (pk / f"PROMPT_{name}.md").write_text(text)
        print(f"  {pk / f'PROMPT_{name}.md'} ({len(text.split())} words, {len(files)} images)")
        ok = sender(pk / "js" / f"{name}_draw.js", f"{cls} {name}", text, files, True)
    src = "the attached image" if attach else "the image you just drew"
    pick = [(f"{name}.png", str(pk / "out" / f"{name}.png"))] if attach else []
    b = bare(lay, src, T.bare_extras(c, lay)); (pk / f"PROMPT_{name}_bare.md").write_text(b)
    ok &= send.copy_sender(pk / "js" / f"{name}_bare.js", f"{cls} {name} bare", b, pick, attach, done)
    src = "the attached image" if attach else "the FIRST image you drew in this chat (the one with the green rod)"
    groups = kept_groups(c, lay, sheet, copies)          # no weapon-group copies by default (ACCEPTANCE.md J4)
    for old in ([] if done else list(pk.glob(f"PROMPT_{name}_rod_*.md")) + list((pk / "js").glob(f"{name}_rod_*.js"))):
        if old.stem.split("_rod_")[1].split("-")[0].split(".")[0] not in groups:
            old.unlink(); print(f"  removed {old.name} (not a copy of this card)")
    for g in groups:
        r = group_copy(c, lay, g, src, std, hold_of(g)); (pk / f"PROMPT_{name}_rod_{g}.md").write_text(r)
        ok &= send.copy_sender(pk / "js" / f"{name}_rod_{g}.js", f"{cls} {name} rod {g}", r, pick, attach, done)
    for m in dict.fromkeys(MISSING):
        print(f"  TODO in the card -> placeholder {{{m}}}")
    if not attach:                                       # no drawing chat: its follow-ups cannot be sent
        kept(pk, name)
    if not ok:
        need = [p for _, p in files + pick if not os.path.exists(p)]
        print(f"FAIL {cls} {name}: the prompts are written, but a sender is not: missing {', '.join(need)}."
              + (f" A fix attaches the sheet's accepted {'drawing' if drawn else 'bare copy'}: file it as {sheet_bare}, then run this command again." if str(sheet_bare) in need else ""))
        return False
    ext = ".gem.js" if send.VIA == "gemini" else ".js"
    if send.WAITS:                                       # the attach form before its drawing is accepted: only the drawing is sent now
        print(f"  1 request now: js/{name}_draw{ext}; the render is filed as out/{name}.png")
        print(f"  the copies follow: file the accepted drawing as out/{name}.png, then run this command again (without --force) for {', '.join('js/' + w for w in send.WAITS)}")
        return True
    run = ([] if done else [f"js/{name}_draw{ext}"]) + [f"js/{name}_bare{ext}"] + [f"js/{name}_rod_{g}{ext}" for g in groups]
    print(f"  {len(run)} request{'s' if len(run) > 1 else ''}, in this order, " + ("each copy in a new chat with the accepted drawing attached" if attach else "one chat") + f": {', '.join(run)}")
    print(f"  renders are filed as " + ", ".join(([] if done else [f"out/{name}.png"]) + [f"out/{name}-bare.png"] + [f"out/{name}-rod_{g}.png" for g in groups]))
    return True


if __name__ == "__main__":
    pos, opt, flags = G.args(sys.argv[1:])
    if not 3 <= len(pos) <= 4 or opt.get("--via", "chatgpt") not in ("chatgpt", "gemini"):
        raise SystemExit(__doc__)
    send.VIA = opt.get("--via", "chatgpt")
    sys.exit(0 if build(pos[0], pos[1], pos[2:], send.attach_form(flags), "--force" in flags, opt.get("--tag"), "--drawing" in flags, opt.get("--only"), opt.get("--redo"), opt.get("--reason"), "--copies" in flags) else 1)
