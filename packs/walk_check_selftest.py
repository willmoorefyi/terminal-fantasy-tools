"""Self-test of the walk gate (spec specs/walk_cycle.md rev 8, W5 self-test cases)."""
import io
import os
import random
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import walk_check as G  # noqa: E402
import walk_model as WM  # noqa: E402

WIP = os.environ.get("TF_WIP_DIR", os.path.expanduser("~/personal/terminal-fantasy-wip"))
PILOT = os.path.join(WIP, "packs/gemini-bm-v2/out")
MARK = (0, 255, 0)
MAG = (255, 0, 255)

# the black mage's palette (blue coat and hat, one brown for boots, gloves and staff)
BM = {"leg_near": (150, 100, 55), "leg_far": (112, 72, 38), "arm_near": (70, 100, 180), "arm_far": (48, 68, 130),
      "hand_near": (150, 100, 55), "hand_far": (150, 100, 55), "body": (62, 90, 168), "coat": (62, 90, 168),
      "head": (24, 22, 34), "stick": (150, 100, 55), "hat": (62, 90, 168), "pelvis": None, "shoulder": None,
      "ink": (20, 18, 28)}


def box(key, **o):
    o.setdefault("robe", True)
    robe = o.pop("robe")
    im, _m = WM.render_box(key, robe=robe, **o)
    return im


def sheet(frames, scales=None, borders=False, shadow=False):
    """Compose four 276-px frames onto a 2 x 2 sheet at the model's box positions."""
    im = Image.new("RGB", WM.CANVAS, MAG)
    d = ImageDraw.Draw(im)
    for i, ((bx, by), f) in enumerate(zip(WM.BOXES, frames)):
        if scales:
            s = scales[i]
            w = round(f.width * s)
            f = f.resize((w, w), Image.NEAREST)
            off = (WM.BOX - w) // 2
            g = Image.new("RGB", (WM.BOX, WM.BOX), MAG)
            # keep the feet on the ground line
            dy = WM.GROUND - round(WM.GROUND * s)
            g.paste(f, (off, dy))
            f = g
        im.paste(f, (bx, by))
        if shadow:
            gy = by + WM.GROUND
            d.ellipse([bx + 70, gy - 6, bx + 206, gy + 8], fill=(150, 40, 150))
        if borders:
            d.rectangle([bx, by, bx + WM.BOX, by + WM.BOX], outline=(0, 0, 0), width=2)
    if shadow:   # the figures over their shadows
        for (bx, by), f in zip(WM.BOXES, frames):
            a = np.asarray(f)
            m = ~G.is_bg(a.astype(np.int16))
            base = np.asarray(im).copy()
            region = base[by:by + WM.BOX, bx:bx + WM.BOX]
            region[m] = a[m]
            im = Image.fromarray(base)
    return im


def native_pixelize(f):
    """Bring a box to native px (60 px figure) and back up by 3.45 with nearest-neighbour."""
    n = round(WM.BOX / 3.45)
    small = f.resize((n, n), Image.NEAREST)
    return small.resize((WM.BOX, WM.BOX), Image.NEAREST)


def jpeg(im, q=80):
    b = io.BytesIO()
    im.save(b, "JPEG", quality=q)
    b.seek(0)
    return Image.open(b).convert("RGB")


def dressed(seed=1, marker=False, extra=None, scales=None, keys=None, per_key=None, post=None, **sheet_kw):
    """The realistic positive: palette, pixelized, jittered per frame, size jitter, JPEG."""
    rnd = random.Random(seed)
    frames = []
    keys = keys or WM.KEYS
    for i, k in enumerate(keys):
        cols = dict(BM)
        if marker:
            cols["stick"] = MARK
        o = dict(hat=True, weapon="staff", colors=cols, hem_scale=0.5,
                 hat_jit=rnd.uniform(-2, 2) / 60 * 1.44, hem_jit=rnd.uniform(-1, 1) / 60 * 1.44,
                 hand_jit=(rnd.uniform(-1, 1) / 60 * 1.44, rnd.uniform(-1, 1) / 60 * 1.44))
        o.update(extra or {})
        if per_key and i in per_key:
            o.update(per_key[i])
        frames.append(native_pixelize(box(k, **o)))
    if post:
        frames = post(frames)
    if scales is None:
        scales = [rnd.uniform(0.99, 1.01) for _ in frames]   # build note 7: under 1 native px
    return jpeg(sheet(frames, scales=scales, **sheet_kw))


def save(im, d, name):
    p = os.path.join(d, name)
    im.save(p)
    return p


def run_case(d, name, drawn, marker=None, expect="PASS", codes=(), lay=None, weapon=True, quiet=False):
    lay = lay or G.default_layout()
    rec = G.check(drawn, marker, "#00FF00", lay, weapon=weapon)
    got = [f["code"] for f in rec["failures"]] + [n.split(":")[0] for n in rec["notes"]]
    ok = rec["result"] == expect and all(any(c in g for g in got) for c in codes)
    print(("ok  " if ok else "BAD ") + f"{name}: {rec['result']} {got}")
    if not ok or not quiet:
        for k, v in rec.get("margins", {}).items():
            print(f"      margin {k}: {v}")
    return ok, rec


def run(only=None):
    d = tempfile.mkdtemp(prefix="walkcheck_")
    results = []
    lay = G.default_layout()

    def case(name, *a, **k):
        if only and name not in only:
            return
        results.append(run_case(d, name, *a, **k)[0])

    # ---- positives
    LEGS = {"leg_near": BM["leg_near"], "leg_far": BM["leg_far"]}   # the gate finds boots by colour
    clean = [box(k, hat=True, weapon="staff", colors=LEGS) for k in WM.KEYS]
    clean_m = [box(k, hat=True, weapon="staff", colors=dict(LEGS, stick=MARK)) for k in WM.KEYS]
    case("mannequin dressed clean", save(sheet(clean), d, "c.png"), save(sheet(clean_m), d, "cm.png"))
    case("mannequin plain (no weapon)", save(sheet([box(k, robe=False, weapon="none", colors=LEGS) for k in WM.KEYS]), d, "p.png"),
         lay=G.default_layout(robe=False, hat=False, weapon="none"))
    case("mannequin robe (no weapon)", save(sheet([box(k, weapon="none", colors=LEGS) for k in WM.KEYS]), d, "r.png"),
         lay=G.default_layout(robe=True, hat=False, weapon="none"))
    dr, drm = save(dressed(), d, "d.jpg"), save(dressed(marker=True), d, "dm.jpg")
    case("dressed realistic", dr, drm)
    mir = lambda fr: [f.transpose(Image.FLIP_LEFT_RIGHT) for f in fr]  # noqa: E731
    case("dressed mirrored (faces right)", save(dressed(post=mir), d, "dmir.jpg"), save(dressed(marker=True, post=mir), d, "dmirm.jpg"))
    dark = dict(BM, leg_far=(80, 50, 26))
    case("dressed far boot 20 L* darker still", save(dressed(extra={"colors": dark}), d, "dk.jpg"),
         save(dressed(marker=True, extra={"colors": dict(dark, stick=MARK)}), d, "dkm.jpg"))
    sole = dict(BM, sole=(30, 22, 20))
    case("dressed wide dark soles", save(dressed(extra={"colors": sole}), d, "so.jpg"),
         save(dressed(marker=True, extra={"colors": dict(sole, stick=MARK)}), d, "som.jpg"))
    m3 = Image.open(drm)
    m3 = Image.fromarray(np.roll(np.asarray(m3), 3, axis=1))
    case("marker shifted 3 px", dr, save(m3, d, "m3.png"))

    # ---- negatives
    if os.path.exists(os.path.join(PILOT, "s2loco-staff-3.jpeg")):
        im = Image.open(os.path.join(PILOT, "s2loco-staff-3.jpeg")).convert("RGB")
        w, h = im.size
        A, B = im.crop((0, 0, w // 2, h // 2)), im.crop((w // 2, 0, w, h // 2))
        s = Image.new("RGB", (w, h), MAG)
        for i, f in enumerate((A, B, A, B)):
            s.paste(f, ((i % 2) * (w // 2), (i // 2) * (h // 2)))
        case("rev 4 pilot walk A,B,A,B", save(s, d, "rev4.png"), expect="FAIL", codes=("COPY",),
             lay=G.default_layout(weapon="none"), weapon=False)
    if os.path.exists(os.path.join(PILOT, "s2-staff.jpeg")):
        im = Image.open(os.path.join(PILOT, "s2-staff.jpeg")).convert("RGB")
        k = im.width / 900
        A = im.crop((int(40 * k), int(10 * k), int(270 * k), int(220 * k)))
        B = im.crop((int(335 * k), int(10 * k), int(565 * k), int(220 * k)))
        w, h = A.size
        s = Image.new("RGB", (w * 2 + 80, h * 2 + 80), MAG)
        for i, f in enumerate((A, B, A, B)):
            s.paste(f, ((i % 2) * (w + 80) + 20, (i // 2) * (h + 80) + 20))
        case("old v2 sheet 2 walk A,B,A,B", save(s, d, "v2.png"), expect="FAIL", codes=("COPY",),
             lay=G.default_layout(weapon="none"), weapon=False)
    one = [dressed().crop((bx, by, bx + WM.BOX, by + WM.BOX)) for bx, by in WM.BOXES[:1]] * 4
    one_m = [dressed(marker=True).crop((bx, by, bx + WM.BOX, by + WM.BOX)) for bx, by in WM.BOXES[:1]] * 4
    case("one frame four times", save(sheet(one), d, "one.png"), save(sheet(one_m), d, "onem.png"), expect="FAIL", codes=("COPY",))
    ck = ["CONTACT 1", "CONTACT 1", "CONTACT 2", "CONTACT 2"]
    case("PASS replaced by CONTACT", save(dressed(keys=ck), d, "pc.jpg"), save(dressed(keys=ck, marker=True), d, "pcm.jpg"),
         expect="FAIL", codes=("NO FOOT LIFTED", "NO BOB"))

    def stretch(fr):
        out = list(fr)
        for i, src in ((1, 0), (3, 2)):
            f = fr[src]
            g = Image.new("RGB", f.size, MAG)
            fb = int(np.nonzero(~G.is_bg(np.asarray(f).astype(np.int16)))[0].max())   # the soles' lowest row
            hh = round(fb * 1.08)
            st = f.crop((0, 0, f.width, fb + 1)).resize((f.width, hh + 1), Image.NEAREST)
            g.paste(st, (0, fb - hh))
            out[i] = g
        return out
    case("PASS = CONTACT stretched 8 %", save(dressed(post=stretch), d, "st.jpg"), save(dressed(post=stretch, marker=True), d, "stm.jpg"),
         expect="FAIL", codes=("BODY STRETCHED", "NO FOOT LIFTED"))
    hem = {1: {"hem_raise": 0.05}, 3: {"hem_raise": 0.05}}
    hk = ["CONTACT 1", "CONTACT 1", "CONTACT 2", "CONTACT 2"]
    case("CONTACT with hem raised as PASS", save(dressed(keys=hk, per_key=hem), d, "hm.jpg"),
         save(dressed(keys=hk, per_key=hem, marker=True), d, "hmm.jpg"), expect="FAIL", codes=("NO FOOT LIFTED",))

    def sink(fr):
        out = list(fr)
        for i in (1, 3):
            f = np.asarray(fr[i]).copy()
            cut = int(WM.GROUND - 0.35 * 207)
            dy = 5
            top = f[:cut].copy()
            f[:cut] = MAG
            f[dy:cut + dy][~G.is_bg(top.astype(np.int16))] = top[~G.is_bg(top.astype(np.int16))]
            out[i] = Image.fromarray(f)
        return out
    case("PASS upper body sunk 1.5 native px", save(dressed(post=sink), d, "sk.jpg"), save(dressed(post=sink, marker=True), d, "skm.jpg"),
         expect="FAIL", codes=("NO BOB",))
    gl = {"plant": True, "hand_low": 0.30 * 1.44}
    case("PASS planted, glove lowered", save(dressed(extra=gl), d, "gl.jpg"), save(dressed(extra=gl, marker=True), d, "glm.jpg"),
         expect="FAIL", codes=("NO FOOT LIFTED",))
    sc = [1.0, 1.0, 1.15, 1.0]
    case("one frame 15 % larger", save(dressed(scales=sc), d, "sz.jpg"), save(dressed(scales=sc, marker=True), d, "szm.jpg"),
         expect="FAIL", codes=("DIFFERENT SIZES",))
    fz = {"freeze_arm": True}
    case("free arm frozen, staff rotated", save(dressed(extra=fz, per_key={2: {"stick_rot": 15}}), d, "fz.jpg"),
         save(dressed(extra=fz, per_key={2: {"stick_rot": 15}}, marker=True), d, "fzm.jpg"), expect="FAIL", codes=("ARMS DO NOT SWING",))
    case("shadow ellipses", save(dressed(shadow=True), d, "sh.jpg"), save(dressed(shadow=True, marker=True), d, "shm.jpg"),
         expect="FAIL", codes=("SHADOW",))
    case("box borders drawn", save(dressed(borders=True), d, "bo.jpg"), save(dressed(borders=True, marker=True), d, "bom.jpg"),
         expect="FAIL", codes=("GUIDE",))
    sw = ["CONTACT 1", "PASS 2", "CONTACT 2", "PASS 1"]
    case("PASS 1 and PASS 2 swapped", save(dressed(keys=sw), d, "sw.jpg"), save(dressed(keys=sw, marker=True), d, "swm.jpg"),
         expect="FAIL", codes=("WRONG ORDER",))
    m30 = Image.fromarray(np.roll(np.asarray(Image.open(drm)), 30, axis=1))
    case("marker shifted 30 px", dr, save(m30, d, "m30.png"), expect="FAIL", codes=("MARKER INVALID",))
    glv = dict(BM, stick=MARK, hand_far=MARK)
    case("marker paints the glove", dr, save(dressed(marker=True, extra={"colors": glv}), d, "mg.jpg"), expect="FAIL", codes=("MARKER INVALID",))
    arm_ = dict(BM, stick=MARK, hand_far=MARK, arm_far=MARK)
    case("marker paints the weapon arm", dr, save(dressed(marker=True, extra={"colors": arm_}), d, "ma.jpg"),
         expect="FAIL", codes=("MARKER INVALID",))
    one_mir = lambda fr: [fr[0].transpose(Image.FLIP_LEFT_RIGHT)] + list(fr[1:])  # noqa: E731
    case("one frame mirrored", save(dressed(post=one_mir), d, "om.jpg"), save(dressed(post=one_mir, marker=True), d, "omm.jpg"),
         expect="FAIL", codes=("FACING MIXED",))
    # FACING UNSURE: a symmetric frontal blob, four times
    sym = Image.new("RGB", (WM.BOX, WM.BOX), MAG)
    dd = ImageDraw.Draw(sym)
    cx = WM.BOX // 2 + 12
    dd.ellipse([cx - 30, 40, cx + 30, 100], fill=(60, 60, 60))
    dd.rectangle([cx - 35, 100, cx + 35, 200], fill=(80, 80, 80))
    dd.rectangle([cx - 30, 200, cx - 8, WM.GROUND], fill=(120, 80, 40))
    dd.rectangle([cx + 8, 200, cx + 30, WM.GROUND], fill=(120, 80, 40))
    case("symmetric frontal figure", save(sheet([sym] * 4), d, "sym.png"), expect="FAIL", codes=("FACING UNSURE",),
         lay=G.default_layout(weapon="none"), weapon=False)
    # SCALE UNSURE (the import GIF's scale cross-check)
    if not only or "scale unsure" in only:
        import walk_gif
        ok = walk_gif.scale_from({"torso": 10, "brim": 20, "hat": 30}, {"torso": 40, "brim": 80, "hat": 120 * 1.08})[1] == "SCALE UNSURE"
        ok2 = walk_gif.scale_from({"torso": 10, "brim": 20, "hat": 30}, {"torso": 40, "brim": 80, "hat": 121})[1] is None
        print(("ok  " if ok and ok2 else "BAD ") + "scale unsure: one feature skewed 8 %")
        results.append(ok and ok2)
    n_bad = results.count(False)
    print(f"selftest: {len(results) - n_bad} of {len(results)} ok ({d})")
    return 1 if n_bad else 0


if __name__ == "__main__":
    sys.exit(run(set(sys.argv[1:]) or None))
