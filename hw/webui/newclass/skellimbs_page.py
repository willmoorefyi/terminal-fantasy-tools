"""The review page of the limb audit (skellimbs.py, `checks.py skeleton-limbs ... --md`).

Writes under <out>: img/<class>_<frame>.png, one per frame that is not OK: the cell x4 on magenta three ways, side by
side: the sprite, the wireframe alone (orange = the near arm, blue = the far arm, brown = the near leg, teal = the far
leg, white = head and spine), and the wireframe over the sprite with each failing bone in red (MISSING) or yellow
(HIDDEN) and a red ring round a surplus fist (EXTRA). ok_<class>.png: a sample of OK frames (the overlay only).
index.html and LIMBS.md: the count table (class x verdict), the flagged frames per class with what a person saw on
each (skellimbs_looked.yaml: real / likely false alarm), the HIDDEN and NOT-JUDGED frames, the OK sample.
gaps.md and gaps.json: per class the frames judged real gaps.
What a picture does not show: the weapon, the shield overlay and the motion; the wireframe is the model's guess of
the pose with the weapon hand moved to the recorded fist, not a tracing of the drawing.
"""
from __future__ import annotations

import html
import json
import os
import sys
from pathlib import Path

import yaml
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import skel as K  # noqa: E402
import skellimbs as L  # noqa: E402

S, BAR = 4, 14
MAG = (255, 0, 255)
RED, YEL = (255, 0, 0), (255, 255, 0)
BONES = {"upper_arm": ("sh", "el"), "forearm": ("el", "hand"), "thigh": ("hip", "knee"), "shin": ("knee", "foot")}
SAMPLE = 4                # OK frames sampled per class
FLAG = ("MISSING", "EXTRA")


def looked() -> dict:
    p = C.HERE / "skellimbs_looked.yaml"
    return (yaml.safe_load(p.read_text()) or {}) if p.exists() else {}


def look_of(lk: dict, cls: str, frame: str) -> dict | None:
    """What a person saw on a flagged frame: {real: bool, why}; None when nobody looked."""
    v = (lk.get(cls) or {}).get(frame)
    if v is None:
        return None
    real, _, why = str(v).partition(":")
    return {"real": real.strip() == "real", "why": why.strip()}


def wire(d: ImageDraw.ImageDraw, r: dict, ox: int, oy: int, marks: bool) -> None:
    """The stick figure of a judged frame at x S; `marks`: the failing bones in red / yellow."""
    j = r["j"]; P = lambda p: (ox + p[0] * S, oy + p[1] * S)   # noqa: E731
    bad = {m for m in r.get("marks") or [] if isinstance(m, str)}
    tone = {n: (RED if v == "MISSING" else YEL) for n, v, _ in r["parts"] if v in ("MISSING", "HIDDEN")}

    def limb(names, col, part, bones):
        for (a, b), bone in zip(zip(names, names[1:]), bones):
            hit = marks and bone in bad
            d.line([P(j[a]), P(j[b])], fill=tone.get(part, col) if hit else col, width=5 if hit else 3)
        for n in names[1:]:
            x, y = P(j[n]); hit = marks and (f"{n.split('_')[0]}_{n[-1]}" in bad) and n.startswith(("hand", "foot"))
            q = 6 if hit else 3
            d.ellipse([x - q, y - q, x + q, y + q], fill=tone.get(part, col) if hit else col, outline=(40, 40, 40))
    for s in "fn":                                        # the far limbs first: the near ones lie over them
        limb([f"hip_{s}", f"knee_{s}", f"foot_{s}"], tuple(K.COL[f"leg_{s}"]), f"{L.SIDE[s]} leg", [f"thigh_{s}", f"shin_{s}"])
        if s == "f":
            hip = [(j["hip_n"][0] + j["hip_f"][0]) / 2, (j["hip_n"][1] + j["hip_f"][1]) / 2]
            body = RED if marks and "torso" in bad else tuple(K.COL["body"])
            d.line([P(j["neck"]), P(hip)], fill=body, width=3); d.line([P(j["sh_f"]), P(j["sh_n"])], fill=body, width=3)
            d.line([P(j["hip_f"]), P(j["hip_n"])], fill=body, width=3)
            hx, hy = P(j["head"]); q = r["head_r"] * S
            d.ellipse([hx - q, hy - q, hx + q, hy + q], outline=RED if marks and "head" in bad else tuple(K.COL["body"]), width=3)
    for s in "fn":
        limb([f"sh_{s}", f"el_{s}", f"hand_{s}"], tuple(K.COL[f"arm_{s}"]), f"{L.SIDE[s]} arm", [f"upper_arm_{s}", f"forearm_{s}"])
    for m in r.get("marks") or [] if marks else []:
        if not isinstance(m, str):
            x, y = P(m[1]); d.ellipse([x - 22, y - 22, x + 22, y + 22], outline=RED, width=3)


def tile(r: dict, how: str, text: str, colour=(30, 30, 30)) -> Image.Image:
    """One x4 tile on magenta: how = sprite | wire | over."""
    a = r["im"]; h, w = a.shape[:2]
    im = Image.new("RGB", (w * S, h * S + BAR), MAG)
    if how != "wire":
        big = Image.fromarray(a).resize((w * S, h * S), Image.Resampling.NEAREST); im.paste(big, (0, BAR), big)
    d = ImageDraw.Draw(im)
    if how != "sprite" and r.get("j"):
        wire(d, r, 0, BAR, how == "over")
    d.rectangle([0, 0, w * S, BAR - 1], fill=colour); d.text((3, 1), text, fill=(255, 255, 255))
    return im


def strip(tiles: list[Image.Image]) -> Image.Image:
    out = Image.new("RGB", (sum(t.width for t in tiles) + 4 * (len(tiles) - 1), max(t.height for t in tiles)), MAG); x = 0
    for t in tiles:
        out.paste(t, (x, 0)); x += t.width + 4
    return out


def three(cls: str, r: dict) -> Image.Image:
    col = {"MISSING": (150, 0, 0), "EXTRA": (150, 0, 0), "HIDDEN": (120, 100, 0)}.get(r["verdict"], (30, 30, 30))
    return strip([tile(r, "sprite", f"{cls} {r['frame']}"), tile(r, "wire", "the wireframe (the model)"), tile(r, "over", r["verdict"], col)])


def bones_of(r: dict) -> str:
    return ", ".join(f"{n} ({v})" for n, v, _ in r["parts"] if v != "OK")


def follows(rows: list[dict], r: dict) -> str | None:
    """The flagged key a flagged derived frame was laid on (its defect is the key's)."""
    if r["key"] or not r["as"]:
        return None
    k = r["as"].split(" ")[0].lower()
    return k if any(x["frame"] == k and x["verdict"] in FLAG for x in rows) else None


def write(res: list[dict], repo: Path, out: Path) -> Path:
    out = Path(out); (out / "img").mkdir(parents=True, exist_ok=True); lk = looked()
    done = [r for r in res if not r["skip"]]
    tot = {v: sum(L.counts(r["rows"])[v] for r in done) for v in L.VERDICTS}; n_frames = sum(len(r["rows"]) for r in done)
    md = ["# The limb audit of the hero battle sheets", "",
          f"`checks.py skeleton-limbs` over the built battle atlas of `{repo}`: {len(done)} classes, {n_frames} frames. Per frame the class's skeleton (the pose model) is laid over the figure and each arm, hand, leg and foot is asked for, with the head and the torso.",
          "", "**How to read a row.** Three pictures at x4 on magenta: the sprite; the wireframe alone (orange = the near arm, blue = the far arm, brown = the near leg, teal = the far leg); the wireframe over the sprite with the failing bone in red (MISSING) or yellow (HIDDEN), a red ring round a surplus fist (EXTRA).",
          "", "**Verdicts.** OK: every limb found. MISSING: the model's limb has no figure px under it and no fist was found in the arm's reach (or below the knee there is one narrow leg). HIDDEN: the limb lies inside the silhouette (behind the body, under a robe or a cape, or drawn over the body in the body's colours): it cannot be told from a limb that was never drawn. EXTRA: a fist-like blob of hand colour that neither hand joint explains. NOT-JUDGED: the reason is given.",
          "", "**Limits.** The wireframe is the model's guess of the pose (a card's skeleton, or the stock pose of the key), with the weapon hand moved to the fist the atlas records. A flag asks for a look; `real` / `likely false alarm` under each flagged frame is what a person saw on it. A limb drawn over the body in the body's colours reads HIDDEN, a cape that hangs to the ground beside one leg reads as a second leg, a third arm with no fist-like hand passes. Not in scope: the heroes' field sheets, monsters, bosses and NPCs (not humanoid, or too small for this wireframe). The pictures show no weapon, no shield overlay and no motion.",
          "", "## Counts", "", "| class | frames | " + " | ".join(L.VERDICTS) + " | real gaps |", "|---|---|" + "---|" * (len(L.VERDICTS) + 1)]
    gaps: dict[str, list[dict]] = {}
    for r in done:
        n = L.counts(r["rows"]); real = []
        for x in r["rows"]:
            if x["verdict"] in FLAG:
                lo = look_of(lk, r["cls"], x["frame"])
                if lo and lo["real"]:
                    real.append({"frame": x["frame"], "key": x["key"], "verdict": x["verdict"], "bones": bones_of(x), "seen": lo["why"], "follows": follows(r["rows"], x)})
        if real:
            gaps[r["cls"]] = real
        md.append(f"| {r['cls']} | {len(r['rows'])} | " + " | ".join(str(n[v]) for v in L.VERDICTS) + f" | {len(real)} |")
    md += [f"| **total** | {n_frames} | " + " | ".join(str(tot[v]) for v in L.VERDICTS) + f" | {sum(len(v) for v in gaps.values())} |", ""]
    for r in res:
        if r["skip"]:
            md += [f"NOT COVERED `{r['cls']}`: {r['skip']}", ""]

    def section(title: str, verdicts: tuple, intro: str) -> None:
        md.extend([f"## {title}", "", intro, ""])
        for r in done:
            rows = [x for x in r["rows"] if x["verdict"] in verdicts]
            if not rows:
                continue
            md.extend([f"### {r['cls']} ({len(rows)})", "", f"Skeleton: {r['by']}.", ""])
            for x in rows:
                p = out / "img" / f"{r['cls']}_{x['frame']}.png"
                if x.get("j"):
                    three(r["cls"], x).save(p)
                else:
                    tile(x, "sprite", f"{r['cls']} {x['frame']}").save(p)
                lo = look_of(lk, r["cls"], x["frame"]) if x["verdict"] in FLAG else None
                seen = "" if x["verdict"] not in FLAG else (f" **{'real' if lo['real'] else 'likely false alarm'}**: {lo['why']}" if lo else " **not looked at** (measured only)")
                fo = follows(r["rows"], x)
                md.extend([f"**{x['frame']}** ({'key' if x['key'] else 'derived'}{', laid on ' + x['as'] if x['as'] else ''}): {x['verdict']}.{seen}{' Its defect is the key ' + fo.upper() + chr(39) + 's.' if fo else ''}", "",
                           f"![{r['cls']} {x['frame']}](img/{p.name})", "", f"Measured: {x['why']}", ""])
    section("Flagged frames (MISSING, EXTRA)", FLAG, "Every frame the check flags, with what a person saw on it.")
    section("HIDDEN frames", ("HIDDEN",), "A limb inside the silhouette. Measured only: these were not looked at one by one.")
    section("NOT-JUDGED frames", ("NOT-JUDGED",), "Frames with no verdict, each with its reason.")
    md += ["## A sample of OK frames", "", f"The first {SAMPLE} OK key frames of each class (the wireframe over the sprite), to judge the check itself.", ""]
    for r in done:
        ok = [x for x in r["rows"] if x["verdict"] == "OK" and x["key"]][:SAMPLE]
        if ok:
            p = out / "img" / f"ok_{r['cls']}.png"; strip([tile(x, "over", f"{r['cls']} {x['frame']} OK") for x in ok]).save(p)
            md += [f"![{r['cls']} OK](img/{p.name})", ""]
    (out / "LIMBS.md").write_text("\n".join(md) + "\n")
    (out / "index.html").write_text(page("\n".join(md)))
    g = ["# The limb audit: the real gaps per class", "", "The flagged frames a person judged real (`skellimbs_looked.yaml`), ready to become one render-request task per class. A derived frame follows its key: a fix render of the key redraws it.", ""]
    for cls, rows in gaps.items():
        g += [f"## {cls}", ""] + [f"- `{x['frame']}` ({'key' if x['key'] else 'derived' + (', follows ' + x['follows'].upper() if x['follows'] else '')}): {x['bones']}. {x['seen']}" for x in rows] + [""]
    if not gaps:
        g += ["No frame is marked real.", ""]
    (out / "gaps.md").write_text("\n".join(g) + "\n")
    (out / "gaps.json").write_text(json.dumps({"classes": gaps, "frames": n_frames, "counts": tot}, indent=1) + "\n")
    return out / "index.html"


def page(md: str) -> str:
    """A plain HTML rendering of the report's markdown (headings, paragraphs, tables, images, bold, code)."""
    import re
    def inline(t: str) -> str:
        t = html.escape(t, quote=False)
        t = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img src="\2" alt="\1" loading="lazy">', t)
        t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
        return re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    out, table = [], False
    for ln in md.splitlines():
        if ln.startswith("|"):
            cells = [c.strip() for c in ln.strip("|").split("|")]
            if set(ln) <= set("|- "):
                continue
            if not table:
                out.append("<table>"); table = True
                out.append("<tr>" + "".join(f"<th>{inline(c)}</th>" for c in cells) + "</tr>"); continue
            out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in cells) + "</tr>"); continue
        if table:
            out.append("</table>"); table = False
        m = re.match(r"(#+) (.*)", ln)
        if m:
            out.append(f"<h{len(m.group(1))}>{inline(m.group(2))}</h{len(m.group(1))}>")
        elif ln.strip():
            out.append(f"<p>{inline(ln)}</p>")
    if table:
        out.append("</table>")
    css = "body{font:14px/1.45 system-ui;margin:24px;max-width:1100px;background:#1b1b1f;color:#ddd}img{image-rendering:pixelated;max-width:100%}table{border-collapse:collapse}td,th{border:1px solid #555;padding:2px 8px;text-align:right}td:first-child,th:first-child{text-align:left}code{background:#333;padding:0 3px}h3{margin-top:28px}"
    return f"<!doctype html><meta charset=utf-8><title>The limb audit</title><style>{css}</style>\n" + "\n".join(out) + "\n"
