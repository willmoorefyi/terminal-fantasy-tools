"""Family eval harness: join the evaluators' verdict files with the packet keys (any weapon family).

Generalised from tools/aggregate.py (the sword harness, untouched): the rules below are the same; a row also names
its weapon family, the summary has a table per family, and the control kinds are whatever the keys name (the sword's
`angle`, `offset`, `hidden` and the family kinds `head_grip`, `reversed`, `end_grip`, `float`), so a weak KIND shows
up as its own catch rate.

  python3 -I -B aggregate.py --eval DIR --verdicts DIR2 --out DIR3
  python3 -I -B aggregate.py --selftest

DIR is a packets.py output (DIR/<unit>/key.json), DIR2 holds verdict JSON files (any names, any depth; schema in
rubric.md; each names its `packet` = "<unit>/<A|B>" and its `evaluator`). Writes into DIR3:
  summary.md       evaluators (control catch rate, validity) and counts per unit
  findings.tsv     every real frame and strip whose combined verdict is not PASS
                   (unit, family, class, weapon, frame, animation, verdict, questions failed, the evaluators' reasons)
  all_frames.tsv   the same columns for every real frame and strip, PASS included
  evaluators.tsv   per evaluator and per verdict file: controls, caught, rate, per control kind
  results.json     all of it, machine readable

Rules:
  - An evaluator's verdict on a frame is FAIL when it wrote FAIL or answered `no` to any of Q1..Q6 (a file that says
    `no` and PASS is corrected and counted in `inconsistent`); else MINOR / PASS as written (`unclear` with no verdict
    counts as MINOR). A frame missing from a verdict file was not judged by that evaluator.
  - Control catch rate = controls judged FAIL / controls shown to the evaluator, over all its packets (a control it
    skipped counts as missed). VALID at >= 80 %. Only valid evaluators count below.
  - A real frame: FAIL if any valid evaluator who saw it REAL (in a packet where it is not a control) said FAIL, else
    MINOR if any said MINOR, else PASS; UNJUDGED when no valid evaluator saw it real.
  - A strip is judged from the packets where it shows no control (packets.py puts each strip's controls in one
    packet only). If it has a control in every packet, a FAIL counts only when it names at least one real frame id.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

VALID_AT = 0.80
QS = ["q1_held", "q2_wrist", "q3_action", "q4_depth", "q5_visible", "q6_art"]
ORDER = {"FAIL": 0, "MINOR": 1, "PASS": 2, "UNJUDGED": 3}


def answer(obj: dict, q: str) -> tuple[str, str]:
    """(answer, reason) of question `q`: flat (`q1_held`, `q1_why`) or nested ({"answer", "reason"}); short key too."""
    v = obj.get(q, obj.get(q.split("_")[0]))
    why = obj.get(q.split("_")[0] + "_why", "")
    if isinstance(v, dict):
        why = v.get("reason") or v.get("why") or why
        v = v.get("answer") or v.get("a")
    return (str(v).strip().lower() if v is not None else ""), str(why or "").strip()


def frame_verdict(obj: dict) -> dict | None:
    """One evaluator's judgement of one frame, normalised: {verdict, failed [q...], reasons, inconsistent}."""
    if not isinstance(obj, dict):
        return None
    ans = {q: answer(obj, q) for q in QS}
    failed = [q for q in QS if ans[q][0] == "no"]
    unclear = [q for q in QS if ans[q][0] == "unclear"]
    v = str(obj.get("verdict", "")).strip().upper()
    if v not in ("PASS", "MINOR", "FAIL"):
        if not any(a for a, _ in ans.values()):
            return None                                   # nothing usable: not judged
        v = "FAIL" if failed else ("MINOR" if unclear else "PASS")
    bad = bool(failed) and v != "FAIL"
    if bad:
        v = "FAIL"                                        # the rubric's rule: any `no` is a FAIL
    why = "; ".join(f"{q.split('_')[0].upper()} {ans[q][0]}: {ans[q][1]}" for q in QS if ans[q][0] in ("no", "unclear"))
    return {"verdict": v, "failed": failed, "unclear": unclear, "inconsistent": bad,
            "reason": " | ".join(x for x in (str(obj.get("reason", "")).strip(), why) if x),
            "describe": str(obj.get("describe", "")).strip()}


def strip_verdict(obj: dict) -> dict | None:
    if not isinstance(obj, dict):
        return None
    a, why = answer(obj, "q7_continuity")
    v = str(obj.get("verdict", "")).strip().upper()
    if v not in ("PASS", "MINOR", "FAIL"):
        if not a:
            return None
        v = {"no": "FAIL", "unclear": "MINOR"}.get(a, "PASS")
    if a == "no":
        v = "FAIL"
    ids = obj.get("ids") or []
    return {"verdict": v, "ids": [str(i) for i in ids] if isinstance(ids, list) else [],
            "reason": " | ".join(x for x in (str(obj.get("reason", "")).strip(), f"Q7 {a}: {why}" if a in ("no", "unclear") else "") if x)}


def combine(vs: list[str]) -> str:
    return min(vs, key=ORDER.get) if vs else "UNJUDGED"


def run(eval_dir: Path, verdict_dir: Path, out: Path) -> dict:
    keys = {}
    for p in sorted(eval_dir.glob("*/key.json")):
        k = json.loads(p.read_text())
        keys[k["unit"]] = k
    packets = {f"{u}/{s}": (k, s) for u, k in keys.items() for s in k["packets"]}
    problems: list[str] = []
    files = []                                             # one row per usable verdict file
    for p in sorted(verdict_dir.rglob("*.json")):
        try:
            v = json.loads(p.read_text())
        except Exception as e:
            problems.append(f"{p}: not JSON ({e})")
            continue
        if not isinstance(v, dict) or "packet" not in v or "frames" not in v:
            problems.append(f"{p}: no `packet` / `frames` (not a verdict file)")
            continue
        name = str(v["packet"]).strip().strip("/")
        if name not in packets:
            problems.append(f"{p}: unknown packet {name!r}")
            continue
        k, side = packets[name]
        pk = k["packets"][side]
        ev = str(v.get("evaluator") or p.stem).strip()
        fr = {i: frame_verdict(o) for i, o in (v.get("frames") or {}).items() if i in pk["ids"]}
        fr = {i: o for i, o in fr.items() if o}
        unknown = sorted(set(v.get("frames") or {}) - set(pk["ids"]))
        if unknown:
            problems.append(f"{p}: frame ids not in the packet: {unknown}")
        missing = sorted(set(pk["ids"]) - set(fr))
        if missing:
            problems.append(f"{p}: {len(missing)} frames not judged: {missing}")
        st = {an: strip_verdict(o) for an, o in (v.get("strips") or {}).items() if an in pk["strips"]}
        st = {an: o for an, o in st.items() if o}
        caught = {i: (i in fr and fr[i]["verdict"] == "FAIL") for i in pk["controls"]}
        files.append({"file": str(p), "packet": name, "unit": k["unit"], "side": side, "evaluator": ev, "frames": fr,
                      "strips": st, "controls": len(caught), "caught": sum(caught.values()),
                      "caught_ids": caught, "inconsistent": sum(o["inconsistent"] for o in fr.values())})

    # ---- evaluators: control catch rate over every packet they judged
    evs: dict[str, dict] = {}
    for f in files:
        e = evs.setdefault(f["evaluator"], {"evaluator": f["evaluator"], "files": 0, "controls": 0, "caught": 0,
                                            "kinds": defaultdict(lambda: [0, 0]), "real": 0, "real_fail": 0})
        e["files"] += 1
        e["controls"] += f["controls"]
        e["caught"] += f["caught"]
        ctl = keys[f["unit"]]["packets"][f["side"]]["controls"]
        for i, hit in f["caught_ids"].items():
            kd = e["kinds"][ctl[i]["kind"]]
            kd[0] += int(hit)
            kd[1] += 1
        for i, o in f["frames"].items():
            if i not in ctl:
                e["real"] += 1
                e["real_fail"] += o["verdict"] == "FAIL"
    for e in evs.values():
        e["rate"] = e["caught"] / e["controls"] if e["controls"] else 0.0
        e["valid"] = bool(e["controls"]) and e["rate"] >= VALID_AT - 1e-9
        e["kinds"] = {k: v for k, v in sorted(e["kinds"].items())}
    valid = {n for n, e in evs.items() if e["valid"]}

    # ---- real frames and strips
    rows = []
    per_unit = {}
    for unit, k in keys.items():
        cnt = {"frames": defaultdict(int), "strips": defaultdict(int)}
        for fid, fmeta in k["frames"].items():
            seen = []                                      # (evaluator, judgement) by valid evaluators, frame real
            for f in files:
                if f["unit"] != unit or f["evaluator"] not in valid:
                    continue
                pk = k["packets"][f["side"]]
                i = next((i for i, x in pk["ids"].items() if x == fid), None)
                if i is None or i in pk["controls"] or i not in f["frames"]:
                    continue
                seen.append((f["evaluator"], f["side"], i, f["frames"][i]))
            v = combine([o["verdict"] for _e, _s, _i, o in seen])
            failed = sorted({q for _e, _s, _i, o in seen if o["verdict"] == "FAIL" for q in o["failed"]})
            reasons = " || ".join(f"{e} ({s}/{i}) {o['verdict']}: {o['reason']}" for e, s, i, o in seen if o["verdict"] != "PASS")
            rows.append({"unit": unit, "family": k.get("family", ""), "class": k["class"], "weapon": k["weapon"], "frame": fid,
                         "animation": ",".join(fmeta["animations"]), "verdict": v,
                         "failed": ",".join(q.split("_")[0].upper() for q in failed), "reasons": reasons,
                         "judges": len(seen), "type": "frame"})
            cnt["frames"][v] += 1
        for an in k["packets"]["A"]["strips"]:
            clean = set(k.get("strips_clean_in", {}).get(an, []))
            seen = []
            for f in files:
                if f["unit"] != unit or f["evaluator"] not in valid or an not in f["strips"]:
                    continue
                o = f["strips"][an]
                ctl = k["packets"][f["side"]]["controls"]
                if clean:
                    if f["side"] not in clean:
                        continue                           # this packet's strip shows a control: not a fair test
                elif o["verdict"] != "FAIL" or not any(i not in ctl for i in o["ids"]):
                    continue                               # a control in every packet: only a FAIL naming a real frame counts
                seen.append((f["evaluator"], f["side"], o))
            v = combine([o["verdict"] for _e, _s, o in seen])
            rows.append({"unit": unit, "family": k.get("family", ""), "class": k["class"], "weapon": k["weapon"],
                         "frame": "(strip)", "animation": an,
                         "verdict": v, "failed": "Q7" if v == "FAIL" else "",
                         "reasons": " || ".join(f"{e} ({s}: {','.join(o['ids'])}) {o['verdict']}: {o['reason']}"
                                                for e, s, o in seen if o["verdict"] != "PASS"),
                         "judges": len(seen), "type": "strip"})
            cnt["strips"][v] += 1
        per_unit[unit] = {t: dict(c) for t, c in cnt.items()}

    # ---- write
    out.mkdir(parents=True, exist_ok=True)
    cols = ["unit", "family", "class", "weapon", "frame", "animation", "verdict", "failed", "reasons"]

    def tsv(path: Path, rs: list[dict]) -> None:
        def clean(s):
            return str(s).replace("\t", " ").replace("\n", " ")
        path.write_text("\t".join(cols) + "\n" + "".join("\t".join(clean(r[c]) for c in cols) + "\n" for r in rs))
    rows.sort(key=lambda r: (r["unit"], r["type"] != "frame", r["frame"], r["animation"]))
    tsv(out / "all_frames.tsv", rows)
    tsv(out / "findings.tsv", sorted([r for r in rows if r["verdict"] != "PASS"],
                                     key=lambda r: (ORDER[r["verdict"]], r["unit"], r["type"] != "frame", r["frame"])))
    ev_rows = sorted(evs.values(), key=lambda e: e["evaluator"])
    with (out / "evaluators.tsv").open("w") as fh:
        fh.write("evaluator\tfile\tpacket\tcontrols\tcaught\trate\tvalid\tper_kind\treal_judged\treal_failed\n")
        for e in ev_rows:
            kinds = " ".join(f"{k}:{a}/{b}" for k, (a, b) in e["kinds"].items())
            fh.write(f"{e['evaluator']}\t(all {e['files']})\t\t{e['controls']}\t{e['caught']}\t{e['rate']:.2f}\t"
                     f"{'yes' if e['valid'] else 'NO'}\t{kinds}\t{e['real']}\t{e['real_fail']}\n")
            for f in files:
                if f["evaluator"] == e["evaluator"]:
                    fh.write(f"{e['evaluator']}\t{f['file']}\t{f['packet']}\t{f['controls']}\t{f['caught']}\t"
                             f"{(f['caught'] / f['controls'] if f['controls'] else 0):.2f}\t\t\t\t\n")
    kinds_all: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for e in evs.values():
        for kd, (a, b) in e["kinds"].items():
            kinds_all[kd][0] += a
            kinds_all[kd][1] += b
    tot = defaultdict(int)
    for r in rows:
        if r["type"] == "frame":
            tot[r["verdict"]] += 1
    md = ["# Weapon family evaluation: aggregate", "",
          f"Packets: `{eval_dir}` ({len(keys)} units). Verdict files: `{verdict_dir}` ({len(files)} usable). "
          f"Evaluators: {len(evs)}, valid (control catch rate >= {VALID_AT:.0%}): {len(valid)}.", "",
          f"Real frames: {tot['PASS']} PASS, {tot['MINOR']} MINOR, {tot['FAIL']} FAIL, {tot['UNJUDGED']} UNJUDGED.", "",
          "## Evaluators", "", "| evaluator | files | controls | caught | rate | valid | per kind (caught/shown) | real frames failed |",
          "|---|---|---|---|---|---|---|---|"]
    for e in ev_rows:
        kinds = ", ".join(f"{k} {a}/{b}" for k, (a, b) in e["kinds"].items())
        md.append(f"| {e['evaluator']} | {e['files']} | {e['controls']} | {e['caught']} | {e['rate']:.0%} | "
                  f"{'yes' if e['valid'] else '**NO**'} | {kinds} | {e['real_fail']}/{e['real']} |")
    md += ["", "Control kinds over all evaluators (a kind that is caught much less than the others is a weak control, "
           "not a weak evaluator): " + (", ".join(f"{k} {a}/{b}" for k, (a, b) in sorted(kinds_all.items())) or "none"), "",
           "## Units", "", "| unit | frames PASS | MINOR | FAIL | UNJUDGED | strips PASS | MINOR | FAIL | UNJUDGED |",
           "|---|---|---|---|---|---|---|---|---|"]
    for unit, c in per_unit.items():
        f, s = c["frames"], c["strips"]
        md.append(f"| {unit} | " + " | ".join(str(f.get(v, 0)) for v in ("PASS", "MINOR", "FAIL", "UNJUDGED")) + " | "
                  + " | ".join(str(s.get(v, 0)) for v in ("PASS", "MINOR", "FAIL", "UNJUDGED")) + " |")
    fam_cnt: dict[str, dict] = {}
    for r in rows:                                         # real frames and strips per weapon family
        c = fam_cnt.setdefault(r["family"] or "(none)", {"units": set(), "frame": defaultdict(int), "strip": defaultdict(int)})
        c["units"].add(r["unit"])
        c[r["type"]][r["verdict"]] += 1
    md += ["", "## Families", "", "| family | units | frames PASS | MINOR | FAIL | UNJUDGED | strips PASS | MINOR | FAIL | UNJUDGED |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for fam, c in fam_cnt.items():
        md.append(f"| {fam} | {len(c['units'])} | " + " | ".join(str(c["frame"].get(v, 0)) for v in ("PASS", "MINOR", "FAIL", "UNJUDGED"))
                  + " | " + " | ".join(str(c["strip"].get(v, 0)) for v in ("PASS", "MINOR", "FAIL", "UNJUDGED")) + " |")
    md += ["", "## Problems with the verdict files", ""] + ([f"- {p}" for p in problems] or ["None."])
    inc = [(f["file"], f["inconsistent"]) for f in files if f["inconsistent"]]
    md += ["", "Frames where a file said `no` but not FAIL (counted as FAIL): "
           + (", ".join(f"{n} in {p}" for p, n in inc) or "none") + "."]
    (out / "summary.md").write_text("\n".join(md) + "\n")
    families = {fam: {"units": sorted(c["units"]), "frames": dict(c["frame"]), "strips": dict(c["strip"])}
                for fam, c in fam_cnt.items()}
    res = {"evaluators": [{**e} for e in ev_rows], "valid": sorted(valid), "rows": rows, "units": per_unit,
           "families": families,
           "problems": problems, "control_kinds": {k: v for k, v in kinds_all.items()}}
    (out / "results.json").write_text(json.dumps(res, indent=1) + "\n")
    return res


# ----------------------------------------------------------------------------------------------------- self-test
def selftest() -> int:
    """Fabricated keys and verdict files with known answers; every rule in the module doc is asserted."""
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        ev, vd, out = root / "eval", root / "verdicts", root / "out"
        frames = [f"fr{n}" for n in range(1, 13)]

        def key(unit: str) -> dict:
            def pk(ctl: list[int]) -> dict:
                kinds = KINDS[unit]
                return {"ids": {f"f{n:02d}": f"fr{n}" for n in range(1, 13)},
                        "controls": {f"f{n:02d}": {"frame": f"fr{n}", "kind": kinds[j % len(kinds)]} for j, n in enumerate(ctl)},
                        "strips": {"idle": ["f11", "f12"], "walk": ["f01", "f06"], "run": ["f02", "f11"]}}
            return {"unit": unit, "family": FAM[unit], "class": "tester", "weapon": "x",
                    "frames": {f: {"animations": ["idle"] if f in ("fr11", "fr12") else [f]} for f in frames},
                    # A's controls: fr1..5; B's: fr6..10; fr11, fr12 real in both. idle clean in both packets, run
                    # clean in B only, walk has a control in both.
                    "packets": {"A": pk([1, 2, 3, 4, 5]), "B": pk([6, 7, 8, 9, 10])},
                    "strips_clean_in": {"idle": ["A", "B"], "run": ["B"]}}
        # u1 is a hammer unit with its two family kinds among the controls, u2 a staff unit
        KINDS = {"u1__hammer": ["angle", "head_grip", "hidden", "reversed", "offset"],
                 "u2__staff": ["end_grip", "float", "hidden"]}
        FAM = {"u1__hammer": "hammer", "u2__staff": "staff"}
        for unit in ("u1__hammer", "u2__staff"):
            (ev / unit).mkdir(parents=True)
            (ev / unit / "key.json").write_text(json.dumps(key(unit)))

        def fr(verdict: str, **q) -> dict:
            o = {"describe": "x", "verdict": verdict, "reason": f"because {verdict}"}
            for name in QS:
                o[name] = q.get(name.split("_")[0], "yes")
                o[name.split("_")[0] + "_why"] = "" if o[name] == "yes" else "seen"
            return o

        def write(name: str, packet: str, evaluator: str, fails: list[int], extra: dict | None = None,
                  strips: dict | None = None, skip: tuple = ()) -> None:
            fs = {f"f{n:02d}": (fr("FAIL", q1="no") if n in fails else fr("PASS")) for n in range(1, 13) if n not in skip}
            fs.update(extra or {})
            vd.mkdir(exist_ok=True)
            (vd / name).write_text(json.dumps({"packet": packet, "evaluator": evaluator, "frames": fs,
                                               "strips": strips or {}}))
        ok = {"q7_continuity": "yes", "verdict": "PASS", "ids": [], "reason": ""}
        # good_A: all 5 controls of A, fails the real fr6 (Q1), MINOR on fr11
        write("a1.json", "u1__hammer/A", "good_A", [1, 2, 3, 4, 5, 6], {"f11": fr("MINOR", q4="unclear")},
              {"idle": ok, "walk": {"q7_continuity": "no", "verdict": "FAIL", "ids": ["f01"], "reason": "jump"},
               "run": {"q7_continuity": "no", "verdict": "FAIL", "ids": ["f02"], "reason": "jump"}})
        # sloppy_A: 3 of 5 controls = 60 %: invalid; its FAIL on the real fr7 must be ignored
        write("a2.json", "u1__hammer/A", "sloppy_A", [1, 2, 3, 7])
        # good_B: 4 of 5 controls = 80 %: valid; fr12 says Q2 no but PASS -> corrected to FAIL; nested answer form
        write("b1.json", "u1__hammer/B", "good_B", [6, 7, 8, 9],
              {"f12": {**fr("PASS"), "q2_wrist": {"answer": "no", "reason": "bent"}}},
              {"idle": ok, "run": ok, "walk": {"q7_continuity": "no", "verdict": "FAIL", "ids": ["f01", "f06"], "reason": "hand change"}})
        # partial_B: all controls, skipped the real f03
        write("b2.json", "u1__hammer/B", "partial_B", [6, 7, 8, 9, 10], skip=(3,))
        # u2: only an invalid evaluator -> everything UNJUDGED
        write("c1.json", "u2__staff/A", "blind_A", [])
        (vd / "junk.json").write_text("{not json")
        (vd / "other.json").write_text(json.dumps({"packet": "nope/A", "evaluator": "x", "frames": {}}))
        r = run(ev, vd, out)
        e = {x["evaluator"]: x for x in r["evaluators"]}
        row = {(x["unit"], x["frame"], x["animation"]): x for x in r["rows"]}

        def v(unit, frame, an=None):
            return next(x for (u, f, a), x in row.items() if u == unit and f == frame and (an is None or a == an))["verdict"]
        checks = [
            (e["good_A"]["rate"] == 1.0 and e["good_A"]["valid"], "good_A valid at 100 %"),
            (abs(e["sloppy_A"]["rate"] - 0.6) < 1e-9 and not e["sloppy_A"]["valid"], "sloppy_A invalid at 60 %"),
            (abs(e["good_B"]["rate"] - 0.8) < 1e-9 and e["good_B"]["valid"], "good_B valid at exactly 80 %"),
            (not e["blind_A"]["valid"], "blind_A invalid at 0 %"),
            (e["good_A"]["kinds"] == {"angle": [1, 1], "head_grip": [1, 1], "hidden": [1, 1], "offset": [1, 1],
                                      "reversed": [1, 1]}, "per-kind counts, the family kinds included"),
            (e["sloppy_A"]["kinds"]["reversed"] == [0, 1] and e["sloppy_A"]["kinds"]["head_grip"] == [1, 1],
             "a missed family kind is counted against its own kind"),
            (e["blind_A"]["kinds"] == {"end_grip": [0, 2], "float": [0, 2], "hidden": [0, 1]}, "the staff kinds are counted"),
            (r["families"]["hammer"]["frames"] == {"FAIL": 2, "MINOR": 1, "PASS": 9}
             and r["families"]["staff"]["frames"] == {"UNJUDGED": 12}, "per-family frame counts"),
            (all(x["family"] == FAM[x["unit"]] for x in r["rows"]), "every row names its family"),
            ("| hammer | 1 |" in (out / "summary.md").read_text(), "summary.md has the family table"),
            ((out / "findings.tsv").read_text().splitlines()[0].split("\t")[1] == "family", "findings.tsv has a family column"),
            (v("u1__hammer", "fr6") == "FAIL", "fr6 FAIL (good_A saw it real)"),
            (row[("u1__hammer", "fr6", "fr6")]["failed"] == "Q1", "fr6 failed question Q1"),
            (v("u1__hammer", "fr7") == "PASS", "fr7 PASS: the invalid evaluator's FAIL is ignored"),
            (v("u1__hammer", "fr11") == "MINOR", "fr11 MINOR beats PASS"),
            (v("u1__hammer", "fr12") == "FAIL", "fr12 FAIL: `no` with PASS is corrected"),
            (all(v("u1__hammer", f"fr{n}") == "PASS" for n in (1, 2, 3, 4, 5, 8, 9, 10)), "the other frames PASS"),
            (row[("u1__hammer", "fr3", "fr3")]["judges"] == 1, "fr3 judged by one evaluator (the other skipped it)"),
            (all(x["verdict"] == "UNJUDGED" for x in r["rows"] if x["unit"] == "u2__staff"), "u2 UNJUDGED"),
            (v("u1__hammer", "(strip)", "idle") == "PASS", "strip idle PASS (clean in both)"),
            (v("u1__hammer", "(strip)", "run") == "PASS", "strip run PASS: only the clean packet B counts"),
            (v("u1__hammer", "(strip)", "walk") == "FAIL", "strip walk FAIL: B names a real frame, A's names a control"),
            (row[("u1__hammer", "(strip)", "walk")]["judges"] == 1, "strip walk: A's control-only FAIL dropped"),
            (len(r["problems"]) == 3, f"3 file problems (junk, unknown packet, skipped frame): {r['problems']}"),
            ((out / "findings.tsv").read_text().count("\n") == 1 + 4 + 12 + 3,
             "findings.tsv: header, u1's 2 FAIL + 1 MINOR frames + strip walk, u2's 12 frames + 3 strips UNJUDGED"),
            ("good_B" in (out / "summary.md").read_text(), "summary.md written"),
        ]
        bad = [m for okk, m in checks if not okk]
        for m in bad:
            print("SELFTEST FAIL:", m)
        print(f"selftest: {len(checks) - len(bad)}/{len(checks)} checks pass")
        return 1 if bad else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--eval")
    ap.add_argument("--verdicts")
    ap.add_argument("--out")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if not (a.eval and a.verdicts and a.out):
        ap.error("--eval, --verdicts and --out are required")
    r = run(Path(a.eval), Path(a.verdicts), Path(a.out))
    print(f"evaluators {len(r['evaluators'])}, valid {len(r['valid'])}; "
          + ", ".join(f"{v} {sum(1 for x in r['rows'] if x['type'] == 'frame' and x['verdict'] == v)}"
                      for v in ("PASS", "MINOR", "FAIL", "UNJUDGED")) + f" real frames -> {a.out}/summary.md")
    for p in r["problems"]:
        print("PROBLEM", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
