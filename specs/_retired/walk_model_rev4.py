"""Locomotion pose model (specs/walk_cycle.md M2).

A profile artist's mannequin facing LEFT in a full contact stride: near leg solid blue, far leg solid red,
drawn by code so the stride and the leg colours are exact for every class.

    python3 -I packs/walk_model.py OUT.png [--layout OUT.json] [--title TEXT]
"""
import argparse, json, math
from PIL import Image, ImageDraw, ImageFont

MAG = (255, 0, 255)
NEAR, FAR = (40, 90, 230), (150, 25, 25)   # far leg a darker red: it is in shadow
BODY, BODY_D = (150, 150, 150), (110, 110, 110)
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
BOX, PITCH_X, PITCH_Y, X0, Y0 = 276, 326, 396, 40, 70
GROUND = 262            # box-relative ground line: native feet row 76 at scale 3.45
HEIGHT = 207            # mannequin height in px (about a 60-px native hero at scale 3.45)

FRAMES = [
    ("WALK A", "walk", True,
     "WALK, contact step: his LEFT leg (near the viewer, BLUE) a full stride FORWARD, front heel down; his RIGHT leg (far, RED) behind, toe pushing off. Weapon in his usual hand."),
    ("WALK B", "walk", False,
     "WALK, the next step: his RIGHT leg (far, RED) a full stride FORWARD, front heel down; his LEFT leg (near, BLUE) behind, toe pushing off. Same facing as WALK A, NOT a mirror. Same weapon hand."),
    ("RUN A", "run", True,
     "RUN: leaning forward; his LEFT leg (near, BLUE) forward on the ground; his RIGHT leg (far, RED) kicked up behind. Weapon in the same hand as the walk."),
    ("RUN B", "run", False,
     "RUN, the next stride: his RIGHT leg (far, RED) forward on the ground; his LEFT leg (near, BLUE) kicked up behind. Same facing as RUN A, NOT a mirror."),
]


def ik(hip, ankle, l1, l2, bend):
    """Knee for a two-bone leg; bend = -1 puts the knee toward screen-left (the facing)."""
    dx, dy = ankle[0] - hip[0], ankle[1] - hip[1]
    d = min(math.hypot(dx, dy), l1 + l2 - 0.01)
    a = math.atan2(dy, dx)
    c = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    b = math.acos(max(-1.0, min(1.0, c)))
    ang = a + b if bend < 0 else a - b
    return (hip[0] + l1 * math.cos(ang), hip[1] + l1 * math.sin(ang))


def limb(g, pts, col, w):
    for a, b in zip(pts, pts[1:]):
        g.line((a, b), fill=col, width=w)
    for p in pts:
        g.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col)


def foot(g, ankle, toe_dir, col, toe_y=None):
    """A boot: heel at the ankle, toe pointing along toe_dir (-1 = left). toe_y puts the toe on a row
    (a pushing-off back foot, heel raised); None draws the foot flat at the ankle's height."""
    L = HEIGHT * 0.14
    tx = ankle[0] + toe_dir * L * 0.9
    ty = ankle[1] + 8 if toe_y is None else toe_y
    hx = ankle[0] - toe_dir * L * 0.2
    g.polygon([(hx, ankle[1] - 8), (ankle[0] + toe_dir * 6, ankle[1] - 8), (tx, ty - 7), (tx, ty + 2),
               (hx, ankle[1] + 9)], fill=col)


def mannequin(kind, near_forward):
    W = BOX
    im = Image.new("RGBA", (W, BOX), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    H, gy = HEIGHT, GROUND
    thigh, shin = H * 0.25, H * 0.24
    lw = int(H * 0.075)
    cx = W / 2
    if kind == "walk":
        stride = H * 0.40
        hip = (cx, gy - H * 0.50)
        reach = 0.995 * (thigh + shin)                 # both legs nearly straight: a real contact pose
        drop = math.sqrt(reach ** 2 - (stride / 2) ** 2)
        front_ank = (cx - stride / 2, min(gy - 10, hip[1] + drop))
        back_ank = (cx + stride / 2, min(gy - 12, hip[1] + drop))   # heel up, toe on the ground
        back_lift, lean = 1.0, 0.0
    else:
        stride = H * 0.40
        hip = (cx + 6, gy - H * 0.44)
        front_ank = (cx - stride / 2, gy - 10)
        back_ank = (cx + H * 0.30, gy - H * 0.30)      # kicked up behind
        back_lift, lean = 0.6, 0.18
    legs = {"front": front_ank, "back": back_ank}
    near_leg, far_leg = ("front", "back") if near_forward else ("back", "front")
    # torso, head, arms (neutral grey), far leg first, then body, then near leg on top
    sh = (hip[0] - lean * H * 0.30, hip[1] - H * 0.30)
    head = (sh[0] - lean * 20, sh[1] - H * 0.12)

    def leg(which, col):
        ank = legs[which]
        knee = ik(hip, ank, thigh, shin, -1)
        limb(g, [hip, knee, ank], col, lw)
        foot(g, ank, -1, col, (gy + 2) if (which == "back" and kind == "walk") else None)

    leg(far_leg, FAR)
    limb(g, [(sh[0] + 6, sh[1] + 8), (sh[0] + 14, sh[1] + H * 0.17), (sh[0] + 8, sh[1] + H * 0.27)], BODY_D, lw - 4)
    g.polygon([(hip[0] - 18, hip[1] + 6), (hip[0] + 18, hip[1] + 6), (sh[0] + 20, sh[1]), (sh[0] - 20, sh[1])], fill=BODY)
    g.ellipse((head[0] - 19, head[1] - 22, head[0] + 19, head[1] + 22), fill=BODY)
    g.polygon([(head[0] - 19, head[1] - 2), (head[0] - 29, head[1] + 6), (head[0] - 17, head[1] + 10)], fill=BODY)  # nose: facing
    leg(near_leg, NEAR)
    limb(g, [(sh[0] - 4, sh[1] + 8), (sh[0] - 12, sh[1] + H * 0.17), (sh[0] - 8, sh[1] + H * 0.27)], BODY, lw - 4)
    return im


def wrap(text, width=36):
    out, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + 1 > width:
            out.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    return out + [cur]


def build(title):
    fT, fL, fS = (ImageFont.truetype(FONT, s) for s in (22, 17, 14))
    img = Image.new("RGB", (1024, Y0 + 2 * PITCH_Y), MAG)
    g = ImageDraw.Draw(img)
    g.text((10, 4), title, font=fT, fill=(0, 0, 0))
    g.text((10, 34), "BLUE leg = near the viewer = his LEFT leg.  RED leg = far = his RIGHT leg.", font=fS, fill=(0, 0, 0))
    layout = {"boxes": {}, "pairs": [["WALK A", "WALK B"], ["RUN A", "RUN B"]], "kinds": {}}
    for i, (label, kind, near_fwd, note) in enumerate(FRAMES):
        x, y = X0 + (i % 2) * PITCH_X, Y0 + (i // 2) * PITCH_Y
        g.rectangle((x, y, x + BOX, y + BOX), outline=(0, 0, 0), width=2)
        g.line((x + 4, y + GROUND, x + BOX - 4, y + GROUND), fill=(90, 0, 90), width=2)
        img.paste(mannequin(kind, near_fwd), (x, y), mannequin(kind, near_fwd))
        g.text((x + 6, y + 4), label, font=fL, fill=(0, 0, 0))
        for k, line in enumerate(wrap(note)):
            g.text((x, y + BOX + 4 + k * 16), line, font=fS, fill=(0, 0, 0))
        layout["boxes"][label] = [x, y, x + BOX, y + BOX]
        layout["kinds"][label] = kind
    return img, layout


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--layout")
    ap.add_argument("--title", default="IMAGE 4: WALK AND RUN POSE MODEL (legs and stride only: not the character)")
    a = ap.parse_args()
    img, layout = build(a.title)
    img.save(a.out)
    if a.layout:
        json.dump(layout, open(a.layout, "w"), indent=1)
    print("wrote", a.out, img.size)
