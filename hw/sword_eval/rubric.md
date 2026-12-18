# Rubric: judging sword-holding battle sprites

You are checking pixel-art frames of one hero from a turn-based RPG battle. The hero holds a sword. Your job is to
say, frame by frame, whether the sword is drawn in a way a player would accept. You need no other knowledge of the
game. Follow this file exactly.

## What you were given

- A **packet folder**. Read only the files inside it, and this rubric. Do not list or open any other folder.
- An **evaluator name** and an **output file path**. Write your answers there, and nowhere inside the packet folder.

The packet folder holds:

- `packet.json`: for each frame id (`f01`, `f02`, ...) one sentence saying what the hero is DOING in that frame
  (`action`) and which animation(s) the frame belongs to; under `strips`, each animation's frame ids in playback
  order; and the packet's name (`packet`).
- `fNN.png`, one per frame id. Two pictures side by side of the same frame, enlarged (each small square is one
  pixel of the sprite):
  - LEFT: the hero alone, without the sword.
  - RIGHT: the hero as the player sees it, with the sword.
- `s_<animation>.png`, one per animation: its frames with the sword, left to right and then row by row, in playback
  order, each tile captioned with its frame id. A frame id can appear more than once in a strip.

In every picture the background is magenta and the thin cyan line is the ground the hero stands on. The enemies
are off-screen to the LEFT; the hero faces left unless the action says otherwise. Some frame pictures are enlarged
a little less than others; that means nothing.

## Rules

1. Open and look at EVERY image in the packet: every `fNN.png` and every `s_*.png`. Do not skip or sample.
2. Judge only what is drawn. Do not assume what the artist intended, and do not excuse a problem because another
   frame is fine.
3. Be strict. An unknown share of the frames are deliberately wrong. Passing a wrong frame is a worse mistake than
   failing a doubtful one, but every `no` needs a reason you can point to in the picture.
4. Judge each frame on its own first (all frames), then the strips.
5. The ground is solid. A sword tip that touches the cyan line or dips at most 2 pixel squares under it is fine; a
   sword that goes 3 or more pixel squares below the line is wrong (answer `no` to Q3). The knocked-out frame is the
   only exception (see below).
6. Do not try to guess which frames are the deliberately wrong ones from anything other than the drawing.

## Per frame

First **describe** what you see in the RIGHT picture, in at most 25 words: which hand the sword is in (the hand
nearer the left edge, the hand nearer the right edge, both, or "none"), where the blade points (up, down, left,
right or between), and what overlaps what.

Then answer each question `yes`, `no` or `unclear`. Give a short reason whenever the answer is not `yes`.

- **Q1 held.** The hilt sits in a hand that is drawn closed in a way that could grip it. Not floating in the air,
  not pasted over an open hand, an arm or the body, not beside the hand.
- **Q2 wrist.** The direction of the blade is physically possible for that hand, wrist and forearm as drawn. Find
  the forearm of the sword hand (elbow to fist) first. A sword is held with the blade leaving the thumb side of the
  fist; it cannot fold back over its own forearm.
- **Q3 action.** The sword's position and direction make sense for the action in `packet.json`, with the enemy to
  the left (and rule 5: not through the ground). A sword is swung as an extension of the arm. When the action is
  the moment a cut or thrust LANDS, the blade must reach toward the enemy: it points left (between up-left and
  down-left) and roughly continues the line of the sword arm. A blade that hangs straight down, or nearly so, from
  an outstretched fist at the moment of impact is `no`, however well it is gripped. In a wind-up the blade is
  drawn up or back; in a follow-through it is low after passing the enemy. If you would call the pose odd or
  unnatural for the action, answer `no`, not `unclear`.
- **Q4 depth.** The overlaps are right: the gripping fingers over the hilt; the blade in front of or behind the
  body, head, shield and other arm as the pose implies. The sword is one rigid object that starts in the gripping
  hand, so it lies at that hand's depth: when the gripping hand is drawn in front of a leg, the torso or the other
  arm, the hilt and the blade next to it must be in front of that part too. A sword whose hand is in front of a
  limb while its guard or blade passes behind that same limb (so the limb looks see-through, or the blade seems to
  come out of the body) is `no`. So is a hilt drawn on top of the fingers that should wrap it.
- **Using `unclear`.** `unclear` is only for when there are too few pixels to tell. If you can point to a concrete
  inconsistency in the picture, the answer is `no`.
- **Q5 visible.** The sword is clearly visible: not a sliver, not mostly hidden, not missing.
- **Q6 art.** The hero drawing itself is sound, judged mainly on the LEFT picture. Check each of these in turn:
  (a) trace every limb from the body to its end: each arm reaches its hand and each leg reaches its foot as solid
  drawing. A wedge, slot or notch of magenta that cuts into a limb, leaves a shin, thigh or forearm missing or
  thinner than a few pixels, or separates a foot or hand from the rest, is `no`, even when the gap is open to the
  background and not an enclosed hole; (b) no enclosed magenta holes inside the figure; (c) no facial feature
  missing that the hero has in the other frames of this packet (eyes especially); (d) no leftover weapon-like
  fragment (a stub, stick, hilt or blade piece at or near a hand) and no stray pixels. For (d) only, judge the
  RIGHT picture: a fragment that still shows when the sword is drawn (for example something sticking out of the
  other side of the fist, or out of the empty hand) is `no`; a fragment that the drawn sword covers completely is
  not a defect here, mention it in the reason and leave the answer `yes`; (e) no part re-shaded or
  restyled compared with the other frames.

Then give the frame a **verdict** and a one-sentence **reason**:

- `FAIL`: any of Q1 to Q6 is `no`.
- `MINOR`: no `no`, but something is `unclear`, or there is a small cosmetic flaw a player would not notice in
  motion.
- `PASS`: all six are `yes` and you saw nothing wrong.

**The knocked-out frame** (the action says the hero is knocked out and the sword is dropped): the sword is meant to
lie on the ground, not in a hand. For this frame only, Q1 is `yes` when the sword rests on the ground near the
hero (not in a hand, not hovering, not standing on end), and Q2 is `yes` when it lies flat. Q3 to Q6 as usual.

## Per strip

Look at each `s_<animation>.png` as a sequence, tile to tile, including from the last tile back to the first
(animations loop or return to the idle stance).

- **Q7 continuity.** The sword moves along a believable path: no jump to another place, no change of hand, no
  flicker between in front of the body and behind it, no tile where it vanishes. One exception, by design: a strip
  may begin (and end) with the idle stance, and the sword may be in the other hand in the idle stance than in the
  animation's own tiles (for example the free hand casts a spell). Do not fail that change; judge hand changes only
  among the animation's own tiles.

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
