#!/usr/bin/env python3
"""Walk pose model (spec specs/walk_cycle.md rev 5, W2).

A 3D stick mannequin posed in the four keys of a walk (CONTACT 1, PASS 1,
CONTACT 2, PASS 2), projected with a fixed 3/4 camera (facing screen-left,
turned toward the viewer) and drawn on a 2 x 2 sheet.

  python3 -I packs/walk_model.py OUT.png [--layout OUT.json] [--robe]
      [--gif OUT.gif] [--frames DIR] [--weapon-hand near|far] [--no-notes]

World frame (units of the figure's height H): X the figure's forward, Y up,
Z the figure's left = the near side (toward the viewer).
"""
import argparse
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

MAGENTA = (255, 0, 255)
BOX = 276
GROUND = 262            # ground line, px from the box top (feet row 76 at 3.45)
HEIGHT = 207            # figure height in px (60 native px at 3.45)
BOXES = [(40, 70), (366, 70), (40, 466), (366, 466)]
KEYS = ["CONTACT 1", "PASS 1", "CONTACT 2", "PASS 2"]
CANVAS = (1024, 862)

YAW = math.radians(40)   # from profile toward the viewer
TILT = math.radians(6)  # look-down

# body proportions (fractions of H)
THIGH, SHIN = 0.235, 0.235
ANKLE_H, FOOT = 0.035, 0.085
HIP_Z, SHO_Z = 0.075, 0.125
SPINE, NECK, HEAD_R = 0.29, 0.075, 0.075
UPPER, FORE = 0.15, 0.14
STRIDE = 0.40            # front ankle to back ankle at contact
LIFT = 0.09              # the swinging ankle's height above standing, at passing
HEEL_UP = math.radians(38)

NEAR = (200, 200, 200)
FAR = (110, 110, 110)
BODY = (150, 150, 150)
COAT = (132, 132, 142)
HEADC = (180, 180, 180)
INK = (30, 30, 30)
STICK = (95, 62, 30)

# per key: which leg leads (steps forward at contact, swings at passing)
LEAD = {"CONTACT 1": "near", "PASS 1": "far", "CONTACT 2": "far", "PASS 2": "near"}


def other(side):
    return "far" if side == "near" else "near"


def ik(hip, ankle, l1, l2):
    """2-bone IK in the X-Y plane; the knee bends forward (+X)."""
    dx, dy = ankle[0] - hip[0], ankle[1] - hip[1]
    d = min(math.hypot(dx, dy), (l1 + l2) * 0.9999)
    a = math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    base = math.atan2(dy, dx)
    k1 = (hip[0] + l1 * math.cos(base + a), hip[1] + l1 * math.sin(base + a))
    k2 = (hip[0] + l1 * math.cos(base - a), hip[1] + l1 * math.sin(base - a))
    return max(k1, k2)


def pose(key, weapon_hand="far"):
    """Joint positions (3D) of one key."""
    contact = key.startswith("CONTACT")
    lead = LEAD[key]
    J = {}
    feet = {}
    run = OPT.get("run")
    if run and contact:
        # landing: the lead foot flat under the body's front, knee bent; the trailing foot kicked up behind
        front = (0.13, ANKLE_H)
        back = (-0.24, 0.16)
        reach = (THIGH + SHIN) * 0.86
        hy = ANKLE_H + math.sqrt(max(reach * reach - front[0] ** 2, 0.0))
        feet[lead] = ("stand", front)
        feet[other(lead)] = ("swing", back)
        hip_yaw = math.radians(10 if lead == "near" else -10)
    elif run:
        # flight: both feet off the ground; the lead knee driven high and forward, the other leg pushing off behind
        hy = ANKLE_H + (THIGH + SHIN) * 0.95 + 0.07
        feet[lead] = ("swing", (0.08, 0.25))
        feet[other(lead)] = ("back", (-0.20, 0.11))
        hip_yaw = math.radians(-6 if lead == "near" else 6)
    elif contact:
        front = (STRIDE / 2, ANKLE_H)
        back = (-STRIDE / 2, 0.006 + FOOT * math.sin(HEEL_UP))
        reach = (THIGH + SHIN) * 0.94
        hy = min(ay + math.sqrt(max(reach * reach - ax * ax, 0.0)) for ax, ay in (front, back))
        feet[lead] = ("front", front)
        feet[other(lead)] = ("back", back)
        hip_yaw = math.radians(8 if lead == "near" else -8)
    else:
        hy = ANKLE_H + (THIGH + SHIN) * 0.995
        feet[lead] = ("stand", (0.07, ANKLE_H)) if OPT.get("plant") else ("swing", (-0.035, ANKLE_H + LIFT))
        feet[other(lead)] = ("stand", (-0.005, ANKLE_H))
        hip_yaw = 0.0
    sho_yaw = -hip_yaw * 1.4
    lean = math.radians(14 if run else 4)
    J["pelvis"] = (0.0, hy, 0.0)
    for side in ("near", "far"):
        sz = HIP_Z if side == "near" else -HIP_Z
        hx, hz = -sz * math.sin(hip_yaw), sz * math.cos(hip_yaw)
        role, ank = feet[side]
        knee = ik((hx, hy), ank, THIGH, SHIN)
        J[side + "_hip"] = (hx, hy, hz)
        J[side + "_knee"] = (knee[0], knee[1], hz)
        J[side + "_ankle"] = (ank[0], ank[1], hz)
        if role == "front":      # heel down, toe up
            heel, toe = (ank[0] - 0.02, 0.0), (ank[0] + FOOT * 0.9, ANKLE_H + 0.03)
        elif role == "back":     # heel up, toe on the ground ahead of the ankle
            heel = (ank[0] - 0.02, ank[1] - 0.01)
            toe = (ank[0] + FOOT * math.cos(HEEL_UP), 0.004)
        elif role == "swing":    # off the ground, toe a little down
            heel = (ank[0] - 0.02, ank[1] - ANKLE_H * 0.6)
            toe = (ank[0] + FOOT * 0.85, ank[1] - ANKLE_H * 0.9)
        else:                    # standing, flat
            heel, toe = (ank[0] - 0.02, 0.0), (ank[0] + FOOT, 0.003)
        J[side + "_heel"] = (heel[0], heel[1], hz)
        J[side + "_toe"] = (toe[0], toe[1], hz)
    sx = SPINE * math.sin(lean)
    sy = hy + SPINE * math.cos(lean)
    J["neck"] = (sx, sy, 0.0)
    J["head"] = (sx + 0.012, sy + NECK + HEAD_R * 0.6, 0.0)
    for side in ("near", "far"):
        sz = SHO_Z if side == "near" else -SHO_Z
        shx, shz = sx - sz * math.sin(sho_yaw), sz * math.cos(sho_yaw)
        J[side + "_sho"] = (shx, sy - 0.01, shz)
        weapon = side == weapon_hand
        # an arm swings forward when its own leg is back
        fwd = (1 if feet[side][0] == "back" else -1) if contact else 0
        if run:
            # the arm opposite the forward leg swings forward
            fwd = -1 if (feet[side][0] == "stand" if contact else feet[side][0] == "swing") else 1
        if OPT.get("freeze_arm") and not weapon:
            fwd = 1 if side == "far" else -1   # CONTACT 1's swing in every key
        ang = fwd * math.radians(8 if weapon else 32)
        if weapon:
            ang += math.radians(8)
        bend = math.radians(62 if weapon else (34 if fwd > 0 else 12))
        if run:
            ang = fwd * math.radians(6 if weapon else 42) + (math.radians(20) if weapon else 0.0)
            bend = math.radians(70 if weapon else 88)
        ex, ey = shx + UPPER * math.sin(ang), sy - 0.01 - UPPER * math.cos(ang)
        hx_, hy_ = ex + FORE * math.sin(ang + bend), ey - FORE * math.cos(ang + bend)
        J[side + "_elbow"] = (ex, ey, shz * 1.05)
        jx, jy = OPT.get("hand_jit", (0.0, 0.0))
        if OPT.get("hand_low") is not None and not weapon:
            hy_ = OPT["hand_low"]
            ex, ey = shx + 0.02, (sy + hy_) / 2
        J[side + "_hand"] = (hx_ + jx, hy_ + jy, shz * 1.1)
    h = J[weapon_hand + "_hand"]
    el, L = math.radians((66 if OPT.get("run") else 80) + OPT.get("stick_rot", 0.0)), 0.66
    J["stick_top"] = (h[0] + 0.58 * L * math.cos(el), h[1] + 0.58 * L * math.sin(el), h[2] + 0.01)
    J["stick_bot"] = (h[0] - 0.42 * L * math.cos(el), max(0.06, h[1] - 0.42 * L * math.sin(el)), h[2] + 0.01)
    return J


def project(p):
    """3D -> (screen x right, screen y up, depth toward the viewer)."""
    x, y, z = p
    depth = x * math.sin(YAW) + z * math.cos(YAW)
    sx = -x * math.cos(YAW) + z * math.sin(YAW)
    sy = y * math.cos(TILT) - depth * math.sin(TILT)
    return sx, sy, depth


def capsule(dr, a, b, w, fill):
    for col, ww in ((INK, w + 4), (fill, w)):
        dr.line([a, b], fill=col, width=max(1, int(ww)))
        r = ww / 2
        for c in (a, b):
            dr.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=col)


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def _hull2(pts):
    """Convex hull of 2D screen points."""
    pts = sorted(set((round(x, 2), round(y, 2)) for x, y in pts))
    if len(pts) < 3:
        return pts

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


HEM_Y = 0.17


def coat_polygon(J, P):
    """A coat from the shoulders to the shins, pushed out by the legs."""
    pts3 = []
    for s in ("near", "far"):
        pts3.append(lerp(J[s + "_sho"], J["neck"], 0.2))
        k, a = J[s + "_knee"], J[s + "_ankle"]
        hem_y = HEM_Y + OPT.get("hem_raise", 0.0)
        if k[1] > hem_y > a[1]:
            q = lerp(k, a, (k[1] - hem_y) / (k[1] - a[1]))
        else:  # the shin is above the hem (a lifted leg): the hem follows the knee
            q = lerp(k, a, 0.55)
        hs = OPT.get("hem_scale", 1.0)
        qx = J["pelvis"][0] + (q[0] - J["pelvis"][0]) * hs + OPT.get("hem_jit", 0.0)
        kx = J["pelvis"][0] + (k[0] - J["pelvis"][0]) * (0.5 + 0.5 * hs)
        pts3 += [(qx + 0.04, q[1], q[2]), (qx - 0.035, q[1], q[2]), (kx + 0.035, k[1], k[2])]
    pel = J["pelvis"]
    pts3 += [(pel[0] - 0.13, HEM_Y + OPT.get("hem_raise", 0.0) + 0.015, 0.0), (pel[0] - 0.10, pel[1], 0.0)]
    return hull([P(p) for p in pts3])


OPT = {"hat": False, "weapon": "staff", "hold": None}
HAT_C = 0.50   # the cone's height above the brim (body units)


def unit():
    """px per body unit: the whole figure (hat included) is HEIGHT px tall."""
    return HEIGHT / (0.94 + HAT_C) if OPT["hat"] else HEIGHT


def draw_figure(dr, J, ox, gy, robe, weapon_hand):
    UPX = unit()

    def P(p):
        sx, sy, _ = project(p)
        return (ox + sx * UPX, gy - sy * UPX)
    W = UPX * 0.055
    C = {"leg_near": NEAR, "leg_far": FAR, "arm_near": NEAR, "arm_far": FAR, "hand_near": NEAR, "hand_far": FAR,
         "body": BODY, "coat": COAT, "head": HEADC, "stick": STICK, "hat": (120, 120, 150),
         "pelvis": (95, 95, 165), "shoulder": (165, 95, 95), "ink": INK, "sole": None}
    C.update(OPT.get("colors", {}))
    ink = C["ink"]

    def cap(a, b, w, fill):
        for col, ww in ((ink, w + 4), (fill, w)):
            dr.line([a, b], fill=col, width=max(1, int(ww)))
            r = ww / 2
            for c in (a, b):
                dr.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=col)

    def leg(side):
        col = C["leg_" + side]
        cap(P(J[side + "_hip"]), P(J[side + "_knee"]), W * 1.1, col)
        cap(P(J[side + "_knee"]), P(J[side + "_ankle"]), W, col)
        dr.polygon([P(J[side + "_heel"]), P(J[side + "_ankle"]), P(J[side + "_toe"])], fill=col, outline=ink)
        cap(P(J[side + "_heel"]), P(J[side + "_toe"]), W * 0.7, col)
        if C["sole"] and J[side + "_toe"][1] < 0.01 and J[side + "_heel"][1] < 0.01:
            a, b = P(J[side + "_heel"]), P(J[side + "_toe"])
            dr.line([(a[0] - 6, a[1] + 2), (b[0] + 6, b[1] + 2)], fill=C["sole"], width=6)

    def hand(side):
        h, r = P(J[side + "_hand"]), W * 0.6
        dr.ellipse([h[0] - r, h[1] - r, h[0] + r, h[1] + r], fill=C["hand_" + side], outline=ink, width=2)

    def arm(side):
        col = C["arm_" + side]
        cap(P(J[side + "_sho"]), P(J[side + "_elbow"]), W * 0.85, col)
        cap(P(J[side + "_elbow"]), P(J[side + "_hand"]), W * 0.75, col)
        if side != weapon_hand or OPT["weapon"] == "none":
            hand(side)

    def stick():
        if OPT["weapon"] != "none":
            cap(P(J["stick_bot"]), P(J["stick_top"]), W * 0.4, C["stick"])
            if OPT["weapon"] == "staff":
                t, r = P(J["stick_top"]), W * 0.55
                dr.ellipse([t[0] - r, t[1] - r, t[0] + r, t[1] + r], fill=C["stick"], outline=ink, width=2)
            hand(weapon_hand)   # the gripping hand wraps over the shaft

    arm("far")
    if weapon_hand == "far":
        stick()
    leg("far")
    if robe:
        leg("near")
        dr.polygon(coat_polygon(J, P), fill=C["coat"], outline=ink)
    tor = []
    for k in ("near_hip", "far_hip", "far_sho", "near_sho"):
        x, y, z = J[k]
        tor += [P((x + 0.05, y, z * 0.9)), P((x - 0.05, y, z * 0.9))]
    dr.polygon(hull(tor), fill=C["body"], outline=ink)
    if C["pelvis"]:
        cap(P(J["near_hip"]), P(J["far_hip"]), W * 0.7, C["pelvis"])
    if C["shoulder"]:
        cap(P(J["near_sho"]), P(J["far_sho"]), W * 0.7, C["shoulder"])
    if not robe:
        leg("near")
    hc, r = P(J["head"]), HEAD_R * UPX
    dr.ellipse([hc[0] - r, hc[1] - r, hc[0] + r, hc[1] + r], fill=C["head"], outline=ink, width=2)
    fx = project((1, 0, 0))[0]
    dr.polygon([(hc[0] + fx * r * 0.7, hc[1] - 8), (hc[0] + fx * r * 1.15, hc[1] - 1),
                (hc[0] + fx * r * 0.7, hc[1] + 5)], fill=C["head"], outline=ink)
    dr.line([P((J["head"][0] - 0.11, J["head"][1] + 0.035, 0)),
             P((J["head"][0] + 0.12, J["head"][1] + 0.035, 0))], fill=ink, width=3)
    if OPT["hat"]:
        hx, hy, _ = J["head"]
        by_ = hy + 0.02
        ring = [(math.cos(t), math.sin(t)) for t in [i * math.pi / 12 for i in range(24)]]
        # a brim with thickness (its rim 0.03 deep), so the shallow tilt never thins it below 2 native px
        low = [P((hx + 0.16 * c, by_ - 0.03, 0.16 * s_)) for c, s_ in ring]
        up = [P((hx + 0.16 * c, by_, 0.16 * s_)) for c, s_ in ring]
        dr.polygon(_hull2(low + up), fill=C["hat"], outline=ink)
        dr.polygon(up, fill=C["hat"], outline=ink)
        tip = P((hx - 0.07 + OPT.get("hat_jit", 0.0), by_ + HAT_C, 0.0))
        left = P((hx + 0.10, by_ + 0.01, 0.0))
        right = P((hx - 0.10, by_ + 0.01, 0.0))
        mid = P((hx - 0.02, by_ + HAT_C * 0.55, 0.0))
        dr.polygon(hull([left, right, P((hx + 0.045, by_ + HAT_C * 0.6, 0.0)), mid, tip]), fill=C["hat"], outline=ink)
    arm("near")
    if weapon_hand == "near":
        stick()
    return P


NOTES = {
    "CONTACT 1": "1. CONTACT: his LEFT leg (nearest the viewer) a full stride forward, heel down; his RIGHT leg behind, heel up, toe on the ground. Left arm swung back; staff in his right hand. Both feet on the ground line; legs apart, so his head and shoulders are lower than in boxes 2 and 4.",
    "PASS 1": "2. PASSING: standing on his straight LEFT leg, foot flat on the ground line; his RIGHT knee bent forward, right foot lifted off the ground, passing the left ankle. Left arm at his side. The standing leg is straight, so his head and shoulders are higher than in boxes 1 and 3.",
    "CONTACT 2": "3. CONTACT: his RIGHT leg (far side) a full stride forward, heel down; his LEFT leg behind, heel up, toe on the ground. Left arm swung forward; staff in his right hand. Both feet on the ground line; legs apart, so his head and shoulders are lower than in boxes 2 and 4.",
    "PASS 2": "4. PASSING: standing on his straight RIGHT leg, foot flat on the ground line; his LEFT knee bent forward, left foot lifted off the ground, passing the right ankle. Left arm at his side. The standing leg is straight, so his head and shoulders are higher than in boxes 1 and 3.",
}


def wrap(text, n=40):
    out, line = [], ""
    for w in text.split():
        if line and len(line) + len(w) + 1 > n:
            out.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    out.append(line)
    return out


def font(sz):
    for p in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def box_measure(J, P, bx, by):
    pts = {k: P(v) for k, v in J.items()}
    top = min(p[1] for p in pts.values()) - HEAD_R * unit()
    rel = lambda p: [round(p[0] - bx, 1), round(p[1] - by, 1)]  # noqa: E731
    return {"head_top": round(top - by, 1), **{k: rel(pts[k]) for k in
            ("near_toe", "far_toe", "near_heel", "far_heel", "near_ankle", "far_ankle", "near_hand", "far_hand")}}


def _note(k: str) -> str:
    t = (RUN_NOTES if OPT.get("run") else NOTES)[k]
    return t.replace("staff in his right hand", OPT["hold"]) if OPT.get("hold") else t


RUN_NOTES = {
    "CONTACT 1": "1. LANDING: leaning forward; his LEFT foot (nearest the viewer) lands flat under him, knee bent; his RIGHT leg kicked up behind, foot off the ground. Left arm pumped back, bent; staff in his right hand, tilted forward.",
    "PASS 1": "2. FLIGHT: both feet off the ground; his RIGHT knee driven high and forward, his LEFT leg stretched back pushing off. Left arm pumped forward, bent. His whole body is higher than in boxes 1 and 3.",
    "CONTACT 2": "3. LANDING: leaning forward; his RIGHT foot (far side) lands flat under him, knee bent; his LEFT leg kicked up behind, foot off the ground. Left arm pumped forward, bent; staff in his right hand, tilted forward.",
    "PASS 2": "4. FLIGHT: both feet off the ground; his LEFT knee driven high and forward, his RIGHT leg stretched back pushing off. Left arm pumped back, bent. His whole body is higher than in boxes 1 and 3.",
}


def build(robe=False, weapon_hand="far", notes=True):
    im = Image.new("RGB", CANVAS, MAGENTA)
    dr = ImageDraw.Draw(im)
    f_title, f_lbl, f_note = font(20), font(16), font(13)
    if notes:
        dr.text((10, 8), ("IMAGE 4: RUN POSE MODEL (four moments of one running stride; a pose diagram, not the character)" if OPT.get("run") else "IMAGE 4: WALK POSE MODEL (four moments of one step; a pose diagram, not the character)"),
                fill=(0, 0, 0), font=f_title)
        dr.text((10, 36), "Grey mannequin, three-quarter view, facing left. Light limbs = his LEFT side (near the viewer); dark limbs = his RIGHT side. Played in order 1, 2, 3, 4.",
                fill=(0, 0, 0), font=f_note)
    layout = {"canvas": list(CANVAS), "box": BOX, "ground": GROUND, "height": HEIGHT,
              "robe": robe, "weapon_hand": weapon_hand, "keys": []}
    poses = [pose(k, weapon_hand) for k in KEYS]
    # the contact head height, for the dashed bob line
    tmp = Image.new("RGB", CANVAS)
    tops = []
    for (bx, by), J in zip(BOXES, poses):
        P = draw_figure(ImageDraw.Draw(tmp), J, bx + BOX // 2 + 12, by + GROUND, robe, weapon_hand)
        tops.append(box_measure(J, P, bx, by)["head_top"])
    contact_top = min(tops[0], tops[2])
    for k, (bx, by), J in zip(KEYS, BOXES, poses):
        dr.rectangle([bx, by, bx + BOX, by + BOX], outline=(0, 0, 0), width=2)
        gy = by + GROUND
        dr.line([bx + 4, gy, bx + BOX - 4, gy], fill=(0, 0, 0), width=2)
        y = by + contact_top
        for x0 in range(bx + 6, bx + BOX - 10, 14):
            dr.line([x0, y, x0 + 7, y], fill=(70, 0, 70), width=1)
        P = draw_figure(dr, J, bx + BOX // 2 + 12, gy, robe, weapon_hand)
        if notes:
            dr.text((bx + 6, by + 5), k, fill=(0, 0, 0), font=f_lbl)
            for i, ln in enumerate(wrap(_note(k), 44)):
                dr.text((bx, by + BOX + 6 + i * 15), ln, fill=(0, 0, 0), font=f_note)
        layout["keys"].append({"key": k, "box": [bx, by, bx + BOX, by + BOX],
                               "measured": box_measure(J, P, bx, by)})
    return im, layout


def render_box(key, robe=False, weapon_hand="far", size=BOX, ground=GROUND, bg=MAGENTA, **opt):
    """One key in a box, with temporary OPT overrides (used by the gate's self-test)."""
    old = dict(OPT)
    OPT.update(opt)
    try:
        im = Image.new("RGB", (size, size), bg)
        J = pose(key, weapon_hand)
        P = draw_figure(ImageDraw.Draw(im), J, size // 2 + 12, ground, robe, weapon_hand)
        meas = box_measure(J, P, 0, 0)
        meas["unit_px"] = unit()
        meas["weapon_len_px"] = math.dist(P(J["stick_top"]), P(J["stick_bot"]))
    finally:
        OPT.clear()
        OPT.update(old)
    return im, meas


def frames(robe=False, weapon_hand="far"):
    """The four boxes without notes, borders or guide lines (for GIFs and the gate's self-test)."""
    out = []
    for k in KEYS:
        im = Image.new("RGB", (BOX, BOX), MAGENTA)
        draw_figure(ImageDraw.Draw(im), pose(k, weapon_hand), BOX // 2 + 12, GROUND, robe, weapon_hand)
        out.append(im)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--layout")
    ap.add_argument("--robe", action="store_true")
    ap.add_argument("--gif")
    ap.add_argument("--frames")
    ap.add_argument("--weapon-hand", choices=["near", "far"], default="far")
    ap.add_argument("--no-notes", action="store_true")
    ap.add_argument("--hat", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--yaw", type=float, default=40.0)
    ap.add_argument("--weapon", choices=["staff", "none"], default="staff")
    ap.add_argument("--hold", help="replaces 'staff in his right hand' in the notes, e.g. 'sword in his right hand, shield on his left arm'")
    a = ap.parse_args()
    OPT["hat"], OPT["weapon"], OPT["run"] = a.hat, a.weapon, a.run
    OPT["hold"] = a.hold
    global YAW
    YAW = math.radians(a.yaw)
    im, layout = build(a.robe, a.weapon_hand, not a.no_notes)
    im.save(a.out)
    if a.layout:
        with open(a.layout, "w") as fh:
            json.dump(layout, fh, indent=1)
    fr = frames(a.robe, a.weapon_hand)
    if a.frames:
        os.makedirs(a.frames, exist_ok=True)
        for k, c in zip(KEYS, fr):
            c.save(os.path.join(a.frames, k.lower().replace(" ", "_") + ".png"))
    if a.gif:
        fr[0].save(a.gif, save_all=True, append_images=fr[1:], duration=250, loop=0)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
