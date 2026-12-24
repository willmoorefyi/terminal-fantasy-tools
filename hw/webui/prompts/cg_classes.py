"""ChatGPT strict-prompt packs for the eight classic classes not yet drawn (specs/chatgpt_hero_sprites.md).

python3 cg_classes.py [class ...]   writes $TF_WIP_DIR/packs/chatgpt-<class>/ (refs, guides, PROMPT_*.md)
and the playwright scripts .playwright-mcp/cl/<class>_<sheet>_{send,rod}.js in the game's main checkout.
One new chat per sheet: the drawing, then its rod copy in the same chat.
"""
import base64, json, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
GAME = "/Users/wlmmoor/personal/terminal-fantasy"
HWT = GAME + "/.claude/worktrees/hw/"
APP = HWT + "assets-src/gen/approved/"
WA = HWT + "assets/sprites/"
WIP = os.path.expanduser("~/personal/terminal-fantasy-wip/packs/")
JS = GAME + "/.playwright-mcp/cl/"
CLDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "classes") + "/"  # skeletons, guides, helpers
KG = WIP + "gemini-knight/guides/"            # the warrior's finished sheets (fighter guides)
BW = WIP + "gemini-black_wizard/out/"          # the black wizard's finished sheets (mage guides)
MAG = (255, 0, 255)

LOOKS = {
 "thief": ("THIEF", "young adult", """- Hair: messy spiky blond hair (#CEA54A, #AD8C31, shade #8C6318) with a RED headband (#9C2129) tied round the brow, its two short tails flying out at the back.
- Face: young adult, skin #EFBD8C with shade #BD7352, dark eyes, no beard.
- Top: a sleeveless GREEN tunic (#5A8452, shade #314A39); both arms bare from the shoulder (skin colours), each wrist in a brown leather wrap.
- Waist: a brown leather belt with pouches (#845A42, dark #523929) and a small grey buckle (#BDC6C6).
- Legs: dark green trousers (#314A39).
- Feet: brown leather boots to mid-shin (#845A42, #523929).
- He wears NO armour, NO cape and NO shield. The tunic is green, never blue, never grey."""),
 "ninja": ("NINJA", "young adult", """- Head: a dark charcoal hood and face mask (#39424A, shade #292931) covering everything but a narrow strip round the eyes (skin #E7B58C, shade #AD735A, dark eyes); a RED headband (#AD2121, #732121, dark #421010) tied round the hood with two long tails streaming back behind the head.
- Body: a dark charcoal ninja suit from neck to feet (#39424A, shade #292931): long sleeves, wrapped forearms, a sash at the waist in the same charcoal, trousers bound at the shins.
- Hands: charcoal gloves; feet: charcoal split-toe boots.
- The suit is dark charcoal grey, never pure black (only the outline is near-black), never blue. No armour, no cape, no shield."""),
 "monk": ("MONK", "young adult", """- Hair: short black hair (#313131) with a WHITE headband (#CEC6BD, shade #A59C9C) whose two tails stick out at the back.
- Face: young adult, skin #E7A573 with shade #BD7B52 and #945A39, dark eyes, no beard.
- Gi top: a sleeveless bright ORANGE gi (#F78408, #D66308, shade #BD4A08 and #733921, darkest #421808), crossed open at the chest; both arms bare and muscular from the shoulder (skin colours).
- Hands: white cloth wraps round both forearms and fists (#CEC6BD, #A59C9C, shade #8C7B6B).
- Waist: a WHITE sash belt (#CEC6BD, #A59C9C) knotted at the front, its ends hanging.
- Legs: wide orange gi trousers (the gi colours). Feet: brown sandals (#945A39, #733921) over bare feet.
- No armour, no cape, no shield. The gi is orange, never red, never yellow."""),
 "master": ("MASTER", "older adult, about forty", """- Head: completely BALD, no hair at all; skin #D69463 with shade #B56B4A and #945A39; a calm, stern face, dark eyes, no beard.
- Gi top: a sleeveless OCHRE-GOLD gi (#CEAD42, #BD9421, shade #946318 and #8C7B52, darkest #422918), crossed at the chest; both arms bare and muscular from the shoulder.
- Hands: cream cloth wraps round both forearms and fists (#D6CEA5, shade #B5A57B).
- Waist: a cream sash belt (#D6CEA5, #B5A57B) knotted at the front, its ends hanging.
- Legs: wide ochre gi trousers (the gi colours). Feet: cream cloth shoes (#D6CEA5, #B5A57B).
- No armour, no cape, no shield. The gi is ochre-gold, never orange, never brown."""),
 "white_mage": ("WHITE MAGE", "young adult", """- Hood: a WHITE hood with a pointed tip, framing the face (#E7E7DE, #EFE7DE, #D6D6CE, shade #BDBDB5 and #B5B5AD, darkest #8C8C8C and #63636B).
- Hair: brown fringe showing under the hood (#9C6B42, dark #634231).
- Face: young adult, skin #E7AD73, light #EFD6CE, dark eyes.
- Robe: a long WHITE robe (the hood colours) to the ankles with wide bell sleeves; RED zigzag triangle trim (#C62139) round both sleeve cuffs and round the hem.
- Hands: bare. Feet: brown boots just showing under the hem (#634231).
- The robe is white with red triangles, never pink, never grey-blue. No armour, no cape, no shield."""),
 "white_wizard": ("WHITE WIZARD", "adult with silver-white hair", """- Hood: a WHITE hood framing the face with a GOLD trim band round its edge (white #FFFFFF, #EFEFE7, #CECECE, shade #C6C6C6, #A5A5AD, darkest #7B7B84; gold #F7DE5A, #CEAD21, dark #A57B21).
- Hair: silver-white hair (#EFEFE7, #CECECE) under the hood.
- Face: skin #F7C69C with shade #C6845A, dark eyes.
- Robe: a long pure WHITE robe to the ankles with wide sleeves, gold trim bands at the collar, both cuffs and the hem.
- Feet: gold shoes (#CEAD21, #A57B21).
- The robe is white and gold, never cream, never yellow all over. No armour, no cape, no shield."""),
 "red_mage": ("RED MAGE", "young adult", """- Hat: a wide-brimmed RED hat (#CE2929, #841831, dark #522118) with a long WHITE feather plume (#D6D6D6, shade #9C9CA5) sweeping up and back.
- Hair: brown hair (#946339, #6B3929) under the brim.
- Face: young adult, skin #E7AD73 with shade #BD8C7B, dark eyes, no beard.
- Coat: a long RED coat (#CE2929, #841831, dark #522118) to below the knees, open at the front, with a white collar and front edging (#D6D6D6, #9C9CA5).
- Legs: white trousers (#D6D6D6, shade #9C9CA5 and #737B84).
- Hands: brown leather gloves (#946339, #6B3929). Feet: brown boots (#946339, #6B3929).
- The coat and hat are red, never orange, never purple. No armour plate, no shield."""),
 "red_wizard": ("RED WIZARD", "older adult with long silver hair", """- Hat: a wide-brimmed CRIMSON hat (#B51042, #9C1839, dark #6B1031, darkest #390818) with a long cream feather plume (#D6C6AD, shade #B5A573) sweeping up and back.
- Hair: long silver-grey hair (#9C9C8C, shade #6B6B73) falling to the shoulders.
- Face: skin #D6C6AD tones with warm shade, dark eyes.
- Coat: a long CRIMSON coat (#B51042, #9C1839, #6B1031, #390818) to the shins, with GOLD trim (#D6944A, #AD6B39, dark #8C5221) along its edges, cuffs and hem.
- Legs: gold-tan trousers (#D6944A, #AD6B39). Hands: cream gloves (#D6C6AD, #B5A573). Feet: crimson boots.
- The coat is crimson with gold trim, never bright orange-red, never purple-blue. No armour plate, no shield."""),
}

# carry weapon (S1, S2, walk, run), and the drawn profile sheets: sheet -> (weapon id, label, description)
W = {
 "sword": ("long_sword", "a straight steel sword: silver blade, a crossguard, a wrapped grip and a pommel"),
 "katana": ("katana", "a katana: a long slightly curved single-edged silver blade, a small round guard and a long wrapped grip"),
 "knife": ("large_dagger", "a dagger: a short straight silver blade, a small crossguard and a short grip"),
 "rapier": ("rapier", "a slim rapier: a long thin silver blade, a cup guard and a grip"),
 "axe": ("hand_axe", "a battle axe: a broad steel head and a long wooden haft"),
 "greatsword": ("giant_sword", "a great sword: a long broad two-handed blade, a wide crossguard and a long grip"),
 "hammer": ("hammer", "a war hammer: a heavy blunt metal head on a long wooden haft"),
 "staff": ("staff", "a long wooden staff with a carved head, as long as the hero is tall"),
 "nunchaku": ("iron_nunchaku", "a nunchaku: two short sticks joined end to end by a short chain"),
}
CLS = {
 "thief": dict(kind="fighter", carry="sword", sheets=[("slash", "sword"), ("thrust", "knife"), ("punch", None)]),
 "ninja": dict(kind="fighter", carry="katana", sheets=[("slash", "katana"), ("heavy", "axe"), ("thrust", "knife"), ("flail", "nunchaku"), ("punch", None)]),
 "monk": dict(kind="fighter", carry="katana", sheets=[("slash", "katana"), ("flail", "nunchaku"), ("punch", None)]),
 "master": dict(kind="fighter", carry="katana", sheets=[("slash", "katana"), ("flail", "nunchaku"), ("punch", None)]),
 "white_mage": dict(kind="mage", carry="staff", sheets=[("slash", "katana"), ("heavy", "hammer"), ("staff", "staff"), ("punch", None)]),
 "white_wizard": dict(kind="mage", carry="staff", sheets=[("slash", "katana"), ("heavy", "hammer"), ("staff", "staff"), ("punch", None)]),
 "red_mage": dict(kind="fighter", carry="sword", sheets=[("slash", "sword"), ("heavy", "greatsword"), ("thrust", "rapier"), ("staff", "staff"), ("punch", None)]),
 "red_wizard": dict(kind="fighter", carry="sword", sheets=[("slash", "sword"), ("heavy", "greatsword"), ("thrust", "rapier"), ("staff", "staff"), ("punch", None)]),
}

def wdesc(w):
    if w == "nunchaku":
        return W[w][1] + ". The hero holds ONE stick in the fist; the chain and the other stick hang or swing from its end"
    return W[w][1]

# ---------------------------------------------------------------- figures
CARRY = {"thief": "RIGHT"}   # the carry hand of the walk and run, fixed by the class's accepted walk
CUR = {"cls": None}
def carry(): return CARRY.get(CUR["cls"], "LEFT")
def other(): return "RIGHT" if carry() == "LEFT" else "LEFT"
def fig_fighter(sheet, w, wn):
    WH = f"The {wn} is in his LEFT-side hand in every figure"
    if sheet == "s1":
        return f"""THE NINE FIGURES, in reading order (row 1 left to right, then rows 2 and 3). Copy each figure's body, legs, feet and lean from the same place in image 4. Image 4's warrior carries a round shield on his RIGHT-side arm: my hero has NO shield, and wherever the warrior's shield arm is, my hero's RIGHT-side arm is in the same place ending in an empty fist. {WH} but DEFEND.

- Row 1, figure 1, READY: battle stance, knees bent; the {wn} held forward and up to the upper left in the LEFT-side hand; the RIGHT-side fist raised before the chest.
- Row 1, figure 2, CAST: the RIGHT-side arm raised high above the head, hand open, calling down magic; the {wn} low in the LEFT-side hand, pointing down to the lower left.
- Row 1, figure 3, HURT: recoiling back to the right, head thrown back, one foot lifted; the {wn} slanting down-left in the LEFT-side hand; the RIGHT-side arm flung out to the right.
- Row 2, figure 1, DOWN: lying flat on the front, limp, face down; the {wn} lying on the ground in front, no hand on it.
- Row 2, figure 2, VICTORY: standing tall, the {wn} thrust straight up overhead in the LEFT-side hand; the RIGHT-side fist at the hip.
- Row 2, figure 3, KNEEL: down on one knee, head low, exhausted; the {wn} planted point-down in the ground at the left, the LEFT-side hand on its grip; the RIGHT-side hand on the raised knee.
- Row 3, figure 1, READY GAUGE: stepping forward, eager, the {wn} raised up to the upper left above the head in the LEFT-side hand; the RIGHT-side fist before the body.
- Row 3, figure 2, VICTORY B: relaxed, the {wn} resting back on the shoulder, held in the LEFT-side hand at the shoulder; the RIGHT-side hand on the hip.
- Row 3, figure 3, DEFEND: crouched low, guarding; the {wn} held crosswise in front of the face in the RIGHT-side hand, the LEFT-side forearm raised beside it. (This one figure swaps hands, exactly as image 4's warrior does.)"""
    if sheet == "s2":
        return f"""THE FOUR FIGURES in a 2 x 2 grid, at the places of image 4. Copy each figure's body, legs, feet and lean. My hero has NO shield: where image 4's warrior has his shield, my hero's arm is in the same place ending in an empty fist.

- Top-left, OFFHAND: lunging left, the RIGHT-side... no: the LEFT-side arm thrust far forward to the left in a palm strike or punch with the EMPTY hand; the {wn} raised high behind the head in the RIGHT-side hand. Nothing crosses in front of the legs.
- Top-right, CHANT B: standing, casting: the {wn} held upright in the LEFT-side hand, the RIGHT-side hand pushed out toward the left, palm open, as if releasing a spell.
- Bottom-left, ITEM: standing, a small red potion bottle held up in the RIGHT-side hand; the {wn} pointing down at the left in the LEFT-side hand.
- Bottom-right, EVADE: dodging back to the right, one foot lifted; the {wn} held out to the left in the LEFT-side hand; the RIGHT-side arm raised to balance."""
    if sheet in ("walk", "run"):
        return loco(sheet, f"The {wn} is carried low in the {carry()}-side hand, slanting down to the lower left, and stays in that hand, at the same angle, in all four figures. The weapon arm is the SAME arm in every figure: follow it from the hand back to its shoulder; it is always the {carry()}-side shoulder, and that arm does not swing with the legs: its fist stays at waist height just in front of the body in all four figures. The whole weapon stays CLEAR of the legs in every figure: the blade passes IN FRONT of the forward knee and ends ahead of it, never across, behind or through a thigh, knee or boot; no leg is drawn over the blade and the blade is drawn over no leg. The {other()}-side hand holds nothing (there is no shield): a closed fist that swings opposite to the legs, as given below.", other())
    return PROFILE[sheet](wn, "his")


# the far leg's colour set in the walk and run (rev 2: a named, clearly darker hex set makes the leg swap visible and drawn)
FARLEG = {"thief": "trousers dark green #24381F and boot dark brown #5A3A1E",
          "ninja": "trousers, wraps and boot near-black #15171D with only a faint #262A33 highlight",
          "monk": "trousers burnt orange #8C3A10 and sandal dark brown #4A2410",
          "master": "trousers dark ochre #6B4A18 and shoe dark tan #7B6B42",
          "white_mage": "the robe hem on that side and the boot in shade grey #9C9C94 and dark brown #3A2418",
          "white_wizard": "the robe hem on that side and the boot in shade grey #A5A5A5 and dark grey-brown #4A3A31",
          "red_mage": "trousers grey #737B84 and boot dark brown #4A2418",
          "red_wizard": "trousers dark tan #8C5A29 and boot dark crimson #4A0821"}

def loco(sheet, carry_line, free, extra=""):
    """Per-figure walk / run text: which leg is in front and where the free fist is, in every figure."""
    legs = ("The two legs are told apart by WHERE THEY JOIN THE BODY, not by colour. The NEAR leg is the one nearer the viewer: its thigh starts at the FRONT of the pelvis and is drawn OVER the far thigh where they cross. "
            "The FAR leg is on the other side of the body: its thigh starts at the BACK of the pelvis and is partly HIDDEN behind the near thigh. When a leg changes from front to back between figures, the HIP JOINS change too: "
            "the thigh that crosses in front of the other one changes. Both legs keep the hero's normal colours with the light from the upper left in every figure; the far leg may be one small step of shade cooler, the same in all four figures. "
            "Never draw one leg much darker than the other, and never show a leg swap only by changing colours: move the legs. Image 6 is the skeleton of each figure: copy its hip, knee and ankle positions.")
    if sheet == "walk":
        figs = f"""- Top-left, CONTACT 1: the NEAR leg is stepped FORWARD (to the left), straight, its heel just touching the ground; the FAR leg is stretched BACK (to the right), only its toe on the ground. The free arm swings FORWARD: its empty fist is in front of the stomach, just above the weapon hand. Widest stance of the cycle.
- Top-right, PASS 1: the NEAR leg is straight down under the hips, its whole boot flat, carrying the weight; the FAR leg is bent at the knee and lifted, its boot off the ground, passing beside the near ankle on its way forward. The free fist hangs straight down at the side. The body is 1-2 pixels higher than in CONTACT 1. Narrowest stance of the cycle.
- Bottom-left, CONTACT 2: the opposite of CONTACT 1: now the FAR leg is stepped FORWARD with its heel down, its thigh still partly behind the near thigh at the hip, and the NEAR leg is stretched BACK on its toe, its thigh drawn over the far one and angled back. The free arm swings BACK: its empty fist is behind the hip.
- Bottom-right, PASS 2: the opposite of PASS 1: the FAR leg is straight down under the hips carrying the weight; the NEAR leg is bent and lifted, passing forward. The free fist hangs at the side."""
        check = ("CHECK BEFORE YOU FINISH, by the skeleton, not by colour: in CONTACT 1 the near thigh angles FORWARD from the hip, in CONTACT 2 it angles BACK; in PASS 1 the near leg carries the weight, in PASS 2 the far leg does. Both legs are lit normally in every figure. "
                 "The free fist is ahead of the chest in CONTACT 1 and behind the hip in CONTACT 2. The two left figures must NOT be copies of each other, and the two right figures must NOT be copies of each other: all four poses are different drawings.")
    else:
        figs = f"""- Top-left, STRIDE A: the NEAR leg is planted FORWARD (to the left) under the leaning body, knee bent, boot flat; the FAR leg is pushed far BACK (to the right) and kicked up, its knee bent, its boot sole facing up behind. The free arm pumps FORWARD: its empty fist is in front of the chest, just above the weapon hand.
- Top-right, FLIGHT A: both boots off the ground with a clear gap of magenta under them: the FAR leg now drives FORWARD with its knee high in front of the body; the NEAR leg trails BACK, folded at the knee, its boot high behind. The free arm is pulled BACK: its empty fist is behind the hip.
- Bottom-left, STRIDE B: the opposite of STRIDE A: the FAR leg is planted forward, knee bent, its thigh partly behind the near thigh at the hip; the NEAR leg is kicked up behind, sole up, its thigh drawn over the far one and angled back. The free arm is pulled BACK: its empty fist is behind the hip.
- Bottom-right, FLIGHT B: the opposite of FLIGHT A: both boots off the ground; the NEAR leg drives forward with its knee high in front; the FAR leg trails back, folded, its boot high behind. The free arm pumps FORWARD: its empty fist is in front of the chest, just above the weapon hand."""
        check = ("This is a RUN, not a walk: the torso leans forward about 20 degrees, the head is low and forward, the stride is twice as long as a walking step. "
                 "CHECK BEFORE YOU FINISH, by the skeleton, not by colour: the planted leg is the near leg in STRIDE A and the far leg in STRIDE B; the high front knee is the far leg's in FLIGHT A and the near leg's in FLIGHT B; both legs are lit normally in every figure; the free fist is forward in STRIDE A and FLIGHT B and back in FLIGHT A and STRIDE B. "
                 "The two left figures must NOT be copies of each other, and the two right figures must NOT be copies of each other: all four poses are different drawings.")
    arms = (f"ARMS: the hero has exactly TWO arms in every figure, no more: the WEAPON ARM (its hand holding the weapon, as said above) and the FREE ARM (the {free}-side arm, ending in the empty fist). "
            "Each arm comes out of its own shoulder and is one unbroken limb: upper arm, elbow, forearm with its bracer, fist. The free arm swings from its shoulder like a pendulum: "
            "when its fist is FORWARD there is NO arm or fist at the back or at the hip; when its fist is BACK there is NO fist in front of the body. Never draw a second free fist.")
    figs = figs + "\n- " + arms
    check = check + " Count the arms in each figure: two shoulders, two arms, two hands (one on the weapon, one empty fist)."
    names = "top-left CONTACT 1, top-right PASS 1, bottom-left CONTACT 2, bottom-right PASS 2" if sheet == "walk" else "top-left STRIDE A, top-right FLIGHT A, bottom-left STRIDE B, bottom-right FLIGHT B"
    what = "walk" if sheet == "walk" else "run"
    return f"""THE FOUR FIGURES of a {what} cycle in a 2 x 2 grid, at the places of image 4 ({names}). Image 4 shows the places and the size; the legs and arms below are what to draw, figure by figure.

- In all four the hero {what}s toward the LEFT. {carry_line}
- {legs}
{figs}
{extra}
{check}"""


PROFILE = {
 "slash": lambda wn, p: f"""THE THREE FIGURES (copy each figure of image 4)

The {wn} is in the LEFT-side hand in all three figures. It never changes hands: in every figure, follow the arm that holds it back to its shoulder: it is always the LEFT-side shoulder's arm, even where the arms cross in front of the body. The RIGHT-side hand is an empty fist (image 4's shield is not drawn).

- Figure 1 (left), WIND-UP: legs wide in a firm stance, the LEFT-side foot forward and the RIGHT-side foot back, knees slightly bent. The LEFT-side arm is raised high and back beside the head, the fist above the head, the {wn} pointing up and back over the shoulder at about 45 degrees, its tip near the top of the image. The RIGHT-side fist is before the chest.
- Figure 2 (middle), STRIKE: a deep lunge, the LEFT-side knee bent forward over its boot, the RIGHT-side leg stretched back, the body leaning forward. The LEFT-side arm has swung down and forward, the {wn} reaching out low to the LEFT, its tip pointing down-left toward the ground ahead.
- Figure 3 (right), FOLLOW-THROUGH: a low crouched stance, both knees bent, feet apart. The LEFT-side arm has finished the cut: it has swept down and across in front of the body, the LEFT-side fist low in front of the forward knee, still gripping the {wn}, which points down and forward to the LEFT, its tip near the ground ahead of the front boot. The RIGHT-side fist is empty, pulled back by the RIGHT-side hip. The {wn} is still in the LEFT-side hand: it never passes to the RIGHT-side hand and never points back to the right.""",
 "heavy": lambda wn, p: f"""THE THREE FIGURES (copy each figure of image 4)

In all three figures the hero holds the {wn} in BOTH hands, the LEFT-side hand lower on the grip near its end and the RIGHT-side hand higher toward the head or blade. Image 4's shield on his back is not drawn.

- Figure 1 (left), RAISE: a wide stance, the LEFT-side leg forward, the RIGHT-side leg back. Both arms lifted high above the RIGHT-side shoulder, the {wn} raised up and back, its head or blade up at the top of the image behind and above the head.
- Figure 2 (middle), SMASH: a deep lunge, the LEFT-side knee bent forward, the RIGHT-side leg stretched far back, the body leaning forward and down, both arms swung down in front, the {wn} striking the ground ahead to the LEFT.
- Figure 3 (right), IMPACT: dropped onto one knee: the RIGHT-side knee on the ground, the LEFT-side foot planted ahead with that knee up. Both fists low in front of the waist, the {wn} slanting down-left to its head resting on the ground ahead.""",
 "thrust": lambda wn, p: f"""THE THREE FIGURES (copy each figure of image 4)

The {wn} is in the LEFT-side hand in all three figures, pointing straight out to the LEFT, level with the ground. The RIGHT-side hand is an empty fist held back by the chest (image 4's shield is not drawn).

- Figure 1 (left), GUARD: a fencing stance, knees bent, the LEFT-side foot forward and the RIGHT-side foot back. The LEFT-side fist drawn back at the waist, the {wn} level and pointing left at waist height.
- Figure 2 (middle), LUNGE: a full lunge, the LEFT-side knee deeply bent forward over its boot, the RIGHT-side leg stretched straight back. The LEFT-side arm fully extended straight out to the LEFT at chest height, the {wn} level and reaching out. Keep the whole figure and weapon compact: the point must stay well inside the figure's own third of the image.
- Figure 3 (right), RECOVER: back up into the fencing stance, knees bent, feet apart, the LEFT-side arm bent with the fist before the chest, the {wn} level and pointing left at chest height.""",
 "punch": lambda wn, p: """THE THREE FIGURES (copy each figure of image 4)

No weapon in any figure. Both hands are closed fists (image 4's shield is not drawn).

- Figure 1 (left), CHAMBER: a fighting stance, the LEFT-side foot forward and the RIGHT-side foot back, knees bent. The LEFT-side fist pulled back to the hip, the RIGHT-side fist up guarding the chin.
- Figure 2 (middle), JAB: a forward lunge, the LEFT-side knee bent forward, the RIGHT-side leg stretched back. The LEFT-side arm thrown fully straight out to the LEFT at shoulder height, the fist closed and clear of the body at the end of it.
- Figure 3 (right), RECOVER: stepping back, both fists up in guard at chest height, the weight shifted back.""",
 "flail": lambda wn, p: f"""THE THREE FIGURES (image 4 shows only where each figure stands and how the legs are set; it is the same martial artist without a weapon)

The {wn} is in the LEFT-side hand in all three figures: the fist grips ONE stick, and the chain and the second stick swing from its end. The RIGHT-side hand is an empty fist.

- Figure 1 (left), WIND: a wide stance, the LEFT-side foot forward. The LEFT-side fist raised high beside the head, the held stick pointing up, the chain and second stick flung back over the shoulder behind the head. The RIGHT-side fist guards the chest.
- Figure 2 (middle), WHIRL: stepping in, the LEFT-side arm out in front at shoulder height, the held stick pointing forward-left, the second stick whirling in a circle ahead of the fist (draw it at the top of its circle, above the fist).
- Figure 3 (right), SNAP: a deep lunge, the LEFT-side arm fully extended to the LEFT, the held stick level, the chain pulled straight and the second stick snapped out in line beyond it to the LEFT.""",
 "staff": lambda wn, p: f"""THE THREE FIGURES (copy each figure of image 4: a two-handed staff swing)

In all three figures the hero holds the {wn} in BOTH hands, the LEFT-side hand higher toward the head of the staff and the RIGHT-side hand lower near its foot, exactly as image 4.

- Figure 1 (left), WIND-UP: stepping back, the staff raised up and back over the RIGHT-side shoulder in both hands, its head high behind the head.
- Figure 2 (middle), STRIKE: stepping forward with the LEFT-side foot, the body leaning in, both arms swung down and forward, the staff's head striking out low to the LEFT.
- Figure 3 (right), FOLLOW-THROUGH: the staff swung through and down across the body, its head low near the ground at the RIGHT, the knees bent.""",
}

def fig_mage(sheet, w, wn):
    if sheet == "s1":
        return f"""THE NINE FIGURES, in reading order (row 1 left to right, then rows 2 and 3). Copy each figure's body, legs, feet, lean, arms and the line of the staff from the same place in image 4 (a black-robed wizard). The {wn} is in the same hand as in image 4 in every figure.

- Row 1, figure 1, READY: standing, knees bent, the {wn} held upright at the left in the LEFT-side hand, the RIGHT-side fist before the chest.
- Row 1, figure 2, CAST: the RIGHT-side arm thrust up and forward, hand open, casting; the {wn} slanting low across the front in the LEFT-side hand.
- Row 1, figure 3, HURT: recoiling back to the right, one foot lifted; the {wn} slanting low across the front.
- Row 2, figure 1, DOWN: lying flat on the front, limp; the {wn} lying on the ground below, no hand on it.
- Row 2, figure 2, VICTORY: the {wn} raised high overhead on a slant, the RIGHT-side fist clenched.
- Row 2, figure 3, KNEEL: down on one knee, head low; the {wn} planted upright at the left in the LEFT-side hand, leaning on it.
- Row 3, figure 1, READY GAUGE: a wide stance, the {wn} held across the body in both hands, head up-left, ready.
- Row 3, figure 2, VICTORY B: relaxed, the {wn} resting on the shoulder, its head up-right behind.
- Row 3, figure 3, DEFEND: crouched low, the {wn} held level across the front in both hands as a guard."""
    if sheet == "s2":
        return f"""THE FOUR FIGURES in a 2 x 2 grid, at the places of image 4. Copy each figure's body, legs, feet, arms and the line of the staff.

- Top-left, OFFHAND: the LEFT-side arm thrust out to the left, palm open, striking with a burst of force from the empty hand; the {wn} held upright at the right in the RIGHT-side hand.
- Top-right, CHANT B: standing, chanting: the LEFT-side hand raised before the face, the {wn} upright at the right in the RIGHT-side hand.
- Bottom-left, ITEM: a small potion bottle held up in the LEFT-side hand; the {wn} slanting across the body in the RIGHT-side hand.
- Bottom-right, EVADE: dodging back to the right, leaning away, the {wn} slanting down to the left."""
    if sheet in ("walk", "run"):
        return loco(sheet, f"The {wn} is held upright in the LEFT-side hand, exactly as image 4, and stays in that hand in all four figures. The RIGHT-side hand holds nothing: a closed fist that swings opposite to the legs, as given below.", "RIGHT",
                    "- The robe's hem swings with the legs; both boots always show under it, so the leg positions above are clear." + (" The robe flies back behind the runner." if sheet == "run" else ""))
    return PROFILE[sheet](wn, "their")

def guide(kind, sheet):
    if sheet == "flail": return CLDIR + "g_flail.png"
    if sheet in ("heavy", "thrust") or kind == "fighter" and sheet != "staff":
        return KG + f"g_{sheet}.png"
    return {"s1": BW + "s1-staff.jpeg", "s2": CLDIR + "g_mage_s2.png", "walk": BW + "walk.jpeg", "run": BW + "run.jpeg",
            "staff": BW + "s3-staff.jpeg", "slash": BW + "slash.jpeg", "punch": BW + "punch.jpeg"}[sheet]

GUIDE_WHO = {"fighter": "a red-and-silver warrior with spiky brown hair and a shield", "mage": "a black wizard in a blue robe and a pointed hat"}
LAYOUT = {"s1": "Nine figures in a 3 x 3 grid", "s2": "Four figures in a 2 x 2 grid", "walk": "Four figures in a 2 x 2 grid", "run": "Four figures in a 2 x 2 grid"}
WHAT = {"s1": "a nine-figure battle sheet (3 x 3 grid)", "s2": "a four-figure action sheet (2 x 2 grid)", "walk": "a four-figure WALK cycle (2 x 2 grid)",
        "run": "a four-figure RUN cycle (2 x 2 grid)", "slash": "a three-figure SLASH, left to right, in one row", "heavy": "a three-figure two-handed HEAVY SMASH, left to right, in one row",
        "thrust": "a three-figure THRUST, left to right, in one row", "punch": "a three-figure UNARMED PUNCH, left to right, in one row",
        "flail": "a three-figure NUNCHAKU attack, left to right, in one row", "staff": "a three-figure two-handed STAFF SWING, left to right, in one row"}

def prompt(cls, sheet, w):
    CUR["cls"] = cls
    noun, age, look = LOOKS[cls]; kind = CLS[cls]["kind"]; wn = w if w else "weapon"
    wname = {"greatsword": "great sword"}.get(w, w)
    view = "5_view.png"
    imgs = [f"1. `1_hero.png`, THE CHARACTER. My {noun} in several poses. This is the only authority for how the hero looks. Ignore what the hero holds in it."]
    if w: imgs.append(f"2. `2_{w}.png`, THE WEAPON: {wdesc(w)}. Draw exactly this weapon, at a size that suits the hero.")
    else: imgs.append("2. (no image 2: in this sheet the hero holds NO weapon.)")
    who = "a martial artist (no weapon drawn)" if sheet == "flail" else GUIDE_WHO["mage" if (kind == "mage" and sheet not in ("heavy", "thrust")) or sheet == "staff" else "fighter"]
    imgs.append(f"4. `4_pose_guide`, THE POSES: a finished sheet of a DIFFERENT character, {who}. Copy from it ONLY the layout, where each figure stands, the body positions, the arms, the legs, the feet, the lean and where the weapon is held. Copy NOTHING of its look: not its hair, clothes, colours{', shield' if 'shield' in who else ''} or hat.")
    imgs.append(f"5. `{view}`, MY {noun} IN THIS VIEW: the same hero already drawn in the battle view. Use it for the angle, the size and how the outfit looks from this side.")
    if sheet in ("walk", "run"): imgs.append("6. `6_skeleton.png`, THE SKELETON: a grey stick mannequin in the same four moments. Copy from it ONLY the joints of each figure: where each hip, knee, ankle, shoulder, elbow and fist is. Its light and dark limbs only label its two sides; do NOT colour the hero's legs or arms that way. Ignore the staff it holds and its labels.")
    rule_w = f"the {wname}" if w else "no weapon"
    t = f"""I am making sprites for a 16-bit pixel-art RPG. Draw ONE image: {WHAT[sheet]} of my {noun}, holding {rule_w}. {("Five images are attached, numbered 1, 2, 4, 5 and 6" if sheet in ("walk", "run") else "Four images are attached, numbered 1, 2, 4 and 5") if w else "Three images are attached, numbered 1, 4 and 5"} by their file names; read every rule below before drawing.

ATTACHED IMAGES

""" + "\n".join(imgs) + f"""

THE CHARACTER, WHICH MUST NOT CHANGE

Draw my {noun} ({age}) exactly as in image 1, in every figure. Check each item:

{look}
- Outline: a 1-pixel near-black outline (#06040A) round every shape, as in image 1.
- Use only these colours (and the weapon's own colours). No new colours, gradients, glows or soft shading.

THE STYLE, WHICH MUST NOT CHANGE

- Crisp hand-placed pixel art at the SAME pixel size as image 1: every art pixel a clean square block of one colour, no anti-aliasing, no blur, no painterly shading, no noise.
- Light from the upper left: highlights upper-left, shade lower-right.
- Facing LEFT (toward the left edge), body turned a little toward the viewer, as in image 4.
- The same proportions as image 1: about 5 heads tall, a big head, a sturdy body. Every figure the same size.

"LEFT-side" always means the hand, arm, leg or foot nearer the LEFT edge of the image; "RIGHT-side" the one nearer the RIGHT edge.

THE LAYOUT

{LAYOUT.get(sheet, "Three figures in one row, left to right")}, exactly where the figures stand in image 4 (the pose guide), the same size, every foot on its own row's ground line.

""" + (fig_mage if kind == "mage" else fig_fighter)(sheet, w, wname or "weapon") + f"""

ANATOMY CHECK (do this for every figure before you finish)

- Exactly two arms, each coming out of its own shoulder; exactly two hands; exactly two legs and two feet, both visible.
- The weapon is in the hand or hands this prompt names for that figure; nothing has changed hands within the sheet.
- Every outfit part matches image 1 and the colour list above.
- Every figure is a different drawing; none is a copy of another.

BACKGROUND AND OUTPUT

A flat pure magenta (#FF00FF) background filling the whole image, the same width-to-height shape as image 4. No text, labels, numbers, box lines, grid lines, ground line, shadows, motion lines, dust or effects: only the figures on plain magenta.
"""
    return t.replace("lunging left, the RIGHT-side... no: the LEFT-side", "lunging left, the LEFT-side")

def rodtxt(w, sheet):
    two = sheet in ("heavy", "staff")
    name = {"greatsword": "great sword"}.get(w, w)
    if w == "nunchaku":
        what = "the nunchaku's held stick only (the stick inside the fist): replace that one stick with the rod; erase the chain and the second stick entirely (magenta)"
    else:
        what = f"the whole {name} (blade or head, guard, grip and pommel or haft)"
    tip = {"staff": "the staff's head end", "axe": "the axe head end", "hammer": "the hammer head end", "nunchaku": "the end the chain hung from"}.get(w, "the blade's point")
    return f"""Now make a copy of the image you just drew with ONE change only. This copy is a placeholder for my game: the weapon will be drawn over it later by code, so the rod must sit exactly where the weapon was.

In every figure that holds the weapon, replace {what} with a perfectly straight, flat pure green (#00FF00) rod running along the same line, from the same butt end to the same tip, at exactly the same length, position and angle. The rod is about 3 pixels thick, one flat colour, with no outline, shading or highlight. Make the last 3 pixels at its TIP end ({tip}) pure cyan (#00FFFF). A weapon lying on the ground (not held) is replaced the same way, by a plain rod with NO hand or fist drawn on it.

The rod stays in exactly the same {'two hands' if two else 'hand'} as the weapon in each figure. The fingers stay drawn OVER the rod, so the rod passes through the fist and shows on both sides of it. Do not move it to the other hand, do not shorten it, do not bend it.

Change nothing else, pixel for pixel: the same figures in the same places, the same poses, the same colours, the same flat pure magenta (#FF00FF) background, no text or lines."""

# ---------------------------------------------------------------- refs
from PIL import ImageDraw, ImageFont
F = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
big, mid, sm = ImageFont.truetype(F, 20), ImageFont.truetype(F, 16), ImageFont.truetype(F, 13)
MAIN, WA_ = APP, WA
def wrap(t, n=40):
    l = [""]
    for x in t.split():
        if len(l[-1]) + len(x) + 1 > n: l.append(x)
        else: l[-1] = (l[-1] + " " + x).strip()
    return l

def hero(cls, label, out):
    m = json.load(open(APP + cls + "/battle.json")); im = Image.open(APP + cls + "/battle.png").convert("RGBA")
    cols = m["layout"][0]; poses = [p for p in ["ready", "attack", "cast", "hurt", "victory"] if p in m["poses"]]
    W = 330 * len(poses) + 40; c = Image.new("RGB", (W, 400), MAG); d = ImageDraw.Draw(c)
    d.text((16, 8), f"IMAGE 1: THE HERO, {label} (the look only; ignore what is held here)", font=big, fill=(0, 0, 0))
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


def hwkey(c, k):
    m = json.load(open(APP + c + "/hw/battle.json")); im = Image.open(APP + c + "/hw/battle.png").convert("RGBA")
    i = m["poses"].index(k); cc, r = i % m["layout"][0], i // m["layout"][0]
    return im.crop((cc * 80, r * 80, cc * 80 + 80, r * 80 + 80))

def view(cls, out):
    c = Image.new("RGB", (1360, 400), MAG)
    for j, k in enumerate(["ready", "walk_a", "walk_b", "run_a"]):
        try: f = hwkey(cls, k).resize((320, 320), Image.NEAREST)
        except ValueError: continue
        c.paste(f, (20 + j * 335, 40), f)
    c.save(out)

def mage_s2():
    im = Image.open(BW + "s2-staff.jpeg").convert("RGB"); W3, H3 = im.width // 3, im.height // 3
    cells = [(2, 0), (0, 1), (1, 1), (2, 1)]   # OFFHAND, CHANT B, ITEM, EVADE of the 3 x 3 sheet
    c = Image.new("RGB", (W3 * 2, H3 * 2), MAG)
    for j, (x, y) in enumerate(cells):
        c.paste(im.crop((x * W3, y * H3, x * W3 + W3, y * H3 + H3)), ((j % 2) * W3, (j // 2) * H3))
    c.save(CLDIR + "g_mage_s2.png")

def b64(p): return base64.b64encode(open(p, "rb").read()).decode()
def mime(p): return "image/png" if p.endswith("png") else "image/jpeg"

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
await p.waitForTimeout(4000); await p.evaluate(()=>{document.title='ChatGPT (sent)'}); await p.screenshot({path:'.playwright-mcp/cl/last.png'}); return 'sent %(name)s'; }"""
NAV = """await p.goto('https://chatgpt.com/g/g-p-6b16321cdbf081919d3c48c15cd14b06/project', {waitUntil: 'domcontentloaded'}); await p.waitForTimeout(6000);"""

# the walk / run skeleton (packs/walk_model.py, the user-approved mannequin; rev 3): joints only, its light/dark limbs only label its sides
SKEL = {"walk": CLDIR + "skel/walk_near.png", "run": CLDIR + "skel/run_near.png"}

def build(cls):
    o = WIP + f"chatgpt-{cls}/"; os.makedirs(o + "out", exist_ok=True); os.makedirs(JS, exist_ok=True)
    hero(cls, LOOKS[cls][0].lower(), o + "1_hero.png")
    view(cls, o + "5_view.png")
    ws = {CLS[cls]["carry"]} | {w for _, w in CLS[cls]["sheets"] if w}
    for w in ws:
        weapon(W[w][0], f"IMAGE 2: THE {w.upper()} (draw exactly this weapon)", W[w][1], o + f"2_{w}.png")
    kind = CLS[cls]["kind"]
    sheets = [(s, CLS[cls]["carry"]) for s in ("walk", "s1", "s2", "run")] + CLS[cls]["sheets"]
    plan = []
    for s, w in sheets:
        t = prompt(cls, s, w); open(o + f"PROMPT_{s}.md", "w").write(t)
        g = guide(kind, s); gname = "4_pose_guide" + os.path.splitext(g)[1]
        vref = o + "out/walk.png" if s not in ("walk", "run") and os.path.exists(o + "out/walk.png") else o + "5_view.png"
        files = [("1_hero.png", o + "1_hero.png")] + ([(f"2_{w}.png", o + f"2_{w}.png")] if w else []) + [(gname, g), ("5_view.png", vref)]
        if s in ("walk", "run"): files.append(("6_skeleton.png", SKEL[s]))
        items = [{"name": n, "type": mime(p), "b64": b64(p)} for n, p in files]
        open(JS + f"{cls}_{s}_send.js", "w").write(SEND % dict(nav=NAV, items=json.dumps(items), text=json.dumps(t), name=f"{cls} {s}"))
        if w:
            r = rodtxt(w, s); open(o + f"PROMPT_{s}_rod.md", "w").write(r)
            open(JS + f"{cls}_{s}_rod.js", "w").write(SEND % dict(nav="", items="[]", text=json.dumps(r), name=f"{cls} {s} rod"))
        plan.append((s, w, len(t.split())))
    json.dump(plan, open(o + "plan.json", "w"))
    return plan

if __name__ == "__main__":
    mage_s2()
    for c in (sys.argv[1:] or list(CLS)):
        print(c, build(c))
