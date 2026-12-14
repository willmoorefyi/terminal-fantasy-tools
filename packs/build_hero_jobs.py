"""Pass HW (docs/HERO_WEAPON_PLAN.md 2.6): ChatGPT Drive job packs for the hero redraw.

  python3 -I build_hero_jobs.py build <out_dir> <class> [<job> ...]   # jobs: a1 a2 b1 [b2] (default: the class's set, from its drawn profiles)
  python3 -I build_hero_jobs.py weapons <out_dir> <sheet>              # a weapon-shape sheet (w1: the P1 shapes; w2 P2 shapes, w3 nunchaku frames, w4 uniques)

Each pack: prompt.txt, 1_this_hero.png (its approved sheet, labelled), 2_partner.png (the pair's other class),
3_style.png (a user-rendered class sheet: style only), 4_layout_guide.png, layout.json (boxes, keys, grips).
Reads the game repo at $FF_REPO, else $TF_GAME_REPO (tfconfig.py). Writes nothing into the repo.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the tools repo root: python3 -I leaves it off sys.path
import tfconfig  # noqa: E402  (TF_GAME_REPO, TF_WIP_DIR)

REPO = tfconfig.game_repo()   # $FF_REPO, else $TF_GAME_REPO
APP = REPO / "assets-src/gen/approved"
MAG = (255, 0, 255)
CANVAS = (1024, 1024)
CELL, FOOT = 80, 76
CORE = ["READY", "ATTACK", "CAST", "HURT", "DOWN", "VICTORY"]

PAIRS = {"warrior": "knight", "knight": "warrior", "thief": "ninja", "ninja": "thief", "monk": "master",
         "master": "monk", "white_mage": "white_wizard", "white_wizard": "white_mage", "black_mage": "black_wizard",
         "black_wizard": "black_mage", "red_mage": "red_wizard", "red_wizard": "red_mage"}

LOOK = {
    "warrior": "a young adult swordsman: spiky brown hair, a silver breastplate and pauldrons over a red tunic, red "
               "belt, black trousers, brown gloves and tall brown boots, a round silver shield strapped to his far "
               "(right) arm",
    "knight": "the warrior promoted, about thirty, with light stubble: blond hair under an open silver knight's helmet "
              "with a white plume, full silver plate armour with gold trim, a blue tabard and a long blue cape, brown "
              "gauntlets and boots, the round silver shield on his far (right) arm",
    "thief": "a young adult rogue: messy spiky blond hair under a red headband, a sleeveless green tunic, a brown "
             "belt with pouches, bare arms with brown wrist wraps, dark green trousers, brown boots; no shield",
    "ninja": "the thief promoted, about thirty: an all-black ninja outfit, a black hood and face mask showing only "
             "the eyes, a red headband whose long tails stream behind the head, black wrapped boots; no shield",
    "monk": "a young adult martial artist: short black hair under a white headband with trailing ends, an orange "
            "sleeveless gi with a white belt, bandaged forearms and fists, bare feet in sandals; no shield",
    "master": "the monk promoted, about thirty, with light stubble: a shaved head, an ochre / mustard gi with a white "
              "belt, bandaged forearms and fists, pale cloth shoes; no shield",
    "white_mage": "a young adult healer: brown hair framing the face inside a deep white hood, a long white robe with "
                  "red triangle (sawtooth) trim at the hem and the cuffs, brown boots; no shield",
    "white_wizard": "the white mage promoted, about thirty: silver hair inside a white hood edged in gold, a long white "
                    "robe with gold trim at the hem, cuffs and hood, gold shoes; no shield",
    "black_mage": "a mysterious mage whose face is hidden in pitch-black shadow with only two glowing yellow eyes, "
                  "under a tall pointed blue wizard hat with a wide brim, a long blue robe with gold trim, brown "
                  "gloves and boots; no shield",
    "black_wizard": "the black mage promoted: the same shadowed face with glowing yellow eyes, a taller pointed purple "
                    "hat, a long purple robe with pale lavender trim, dark gloves and shoes; no shield",
    "red_mage": "a young adult duelist-mage: blond hair, a wide-brimmed red hat with a long white feather, a long red "
                "coat with white trim over white trousers, brown gloves and boots; no shield",
    "red_wizard": "the red mage promoted, about thirty: silver-grey hair, a crimson wide-brimmed hat with a long white "
                  "feather, a long crimson coat with gold trim, tan trousers, brown gloves and boots; no shield",
}
SHIELDED = {"warrior", "knight"}

# pose texts for the heroes without a shield (they replace the shield wording of KEYS)
NO_SHIELD = {
    "READY": ("the battle idle: standing, knees slightly bent, facing left toward the enemies, the far arm up in a "
              "loose guard; the weapon held low in the near (left) hand, blade pointing down and forward", "front"),
    "DEFEND": ("defending: crouched, both forearms raised and crossed in front of the face to guard; the weapon held "
               "back low behind the body in the near hand, blade pointing back", "back"),
    "OFFHAND": ("an off-hand strike: lunging forward and striking with the FAR hand thrust out to the left (an open "
                "palm or a fist); the weapon held back behind the body in the near hand, blade pointing back",
                "back"),
}

# key -> (pose text, grip): grip in front | back | two_hand | drop | guided | none
KEYS = {
    "READY": ("the battle idle: standing, knees slightly bent, facing left toward the enemies, shield arm raised a "
              "little; the weapon held low in the near (left) hand, blade pointing down and forward", "front"),
    "CAST": ("casting a spell: the far hand raised high, palm open, gathering magic (no spell or glow drawn); the "
             "weapon held low in the near hand, blade pointing down", "front"),
    "HURT": ("hit and recoiling away to the RIGHT: flinching, leaning back, head turned down, eyes squeezed; still "
             "holding the weapon low in the near hand", "front"),
    "DOWN": ("knocked out: collapsed face down on the ground, limp, eyes shut; the weapon has fallen from the hand "
             "and lies flat on the ground in front of the hero", "drop"),
    "VICTORY": ("victory: standing tall, the weapon thrust high overhead in the near hand, blade pointing straight "
                "up, smiling", "front"),
    "KNEEL": ("exhausted (a status effect, not defeat): down on one knee, head low, panting, the weapon's point "
              "planted on the ground in front, the near hand on its hilt, blade pointing down", "front"),
    "READY_GAUGE": ("ready to act: weight forward, a step toward the enemies, the weapon raised in front in the near "
                    "hand, blade pointing up and forward", "front"),
    "VICTORY_B": ("a second victory pose: relaxed, the weapon resting on the near shoulder, blade pointing up and "
                  "back, the far hand on the hip, grinning", "front"),
    "DEFEND": ("defending: crouched behind the shield, raised forward to cover the face; the weapon held back low "
               "behind the body in the near hand, blade pointing back", "back"),
    "WALK_A": ("stepping forward to the left (walk frame A: the near foot forward), the weapon carried low in the "
               "near hand, blade pointing down and forward", "front"),
    "WALK_B": ("stepping forward to the left (walk frame B: the far foot forward), the weapon carried low in the "
               "near hand, blade pointing down and forward", "front"),
    "OFFHAND": ("an off-hand strike: lunging forward and bashing with the shield arm thrust to the left; the weapon "
                "held back behind the body, blade pointing back", "back"),
    "CHANT_B": ("casting, second frame: both arms half raised in front, palms forward, focused (no glow drawn); the "
                "weapon held low in the near hand", "front"),
    "ITEM": ("using an item: holding a small round potion bottle up in front of the face with the far hand; the "
             "weapon held low in the near hand", "front"),
    "EVADE": ("dodging: leaning back and away to the right, one foot lifted, the weapon held out to the side in the "
              "near hand, blade pointing up", "front"),
    "RUN_A": ("fleeing: turned around to face RIGHT, running away (run frame A), the weapon carried in the hand "
              "nearest the viewer, blade pointing back", "front"),
    "RUN_B": ("fleeing: turned around to face RIGHT, running away (run frame B, the other foot forward), the weapon "
              "carried in the hand nearest the viewer, blade pointing back", "front"),
    "SLASH_WIND": ("sword-swing wind-up: weight back, the weapon raised back over the near shoulder, blade pointing "
                   "up and back", "front"),
    "SLASH_STRIKE": ("sword swing at impact: lunging forward to the left, the near arm swept down and forward, blade "
                     "pointing forward and down", "front"),
    "SLASH_FOLLOW": ("follow-through: the swing carried past, the near arm low across the front, blade pointing back "
                     "and down", "front"),
    "HEAVY_RAISE": ("a heavy two-handed attack: both hands together on one weapon raised high overhead, blade "
                    "pointing up and back, the body stretched tall", "two_hand"),
    "HEAVY_STRIKE": ("the heavy slam at impact: both hands driving the weapon down in front to the left, blade "
                     "pointing down and forward, knees bent", "two_hand"),
    "HEAVY_FOLLOW": ("after the slam: crouched low, both hands still on the weapon, its head on the ground in front, "
                     "blade pointing down", "two_hand"),
    "THRUST_DRAW": ("a stab wind-up: weight back, the near arm drawn back at waist height, blade pointing straight "
                    "forward (left)", "front"),
    "THRUST_LUNGE": ("the stab at impact: a deep lunge forward to the left, the near arm fully extended at chest "
                     "height, blade pointing straight forward (left)", "front"),
    "THRUST_RECOVER": ("recovering from the stab: pulling back to the stance, the near arm half bent, blade pointing "
                       "forward", "front"),
    "FLAIL_WIND": ("a nunchaku attack wind-up: weight back, the near arm raised back beside the head, the fist "
                   "holding the end of the weapon's handle, which points up and back", "front"),
    "FLAIL_WHIRL": ("the nunchaku whirl: stepping forward, the near arm extended out to the side at shoulder height, "
                    "the fist turned as if spinning the weapon round the wrist, the handle pointing up", "front"),
    "FLAIL_SNAP": ("the nunchaku strike at impact: lunging forward to the left, the near arm whipped out straight in "
                   "front at chest height, the handle pointing straight forward (left)", "front"),
    "PUNCH_CHAMBER": ("a punch wind-up: the near fist drawn back at the hip, the far arm guarding; NO weapon in "
                      "either hand", "guided"),
    "PUNCH_JAB": ("a punch at impact: lunging forward, the near fist driven straight out to the left at face "
                  "height; NO weapon", "guided"),
    "PUNCH_RECOVER": ("recovering from the punch: the near fist pulled back to guard; NO weapon", "guided"),
}

A_JOBS = {
    "a1": ["READY", "CAST", "HURT", "DOWN", "VICTORY", "KNEEL", "READY_GAUGE", "VICTORY_B", "DEFEND"],
    "a2": ["WALK_A", "WALK_B", "OFFHAND", "CHANT_B", "ITEM", "EVADE", "RUN_A", "RUN_B"],
}
PROFILE_KEYS = {"slash": ["SLASH_WIND", "SLASH_STRIKE", "SLASH_FOLLOW"],
                "heavy": ["HEAVY_RAISE", "HEAVY_STRIKE", "HEAVY_FOLLOW"],
                "thrust": ["THRUST_DRAW", "THRUST_LUNGE", "THRUST_RECOVER"],
                "flail": ["FLAIL_WIND", "FLAIL_WHIRL", "FLAIL_SNAP"],
                "punch": ["PUNCH_CHAMBER", "PUNCH_JAB", "PUNCH_RECOVER"]}
# the class x profile matrix comes from `npm run hero-profiles -- --json FILE` (plan 2.3), never recomputed here
PROFILES_JSON = Path(os.environ.get("HW_PROFILES") or tfconfig.wip("hw", "p1", "profiles.json"))   # $TF_WIP_DIR/hw/p1/profiles.json


def class_jobs(cls: str) -> dict[str, list[str]]:
    drawn = json.loads(PROFILES_JSON.read_text())[cls]["drawn"]
    keys = [k for p in drawn for k in PROFILE_KEYS[p]]
    b = {f"b{i // 9 + 1}": keys[i:i + 9] for i in range(0, len(keys), 9)}
    return {**A_JOBS, **b}


def pose(cls: str, k: str) -> tuple[str, str]:
    return NO_SHIELD[k] if cls not in SHIELDED and k in NO_SHIELD else KEYS[k]

GRIP_TAG = {"front": "marker stick, IN FRONT", "back": "marker stick, BEHIND the body", "two_hand": "ONE stick, BOTH fists",
            "drop": "stick lying on the ground", "guided": "cyan dot on the fist", "none": "no marker"}


def font(n):
    for p in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        if Path(p).exists():
            return ImageFont.truetype(p, n)
    return ImageFont.load_default()


def sheet_keys(cls: str) -> dict[str, Image.Image]:
    im = Image.open(APP / cls / "battle.png").convert("RGBA")
    meta = json.loads((APP / cls / "battle.json").read_text())
    cols = im.width // CELL
    names = meta.get("poses") or ["ready", "attack", "cast", "hurt", "down", "victory"]
    out = {}
    for i, n in enumerate(names[:6]):
        c, r = i % cols, i // cols
        out[n.upper()] = im.crop((c * CELL, r * CELL, (c + 1) * CELL, (r + 1) * CELL))
    kp = APP / cls / "battle_kneel.png"
    if kp.exists():
        out["KNEEL"] = Image.open(kp).convert("RGBA").crop((0, 0, CELL, CELL))
    return out


def labelled(keys: dict[str, Image.Image], title: str, s: int = 4) -> Image.Image:
    order = [k for k in CORE + ["KNEEL"] if k in keys]
    gap, top = 16, 70
    W = len(order) * (CELL * s + gap) + gap
    out = Image.new("RGB", (W, CELL * s + top + gap), MAG)
    dr = ImageDraw.Draw(out)
    dr.text((gap, 6), title, fill=(0, 0, 0), font=font(26))
    for i, k in enumerate(order):
        x = gap + i * (CELL * s + gap)
        big = keys[k].resize((CELL * s, CELL * s), Image.Resampling.NEAREST)
        out.paste(big, (x, top), big)
        dr.text((x, 38), k, fill=(0, 0, 0), font=font(22))
    return out


def guide(keys: list[str], grips: dict[str, str]):
    cols, rows = 3, 3
    bw = 276
    lab, gap = 48, 30
    out = Image.new("RGB", CANVAS, MAG)
    dr = ImageDraw.Draw(out)
    ox = (CANVAS[0] - (cols * bw + (cols - 1) * gap)) // 2
    oy = (CANVAS[1] - (rows * (bw + lab) + (rows - 1) * 12)) // 2
    s = bw / CELL
    boxes = {}
    for i, k in enumerate(keys):
        c, r = i % cols, i // cols
        x0, y0 = ox + c * (bw + gap), oy + r * (bw + lab + 12) + lab
        boxes[k] = [x0, y0, x0 + bw, y0 + bw]
        dr.rectangle([x0, y0, x0 + bw - 1, y0 + bw - 1], outline=(150, 150, 150), width=2)
        gy = y0 + int((FOOT + 0.5) * s)
        dr.line([x0 + 4, gy, x0 + bw - 5, gy], fill=(170, 0, 170), width=2)
        dr.text((x0 + 2, y0 - lab + 2), k.replace("_", " "), fill=(0, 0, 0), font=font(20))
        dr.text((x0 + 2, y0 - lab + 24), GRIP_TAG[grips[k]], fill=(40, 40, 40), font=font(15))
    return out, boxes, s


MARKER = """WEAPON RULE (important): draw NO weapon anywhere. Wherever a pose holds a weapon, close that hand into an empty
gripping fist and mark the grip with a MARKER STICK instead:
- a short straight stick, 3 pixels thick (at the sprite's pixel scale), poking out of the fist about 4 pixels on each side;
- the end on the HANDLE side is pure cyan #00FFFF, the end on the BLADE side (the way the weapon's blade would point) is pure yellow #FFFF00; the stick is flat colour, no outline, no shading;
- draw only the parts of the stick that lie over the magenta background: where a part would cross the body, leave that part out (one coloured end is enough);
- "ONE stick, BOTH fists": both fists close on the same stick, one BEHIND the other along the stick's line (like holding a bat or a sword hilt), never stacked one above the other across it; the stick runs straight through both fists;
- "stick lying on the ground": the weapon was dropped: draw the stick, about 14 pixels long, lying flat on the ground line in front of the hero, cyan end toward the hero;
- "cyan dot on the fist": no stick: put a single 2x2 pure cyan dot on the punching fist's knuckles;
- "no marker": nothing.
The label under each box of image 4 says which marker that pose takes. The shield (if the hero has one) is NOT a weapon: draw it as in image 1."""


def prompt(cls: str, job: str, keys: list[str], pal: str) -> str:
    partner = PAIRS[cls]
    poses = "\n".join(f"- {k.replace('_', ' ')}: {pose(cls, k)[0]} [{GRIP_TAG[pose(cls, k)[1]]}]" for k in keys)
    return f"""Pixel-art hero battle sprites for an SNES-style 16-bit RPG battle screen.

Image 1 shows THIS hero ({cls.replace('_', ' ')}) as it looks today, in its labelled poses: {LOOK[cls]}.
Image 2 shows its partner class ({partner.replace('_', ' ')}) for reference only: the two must read as the same person / the same family of design.
Image 3 is a STYLE reference only (another hero of this game, drawn the way the new sprites should be drawn: line weight, shading, palette depth, proportions). Do not copy its character, costume or colours.

Redraw THIS SAME hero from image 1, faithfully: same face, hair, costume, armour, colours, shield (if any), proportions and silhouette, in the crisp style of image 3. This is a careful redraw of an existing character, not a new design. Every pose faces LEFT toward the enemies, except where a pose says otherwise.

Image 4 is the layout guide: draw one figure inside each labelled box, in that box only, standing with its feet on the box's thin dark-magenta ground line. Every figure is the same size as image 1's figures relative to their boxes (the figure about 85-90 % of the box height when standing), and figures never touch or cross their box.

COLOURS: use image 1's colours exactly; its READY pose is drawn with these colours (hex), keep the hair, skin, costume and trim on the same colours in every pose: {pal}.

{MARKER}

Poses (one per box, each clearly different from the others):
{poses}

Format rules:
- background: flat pure magenta #FF00FF everywhere outside the figures and markers (no gradient, no texture);
- crisp pixel art, a dark outline, light from the top left, a limited SNES palette matching image 1;
- no text, labels, box outlines, ground lines, shadows or borders in the output: remove all of image 4's guides and keep only the figures (and their markers) on magenta at the same positions;
- no effects: no magic, glows, sparks, motion lines or dust;
- output one square image of the same size and layout as image 4."""


def palette_hex(cell: Image.Image, n: int = 14) -> str:
    """The READY cell's most-used colours, as hex (the P1 fix rounds matched colours best when given hex)."""
    px = [p[:3] for p in cell.getdata() if p[3] > 0 and p[:3] != MAG]
    count: dict = {}
    for p in px:
        count[p] = count.get(p, 0) + 1
    top = sorted(count, key=lambda c: -count[c])[:n]
    return ", ".join("#%02X%02X%02X" % c for c in top)


def build(out_dir: Path, cls: str, jobs: list[str]):
    me, partner = sheet_keys(cls), sheet_keys(PAIRS[cls])
    pal = palette_hex(me["READY"])
    style = Image.open(APP / "barbarian/battle.png").convert("RGBA")
    style_keys = {k: style.crop((i * CELL, 0, (i + 1) * CELL, CELL)) for i, k in enumerate(CORE)}
    table = class_jobs(cls)
    for job in jobs:
        keys = table[job]
        d = out_dir / f"hw-{cls}-{job}"
        d.mkdir(parents=True, exist_ok=True)
        labelled(me, f"IMAGE 1: THIS HERO ({cls.upper()}) TODAY").save(d / "1_this_hero.png")
        labelled(partner, f"IMAGE 2: PARTNER ({PAIRS[cls].upper()}), reference only").save(d / "2_partner.png")
        labelled(style_keys, "IMAGE 3: STYLE REFERENCE ONLY (another hero)").save(d / "3_style.png")
        g, boxes, s = guide(keys, {k: pose(cls, k)[1] for k in keys})
        g.save(d / "4_layout_guide.png")
        (d / "prompt.txt").write_text(prompt(cls, job, keys, pal) + "\n")
        (d / "layout.json").write_text(json.dumps({"class": cls, "job": job, "keys": keys, "boxes": boxes,
                                                   "grips": {k: pose(cls, k)[1] for k in keys}, "scale": s,
                                                   "cell": [CELL, CELL], "foot": FOOT, "canvas": list(CANVAS)},
                                                  indent=1))
        print(d)


# ---- weapon shapes -------------------------------------------------------------------------------------------
WEAPON_SHEETS = {
    "w1": [("KNIFE", 16, "a small straight knife: short steel blade, wooden grip, tiny guard"),
           ("SHORT SWORD", 26, "a short sword: straight steel blade, simple cross guard, leather grip, round pommel"),
           ("LONG SWORD", 34, "a long sword: a longer straight steel blade with a fuller, a wide cross guard, leather grip"),
           ("GREAT SWORD", 46, "a huge two-handed great sword: very wide long blade, heavy cross guard, long grip"),
           ("AXE", 30, "a one-handed battle axe: wooden haft, a single curved steel blade at the far end"),
           ("HAMMER", 30, "a war hammer: wooden haft, a heavy square steel head at the far end"),
           ("STAFF", 56, "a plain wooden staff: a long straight pole with a small knob at the far end"),
           ("CLAW", 14, "a fighting claw worn over the fist: three short curved steel blades on a leather knuckle band")],
    "w2": [("DAGGER", 20, "a dagger: a slim double-edged steel blade longer than a knife, a small cross guard, wrapped grip"),
           ("CURVED SWORD", 32, "a curved sabre / scimitar: a single-edged steel blade curving up toward the tip, "
                                "a knuckle-bow guard, leather grip"),
           ("RAPIER", 36, "a rapier: a very thin straight steel blade, an ornate swept-hilt basket guard, small pommel"),
           ("KATANA", 36, "a katana: a slightly curved single-edged blade with a pale temper line, a round tsuba "
                          "guard, a long cord-wrapped grip for two hands"),
           ("GREAT AXE", 40, "a great axe: a long two-handed wooden haft, a huge double-bladed steel head at the far end"),
           ("ROD", 30, "a mage's rod: a short metal-shod wand-staff with an ornate head set with a round red gem")],
    "w4": [("EXCALIBUR", 36, "the holy sword: a broad gleaming silver-white blade, a gold winged cross guard, a blue "
                             "gem in the guard, a gold grip and pommel"),
           ("MASAMUNE", 38, "the legendary katana: a long, gently curved blade with a wavy temper line, a gold "
                            "flower-shaped tsuba, a white cord-wrapped grip"),
           ("DEFENDER", 34, "a defender sword: a straight steel blade, a large ornate shell guard that covers the hand, "
                            "deep blue grip"),
           ("SUN BLADE", 34, "the sun sword: a golden-orange blade widening toward a pointed tip, a sun-disc cross "
                             "guard, a red grip"),
           ("THOR HAMMER", 32, "the thunder hammer: a short haft wrapped in leather, a big rectangular silver head with "
                               "gold bands and a lightning-bolt emblem"),
           ("LIGHT AXE", 32, "the light axe: a pale silver haft, a crescent axe blade of glowing white steel edged in "
                             "gold (drawn as solid colours, no glow effect)")],
}

# the nunchaku's five drawn frames (plan 2.5): placed at the grip, never rotated, so each is drawn as it appears
# on screen while the hero faces LEFT
NUNCHAKU = [("REST", "folded: both sticks held together side by side in one hand, pointing down, the short chain "
                     "looped at the bottom"),
            ("WIND", "wound up: the held stick points up and back (right), the loose stick hangs down behind it on "
                     "the chain"),
            ("WHIRL A", "spinning: the held stick points up, the loose stick flies out to the RIGHT on the taut chain, "
                        "level with the hand"),
            ("WHIRL B", "spinning, half a turn later: the held stick points up, the loose stick flies out to the LEFT "
                        "on the taut chain, level with the hand"),
            ("SNAP", "the strike: both sticks and the chain in one straight line pointing LEFT, the held stick at "
                     "the right, the loose stick snapped out at the left end")]


def weapons(out_dir: Path, sheet: str):
    items = WEAPON_SHEETS[sheet]
    d = out_dir / f"hw-weapons-{sheet}"
    d.mkdir(parents=True, exist_ok=True)
    s = 8
    W, rowh, lab = 1536, 120, 30
    out = Image.new("RGB", (W, 1024), MAG)
    dr = ImageDraw.Draw(out)
    boxes = {}
    y = 20
    for name, length, _ in items:
        bw = min(W - 80, length * s + 120)
        x0 = 40
        dr.text((x0, y), f"{name} (about {length} px long)", fill=(0, 0, 0), font=font(20))
        boxes[name] = [x0, y + lab, x0 + bw, y + lab + rowh - lab - 4]
        dr.rectangle([x0, y + lab, x0 + bw - 1, y + rowh - 4], outline=(150, 150, 150), width=2)
        y += rowh
    out.save(d / "2_layout_guide.png")
    warrior = sheet_keys("warrior")
    labelled({k: warrior[k] for k in ("ATTACK", "VICTORY", "DOWN")}, "IMAGE 1: THE HERO'S SCALE AND STYLE (a hero is 80 px tall)").save(d / "1_scale.png")
    lines = "\n".join(f"- {n}: {t}; about {L} pixels long at the hero's pixel scale" for n, L, t in items)
    (d / "prompt.txt").write_text(f"""Pixel-art weapon sprites for an SNES-style 16-bit RPG battle screen.

Image 1 shows a hero of this game at its pixel scale (the hero is 80 pixels tall; each pixel there is one pixel of the art). The weapons below will be held in this hero's hand, so draw them at that same pixel scale and in the same style: crisp pixel art, a dark outline, light from the top left, a limited SNES palette.

Image 2 is the layout guide: draw one weapon inside each labelled box, lying horizontal, its BLADE / HEAD pointing LEFT and its handle to the right, at the length given (in the hero's pixels; the guide is drawn at 8 screen px per art pixel).
Mark where a hand grips each weapon with a single 2x2 pure cyan #00FFFF dot on the handle (for the claw: on the knuckle band).

Weapons:
{lines}

Format rules:
- background: flat pure magenta #FF00FF everywhere outside the weapons;
- no text, labels, box outlines or shadows in the output: remove image 2's guides and keep only the weapons on magenta at the same positions;
- no glows, sparks or motion lines;
- output one landscape image of the same size and layout as image 2.
""")
    (d / "layout.json").write_text(json.dumps({"sheet": sheet, "boxes": boxes, "items": [[n, L] for n, L, _ in items],
                                               "guide_px_per_art_px": s, "canvas": [W, 1024]}, indent=1))
    print(d)


def nunchaku(out_dir: Path):
    d = out_dir / "hw-weapons-w3"
    d.mkdir(parents=True, exist_ok=True)
    s, box, gap, lab = 6, 64, 40, 34
    W, H = 1536, 1024
    out = Image.new("RGB", (W, H), MAG)
    dr = ImageDraw.Draw(out)
    boxes = {}
    bw = box * s
    for i, (name, _) in enumerate(NUNCHAKU):
        c, r = i % 3, i // 3
        x0 = (W - (3 * bw + 2 * gap)) // 2 + c * (bw + gap)
        y0 = 30 + r * (bw + lab + 40) + lab
        dr.text((x0, y0 - lab + 4), f"NUNCHAKU {name}", fill=(0, 0, 0), font=font(20))
        dr.rectangle([x0, y0, x0 + bw - 1, y0 + bw - 1], outline=(150, 150, 150), width=2)
        cx, cy = x0 + bw // 2, y0 + bw // 2
        dr.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], outline=(170, 0, 170), width=2)
        boxes[name] = [x0, y0, x0 + bw, y0 + bw]
    out.save(d / "2_layout_guide.png")
    warrior = sheet_keys("warrior")
    labelled({k: warrior[k] for k in ("ATTACK", "VICTORY")}, "IMAGE 1: THE HERO'S SCALE AND STYLE (a hero is 80 px tall)").save(d / "1_scale.png")
    lines = "\n".join(f"- NUNCHAKU {n}: {t}" for n, t in NUNCHAKU)
    (d / "prompt.txt").write_text(f"""Pixel-art weapon sprites for an SNES-style 16-bit RPG battle screen: one pair of nunchaku in five animation frames.

Image 1 shows a hero of this game at its pixel scale (the hero is 80 pixels tall; each pixel there is one pixel of the art). The nunchaku will be held in this hero's hand, so draw them at that same pixel scale and in the same style: crisp pixel art, a dark outline, light from the top left, a limited SNES palette.

The nunchaku: two plain wooden sticks, each about 13 pixels long and 3 pixels thick, with small steel end caps, joined by a short steel chain of 4-5 links. The SAME nunchaku in every frame: same sticks, same colours, same chain.

Image 2 is the layout guide: draw one frame inside each labelled box (the guide is drawn at {s} screen px per art pixel; each box is {box} art pixels square). The hand is NOT drawn, only the weapon: put the END of the HELD stick (the end the fist grips) at the small circle in the middle of the box, and mark that grip point with a single 2x2 pure cyan #00FFFF dot on the held stick, inside the circle.

Frames:
{lines}

Format rules:
- background: flat pure magenta #FF00FF everywhere outside the weapon;
- no text, labels, box outlines, circles or shadows in the output: remove image 2's guides and keep only the weapon frames on magenta at the same positions;
- no glows, sparks or motion lines;
- output one landscape image of the same size and layout as image 2.
""")
    (d / "layout.json").write_text(json.dumps({"sheet": "w3", "boxes": boxes, "items": [[f"NUNCHAKU {n}", 30] for n, _ in NUNCHAKU],
                                               "frames": [n for n, _ in NUNCHAKU], "grip_at_box_centre": True,
                                               "guide_px_per_art_px": s, "canvas": [W, H]}, indent=1))
    print(d)


def main(argv):
    if argv[:1] == ["build"]:
        cls = argv[2]
        build(Path(argv[1]), cls, argv[3:] or list(class_jobs(cls)))
    elif argv[:1] == ["weapons"]:
        nunchaku(Path(argv[1])) if argv[2] == "w3" else weapons(Path(argv[1]), argv[2])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
