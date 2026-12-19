"""prompt.py <class> <sheet> [--attach]   the prompts and playwright senders of one sheet (A | W | C | D | E) of a new class.

Reads the pair's card and the sheet's layout (guide.py is run first when its files are missing) and writes into
$TF_WIP_DIR/packs/chatgpt-<class>/:
  PROMPT_<sheet>.md               the rod drawing (render 1): a new chat opened from the "game" project
  PROMPT_<sheet>_bare.md          the bare copy (render 2), same chat: every rod removed, fists closed
  PROMPT_<sheet>_rod_<type>.md    sheets A, W, D: a copy of the rod drawing per further rod type of the card, same
                                  chat: only the rod's length and grip change (spec 0.3)
  js/<sheet>_draw.js, js/<sheet>_bare.js, js/<sheet>_rod_<type>.js
                                  one playwright call each (browser_run_code_unsafe): paste the images, send the text,
                                  wait for the image, save every variant as ~/Downloads/cgimg_<N>.png
A sender is written only when every image it attaches exists (sheet A's accepted bare copy for the later sheets).
--attach: the copy senders open a new chat with out/<sheet>.png pasted ("the attached image"), for a drawing that was
picked or fixed after its own chat (spec 0.4).
"""
from __future__ import annotations

import base64
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import guide as G   # noqa: E402
import poses as P   # noqa: E402

WHAT = {"A": "a nine-figure battle sheet (3 x 3 grid)", "W": "a four-figure WALK cycle (2 x 2 grid)",
        "C": "a nine-figure ATTACK sheet (3 x 3 grid: three attacks, one per row, each row read left to right)",
        "D3": "a seven-figure action sheet (3 x 3 grid with two places left empty)", "D2": "a four-figure action sheet (2 x 2 grid)",
        "E": "a three-figure attack, left to right, in one row"}
MISSING: list[str] = []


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


def rod_words(c: dict, lay: dict, std: float) -> str:
    """THE ROD: its look, and each type on this sheet with its stated length and fist place (plan 2, decision N4)."""
    dims = C.rod_dims(); figs = lay["newclass"]["figures"]
    used = [t for t in C.TYPES if any(f.get("rod") == t for f in figs.values())]
    out = ["Wherever a figure below holds the rod, it is a perfectly straight, flat pure green (#00FF00) rod about 3 pixels thick, one flat colour, with no outline, shading or highlight. The last 3 pixels at its TIP end are pure cyan (#00FFFF); the rest is green. "
           "It is a plain marker, not a weapon: no blade, guard, head or decoration. The fingers are drawn OVER the rod, so it passes through the closed fist and shows on both sides of it. A rod is never bent and never changes hands inside one row. Pure green and pure cyan appear nowhere else in the image."]
    for t in used:
        L, frac = dims[t]; pct = round(100 * L / std); px = round(L * C.S)
        keys = [k for k in lay["keys"] if figs[k].get("rod") == t]
        who = "Every rod in this image" if len(used) == 1 else "The rod of " + ", ".join(k.replace("_", " ") for k in keys)
        if t == "pole":
            grip = "The fist is NOT at the end of the rod: it holds the rod one third of the way up from its butt end, so one third of the rod shows behind the fist and two thirds, with the cyan tip, beyond it."
        elif t == "heavy":
            grip = "It is gripped in BOTH hands, close together near its butt end: about a fifth of the rod shows behind the lower fist; the long part and the cyan tip are beyond the upper fist."
        else:
            grip = f"The fist holds it near its butt end: only a short stub (about {round(100 * frac)} % of the rod) shows behind the fist; the long part and the cyan tip are on the other side."
        out.append(f"- {who} stands for {C.TYPE_NAME[t]} and is the same length: about {pct} % of the standing hero's height (about {px} pixels in an image the size of image 2), as the rods of image 2. {grip}")
    return "\n".join(out)


def hand_rule(lay: dict, keys: list[str]) -> str:
    figs = lay["newclass"]["figures"]
    held = {k: figs[k]["hand"] for k in keys if figs[k].get("rod") and figs[k].get("hand") in ("LEFT", "RIGHT")}
    if not held:
        return ""
    main = max(("LEFT", "RIGHT"), key=lambda s: list(held.values()).count(s)); other = "RIGHT" if main == "LEFT" else "LEFT"
    ex = [k.replace("_", " ") for k, h in held.items() if h != main]
    return (f"The rod is in the {main}-side hand in every figure that holds it in one hand" + (f", except {', '.join(ex)}, where it is in the {other}-side hand as image 2 shows" if ex else "")
            + f". The {other}-side hand holds no rod there.")


def figure(c: dict, lay: dict, key: str, redraw: bool) -> str:
    f = lay["newclass"]["figures"][key]; name = P.WALK_NAMES.get(key, key.replace("_", " "))
    over = (c.get("pose_overrides") or {}).get(key)
    head = f"- {place(lay, key)}, {name}: "
    if redraw and f["source"].startswith("drawing:") and not over:
        return head + "the same figure as in the same place of image 2, redrawn as this hero: the same pose, the same limbs, the same rod in the same hand at the same length and angle" + ("" if f.get("rod") else " (no rod in this figure)") + "."
    body = over or (P.WALK[key] if key in P.WALK else P.BODY[key])
    t = head + body + "."
    if over and f.get("rod"):
        t += f" The rod is in the {c['rod_hand']}-side hand."
    elif f.get("rod") and f["grip"] == "two_hand":
        t += f" Both fists on the rod, the lower fist {f['fist']}; the rod points {f['points']}, as image 2."
    elif f.get("rod") and f["grip"] != "drop" and key not in P.WALK:
        t += f" The rod is in the {f['hand']}-side hand, the fist {f['fist']}; the rod points {f['points']}, as image 2."
    if key == "READY":
        t += " " + val(c["personality"]["READY"], "personality.READY: how this hero stands ready")
    keep = c["signature_weapon"].get("keep_on") or []
    if key in keep:
        t += f" In this figure the hero also carries the painted {val(c['signature_weapon']['what'], 'signature_weapon.what')} of image 1 as a prop, away from the rod hand."
    return t


def character(card: dict, cls: str) -> str:
    c = card["classes"][cls]
    outfit = [val(x, "outfit: one line per part with its hex colours") for x in c["outfit"]]
    cols = [x for x in c["palette"] if x["hue"] != "outline" and x["px"] >= 10]
    outline = next((x["hex"] for x in c["palette"] if x["hue"] == "outline"), "#06040A")
    sig = c["signature_weapon"]; keep = sig.get("keep_on") or []
    lines = [f"Draw my {c['name'].upper()} ({val(c['age'], 'age and build')}) exactly as in image 1, in every figure. Check each item:", ""]
    lines += [x if x.startswith(("- ", "{")) else "- " + x for x in outfit]
    lines.append("- The hero's colours, all of them: " + ", ".join(x["hex"] for x in cols) + ".")
    lines.append(f"- Outline: a 1-pixel near-black outline ({outline}) round every shape, as in image 1.")
    for p in c.get("props_painted") or []:
        where = "in every figure" if p["keys"] == "all" else "in " + ", ".join(k.replace("_", " ") for k in p["keys"])
        lines.append(f"- {p['prop']}: part of the hero, drawn {where}; it is never in the rod hand.")
    what = val(sig["what"], "signature_weapon.what: the weapon painted on the pair sheet")
    lines.append(f"- The weapon painted in image 1 ({what}) is " + ("NOT drawn in any figure: my game draws the equipped weapon over the rod." if not keep
                 else "drawn only where a figure below says so; everywhere else it is left out."))
    if c["role"] == "promoted":
        lines.append("- Promoted class: " + val(c["changes"], "changes: what the promoted class changes beyond the outfit"))
    lines.append("- Use only these colours, plus the rod's green and cyan. No new colours, gradients, glows or soft shading.")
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
    shield = " That character carries a shield: my hero has NO shield, and where its shield arm is, my hero's arm is in the same place ending in an empty closed fist." if set(models) & P.SHIELD else ""
    copy = "Copy from it ONLY the layout, where each figure stands, the body positions, the arms, the legs, the feet, the lean, which hand holds the green rod and how the rod points. Copy NOTHING of its look: not its hair, face, clothes, armour or colours."
    if redraw and not models:
        bn = card["classes"][base]["name"].upper()
        imgs.append(f"2. `guide_{sheet}.png`, THE SHEET TO REDRAW: my {bn}, the same person before promotion, already drawn on this sheet with the rods. Redraw the SAME figures in the SAME places and the SAME poses, each rod in the same hand at the same length and angle, as my {noun}: only the look changes, to image 1's.")
    elif redraw:
        bn = card["classes"][base]["name"].upper()
        rows = [", ".join(k.replace("_", " ") for k in keys if figs[k]["source"].startswith(p)) for p in ("drawing:", "model:")]
        imgs.append(f"2. `guide_{sheet}.png`, THE POSES, from two sources. {rows[0]}: my {bn}, the same person before promotion, already drawn: redraw these figures in the same places and poses, each rod as drawn, as my {noun}. {rows[1]}: a DIFFERENT character ({who}). {copy}{shield}")
    else:
        imgs.append(f"2. `guide_{sheet}.png`, THE POSES: this sheet already finished for a DIFFERENT character ({who}), with the green rods in place. {copy}{shield}")
    if sheet == "W":
        files.append(("skeleton.png", str(C.SKEL / "walk_near.png")))
        imgs.append(f"{len(files)}. `skeleton.png`, THE SKELETON: a grey stick mannequin in the same four moments. Copy from it ONLY the joints of each figure: where each hip, knee, ankle, shoulder, elbow and fist is. Its light and dark limbs only label its two sides; do NOT colour the hero's legs or arms that way. Ignore the staff it holds and its labels.")
    if sheet != "A":
        files.append(("sheetA_bare.png", str(pk / "out" / "A-bare.png")))
        imgs.append(f"{len(files)}. `sheetA_bare.png`, MY {noun} IN THIS VIEW: the hero already drawn in this style, without a rod. Use it for the angle, the size and how the outfit looks from this side.")
    grid = lay["canvas"][0] // C.SLOT
    what = WHAT["D3" if sheet == "D" and grid == 3 else "D2" if sheet == "D" else sheet]
    if sheet == "W":
        f0 = figs["WALK_A"]
        figtext = (f"THE FOUR FIGURES of a walk cycle in a 2 x 2 grid, at the places of image 2 (top-left CONTACT 1, top-right PASS 1, bottom-left CONTACT 2, bottom-right PASS 2). Image 2 shows the places and the size; the legs and arms below are what to draw, figure by figure.\n\n"
                   f"- In all four the hero walks toward the LEFT. {val(c['personality']['walk'], 'personality.walk: how this hero walks')}\n"
                   f"- The rod is carried in the {f0.get('hand', c['rod_hand'])}-side hand, the fist {f0.get('fist', 'at waist height')}, pointing {f0.get('points', 'to the lower left')}, and stays in that hand, at the same angle, in all four figures. Follow the rod arm from the hand back to its shoulder: it is the same shoulder in every figure. The other hand holds nothing: a closed fist that swings opposite to the legs.\n"
                   f"- {P.WALK_LEGS}\n" + "\n".join(figure(c, lay, k, False) for k in keys) + f"\n- {P.WALK_ARMS}\n- {P.WALK_HEM}\n\n{P.WALK_CHECK}")
    else:
        parts = [f"THE {len(keys)} FIGURES, in reading order. " + ("Each figure is the one in the same place of image 2." if redraw else "Copy each figure's body, legs, feet, lean and arms from the same place in image 2.")]
        if grid == 3 and len(keys) == 7:
            parts[0] += " The middle and right places of row 2 stay EMPTY (plain magenta)."
        for row in lay["k_groups"]:
            pr = C.profile_of(row[0])
            if pr:
                parts.append(f"{place(lay, row[0]).split(',')[0]} is {P.ROW_NAME[pr]}, three moments left to right. " + val(c["personality"][pr], f"personality.{pr}: how this hero does it")
                             + (" " + hand_rule(lay, row) + " Follow the arm that holds the rod back to its shoulder: it is the same shoulder in all three figures, even where the arms cross in front of the body." if pr not in ("punch", "heavy") else ""))
            elif row[0] in C.A_KEYS[:1] + C.ACTION_KEYS[:1]:
                parts.append(hand_rule(lay, [k for k in keys if not C.profile_of(k)]))
            parts.append("\n".join(figure(c, lay, k, redraw) for k in row))
        figtext = "\n\n".join(p for p in parts if p)
    n = len(files); words = {2: "Two", 3: "Three", 4: "Four"}[n]
    t = f"""I am making sprites for a 16-bit pixel-art RPG. Draw ONE image: {what} of my {noun}. In place of a weapon the hero holds a plain marker ROD (described below): my game draws the equipped weapon over the rod later. {words} images are attached, numbered 1 to {n} in the order of their file names below; read every rule before drawing.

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

{what[0].upper() + what[1:]}, each figure exactly where it stands in image 2, the same size, every foot on its own row's ground line.

THE ROD

{rod_words(c, lay, std)}

{figtext}

ANATOMY CHECK (do this for every figure before you finish)

- Exactly two arms, each coming out of its own shoulder; exactly two hands; exactly two legs and two feet, both visible.
- The rod is in the hand or hands this prompt names for that figure, at the stated length, with its cyan tip at the far end; a figure this prompt gives no rod has none.
- Every outfit part matches image 1 and the colour list above.
- Every figure is a different drawing; none is a copy of another.

BACKGROUND AND OUTPUT

A flat pure magenta (#FF00FF) background filling the whole image, the same width-to-height shape as image 2. No text, labels, numbers, box lines, grid lines, ground line, shadows, motion lines, dust or effects: only the figures and their rods on plain magenta.
"""
    return t, files


def bare(lay: dict, src: str) -> str:
    t = P.BARE.format(src=src); extra = []
    if "ITEM" in lay["keys"]:
        extra.append(P.BARE_ITEM)
    if {"CAST", "CHANT_B", "OFFHAND"} & set(lay["keys"]):
        extra.append(P.BARE_CAST)
    if extra:
        t += "\n\nMost important: " + " Also: ".join(extra)
    return t + "\n"


def type_copy(c: dict, lay: dict, typ: str, src: str, std: float) -> str:
    """A further rod type on a non-attack sheet (spec 0.3): the same hand and angle, only length and grip change."""
    dims = C.rod_dims(); L, frac = dims[typ]; L0 = dims[c["base_rod"]][0]
    pole = " The fist is NOT at the end of the rod: it holds the rod one third of the way up." if typ == "pole" else ""
    stub = "a short stub just behind the fist" if frac < 0.3 else "one third of the rod"
    return f"""Make a copy of {src} with ONE change only: the length of every rod. This copy is a placeholder for my game: a weapon will be drawn over each rod later by code, and this copy's rod stands for {C.TYPE_NAME[typ]}.

In every figure that holds a rod, redraw the rod along the same line, at the same angle, through the same fist, which does not move. Its new length is about {L / L0:.2f} times the rod in the drawing: about {round(100 * L / std)} % of the standing hero's height. About {round(100 * frac)} % of the new rod ({stub}) is on the butt side of the fist; the rest, ending in the cyan tip, is on the side where the cyan tip already is.{pole} The rod stays perfectly straight, flat pure green (#00FF00), about 3 pixels thick, with no outline, shading or highlight; ONLY the last 3 pixels at its TIP end are pure cyan (#00FFFF). Every rod in the image is the same length.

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


def build(cls: str, sheet: str, attach: bool = False) -> None:
    card, base = C.load_card(cls); c = card["classes"][cls]; pk = C.pack(cls, mkdir=True)
    if not C.classes()[cls].get("copyOf"):
        raise SystemExit(f"{cls} is a classic class: its pack is not written by this tool")
    lp = pk / f"layout_{sheet}.json"
    lay = G.build(cls, sheet) if not (lp.exists() and (pk / f"guide_{sheet}.png").exists()) else json.loads(lp.read_text())
    (pk / "js").mkdir(exist_ok=True); (pk / "out").mkdir(exist_ok=True); MISSING.clear()
    std = C.atlas(c["model"])[0]["native_heights"]["ready"]
    text, files = drawing(card, cls, sheet, lay)
    (pk / f"PROMPT_{sheet}.md").write_text(text)
    print(f"{cls} {sheet}: {pk / f'PROMPT_{sheet}.md'} ({len(text.split())} words, {len(files)} images)")
    sender(pk / "js" / f"{sheet}_draw.js", f"{cls} {sheet}", text, files, True)
    src = "the attached image" if attach else "the image you just drew"
    pick = [(f"{sheet}.png", str(pk / "out" / f"{sheet}.png"))] if attach else []
    b = bare(lay, src); (pk / f"PROMPT_{sheet}_bare.md").write_text(b)
    sender(pk / "js" / f"{sheet}_bare.js", f"{cls} {sheet} bare", b, pick, attach)
    if sheet in ("A", "W", "D"):
        src = "the attached image" if attach else "the FIRST image you drew in this chat (the sheet with the green rods)"
        for typ in c["rod_types"]:
            if typ == c["base_rod"]:
                continue
            r = type_copy(c, lay, typ, src, std); (pk / f"PROMPT_{sheet}_rod_{typ}.md").write_text(r)
            sender(pk / "js" / f"{sheet}_rod_{typ}.js", f"{cls} {sheet} rod {typ}", r, pick, attach)
    figs = lay["newclass"]["figures"]
    bkeys = C.key_sheet(C.sheet_plan(card["classes"][base]["profiles"]))
    if c["role"] == "promoted" and any(k in bkeys and figs[k]["source"].startswith("model:") and k not in (c.get("own_pose") or []) for k in lay["keys"]):
        print(f"  WARNING decision N2: {base}'s accepted drawing is not in its pack yet, so this prompt copies the poses of a classic model. Accept {base}'s sheet, then run guide.py and prompt.py again for the 'same figures, redrawn' form.")
    for m in dict.fromkeys(MISSING):
        print(f"  TODO in the card -> placeholder {{{m}}}")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--attach"]
    if len(a) != 2:
        raise SystemExit(__doc__)
    build(a[0], a[1], "--attach" in sys.argv)
