import json, os
from PIL import Image, ImageDraw, ImageFont
G = "/Users/wlmmoor/personal/terminal-fantasy/.claude/worktrees/hw-dowel/assets-src/gen/approved/"
OUT = os.path.expanduser("~/personal/terminal-fantasy-wip/packs/gemini-bm-weapons/")
os.makedirs(OUT, exist_ok=True)
def key(cls, name):
    m = json.load(open(G + cls + "/hw/battle.json")); im = Image.open(G + cls + "/hw/battle.png").convert("RGBA")
    i = m["poses"].index(name); c, r = i % m["layout"][0], i // m["layout"][0]
    return im.crop((c*80, r*80, c*80+80, r*80+80))
F = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
big, mid, sm = ImageFont.truetype(F, 20), ImageFont.truetype(F, 16), ImageFont.truetype(F, 13)
SHEETS = {
 "5_knife_poses.png": ("KNIFE THRUST", "thief", [
   ("THRUST DRAW", "thrust_draw", "draw back: knife pulled back to the hip, point forward, weight on the back foot"),
   ("THRUST LUNGE", "thrust_lunge", "stab at full reach: lunging left, knife arm straight out, point leading"),
   ("THRUST RECOVER", "thrust_recover", "recover: stepping back, knife pulled in, point still toward the enemy")]),
 "6_slash_poses.png": ("SWORD SLASH (one hand)", "thief", [
   ("SLASH WIND", "slash_wind", "wind-up: weight back, katana raised back over the near shoulder in one hand"),
   ("SLASH STRIKE", "slash_strike", "cut at impact: lunging left, blade swept down and forward"),
   ("SLASH FOLLOW", "slash_follow", "follow-through: blade carried past, low across the front")]),
 "7_punch_poses.png": ("UNARMED PUNCH", "monk", [
   ("PUNCH CHAMBER", "punch_chamber", "chamber: fist pulled back to the hip, other arm guarding"),
   ("PUNCH JAB", "punch_jab", "jab: lunging left, punching arm straight out, fist leading"),
   ("PUNCH RECOVER", "punch_recover", "recover: stepping back, fists up in guard")]),
}
def wrap(t, n=38):
    w, l = t.split(), [""]
    for x in w:
        if len(l[-1]) + len(x) + 1 > n: l.append(x)
        else: l[-1] = (l[-1] + " " + x).strip()
    return l
for fn, (title, cls, boxes) in SHEETS.items():
    im = Image.new("RGB", (1024, 466), (255, 0, 255)); d = ImageDraw.Draw(im)
    d.text((10, 6), f"IMAGE 4: {title} POSE MODEL (body position only: not the character)", font=big, fill=(0, 0, 0))
    for i, (lab, k, note) in enumerate(boxes):
        x0 = 40 + i * 326; y0 = 70
        d.text((x0 + 2, y0 - 20), lab, font=mid, fill=(0, 0, 0))
        fig = key(cls, k).resize((276, 276), Image.NEAREST)
        im.paste(fig, (x0, y0), fig)
        d.rectangle((x0, y0, x0 + 276, y0 + 276), outline=(110, 110, 110), width=2)
        gy = y0 + int(76 * 3.45) + 2
        d.line((x0 + 2, gy, x0 + 274, gy), fill=(80, 0, 80), width=2)
        for j, ln in enumerate(wrap(note)):
            d.text((x0 + 4, y0 + 282 + j * 16), ln, font=sm, fill=(0, 0, 0))
    im.save(OUT + fn); print(fn)
