"""Gemini packs for black_wizard, warrior, knight: hero ref, weapon refs, pose models."""
import json, os
from PIL import Image, ImageDraw, ImageFont
MAIN = "/Users/wlmmoor/personal/terminal-fantasy/assets-src/gen/approved/"
HW = "/Users/wlmmoor/personal/terminal-fantasy/.claude/worktrees/hw-fam/assets-src/gen/approved/"
WA = "/Users/wlmmoor/personal/terminal-fantasy/.claude/worktrees/hw-fam/assets/sprites/"
WIP = os.path.expanduser("~/personal/terminal-fantasy-wip/packs/")
F = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
big, mid, sm = ImageFont.truetype(F, 20), ImageFont.truetype(F, 16), ImageFont.truetype(F, 13)
MAG = (255, 0, 255)

def hwkey(cls, name):
    m = json.load(open(HW + cls + "/hw/battle.json")); im = Image.open(HW + cls + "/hw/battle.png").convert("RGBA")
    i = m["poses"].index(name); c, r = i % m["layout"][0], i // m["layout"][0]
    return im.crop((c*80, r*80, c*80+80, r*80+80))

def wrap(t, n=40):
    l = [""]
    for x in t.split():
        if len(l[-1]) + len(x) + 1 > n: l.append(x)
        else: l[-1] = (l[-1] + " " + x).strip()
    return l

def hero(cls, label, out):
    m = json.load(open(MAIN + cls + "/battle.json")); im = Image.open(MAIN + cls + "/battle.png").convert("RGBA")
    cols = m["layout"][0]; poses = [p for p in ["ready", "attack", "cast", "hurt", "victory"] if p in m["poses"]]
    W = 330 * len(poses) + 40; c = Image.new("RGB", (W, 400), MAG); d = ImageDraw.Draw(c)
    d.text((16, 8), f"IMAGE 1: THE HERO, {label} (his look only; ignore what he holds here)", font=big, fill=(0, 0, 0))
    for j, p in enumerate(poses):
        i = m["poses"].index(p); cc, r = i % cols, i // cols
        f = im.crop((cc*80, r*80, cc*80+80, r*80+80)).resize((320, 320), Image.NEAREST)
        c.paste(f, (16 + j*330, 60), f); d.text((16 + j*330, 40), p.upper(), font=mid, fill=(0, 0, 0))
    c.save(out)

def weapon(wid, label, note, out):
    d0 = json.load(open(WA + "weapons-ai.json")); im = Image.open(WA + "weapons-ai.png").convert("RGBA")
    fr = max(d0["weapons"][wid]["frames"], key=lambda f: f[3] - f[2])
    x, y, w, h = fr[:4]; s = max(1, 560 // max(w, h))
    p = im.crop((x, y, x+w, y+h)).resize((w*s, h*s), Image.NEAREST)
    c = Image.new("RGB", (max(560, p.width + 300), p.height + 120), MAG); dd = ImageDraw.Draw(c)
    dd.text((20, 16), label, font=big, fill=(0, 0, 0)); c.paste(p, (60, 80), p)
    for k, ln in enumerate(wrap(note, 34)): dd.text((p.width + 100, 100 + k*22), ln, font=mid, fill=(0, 0, 0))
    c.save(out)

def poses(title, boxes, out, cols=3):
    rows = (len(boxes) + cols - 1) // cols
    c = Image.new("RGB", (1024, 70 + rows * 396), MAG); d = ImageDraw.Draw(c)
    d.text((10, 6), f"IMAGE 4: {title} POSE MODEL (body position only: not the character)", font=big, fill=(0, 0, 0))
    for i, (lab, cls, key, note) in enumerate(boxes):
        x0 = 40 + (i % cols) * 326; y0 = 70 + (i // cols) * 396
        d.text((x0 + 2, y0 - 20), lab, font=mid, fill=(0, 0, 0))
        if cls:
            f = hwkey(cls, key).resize((276, 276), Image.NEAREST); c.paste(f, (x0, y0), f)
        d.rectangle((x0, y0, x0 + 276, y0 + 276), outline=(110, 110, 110), width=2)
        gy = y0 + int(76 * 3.45) + 2; d.line((x0 + 2, gy, x0 + 274, gy), fill=(80, 0, 80), width=2)
        for j, ln in enumerate(wrap(note)): d.text((x0 + 4, y0 + 282 + j * 16), ln, font=sm, fill=(0, 0, 0))
    c.save(out)

# ---- warrior / knight: sword in the LEFT-side hand of the image, shield on the RIGHT-side arm
SW = "sword in the LEFT-side hand"; SH = "shield on the RIGHT-side arm"
S1 = [("READY", "monk", "ready", f"battle stance; {SW}, point up and forward; {SH}, raised in front of the chest"),
      ("CAST", "monk", "cast", f"RIGHT-side arm (with the shield) raised high; {SW}, lowered, point down"),
      ("HURT", "monk", "hurt", f"recoiling to the right; {SW}, gripped low; shield arm flung back"),
      ("DOWN", "monk", "down", "LYING FLAT ON HIS FRONT, limp; sword dropped flat on the ground in front, no hand on it; shield still on his arm"),
      ("VICTORY", "monk", "victory", f"{SW} thrust straight up overhead; shield at his side"),
      ("KNEEL", "monk", "kneel", "DOWN ON ONE KNEE, head low, panting; sword point planted in the ground, leaning on it; shield resting on the knee"),
      ("READY GAUGE", "monk", "ready_gauge", f"step forward; {SW}, raised ready to strike; shield up in front"),
      ("VICTORY B", "monk", "victory_b", "relaxed; sword resting on his shoulder; shield arm at his side"),
      ("DEFEND", "monk", "defend", "crouched behind the shield, held up in front of his face; sword low behind it")]
S2 = [("WALK A", None, None, "LEG DIAGRAM (no model): walking left, NEAR leg forward, far leg behind; sword carried low in the LEFT-side hand, shield on the RIGHT-side arm"),
      ("WALK B", None, None, "LEG DIAGRAM (no model): the opposite of WALK A: FAR leg forward, near leg behind; sword low, shield on"),
      ("OFFHAND", "monk", "offhand", "shoving forward with the shield (shield bash); sword held back"),
      ("CHANT B", "white_mage", "chant_b", "CASTING, the second frame: leaning in, the RIGHT-side hand (shield arm) pushed out toward the enemies; sword held upright in the LEFT-side hand"),
      ("ITEM", "monk", "item", "holding up a small potion bottle in the RIGHT-side hand (shield still on that arm); sword low in the LEFT-side hand"),
      ("EVADE", "monk", "evade", "dodging back to the right, one foot lifted; sword held out to the side; shield up"),
      ("RUN A", "monk", "run_a", "turned to face RIGHT, fleeing (stride A); sword and shield carried"),
      ("RUN B", None, None, "NO MODEL: the same run as RUN A one stride later, facing RIGHT: the OTHER leg forward")]
SLASH = [("SLASH WIND", "thief", "slash_wind", f"wind-up: weight back, {SW} raised back over the shoulder; shield forward"),
         ("SLASH STRIKE", "thief", "slash_strike", "cut at impact: lunging left, blade swept down and forward; shield held in"),
         ("SLASH FOLLOW", "thief", "slash_follow", "follow-through: blade carried past, low across the front")]
HEAVY = lambda m: [("HEAVY RAISE", m, "heavy_raise", "axe raised high overhead in BOTH hands, weight back"),
                   ("HEAVY STRIKE", m, "heavy_strike", "axe brought down hard in front, lunging left, both hands"),
                   ("HEAVY FOLLOW", m, "heavy_follow", "follow-through: axe head low near the ground in front, bent forward")]
THRUST = [("THRUST DRAW", "thief", "thrust_draw", "draw back: the weapon pulled back beside the ribs in the LEFT-side hand, point toward the enemy"),
          ("THRUST LUNGE", "thief", "thrust_lunge", "stab at full reach: lunging left, LEFT-side arm straight out, point leading"),
          ("THRUST RECOVER", "thief", "thrust_recover", "recover: stepping back, weapon pulled in at chest height, point still toward the enemy")]
PUNCH = [("PUNCH CHAMBER", "monk", "punch_chamber", "chamber: LEFT-side fist pulled back to the hip, other arm guarding"),
         ("PUNCH JAB", "monk", "punch_jab", "jab: lunging left, LEFT-side arm straight out, fist leading"),
         ("PUNCH RECOVER", "monk", "punch_recover", "recover: stepping back, both fists up in guard at chest height")]
for cls, label in [("warrior", "warrior"), ("knight", "knight")]:
    o = WIP + f"gemini-{cls}/"; os.makedirs(o, exist_ok=True)
    hero(cls, label, o + "1_hero.png")
    weapon("long_sword", "IMAGE 2: THE SWORD (draw exactly this sword)", "a long sword: point at the top, hilt at the bottom", o + "2_sword.png")
    weapon("great_axe" if cls == "knight" else "hand_axe", "IMAGE 2: THE AXE (draw exactly this axe)", "the heavy weapon: head at the top", o + "2_axe.png")
    weapon("rapier", "IMAGE 2: THE RAPIER (draw exactly this rapier)", "the thrusting weapon: point at the top", o + "2_rapier.png")
    poses("SHEET 1", S1, o + "4_sheet1_poses.png"); poses("SHEET 2", S2, o + "4_sheet2_poses.png")
    poses("SWORD SLASH", SLASH, o + "6_slash_poses.png"); poses("HEAVY AXE", HEAVY("knight" if cls == "warrior" else "warrior"), o + "6_heavy_poses.png")
    poses("RAPIER THRUST", THRUST, o + "6_thrust_poses.png"); poses("UNARMED PUNCH", PUNCH, o + "7_punch_poses.png")
    print(cls, sorted(os.listdir(o)))
o = WIP + "gemini-black_wizard/"; os.makedirs(o, exist_ok=True)
hero("black_wizard", "black wizard", o + "1_hero.png")
weapon("mage_staff", "IMAGE 2: THE STAFF (draw exactly this staff)", "a long staff: head at the top, foot at the bottom", o + "2_staff.png")
print("black_wizard", sorted(os.listdir(o)))
