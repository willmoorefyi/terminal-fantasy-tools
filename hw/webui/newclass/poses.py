"""The pose words of prompt.py: one body line per non-attack key (an attack row's three paragraphs are its move's k1, k2, k3 on the card; no screen sides: the hand and the rod's line come from the pose
guide's recorded grips, layout_<sheet>.json `newclass.figures`), the walk text, and who each classic model is.
Adapted from prompts/cg_classes.py (the classic 12's strict prompts), with a rod in place of the weapon."""

WHO = {"warrior": "a red-and-silver warrior with spiky brown hair and a round shield",
       "knight": "a blue-and-silver armoured knight with a shield",
       "thief": "a blond thief in a green sleeveless tunic with a red headband",
       "ninja": "a ninja in a dark charcoal suit with a red headband",
       "monk": "a monk in an orange gi with a white headband", "master": "a bald master in an ochre gi",
       "white_mage": "a white mage in a white hooded robe with red trim", "white_wizard": "a white wizard in a white and gold robe",
       "black_mage": "a black mage in a blue robe and a pointed straw hat", "black_wizard": "a black wizard in a blue robe and a pointed hat",
       "red_mage": "a red mage in a red coat and a feathered hat", "red_wizard": "a red wizard in a crimson coat and a feathered hat"}
SHIELD = {"warrior", "knight"}

BODY = {
 "READY": "battle stance, knees bent, weight forward, eyes on the enemy to the left",
 "CAST": "standing, the free arm raised high, its hand OPEN with the fingers spread, calling down magic; the rod held low in the other hand",
 "HURT": "recoiling back to the right, head thrown back, one foot lifted. NO rod in this figure: both hands are empty",
 "DOWN": "lying flat on the front, limp, face down. The rod lies on the ground beside the body: a plain rod with NO hand or fist on it",
 "VICTORY": "standing tall in triumph, the rod raised",
 "KNEEL": "down on one knee, head low, exhausted, leaning on the rod",
 "READY_GAUGE": "stepping forward, eager, ready to act, the rod raised",
 "VICTORY_B": "relaxed, the second beat of the victory pose",
 "DEFEND": "crouched low, guarding, the rod held across in front as a guard. The face stays fully drawn",
 "OFFHAND": "lunging to the left, the free arm thrust far forward in a strike with the EMPTY hand; the rod drawn back in the other hand. Nothing crosses in front of the legs",
 "CHANT_B": "standing, casting: the free hand pushed out toward the left, palm OPEN, as if releasing a spell; the rod held in the other hand",
 "ITEM": "standing, a small potion bottle, RED and full, held up in the free hand; the rod held down in the other hand",
 "EVADE": "dodging back to the right, one foot lifted, the free arm raised to balance",
}
# a class with no rest rod (common.rodless, the jester pair): the same poses with nothing in the hand. A prop the hero
# carries is named by the card (`props_painted`), or the card rewrites the pose (`pose_overrides`)
BODY_BARE = {
 "READY": BODY["READY"],
 "CAST": "standing, one arm raised high, its hand OPEN with the fingers spread, calling down magic; the other hand low at the side",
 "HURT": "recoiling back to the right, head thrown back, one foot lifted",
 "DOWN": "lying flat on the front, limp, face down",
 "VICTORY": "standing tall in triumph, one arm raised high",
 "KNEEL": "down on one knee, head low, exhausted, one hand on the ground for support",
 "READY_GAUGE": "stepping forward, eager, ready to act, one hand raised",
 "VICTORY_B": BODY["VICTORY_B"],
 "DEFEND": "crouched low, guarding, both forearms raised in front of the body as a guard. The face stays fully drawn",
 "OFFHAND": "lunging to the left, one arm thrust far forward in a strike with the EMPTY hand; the other hand drawn back at the hip. Nothing crosses in front of the legs",
 "CHANT_B": "standing, casting: one hand pushed out toward the left, palm OPEN, as if releasing a spell; the other hand low at the side",
 "ITEM": "standing, a small potion bottle, RED and full, held up in one hand; the other hand low at the side",
 "EVADE": BODY["EVADE"],
}
# CAST, CHANT_B and ITEM where the classic model moves its weapon to the other hand (skel.swapped): the guide shows a
# stand-in with the rod in a fist, and the words ask only for that fist on the rod, the other arm's gesture and two arms
# (ACCEPTANCE.md N1: which hand it is against READY's is not a defect; D2, D3: an unheld rod and a third hand are)
_KEEP = ("Image 2 shows a stand-in figure in this place, with the rod in a fist. Keep that fist and its rod as image 2 shows them: the {side}-side fist CLOSED round the rod, "
         "at that place and that angle; the rod is held, never loose, never leaning on the body and never on the ground. The OTHER arm, the arm of the {other}-side shoulder, makes the gesture: ")
_KEEP_WORDS = ("The {side}-side fist is CLOSED round the rod, held low in front of the hip; "
               "the rod is held, never loose, never leaning on the body and never on the ground. The OTHER arm, the arm of the {other}-side shoulder, makes the gesture: ")
_TWO = " Exactly two arms: the {side}-side arm ends in the fist on the rod, the {other}-side arm in {hand}; there is no third hand"
KEEP_HAND = {
 "CAST": "standing, casting. " + _KEEP + "it is raised high above the head, its hand OPEN with the fingers spread, calling down magic, and EMPTY. The body stands a little taller than in READY, the head lifted." + _TWO.replace("{hand}", "the open raised hand"),
 "CHANT_B": "standing, casting. " + _KEEP + "it is pushed out toward the left at chest height, above the rod fist, its palm OPEN, as if releasing a spell, and EMPTY. The body stands upright." + _TWO.replace("{hand}", "the open hand"),
 "ITEM": "standing. " + _KEEP + "it is lifted to head height and holds a small potion bottle, RED and full. The body stands upright, the eyes on the bottle." + _TWO.replace("{hand}", "the hand that holds the bottle"),
}


def keep_hand(c: dict, f: dict, key: str):
    """The words of a key whose rod stays in READY's hand against the model (the layout's `keep_hand`), or None."""
    if not f.get("keep_hand") or key not in KEEP_HAND:
        return None
    side = c.get("rod_hand") if c.get("rod_hand") in ("LEFT", "RIGHT") else "LEFT"
    side = f.get("hand") if f.get("hand") in ("LEFT", "RIGHT") else side
    text = KEEP_HAND[key] if f.get("stand_in") else KEEP_HAND[key].replace(_KEEP, _KEEP_WORDS)      # (no stand-in in the guide: in words)
    return text.format(side=side, other="RIGHT" if side == "LEFT" else "LEFT")


WALK_NAMES = {"WALK_A": "CONTACT 1", "WALK_B": "PASS 1", "WALK_C": "CONTACT 2", "WALK_D": "PASS 2"}
# per walk key: (the legs, the free arm); the free arm's part is left out for a hero whose other arm carries a prop
WALK = {
 "WALK_A": ("the NEAR leg is stepped FORWARD (to the left), straight, its heel just touching the ground; the FAR leg is stretched BACK (to the right), only its toe on the ground. Widest stance of the cycle",
            "The free arm swings FORWARD: its empty fist is in front of the stomach"),
 "WALK_B": ("the NEAR leg is straight down under the hips, its whole boot flat, carrying the weight; the FAR leg is bent at the knee and lifted, its boot off the ground, passing beside the near ankle on its way forward. The body is 1-2 pixels higher than in CONTACT 1. Narrowest stance of the cycle",
            "The free fist hangs straight down at the side"),
 "WALK_C": ("the opposite of CONTACT 1: now the FAR leg is stepped FORWARD with its heel down, its thigh still partly behind the near thigh at the hip, and the NEAR leg is stretched BACK on its toe, its thigh drawn over the far one and angled back",
            "The free arm swings BACK: its empty fist is behind the hip"),
 "WALK_D": ("the opposite of PASS 1: the FAR leg is straight down under the hips carrying the weight; the NEAR leg is bent and lifted, passing forward",
            "The free fist hangs at the side"),
}
WALK_LEGS = ("The two legs are told apart by WHERE THEY JOIN THE BODY, not by colour. The NEAR leg is the one nearer the viewer: its thigh starts at the FRONT of the pelvis and is drawn OVER the far thigh where they cross. "
             "The FAR leg is on the other side of the body: its thigh starts at the BACK of the pelvis and is partly HIDDEN behind the near thigh. When a leg changes from front to back between figures, the HIP JOINS change too: "
             "the thigh that crosses in front of the other one changes. Both legs keep the hero's normal colours with the light from the upper left in every figure; the far leg may be one small step of shade cooler, the same in all four figures. "
             "Never draw one leg much darker than the other, and never show a leg swap only by changing colours: move the legs. The skeleton image shows each figure's joints: copy its hip, knee and ankle positions.")
WALK_HEM = ("THE HEM: in all four figures the hem of the tunic, coat, pelt, cloak or robe stops ABOVE the hip join, so the line where each thigh leaves the body is drawn and can be followed. "
            "A long garment is swept back or parted at the front; it never covers the hips or the thighs.")
# a class with `long_garment` on its card (2026-12-22: stride frames redrew a robe as a hip-length coat over trousers, which WALK_HEM asked for)
WALK_LONG = ("THE LENGTH OF {NAME}: in all four figures {name} is exactly as long as on `sheetA_bare.png` (my hero in this view): it reaches {reaches}. A step does not shorten it: it is never drawn "
             "hip-length, never as a short coat or jacket over trousers, and never lifted or cut away to show the thighs. {legs}. The stride is read from the feet and from the part of the legs that is in view; "
             "the hem may sway a little with the step, the same length in every figure. Where a line above speaks of a hip join, a thigh or a knee that {name} covers, {name} is drawn over it: its length comes first.")
WALK_LONG_FIG = " {Name} reaches {reaches} in this frame too, as on `sheetA_bare.png`; {legs_lc}."
WALK_ARMS = ("ARMS: the hero has exactly TWO arms in every figure, no more: the ROD ARM (its hand holding the rod) and the FREE ARM (ending in the empty fist). "
             "Each arm comes out of its own shoulder and is one unbroken limb: upper arm, elbow, forearm, fist. The rod arm does not swing with the legs: its fist stays at the same height in all four figures. "
             "The free arm swings from its shoulder like a pendulum: when its fist is FORWARD there is NO arm or fist at the back or at the hip; when its fist is BACK there is NO fist in front of the body. Never draw a second free fist.")
WALK_ARMS_PROP = ("ARMS: the hero has exactly TWO arms in every figure, no more: the ROD ARM (its hand holding the rod) and the arm that carries {name}. "
                  "Each arm comes out of its own shoulder and is one unbroken limb: upper arm, elbow, forearm, hand. The rod arm does not swing with the legs: its fist stays at the same height in all four figures. {walk}")
WALK_ARMS_DUAL = ("ARMS: the hero has exactly TWO arms in every figure, no more, and each hand holds a rod. Each arm comes out of its own shoulder and is one unbroken limb: upper arm, elbow, forearm, fist. "
                  "Neither arm swings with the legs: each fist stays at the same height in all four figures.")
WALK_ARMS_FLOAT = ("ARMS: the hero has exactly TWO arms in every figure, no more, and both hands are OPEN and empty. Each arm comes out of its own shoulder and is one unbroken limb: upper arm, elbow, forearm, hand. "
                   "Neither arm swings with the legs: both hands stay held forward at the same height in all four figures, and the rod hovers just ahead of them, touched by nothing.")
WALK_ARMS_MOUNT = ("ARMS: the hero has exactly TWO arms in every figure, no more: the WEAPON ARM, with the rod lying along the top of its forearm, and the FREE ARM (ending in an empty fist). "
                   "Each arm comes out of its own shoulder and is one unbroken limb: upper arm, elbow, forearm, fist. The weapon arm does not swing with the legs: it stays bent at the elbow, "
                   "its forearm level at the same height and the same angle in all four figures, its hand a closed fist with NO fingers round the rod. "
                   "The free arm swings from its shoulder like a pendulum: when its fist is FORWARD there is NO arm or fist at the back or at the hip; when its fist is BACK there is NO fist in front of the body. Never draw a second free fist.")
# the walk of a class with no rest rod: no hand holds a rod. One carried prop takes the rod arm's part (held still, the
# other arm swings); two leave no arm to swing; with none the far fist is carried still, as the pose model shows it
WALK_BARE_PROP = "No hand holds a rod or a weapon. {walk} The other hand holds nothing: a closed fist that swings opposite to the legs."
WALK_BARE_PROPS = "No hand holds a rod or a weapon, and neither arm swings with the legs. {walk}"
WALK_BARE_NONE = ("No hand holds a rod or a weapon: both hands are empty closed fists. The fist of the arm farther from the viewer is carried still, low in front of the hip, at the same height in all four figures; "
                  "the other arm is the free arm, and it swings opposite to the legs.")
WALK_ARMS_BARE_PROP = ("ARMS: the hero has exactly TWO arms in every figure, no more: the arm that carries {name} and the FREE ARM (ending in the empty fist). "
                       "Each arm comes out of its own shoulder and is one unbroken limb: upper arm, elbow, forearm, hand. The arm that carries {name} does not swing with the legs: its hand stays at the same height in all four figures. "
                       "The free arm swings from its shoulder like a pendulum: when its fist is FORWARD there is NO arm or fist at the back or at the hip; when its fist is BACK there is NO fist in front of the body. Never draw a second free fist.")
WALK_ARMS_BARE_PROPS = ("ARMS: the hero has exactly TWO arms in every figure, no more, and each hand carries something: {name}. "
                        "Each arm comes out of its own shoulder and is one unbroken limb: upper arm, elbow, forearm, hand. Neither arm swings with the legs: each hand stays at the same height in all four figures.")
WALK_ARMS_BARE_NONE = ("ARMS: the hero has exactly TWO arms in every figure, no more: the STILL ARM (the arm farther from the viewer, its empty fist low in front of the hip) and the FREE ARM (ending in the other empty fist). "
                       "Each arm comes out of its own shoulder and is one unbroken limb: upper arm, elbow, forearm, fist. The still arm does not swing with the legs: its fist stays at the same height in all four figures. "
                       "The free arm swings from its shoulder like a pendulum: when its fist is FORWARD there is NO arm or fist at the back or at the hip; when its fist is BACK there is NO fist in front of the body. Never draw a third fist.")
_CHECK_LEGS = ("CHECK BEFORE YOU FINISH, by the skeleton, not by colour: in CONTACT 1 the near thigh angles FORWARD from the hip, in CONTACT 2 it angles BACK; in PASS 1 the near leg carries the weight, in PASS 2 the far leg does. "
               "Both legs are lit normally in every figure. ")
_CHECK_COPIES = ("The two left figures must NOT be copies of each other, and the two right figures must NOT be copies of each other: all four poses are different drawings. ")
_CHECK_CLEAR = "The whole rod stays CLEAR of the legs in every figure: it never crosses, passes behind or goes through a thigh, knee or boot."
WALK_CHECK = (_CHECK_LEGS + "The free fist is ahead of the body in CONTACT 1 and behind the hip in CONTACT 2. " + _CHECK_COPIES
              + "Count the arms in each figure: two shoulders, two arms, two hands (one on the rod, one empty fist). " + _CHECK_CLEAR)
WALK_CHECK_PROP = _CHECK_LEGS + _CHECK_COPIES + "Count the arms in each figure: two shoulders, two arms, two hands (one on the rod, one on {name}). " + _CHECK_CLEAR
WALK_CHECK_FLOAT = _CHECK_LEGS + _CHECK_COPIES + "Count the arms in each figure: two shoulders, two arms, two open hands, and no hand on the rod. " + _CHECK_CLEAR
WALK_CHECK_MOUNT = (_CHECK_LEGS + "The free fist is ahead of the body in CONTACT 1 and behind the hip in CONTACT 2. " + _CHECK_COPIES
                    + "Count the arms in each figure: two shoulders, two arms, two closed fists; the rod lies on the weapon forearm, it is in no hand and never in the air. " + _CHECK_CLEAR)
WALK_CHECK_DUAL = _CHECK_LEGS + _CHECK_COPIES + "Count the arms in each figure: two shoulders, two arms, two hands, one rod in each. " + _CHECK_CLEAR.replace("The whole rod stays", "Each rod stays")

_NO_ROD = "No figure holds a rod: there is no pure green and no pure cyan in the image."
WALK_CHECK_BARE_PROP = (_CHECK_LEGS + "The free fist is ahead of the body in CONTACT 1 and behind the hip in CONTACT 2. " + _CHECK_COPIES
                        + "Count the arms in each figure: two shoulders, two arms, two hands (one on {name}, one empty fist). " + _NO_ROD)
WALK_CHECK_BARE_PROPS = _CHECK_LEGS + _CHECK_COPIES + "Count the arms in each figure: two shoulders, two arms, two hands, each carrying its own thing ({name}). " + _NO_ROD
WALK_CHECK_BARE_NONE = (_CHECK_LEGS + "The free fist is ahead of the body in CONTACT 1 and behind the hip in CONTACT 2. " + _CHECK_COPIES
                        + "Count the arms in each figure: two shoulders, two arms, two empty closed fists. " + _NO_ROD)

# the proven no-weapon copy text (the bare round of pass HW, D-HW44), with "rod" for "weapon"; {src} is the image named
BARE = """Make a copy of {src} with ONE change only: every figure is now empty-handed. This copy is a base layer for my game: the weapon is drawn over it later by code.

Remove every rod completely: the whole green shaft and its cyan tip{second}, in every figure. Nothing of it may remain: no rod-coloured pixel, no ring, bar, stub, nub, dark line or shadow above, below, beside or inside a hand. A rod lying on the ground is removed too.

Each hand that held the rod stays exactly where it is, in the same pose, as a complete, solid closed fist in the same skin or glove colour with the same dark outline, the same size as that figure's other fist. Do not move the arms. A hand that held no rod stays exactly as it is: an open casting hand stays open, and a hand holding a small bottle keeps the bottle.

Wherever the rod passed in front of the figure (the face, hair, hat, chest, arm, leg, coat or robe), draw the part of the figure that was hidden behind it, in the same style and colours, so the figure is complete and nothing dark or blank is left where the rod was. Take special care with any figure that held the rod across its face or chest: its face must be fully drawn.

Change nothing else, pixel for pixel: the same figures in the same places and sizes, the same poses, the same colours, the same flat pure magenta (#FF00FF) background, no text or lines."""
BARE_ITEM = "the hand that holds the small potion bottle keeps it exactly as drawn: the bottle stays RED and FULL, in the same hand, at the same place; it is not removed, emptied or turned grey."
BARE_CAST = "an open casting hand stays OPEN with its fingers spread, exactly as drawn: it is never closed into a fist. Only a hand that held the rod becomes a closed fist."
