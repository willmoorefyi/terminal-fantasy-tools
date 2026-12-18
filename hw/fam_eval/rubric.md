[[#]] TEMPLATE of the family judge rubric. Never hand this file to a judge: render it per family with
[[#]]   python3 -I -B rubric.py --family <family> --out <file>      (packets.py writes <out>/rubric_<family>.md itself)
[[#]] It is tools/rubric.md (the frozen sword rubric, revision 4) with its sword-specific lines generalised as
[[#]] handoff/oracle-families.md section 5 quotes them; every standard, number and the JSON schema are kept.
[[#]] Syntax: `[[only a b]]` ... `[[end]]` keeps the lines for families a and b only, `[[not a b]]` ... `[[end]]` for
[[#]] every other family; `[[#]]` lines are dropped. Placeholders: {w} the weapon noun, {part} what the hand grips,
[[#]] {Part} the same capitalised, {far} the far end's name. `rubric.py --selftest` checks every family renders with
[[#]] no marker or placeholder left, and that the `sword` render differs from tools/rubric.md only in the listed lines.
# Rubric: judging {w}-holding battle sprites

You are checking pixel-art frames of one hero from a turn-based RPG battle. The hero holds a {w}. Read "This weapon"
first. Your job is to say, frame by frame, whether the {w} is drawn in a way a player would accept. You need no other
knowledge of the game. Follow this file exactly.

## What you were given

- A **packet folder**. Read only the files inside it, and this rubric. Do not list or open any other folder.
- An **evaluator name** and an **output file path**. Write your answers there, and nowhere inside the packet folder.

The packet folder holds:

- `packet.json`: under `weapon`, one sentence saying what this {w} looks like; for each frame id (`f01`, `f02`, ...)
  one sentence saying what the hero is DOING in that frame (`action`) and which animation(s) the frame belongs to;
  under `strips`, each animation's frame ids in playback order; and the packet's name (`packet`).
- `fNN.png`, one per frame id. Two pictures side by side of the same frame, enlarged (each small square is one
  pixel of the sprite):
  - LEFT: the hero alone, without the {w}.
  - RIGHT: the hero as the player sees it, with the {w}.
- `s_<animation>.png`, one per animation: its frames with the {w}, left to right and then row by row, in playback
  order, each tile captioned with its frame id. A frame id can appear more than once in a strip.

In every picture the background is magenta and the thin cyan line is the ground the hero stands on. The enemies
are off-screen to the LEFT; the hero faces left unless the action says otherwise. Some frame pictures are enlarged
a little less than others; that means nothing.

## This weapon

Read the `weapon` sentence of `packet.json` now: it says which end of this {w} is which.

[[only hammer axe]]
- **What the hand grips.** The lower haft: the bare end, away from the head. A hand closes round the haft there in
  every frame; a little of the bare end may stick out behind the fist. The hand never slides up to the head.
- **The far end is the head.** It leaves the fist on the thumb side.
- **Two hands.** In the big swing both fists can be on the haft. The haft then runs through both fists, the second
  fist between the first one and the head.
- **What must show.** The head, and the haft from the outer fist outward.
[[end]]
[[only great_sword]]
- **What the hand grips.** The handle, behind the cross-guard (the hilt).
- **The far end is the blade.** It leaves the fist on the thumb side.
- **Two hands.** In the big swing both fists can be on the long handle, one above the other.
- **What must show.** The blade, from the outer fist outward.
[[end]]
[[only rapier sword katana]]
- **What the hand grips.** The handle, behind the guard (the hilt).
- **The far end is the blade.** It leaves the fist on the thumb side.
- **What must show.** The blade, from the fist outward.
[[end]]
[[only knife]]
- **What the hand grips.** The handle. The knife is small: a fist hides the whole handle, and about 8 pixel squares
  of blade show beyond it.
- **The far end is the blade.** It comes straight out of the fist on the thumb side.
- **What must show.** The blade, starting right at the fist with no gap between fist and blade.
[[end]]
[[only claw]]
- **How it is worn.** A claw is worn on a fist, not held in the fingers: its leather base sits on the fist and the
  metal tines stick out past the knuckles.
- **The far end is the tines.** In every frame they continue the line of the forearm of the fist that wears them.
- **What must show.** The tines.
[[end]]
[[only staff]]
- **A staff is one long pole, held in one of two ways.**
  - STANDING: when the hero stands in the idle stance or kneels, the staff stands upright with its foot on the cyan
    ground line and a hand on the pole below the head.
  - CARRIED: in every other frame a fist grips the pole near its middle, with about as much pole on one side of the
    fist as on the other, and the pole turns about that fist.
- **The far end is the head; the other end is the foot.** The same end stays the head in every frame.
- **A pole crosses the palm.** It never lies along the forearm of the hand that grips it.
- **What must show.** Pole on BOTH sides of the gripping hand, reading as a long pole, not a short stick. Only in
  the defending frame and the off-hand strike may one side be hidden.
[[end]]
[[only nunchaku]]
- **What the hand grips.** One of the two handles, in a fist, in every frame. The other handle is free on the chain.
- **It is drawn in a few fixed shapes.** At rest both handles hang folded together below the fist. In the wind-up
  the free handle is swung up and back. In the whirl the free handle circles below and beside the fist (the game
  alternates two pictures). At impact the chain is pulled straight and the free handle is out toward the enemy.
- **What must show.** Most of the nunchaku: the held handle coming out of the fist, the chain and the free handle.
[[end]]

## Rules

1. Open and look at EVERY image in the packet: every `fNN.png` and every `s_*.png`. Do not skip or sample.
2. Judge only what is drawn. Do not assume what the artist intended, and do not excuse a problem because another
   frame is fine.
3. Be strict. An unknown share of the frames are deliberately wrong. Passing a wrong frame is a worse mistake than
   failing a doubtful one, but every `no` needs a reason you can point to in the picture.
4. Judge each frame on its own first (all frames), then the strips.
5. The ground is solid. Any part of the {w} that touches the cyan line or dips at most 2 pixel squares under it is
   fine; 3 or more is wrong (answer `no` to Q3). The knocked-out frame is the only exception (see below).
[[only staff]]
   A staff standing upright with its foot on the line is correct when the hero stands or kneels.
[[end]]
6. Do not try to guess which frames are the deliberately wrong ones from anything other than the drawing.

## Per frame

[[not staff claw nunchaku]]
First **describe** what you see in the RIGHT picture, in at most 25 words: which hand the {w} is in (the hand
nearer the left edge, the hand nearer the right edge, both, or "none"), where the {far} points (up, down, left,
right or between), and what overlaps what.
[[end]]
[[only staff]]
First **describe** what you see in the RIGHT picture, in at most 25 words: which hand the staff is in (the hand
nearer the left edge, the hand nearer the right edge, both, or "none"), where on the pole that hand is, where the
head points (up, down, left, right or between), and what overlaps what.
[[end]]
[[only claw]]
First **describe** what you see in the RIGHT picture, in at most 25 words: which fist the claw is on (the hand
nearer the left edge, the hand nearer the right edge, or "none"), where the tines point (up, down, left, right or
between), and what overlaps what.
[[end]]
[[only nunchaku]]
First **describe** what you see in the RIGHT picture, in at most 25 words: which hand holds a handle (the hand
nearer the left edge, the hand nearer the right edge, both, or "none"), where the free handle is, and what overlaps
what.
[[end]]

Then answer each question `yes`, `no` or `unclear`. Give a short reason whenever the answer is not `yes`.

- **Q1 held.** The {part} sits in a hand that is drawn closed in a way that could grip it. Not floating in the air,
  not pasted over an open hand, an arm or the body, not beside the hand.
[[only hammer axe]]
  A hand at or just under the head is `no`.
[[end]]
[[only staff]]
  A hand resting on a staff that stands on the ground counts as holding it.
[[end]]
[[only claw]]
  The claw sits on the fist, not beside it or on the forearm.
[[end]]
- **Q2 wrist.** The direction of the {w} is physically possible for that hand, wrist and forearm as drawn. Find
  the forearm of the {w} hand (elbow to fist) first.
[[not staff claw nunchaku]]
  A {w} is held with its far end (the {far}) leaving the thumb side of the fist; it cannot fold back over its own
  forearm.
[[end]]
[[only staff]]
  A pole crosses the palm; it cannot lie along the forearm of the hand that grips it.
[[end]]
[[only claw]]
  The tines continue the line of the forearm.
[[end]]
[[only nunchaku]]
  One handle is in the fist; the other hangs or swings from the chain.
[[end]]
- **Q3 action.** The {w}'s position and direction make sense for the action in `packet.json`, with the enemy to
  the left (and rule 5: not through the ground).
[[only sword katana great_sword]]
  A {w} is swung as an extension of the arm. When the action is the moment a cut or thrust LANDS, the blade must
  reach toward the enemy: it points left (between up-left and down-left) and roughly continues the line of the
  {w} arm. A blade that hangs straight down, or nearly so, from an outstretched fist at the moment of impact is
  `no`, however well it is gripped. In a wind-up the blade is drawn up or back; in a follow-through it is low after
  passing the enemy.
[[end]]
[[only rapier knife]]
  A {w} is used as an extension of the arm. When the action is the moment a cut or thrust LANDS, the blade must
  reach toward the enemy: it points left (between up-left and down-left) and roughly continues the line of the
  {w} arm. A blade that hangs straight down, or nearly so, from an outstretched fist at the moment of impact is
  `no`, however well it is gripped. In the wind-up of a stab the hand is drawn back and the blade may already point
  toward the enemy; after the stab the blade is pulled back, still pointing forward.
[[end]]
[[only claw]]
  A claw is used as an extension of the arm. When the action is the moment the punch LANDS, the tines must reach
  toward the enemy: they point left (between up-left and down-left) and continue the line of the punching arm.
  Tines that hang straight down, or nearly so, from an outstretched fist at the moment of impact are `no`. In the
  wind-up the fist is pulled back; after the punch it is pulled back again.
[[end]]
[[only hammer axe]]
  When the blow LANDS the head must be on the enemy's side of the hands (left), at or below hand height; a head
  still up behind the hero at impact is `no`. In the wind-up the head is high; in the follow-through it is low or on
  the ground in front.
[[end]]
[[only staff]]
  At impact the leading end reaches toward the enemy (left, level or downward); at rest the staff stands upright on
  the ground. When the hero stands in the idle stance or kneels with the staff upright beside the body, its foot
  rests on the cyan line: an upright staff whose foot hangs 4 or more pixel squares above the line in those frames
  is `no`.
[[end]]
[[only nunchaku]]
  At impact the free handle is out toward the enemy with the chain straight.
[[end]]
  If you would call the pose odd or unnatural for the action, answer `no`, not `unclear`.
[[only claw]]
- **Q4 depth.** The overlaps are right: the claw on its fist; the tines in front of or behind the body, head,
  shield and other arm as the pose implies. The claw is one rigid object that starts on its fist, so it lies at
  that hand's depth: when that hand is drawn in front of a leg, the torso or the other arm, the claw must be in
  front of that part too. A claw whose hand is in front of a limb while its tines pass behind that same limb (so the
  limb looks see-through, or the tines seem to come out of the body) is `no`.
[[end]]
[[not nunchaku claw]]
- **Q4 depth.** The overlaps are right: the gripping fingers over the {part}; the {far} in front of or behind the
  body, head, shield and other arm as the pose implies. The {w} is one rigid object that starts in the gripping
  hand, so it lies at that hand's depth: when the gripping hand is drawn in front of a leg, the torso or the other
  arm, the {part} and the length of the {w} next to it must be in front of that part too. A {w} whose hand is in
  front of a limb while the {w} passes behind that same limb (so the limb looks see-through, or the {w} seems to
  come out of the body) is `no`. So is a {part} drawn on top of the fingers that should wrap it.
[[end]]
[[only nunchaku]]
- **Q4 depth.** The overlaps are right: the gripping fingers over the {part}; the chain and the free handle in front
  of or behind the body, head, shield and other arm as the pose implies. The held handle starts in the gripping
  hand, so it lies at that hand's depth: when the gripping hand is drawn in front of a leg, the torso or the other
  arm, the held handle must be in front of that part too. A nunchaku whose hand is in front of a limb while its
  held handle passes behind that same limb (so the limb looks see-through, or the handle seems to come out of the
  body) is `no`. So is a {part} drawn on top of the fingers that should wrap it.
[[end]]
[[only staff]]
  The pole shows on both sides of the gripping hand; a pole that ends at the hand is `no`.
[[end]]
- **Using `unclear`.** `unclear` is only for when there are too few pixels to tell. If you can point to a concrete
  inconsistency in the picture, the answer is `no`.
- **Q5 visible.** The {w} is clearly visible: not a sliver, not mostly hidden, not missing.
[[only hammer axe]]
  Its head is visible.
[[end]]
[[only staff]]
  It shows as a long pole, not a short stick.
[[end]]
- **Q6 art.** The hero drawing itself is sound, judged mainly on the LEFT picture. Check each of these in turn:
  (a) trace every limb from the body to its end: each arm reaches its hand and each leg reaches its foot as solid
  drawing. A wedge, slot or notch of magenta that cuts into a limb, leaves a shin, thigh or forearm missing or
  thinner than a few pixels, or separates a foot or hand from the rest, is `no`, even when the gap is open to the
  background and not an enclosed hole; (b) no enclosed magenta holes inside the figure; (c) no facial feature
  missing that the hero has in the other frames of this packet (eyes especially); (d) no leftover weapon-like
  fragment (a stub, stick, hilt or blade piece at or near a hand) and no stray pixels. For (d) only, judge the
  RIGHT picture: a fragment that still shows when the {w} is drawn (for example something sticking out of the
  other side of the fist, or out of the empty hand) is `no`; a fragment that the drawn {w} covers completely is
  not a defect here, mention it in the reason and leave the answer `yes`; (e) no part re-shaded or
  restyled compared with the other frames.

Then give the frame a **verdict** and a one-sentence **reason**:

- `FAIL`: any of Q1 to Q6 is `no`.
- `MINOR`: no `no`, but something is `unclear`, or there is a small cosmetic flaw a player would not notice in
  motion.
- `PASS`: all six are `yes` and you saw nothing wrong.

**The knocked-out frame** (the action says the hero is knocked out and the {w} is dropped): the {w} is meant to
lie on the ground, not in a hand. For this frame only, Q1 is `yes` when the {w} rests on the ground near the
hero (not in a hand, not hovering, not standing on end), and Q2 is `yes` when it lies flat. Q3 to Q6 as usual.

## Per strip

Look at each `s_<animation>.png` as a sequence, tile to tile, including from the last tile back to the first
(animations loop or return to the idle stance).

- **Q7 continuity.** The {w} moves along a believable path: no jump to another place, no change of hand, no
  flicker between in front of the body and behind it, no tile where it vanishes. One exception, by design: a strip
  may begin (and end) with the idle stance, and the {w} may be in the other hand in the idle stance than in the
  animation's own tiles (for example the free hand casts a spell). Do not fail that change; judge hand changes only
  among the animation's own tiles.
[[only staff]]
  The same end stays the head from tile to tile; the change between standing on the ground and being carried is
  not a jump.
[[end]]
[[only nunchaku]]
  The nunchaku is drawn in a few fixed shapes, so its free handle changes place from tile to tile; judge jumps by
  the hand and the held handle.
[[end]]

Answer `yes`, `no` or `unclear` with a short reason when not `yes`; give a verdict (`FAIL` for `no`, `MINOR` for
`unclear` or a small hitch, `PASS` otherwise), the frame ids where the problem shows (`ids`, empty when there is
none) and a one-sentence reason.

## Output

Write ONE JSON file at the output path you were given, in exactly this shape. Include every frame id and every
strip of `packet.json`. Use only the listed values. No comments, no extra keys.

```json
{
  "packet": "<the value of \"packet\" in packet.json>",
  "evaluator": "<the evaluator name you were given>",
  "frames": {
    "f01": {
      "describe": "<at most 25 words>",
      "q1_held": "yes", "q1_why": "",
      "q2_wrist": "no", "q2_why": "<short reason>",
      "q3_action": "yes", "q3_why": "",
      "q4_depth": "unclear", "q4_why": "<short reason>",
      "q5_visible": "yes", "q5_why": "",
      "q6_art": "yes", "q6_why": "",
      "verdict": "FAIL",
      "reason": "<one sentence>"
    }
  },
  "strips": {
    "idle": {
      "q7_continuity": "yes", "q7_why": "",
      "verdict": "PASS",
      "ids": [],
      "reason": "<one sentence>"
    }
  }
}
```

Allowed values: answers `yes` | `no` | `unclear`; verdicts `PASS` | `MINOR` | `FAIL`. A frame with any `no` must
have the verdict `FAIL`. When you are done, reply with the output path and the counts of PASS, MINOR and FAIL.
