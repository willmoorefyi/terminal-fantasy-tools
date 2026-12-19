"""The pose words of prompt.py: one body line per key (no screen sides: the hand and the rod's line come from the pose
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
 "SLASH_WIND": "WIND-UP: legs wide in a firm stance, knees slightly bent; the rod arm raised high and back beside the head",
 "SLASH_STRIKE": "STRIKE: a deep lunge, the front knee bent over its boot, the back leg stretched, the body leaning forward; the rod arm swung down and forward",
 "SLASH_FOLLOW": "FOLLOW-THROUGH: a low crouched stance, both knees bent, feet apart; the cut finished, the rod fist low; the rod is still in the same hand",
 "HEAVY_RAISE": "RAISE: a wide stance; both arms lifted high, the rod raised up and back in BOTH hands",
 "HEAVY_STRIKE": "SMASH: a deep lunge, the front knee bent, the back leg stretched far back, the body leaning forward and down, both arms swung down in front, the rod in BOTH hands striking toward the ground ahead",
 "HEAVY_FOLLOW": "IMPACT: dropped onto one knee, the other foot planted ahead; both fists low in front of the waist on the rod, its tip resting near the ground ahead",
 "THRUST_DRAW": "GUARD: a fencing stance, knees bent; the rod fist drawn back at the waist, the rod level",
 "THRUST_LUNGE": "LUNGE: a full lunge, the front knee deeply bent over its boot, the back leg stretched straight back; the rod arm fully extended, the rod level. Keep the whole figure and rod inside its own third of the image",
 "THRUST_RECOVER": "RECOVER: back up into the fencing stance, knees bent, the rod arm bent with the fist before the chest, the rod level",
 "PUNCH_CHAMBER": "CHAMBER: a fighting stance, knees bent; one fist pulled back to the hip, the other up guarding the chin. NO rod: both hands are closed fists",
 "PUNCH_JAB": "JAB: a forward lunge; the leading arm thrown fully straight out to the left at shoulder height, its fist closed and clear of the body. NO rod: both hands are closed fists",
 "PUNCH_RECOVER": "RECOVER: stepping back, both fists up in guard at chest height, the weight shifted back. NO rod: both hands are closed fists",
 "FLAIL_WIND": "WIND: a wide stance; the rod fist raised high beside the head, the free fist guarding the chest",
 "FLAIL_WHIRL": "WHIRL: stepping in, the rod arm out in front at shoulder height",
 "FLAIL_SNAP": "SNAP: a deep lunge, the rod arm fully extended to the left, the rod level",
}
ROW_NAME = {"slash": "a one-handed SLASH", "heavy": "a two-handed HEAVY SMASH", "thrust": "a THRUST",
            "punch": "an UNARMED PUNCH (no rod)", "flail": "a NUNCHAKU swing (the rod is the one stick held in the fist; draw no chain and no second stick)"}
WALK_NAMES = {"WALK_A": "CONTACT 1", "WALK_B": "PASS 1", "WALK_C": "CONTACT 2", "WALK_D": "PASS 2"}
WALK = {
 "WALK_A": "the NEAR leg is stepped FORWARD (to the left), straight, its heel just touching the ground; the FAR leg is stretched BACK (to the right), only its toe on the ground. The free arm swings FORWARD: its empty fist is in front of the stomach. Widest stance of the cycle",
 "WALK_B": "the NEAR leg is straight down under the hips, its whole boot flat, carrying the weight; the FAR leg is bent at the knee and lifted, its boot off the ground, passing beside the near ankle on its way forward. The free fist hangs straight down at the side. The body is 1-2 pixels higher than in CONTACT 1. Narrowest stance of the cycle",
 "WALK_C": "the opposite of CONTACT 1: now the FAR leg is stepped FORWARD with its heel down, its thigh still partly behind the near thigh at the hip, and the NEAR leg is stretched BACK on its toe, its thigh drawn over the far one and angled back. The free arm swings BACK: its empty fist is behind the hip",
 "WALK_D": "the opposite of PASS 1: the FAR leg is straight down under the hips carrying the weight; the NEAR leg is bent and lifted, passing forward. The free fist hangs at the side",
}
WALK_LEGS = ("The two legs are told apart by WHERE THEY JOIN THE BODY, not by colour. The NEAR leg is the one nearer the viewer: its thigh starts at the FRONT of the pelvis and is drawn OVER the far thigh where they cross. "
             "The FAR leg is on the other side of the body: its thigh starts at the BACK of the pelvis and is partly HIDDEN behind the near thigh. When a leg changes from front to back between figures, the HIP JOINS change too: "
             "the thigh that crosses in front of the other one changes. Both legs keep the hero's normal colours with the light from the upper left in every figure; the far leg may be one small step of shade cooler, the same in all four figures. "
             "Never draw one leg much darker than the other, and never show a leg swap only by changing colours: move the legs. The skeleton image shows each figure's joints: copy its hip, knee and ankle positions.")
WALK_HEM = ("THE HEM: in all four figures the hem of the tunic, coat, pelt, cloak or robe stops ABOVE the hip join, so the line where each thigh leaves the body is drawn and can be followed. "
            "A long garment is swept back or parted at the front; it never covers the hips or the thighs.")
WALK_ARMS = ("ARMS: the hero has exactly TWO arms in every figure, no more: the ROD ARM (its hand holding the rod) and the FREE ARM (ending in the empty fist). "
             "Each arm comes out of its own shoulder and is one unbroken limb: upper arm, elbow, forearm, fist. The rod arm does not swing with the legs: its fist stays at the same height in all four figures. "
             "The free arm swings from its shoulder like a pendulum: when its fist is FORWARD there is NO arm or fist at the back or at the hip; when its fist is BACK there is NO fist in front of the body. Never draw a second free fist.")
WALK_CHECK = ("CHECK BEFORE YOU FINISH, by the skeleton, not by colour: in CONTACT 1 the near thigh angles FORWARD from the hip, in CONTACT 2 it angles BACK; in PASS 1 the near leg carries the weight, in PASS 2 the far leg does. "
              "Both legs are lit normally in every figure. The free fist is ahead of the body in CONTACT 1 and behind the hip in CONTACT 2. The two left figures must NOT be copies of each other, and the two right figures must NOT be copies of each other: all four poses are different drawings. "
              "Count the arms in each figure: two shoulders, two arms, two hands (one on the rod, one empty fist). The whole rod stays CLEAR of the legs in every figure: it never crosses, passes behind or goes through a thigh, knee or boot.")

# the proven no-weapon copy text (the bare round of pass HW, D-HW44), with "rod" for "weapon"; {src} is the image named
BARE = """Make a copy of {src} with ONE change only: every figure is now empty-handed. This copy is a base layer for my game: the weapon is drawn over it later by code.

Remove every rod completely: the whole green shaft and its cyan tip, in every figure. Nothing of it may remain: no green or cyan pixel, no ring, bar, stub, nub, dark line or shadow above, below, beside or inside a hand. A rod lying on the ground is removed too.

Each hand that held the rod stays exactly where it is, in the same pose, as a complete, solid closed fist in the same skin or glove colour with the same dark outline, the same size as that figure's other fist. Do not move the arms. A hand that held no rod stays exactly as it is: an open casting hand stays open, and a hand holding a small bottle keeps the bottle.

Wherever the rod passed in front of the figure (the face, hair, hat, chest, arm, leg, coat or robe), draw the part of the figure that was hidden behind it, in the same style and colours, so the figure is complete and nothing dark or blank is left where the rod was. Take special care with any figure that held the rod across its face or chest: its face must be fully drawn.

Change nothing else, pixel for pixel: the same figures in the same places and sizes, the same poses, the same colours, the same flat pure magenta (#FF00FF) background, no text or lines."""
BARE_ITEM = "the hand that holds the small potion bottle keeps it exactly as drawn: the bottle stays RED and FULL, in the same hand, at the same place; it is not removed, emptied or turned grey."
BARE_CAST = "an open casting hand stays OPEN with its fingers spread, exactly as drawn: it is never closed into a fist. Only a hand that held the rod becomes a closed fist."
