"""Walk/run alternation gate (specs/walk_cycle.md rev 2, M5 and M7).

    python3 -I packs/walk_check.py --drawn DRAWN --marker MARKER [--ref REF.png] [--json OUT.json]
    python3 -I packs/walk_check.py --same DRAWN ROD
    python3 -I packs/walk_check.py --selftest

DRAWN is a locomotion sheet (WALK A, WALK B / RUN A, RUN B, row-major) on magenta; MARKER is the model's copy
with both boots painted the marker colour (#00FF00 unless --marker-colour). The marker only locates the boots: near / far is read from the drawn pixels
(appearance follows the leg, not the position). Exit 0 only when both pairs pass.
"""
import argparse, hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

NAMES = ["WALK A", "WALK B", "RUN A", "RUN B"]
PAIRS = [(0, 1), (2, 3)]
T = {"marker_iou": 0.85, "boot_frac": 0.004, "stride": 0.12, "de_boots": 12.0, "swap_margin": 6.0,
     "same_iou": 0.90, "green_tol": 90, "changed": 60, "foot_band": 0.35, "band_on_figure": 0.80,
     "band_iou": 0.80, "facing_margin": 0.05}
MARK = (0, 255, 0)
ROD, ROD_HEAD = (0, 255, 0), (0, 255, 255)     # the rod prompt's colours (spec M7)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def record_path(drawn):
    return Path(drawn).with_name(Path(drawn).stem + ".walk_check.json")


def load(p, size=None):
    im = Image.open(p).convert("RGB")
    if size and im.size != size:
        im = im.resize(size, Image.NEAREST)
    return np.asarray(im).astype(np.int32)


def bg(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r > 170) & (b > 170) & (g < 110)


def dist(a, col):
    return np.sqrt(((a - np.array(col)) ** 2).sum(-1))


def lab(rgb):
    c = np.asarray(rgb, float) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ m.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def de(a, b):
    return float(np.linalg.norm(lab(a) - lab(b)))


def components(mask, cs):
    """Connected components of a mask on a grid of cs-px cells: list of (count, x0, y0, x1, y1)."""
    h, w = mask.shape
    gh, gw = -(-h // cs), -(-w // cs)
    pad = np.zeros((gh * cs, gw * cs), bool)
    pad[:h, :w] = mask
    cell = pad.reshape(gh, cs, gw, cs).any((1, 3))
    lab_ = np.zeros((gh, gw), int)
    out = []
    for y in range(gh):
        for x in range(gw):
            if cell[y, x] and not lab_[y, x]:
                lab_[y, x] = 1
                st, pts = [(y, x)], []
                while st:
                    cy, cx = st.pop()
                    pts.append((cy, cx))
                    for yy in (cy - 1, cy, cy + 1):
                        for xx in (cx - 1, cx, cx + 1):
                            if 0 <= yy < gh and 0 <= xx < gw and cell[yy, xx] and not lab_[yy, xx]:
                                lab_[yy, xx] = 1
                                st.append((yy, xx))
                ys, xs = zip(*pts)
                out.append((len(pts), min(xs) * cs, min(ys) * cs, min(w, (max(xs) + 1) * cs), min(h, (max(ys) + 1) * cs)))
    return out


def figures(a):
    fg = ~bg(a)
    close = max(2, int(a.shape[1] * 0.02))
    comps = components(fg, close)
    comps.sort(reverse=True)
    boxes = [c[1:] for c in comps[:4]]
    if len(boxes) < 4:
        return boxes
    by_y = sorted(boxes, key=lambda b: (b[1] + b[3]) / 2)          # top two are row 1, bottom two row 2
    return sorted(by_y[:2], key=lambda b: b[0] + b[2]) + sorted(by_y[2:], key=lambda b: b[0] + b[2])


def two_means(xs):
    lo, hi = np.percentile(xs, 10), np.percentile(xs, 90)
    for _ in range(20):
        a = np.abs(xs - lo) <= np.abs(xs - hi)
        if a.all() or (~a).all():
            break
        lo, hi = xs[a].mean(), xs[~a].mean()
    return a


def frame(d, m, box, mark=None):
    mark = mark or MARK
    x0, y0, x1, y1 = box
    D, M = d[y0:y1, x0:x1], m[y0:y1, x0:x1]
    fd = ~bg(D)
    ys = np.nonzero(fd.any(1))[0]
    top, bot = ys[0], ys[-1]
    h = bot - top + 1
    r = {"box": list(map(int, box)), "height": int(h)}
    green = (dist(M, mark) <= T["green_tol"]) & (np.sqrt(((M - D) ** 2).sum(-1)) > T["changed"])
    fm = ~bg(M) | green
    r["marker_iou"] = float((fd & fm).sum() / max((fd | fm).sum(), 1))
    if r["marker_iou"] < T["marker_iou"]:
        r["err"] = "MARKER INVALID (the marker copy redrew the figure)"
        return r, fd
    band = np.zeros_like(green)
    band[bot - int(h * T["foot_band"]):bot + 1] = True
    # the marker must match the drawn figure where the gate reads it: in the foot band
    gb = green & band
    r["band_iou"] = float((fd & fm & band).sum() / max(((fd | fm) & band).sum(), 1))
    r["green_on_figure"] = float((gb & fd).sum() / max(gb.sum(), 1))
    if r["band_iou"] < T["band_iou"] or (gb.sum() and r["green_on_figure"] < T["band_on_figure"]):
        r["err"] = (f"MARKER INVALID (foot band IoU {r['band_iou']:.2f}, green on the drawn figure "
                    f"{r['green_on_figure']:.2f}: the marker copy moved or spilled)")
        return r, fd
    boot = gb & fd
    r["boot_px"] = int(boot.sum())
    if boot.sum() < T["boot_frac"] * boot.size:
        r["err"] = "ONE BOOT HIDDEN / FEET TOGETHER (no boots marked)"
        return r, fd
    yy, xx = np.nonzero(boot)
    left = two_means(xx.astype(float))
    if left.all() or (~left).all():
        r["err"] = "FEET TOGETHER (one boot cluster)"
        return r, fd
    L, R = (xx[left], yy[left]), (xx[~left], yy[~left])
    if L[0].mean() > R[0].mean():
        L, R = R, L
    if min(len(L[0]), len(R[0])) < 0.15 * len(xx):
        r["err"] = "ONE BOOT HIDDEN (one boot much smaller than the other)"
        return r, fd
    r["stride"] = float((R[0].mean() - L[0].mean()) / h)
    r["boot_left"] = D[L[1], L[0]].mean(0).tolist()
    r["boot_right"] = D[R[1], R[0]].mean(0).tolist()
    r["boot_tops"] = [int(bot - L[1].min()), int(bot - R[1].min())]
    r["de_boots"] = de(r["boot_left"], r["boot_right"])
    if L[0].max() >= R[0].min():
        r["overlap"] = True
    if r["stride"] < T["stride"]:
        r["err"] = f"FEET TOGETHER (stride {r['stride']:.2f})"
    elif r["de_boots"] < T["de_boots"]:
        r["err"] = f"BOOTS LOOK ALIKE (dE {r['de_boots']:.1f}): draw the far leg darker"
    return r, fd


def upper(fd, frac=0.6):
    ys = np.nonzero(fd.any(1))[0]
    xs = np.nonzero(fd.any(0))[0]
    s = fd[ys[0]:ys[0] + int((ys[-1] - ys[0]) * frac), xs[0]:xs[-1] + 1]
    return np.asarray(Image.fromarray(s.astype(np.uint8) * 255).resize((64, 64))) > 127


def iou(a, b):
    return (a & b).sum() / max((a | b).sum(), 1)


def head(fd, frac=0.25):
    return upper(fd, frac)


def facing_same(fa, fb):
    ua, ub = upper(fa), upper(fb)
    return iou(ua, ub) >= iou(ua, ub[:, ::-1])


def check(drawn, marker, ref=None, mark=None):
    mark = tuple(mark or MARK)
    d = load(drawn)
    m = load(marker, (d.shape[1], d.shape[0]))
    boxes = figures(d)
    lines = []
    if len(boxes) != 4:
        return False, [f"FAIL: found {len(boxes)} figures, need 4"], {}
    res = [frame(d, m, b, mark) for b in boxes]
    rec = {"drawn": str(drawn), "drawn_sha256": sha(drawn), "marker": str(marker), "marker_sha256": sha(marker),
           "marker_colour": list(mark), "frames": {}, "pairs": {}, "thresholds": T}
    refu = None
    if ref:
        refu = head(~bg(load(ref)))
    for n, (r, fd) in zip(NAMES, res):
        if refu is not None:
            u = head(fd)
            s_, m_ = float(iou(u, refu)), float(iou(u[:, ::-1], refu))
            r["facing_iou"] = {"same": s_, "mirrored": m_}
            r["facing_vs_ref"] = ("unsure" if abs(s_ - m_) < T["facing_margin"] else "same" if s_ > m_ else "mirrored")
        rec["frames"][n] = r
        s = f"{n}: h {r['height']}, marker IoU {r['marker_iou']:.2f}"
        for k, f in (("stride", "{:.2f}"), ("de_boots", "{:.1f}")):
            if k in r:
                s += f", {k} " + f.format(r[k])
        if "facing_vs_ref" in r:
            s += f", facing vs ref {r['facing_vs_ref']}"
        if "err" in r:
            s += f"  [{r['err']}]"
        lines.append(s)
    ok = True
    for i, j in PAIRS:
        (A, fa), (B, fb) = res[i], res[j]
        name = f"{NAMES[i]} / {NAMES[j]}"
        why = [f"{NAMES[k]}: {res[k][0]['err']}" for k in (i, j) if "err" in res[k][0]]
        info = {}
        if not why:
            if not facing_same(fa, fb):
                why.append("A AND B FACE DIFFERENT WAYS")
            else:
                # front/back by facing: estimate facing from A's silhouette mass vs its boots is unreliable, but
                # the swap test is symmetric in left/right, so screen left/right boots suffice.
                aL, aR, bL, bR = A["boot_left"], A["boot_right"], B["boot_left"], B["boot_right"]
                cross = de(aL, bR) + de(aR, bL)
                straight = de(aL, bL) + de(aR, bR)
                info = {"cross": cross, "straight": straight, "margin": straight - cross}
                if straight - cross < T["swap_margin"]:
                    why.append(f"SAME LEG LEADS (appearance stays with the position: straight {straight:.1f} vs swapped {cross:.1f})")
        retry = None
        if why:
            retry = "marker" if all("MARKER INVALID" in w for w in why) else "drawing"
        rec["pairs"][name] = {"pass": not why, "why": why, "retry": retry, **info}
        if why:
            ok = False
            lines.append(f"FAIL {name}: " + "; ".join(why))
        else:
            lines.append(f"PASS {name}: legs swap (straight {info['straight']:.1f} vs swapped {info['cross']:.1f}), strides {A['stride']:.2f} / {B['stride']:.2f}")
    rec["pass"] = ok
    rs = [p["retry"] for p in rec["pairs"].values() if p["retry"]]
    rec["retry"] = None if not rs else ("drawing" if "drawing" in rs else "marker")
    return ok, lines, rec


def same(drawn, rod):
    d = load(drawn)
    r = load(rod, (d.shape[1], d.shape[0]))
    rodpx = (dist(r, ROD) <= 90) | (dist(r, ROD_HEAD) <= 90)
    ok, lines = True, []
    boxes = figures(d)
    if len(boxes) != 4:
        return False, [f"FAIL: found {len(boxes)} figures, need 4"]
    for n, (x0, y0, x1, y1) in zip(NAMES, boxes):
        fa, fb = ~bg(d[y0:y1, x0:x1]), ~bg(r[y0:y1, x0:x1])
        ys = np.nonzero(fa.any(1))[0]
        lo = ys[-1] - int((ys[-1] - ys[0]) * 0.30)
        keep = ~rodpx[y0:y1, x0:x1]
        v = iou(fa[lo:] & keep[lo:], fb[lo:] & keep[lo:])
        good = v >= T["same_iou"]
        ok &= bool(good)
        lines.append(f"{'PASS' if good else 'FAIL'} {n}: legs IoU {v:.2f} (>= {T['same_iou']})")
    return ok, lines


# ---------------------------------------------------------------- selftest
NEARC, FARC, ROBE, OWN_GREEN = (150, 100, 60), (70, 45, 25), (40, 50, 120), (30, 200, 40)


def synth(frames, path, jpeg=True, broken=False, own_green=False, mirror_b=False):
    """frames: 4 tuples (left boot colour, right boot colour, stride px) -> drawn + marker paths."""
    W, H = 1000, 900
    dr = Image.new("RGB", (W, H), (255, 0, 255))
    mk = Image.new("RGB", (W, H), (255, 0, 255))
    for k, (lc, rc, s) in enumerate(frames):
        cx, by = 250 + (k % 2) * 500, 380 + (k // 2) * 440
        for im, marker in ((dr, False), (mk, True)):
            g = ImageDraw.Draw(im)
            g.polygon([(cx - 40, by - 300), (cx + 40, by - 300), (cx + 70, by - 40), (cx - 70, by - 40)], fill=ROBE)
            g.polygon([(cx - 70, by - 300), (cx - 10, by - 380), (cx + 30, by - 300)], fill=ROBE)   # hat brim/point: facing cue
            if mirror_b and k == 1:
                g.polygon([(cx - 70, by - 300), (cx - 10, by - 380), (cx + 30, by - 300)], fill=(255, 0, 255))
                g.polygon([(cx + 70, by - 300), (cx + 10, by - 380), (cx - 30, by - 300)], fill=ROBE)
            if own_green:
                g.rectangle((cx - 20, by - 200, cx + 20, by - 160), fill=OWN_GREEN)
            for x, c in ((cx - s // 2, lc), (cx + s // 2, rc)):
                g.rectangle((x - 28, by - 40, x + 28, by), fill=(0, 255, 0) if marker else c)
            if broken:
                g.rectangle((cx + 100, by - 250, cx + 104, by - 200), fill=(200, 160, 60))
    p1, p2 = f"{path}_d.{'jpg' if jpeg else 'png'}", f"{path}_m.{'jpg' if jpeg else 'png'}"
    dr.save(p1, quality=85) if jpeg else dr.save(p1)
    mk.save(p2, quality=85) if jpeg else mk.save(p2)
    return p1, p2


def selftest():
    N, F = NEARC, FARC
    good = [(N, F, 140), (F, N, 140), (N, F, 160), (F, N, 160)]
    cases = [
        ("alternating walk and run", dict(frames=good), True),
        ("same leg leads (shuffle)", dict(frames=[(N, F, 140), (N, F, 140), (N, F, 160), (F, N, 160)]), False),
        ("feet together", dict(frames=[(N, F, 30), (F, N, 30), (N, F, 160), (F, N, 160)]), False),
        ("boots look alike", dict(frames=[(N, N, 140), (N, N, 140), (N, F, 160), (F, N, 160)]), False),
        ("hero has his own green", dict(frames=good, own_green=True), True),
        ("png input", dict(frames=good, jpeg=False), True),
        ("broken-off staff tip", dict(frames=good, broken=True), True),
        ("B mirrored", dict(frames=good, mirror_b=True), False),
    ]
    bad = 0
    for k, (name, kw, want) in enumerate(cases):
        d, m = synth(path=f"/tmp/walk_check_st{k}", **kw)
        ok, lines, _ = check(d, m)
        bad += ok != want
        print(f"{'ok' if ok == want else 'WRONG'}: {name}: {'pass' if ok else 'fail'}")
        if ok != want:
            print("   " + "\n   ".join(lines))
    # marker copy that moved the figure
    d, m = synth(frames=good, path="/tmp/walk_check_stmv")
    im = Image.open(m)
    Image.new("RGB", im.size, (255, 0, 255)).save("/tmp/walk_check_stmv_m2.png")
    sh = Image.new("RGB", im.size, (255, 0, 255))
    sh.paste(im.crop((0, 0, im.size[0] - 120, im.size[1])), (120, 0))
    sh.save("/tmp/walk_check_stmv_m2.png")
    ok, lines, _ = check(d, "/tmp/walk_check_stmv_m2.png")
    want = False
    bad += ok != want or not any("MARKER INVALID" in l for l in lines)
    print(f"{'ok' if (not ok and any('MARKER INVALID' in l for l in lines)) else 'WRONG'}: marker redrew the figure: {'pass' if ok else 'fail'}")
    # marker spills onto the background beside one boot (A: left boot, B: right boot) on a shuffle
    d, m = synth(frames=[(N, F, 140), (N, F, 140), (N, F, 160), (F, N, 160)], path="/tmp/walk_check_stsp")
    im = Image.open(m).convert("RGB")
    g = ImageDraw.Draw(im)
    g.rectangle((250 - 70 - 28 - 25, 380 - 40, 250 - 70 - 28, 380), fill=MARK)
    g.rectangle((750 + 70 + 28, 380 - 40, 750 + 70 + 28 + 25, 380), fill=MARK)
    im.save("/tmp/walk_check_stsp_m2.png")
    ok, lines, _ = check(d, "/tmp/walk_check_stsp_m2.png")
    bad += ok
    print(f"{'ok' if not ok else 'WRONG'}: marker spill on a shuffle: {'pass' if ok else 'fail'}")
    # marker copy with the feet shifted 30 px: must be a marker retry, not a drawing failure
    d, m = synth(frames=good, path="/tmp/walk_check_stsh")
    im = Image.open(m).convert("RGB")
    sh = Image.new("RGB", im.size, (255, 0, 255))
    sh.paste(im, (30, 0))
    sh.save("/tmp/walk_check_stsh_m2.png")
    ok, lines, rec = check(d, "/tmp/walk_check_stsh_m2.png")
    good_ = (not ok) and rec.get("retry") == "marker"
    bad += not good_
    print(f"{'ok' if good_ else 'WRONG'}: marker shifted 30 px: retry {rec.get('retry')}")
    if not good_:
        print("   " + "\n   ".join(lines))
    # rod check
    ok, _ = same(d, d)
    bad += not ok
    print(f"{'ok' if ok else 'WRONG'}: --same identical")
    print("selftest", "OK" if not bad else f"FAILED ({bad})")
    return bad == 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--drawn")
    ap.add_argument("--marker")
    ap.add_argument("--ref")
    ap.add_argument("--json")
    ap.add_argument("--same", nargs=2, metavar=("DRAWN", "ROD"))
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--marker-colour", default="00FF00", help="hex; the builder picks green, cyan or yellow, farthest from the class palette")
    a = ap.parse_args()
    mark = tuple(int(a.marker_colour[i:i + 2], 16) for i in (0, 2, 4))
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.same:
        jp = Path(a.json) if a.json else record_path(a.same[0])
        if not jp.exists():
            sys.exit(f"no gate record {jp}: run the gate on {a.same[0]} first")
        rec = json.loads(jp.read_text())
        if rec.get("drawn_sha256") != sha(a.same[0]):
            sys.exit(f"{jp} was made for another drawing (sha256 differs): refusing")
        if not rec.get("pass"):
            sys.exit(f"{a.same[0]} did not pass the gate: no rod step")
        ok, lines = same(*a.same)
        print("\n".join(lines))
        rec["same"] = {"rod": a.same[1], "rod_sha256": sha(a.same[1]), "pass": ok, "lines": lines}
        jp.write_text(json.dumps(rec, indent=1))
        sys.exit(0 if ok else 1)
    if not (a.drawn and a.marker):
        ap.error("--drawn and --marker are required")
    ok, lines, rec = check(a.drawn, a.marker, a.ref, mark)
    print("\n".join(lines))
    out = Path(a.json) if a.json else record_path(a.drawn)
    out.write_text(json.dumps(rec, indent=1))
    print("wrote", out)
    sys.exit(0 if ok else 1)
