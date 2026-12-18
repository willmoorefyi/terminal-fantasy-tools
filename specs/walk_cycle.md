# Walk-cycle spec: a 4-key battle walk that reads as walking (rev 8.1: rev 8, Momus OKAY round 4, calibrated 2026-12-16)

Rev 4 (archived in `specs/_retired/walk_cycle_rev4.md`, with its model and gate) passed its own gate and still failed the user's review: the drawn frames were the same picture with the light and dark legs swapped. Rev 5 replaced the method; Momus's rounds 1-3 (on revs 5-7) found holes in the gate on robed, hatted, staff-carrying heroes, fixed here. Files: this spec, `packs/walk_model.py` (the pose model, rewritten) and `packs/walk_check.py` (the gate, rewritten, with `--selftest`).

## What went wrong in rev 4 (the lessons this revision is built on)

1. **The pose model had two identical poses.** WALK A and WALK B were both contact poses in profile: two legs in a V, the colours swapped. In profile those two poses have the same silhouette, so even a perfect drawing of them looks like standing still. A walk needs frames whose silhouettes differ: the contact (legs apart, body low) and the passing pose (legs together, one knee lifted, body high).
2. **Only the legs moved.** No arm swing, no shoulder or hip turn, no bob, no robe swing.
3. **The gate measured the wrong property.** It tested which boot was darker, not whether the figure moved, so a near-copy passed.
4. **Nobody looked at the motion early.** The first animated preview was of the finished drawing. The mannequin itself was never played as a loop.
5. **The review judged the plan's logic, not its result.** Momus checked that the gate was sound against its own goal; the goal itself was wrong.
6. **Nobody said what to look for.** The user's review had no checklist.

## Goal and rulings

The battle walk is **four drawn keys** played in a loop: CONTACT 1, PASS 1, CONTACT 2, PASS 2. Played as a GIF, the figure must read as walking: legs stepping through, the body bobbing, the free arm and the robe swinging.

User rulings (2026-12-16):

- Four drawn keys per walk (no code-made in-betweens for the leg poses).
- Three-quarter view, the battle view: the figure faces screen-left and slightly toward the viewer, as every battle sprite does.
- Walk first. Run is later, by the same method, on its own sheet.
- Facing is free (the cutter mirrors). The weapon may change hands between sequences, never within one: all four walk keys hold it in the same hand.

**The walk carry (a proposal under the rulings above, shown to the user with the mannequin, W2 and the order of work).** A two-handed carry (the black mage's staff held across the body in both hands, as in every reference) makes arm swing impossible. In the walk the weapon is carried in **one hand**, the weapon hand: a staff or rod upright at the side, its foot off the ground, tip forward; a sword at the side or over the shoulder. The **free arm** swings. This is a change of hands between sequences (ready to walk), which the rulings allow; the user confirms it at the mannequin stop.

## Frame definitions (the standard walk cycle)

Near = the leg and arm nearer the viewer. For a screen-left 3/4 figure that is his left side. The weapon hand is the far (right) hand by default, so the near arm is the free arm and its swing is in plain view; `--weapon-hand near` swaps them for a class whose references hold the weapon in the near hand.

| Key | Legs | Body | Free arm, shoulders, robe |
|---|---|---|---|
| CONTACT 1 | near leg forward, heel down, knee almost straight; far leg back, heel up, toe on the ground | lowest | near (free) arm back, opposing its forward leg; shoulders turned against the hips; the hem pulled forward over the front shin and trailing behind the back leg |
| PASS 1 | near leg straight under the hips, foot flat; far leg lifted, knee bent forward, foot off the ground passing the near ankle | highest (2-3 native px above contact), feet still on the ground line | free arm at the side; shoulders square; the hem hanging, pushed forward by the lifted knee |
| CONTACT 2 | far leg forward, heel down; near leg back, toe on the ground | lowest | near (free) arm forward; shoulders turned the other way; hem as CONTACT 1 with the legs swapped |
| PASS 2 | far leg straight under the hips; near leg lifted, passing | highest | as PASS 1, with the leg roles swapped |

The weapon arm swings a little (about 10 degrees) and holds the weapon in the same hand in all four keys. The bob is the whole upper body moving up and down rigidly; the feet stay on the ground line (no hop).

Why this reads as walking where rev 4 did not: PASS differs from CONTACT in every silhouette band (feet together vs apart, one foot off the ground, the upper body higher), so the loop alternates two different outlines even where CONTACT 1 and CONTACT 2 look alike.

## The method (every future hero sheet, Gemini or ChatGPT)

### W1. A walk sheet of its own

Walk never shares a sheet with static poses. The **walk sheet** is 2 x 2 boxes: row 1 CONTACT 1, PASS 1; row 2 CONTACT 2, PASS 2 (reading order = play order). Box size and scale as the other sheets (`layout.json`: 276-px boxes, scale 3.45, feet row 76, ground line 262 px into the box). Run will get its own 2 x 2 sheet later.

**Anchors.** No identity anchor attached to a walk request may contain a walk or run frame (a shuffle would be copied). Use the hero image, the weapon reference and a static sheet (sheet 1). The one exception is W5's per-key edit, which re-poses an already passing key of the same sheet; the gate's copy test must pass on the assembled sheet.

### W2. Pose model: a 3/4-view mannequin from a 3D skeleton

`packs/walk_model.py OUT.png [--layout OUT.json] [--robe] [--hat] [--weapon staff|sword|none] [--weapon-hand far|near] [--gif OUT.gif] [--frames DIR]` builds a simple 3D skeleton (pelvis, spine, head, shoulders, elbows, hands, hips, knees, ankles, toes), poses it with the joint angles of the four keys above, and projects it with a fixed 3/4 camera and a slight look-down. It draws:

- limbs as capsules, depth-sorted, the near side light grey and the far side darker grey;
- a torso with depth (chest and back), the pelvis and shoulder lines as coloured bars so their counter-turn shows;
- a head with a large nose showing the facing;
- the weapon in the one-hand walk carry (W "walk carry"), in the weapon hand in all four keys;
- with `--robe`: a coat from the shoulders to the shins, pulled forward over the front shin at contact and pushed by the lifted knee at passing, with both boots (the lifted one too) showing below it;
- with `--hat`: a tall cone hat (about 38 % of the height), so the hat's own shape is visibly unchanged from frame to frame;
- the ground line; no shadow.

**Camera.** The default yaw is 40 degrees. At the mannequin stop the user is shown the dressed mannequin at 30, 40 and 50 degrees beside the class's approved READY key and picks the angle that matches it; the chosen yaw is written in the layout json and used for that class's model sheet. (An automatic fit on READY is not used: READY's crouch and raised arms skew any torso measure.)

Size: about 207 px tall in a box (a 60-px native hero at 3.45), feet on the ground line. Each box has a short plain-words note under it (W3). `--gif` writes the four boxes as a loop (magenta background, 250 ms a frame) and `--frames` the four box images; the layout json lists the boxes, the key names, the yaw and the measured mannequin values (head top, foot and hand positions).

### W3. Prompt wording

Each box's note says its pose in plain words, by body side and by picture, and never asks for the figure to be drawn "higher":

- "1. CONTACT: his LEFT leg (nearest the viewer) a full stride forward, heel down; his RIGHT leg behind, heel up, toe on the ground. Left arm swung back. Both feet on the ground line; legs apart, so his head and shoulders are lower than in boxes 2 and 4."
- "2. PASSING: standing on his straight LEFT leg, foot flat on the ground line; his RIGHT knee bent forward, right foot lifted off the ground, passing the left ankle. Left arm at his side. Because the standing leg is straight, his head and shoulders are higher than in boxes 1 and 3; his standing foot stays on the ground line."
- Boxes 3 and 4 the same with the legs and the free arm's direction swapped.

The request also says:

- **Four different poses.** "These are four different moments of one walking step. Every box is a different pose: copy the grey mannequin's pose in each box exactly, its legs, arms and body height. Do not reuse one drawing for another box."
- **The diagram.** "The grey mannequin is only a pose diagram: draw the character from images 1 to 3 in their own colours, at the same three-quarter angle as image 3."
- **The carry.** "While walking he holds the {WEAPON} in his {WEAPON_HAND} hand only, {CARRY} (not across his body in both hands), in all four boxes; his other arm swings freely."
- **Robes.** For a robed hero: "the coat swings with the legs; both boots show below the hem in every box, the lifted boot too."
- **Shading.** "His far leg, far boot and far arm are a little darker, in shadow, partly behind the body."
- **Nothing else.** "No shadow under him, no box lines, no ground line, no text or labels: only the character on the plain magenta background."

### W4. The weapon marker copy

In the same chat or job, right after the drawing, request: "Make a copy of image {DRAWN} with one change only: paint the whole {WEAPON} flat pure {MARK}. Change nothing else." `{MARK}` is green #00FF00, cyan or yellow, whichever is farthest from the class palette. It is the only way the gate tells the weapon from gloves and boots of the same colour (the black mage's staff, gloves and boots are one brown). The gate registers the marker copy to the drawn image: phase correlation on the non-marker pixels (the marker pixels and a 3 px ring round them left out), then the shift applied; the residual after registration must be at most 1 drawn px. Then the rev 4 checks: whole-figure IoU at least 0.85 against the drawn image with marker pixels counted as foreground, and at least 80 % of the marker pixels on the drawn figure. The marker must also be thin and long like the weapon: its largest component's length (the longest axis of its pixels) at least 0.7 x the weapon's expected length (from the layout json, which records the mannequin weapon's length for the class's weapon: staff about 0.66 U, rod or wand shorter), and no marker component that is compact (fill of its bounding box over 50 % and size over 1.5 % of the figure), which is a painted glove or hand. Any failure is a marker retry (2 per drawing), not a drawing failure. A hero with no weapon in the walk skips it.

### W5. Gate: does it move?

```
python3 -I packs/walk_check.py --drawn DRAWN [--weapon-marker MARKER --marker-colour HEX] [--json]
python3 -I packs/walk_check.py --assemble OUT.png --from SHEET:KEY ... (per-key edits, W6)
python3 -I packs/walk_check.py --selftest
```

`--weapon-marker` is required when the layout json names a weapon; without it the gate refuses to run (`WEAPON MARKER MISSING`).

1. **Clean-up, figures and facing.** Background is magenta and its JPEG halo (R > 170, B > 170, G < 110). Components are first assigned to the 2 x 2 grid by the centre of their pixels (the sheet's four quarters), so a weapon tip reaching toward the next box cannot join two figures; within each quarter the foreground is closed by 2 % of the image width and the largest component is the figure (pieces under 1 % of it ignored; none: `FOUR FIGURES NOT FOUND`). The marker registration and weapon mask (step 2) run first; then thin components (bounding-box aspect over 10, or fill under 15 %: copied box borders, ground lines, a dashed guide) found in a quarter, other than components covered by the weapon mask (a staff shaft separated in the JPEG), give `SHADOW OR GUIDE LINES DRAWN`. A shadow is found by hue, not darkness: pixels on or below the soles' rows (from 0.01 U above the figure's lowest row to 0.06 U below it) whose hue is within 20 degrees of magenta, with saturation over 0.3 and value between 0.3 and 0.85 (darker than the background, but never a near-black outline or a dark purple face colour, which the black mage has), spanning wider than the boots (the bottom 0.03 U); found: `SHADOW OR GUIDE LINES DRAWN`. Both are drawing retries with the fix-up line from W3's "Nothing else". **Facing:** decided once per sheet. Each figure's body mask is compared (IoU, aligned on the feet line and the torso centre) with the dressed mannequin's frame of the same key (`--robe --hat` for such a class) and with its mirror; the four straight IoUs and the four mirrored ones are summed, and the larger sum sets the facing (a right-facing sheet is mirrored before the tests). A frame whose own vote goes the other way by more than 0.05 is `FACING MIXED` (a drawing retry). If the two sums differ by under 0.05 in total, the gate does not retry: it records `FACING UNSURE` and asks the user, showing the sheet.
2. **The weapon.** From the registered marker copy (W4), the weapon mask is the pixels within 90 of the marker colour that changed from the drawn image by more than 60 and lie on the drawn figure, dilated by 1 native px (U/60). The registration may move the copy by at most 0.05 U (a larger shift means the copy was redrawn: marker invalid). Besides the length, the marker's thickness is profiled along its main axis in bins of 0.02 U (marker pixels per bin over the bin length); a bin thicker than both 2.5 x the median and the median + 0.02 U is a painted glove or arm on the shaft (marker invalid). All later tests use the figure with the weapon removed (the body mask).
3. **Reference frame.** Each figure's feet line is its lowest body-mask row. Its height unit `U` is the median, over the four figures, of the body height (feet line to the top), so one frame drawn bigger cannot move it. The torso band is the rows from 0.35 U to 0.58 U above the feet line (below a tall hat's brim, above the knees); its horizontal centre is the median x of the body-mask pixels in that band. **Size:** each figure's head-band width (the widest contiguous row, the weapon bridged but not counted, above `head_band_U` over the feet line: 0.555 U for a hatted class, its brim; 0.86 U otherwise, the head) over the median: more than **T_size** off is `FRAMES DRAWN AT DIFFERENT SIZES` (a size retry). The torso-band width is recorded but not tested (arm swing and the hip turn move it by up to 16 %). Frames are not rescaled one by one: a 60 px figure's brim is known to ±1 px (2 %), as coarse as the bob, and one import scale serves all four keys, so a frame drawn a few % off would pulse in the game too.
4. **Not copies (neighbours).** Aligned on the feet line and the torso centre: for each consecutive pair (C1-P1, P1-C2, C2-P2, P2-C1) the IoU of the leg band (the bottom 0.30 U) is at most **T_leg**. A failure names the pair: `PASS 1 IS A COPY OF CONTACT 1`. The opposite pairs (C1-C2, P1-P2) are not tested by silhouette: in a 3/4 view under a robe they can share an outline by design. They are told apart by the leg roles (test 8: the darker boot changes role) and the free arm (test 7); and an opposite pair that is a pixel-level copy (colour IoU at least **T_copy**: the same pixels within ΔE 10 over the body mask, at the best shift within 2 px, since a pasted copy lands a pixel off after the canvases' alignment) fails as `CONTACT 2 IS A COPY OF CONTACT 1`.
5. **Boots.** For each PASS frame, the boot colour is sampled from its standing boot: the body-mask pixels in rows 0.03-0.12 U above the feet line, in the column span of the ground-touching run, leaving out the darkest 25 % of L* (the outline and sole). Its hue and chroma are the median a*, b* of those pixels. Boot pixels are body-mask pixels below 0.35 U within ΔE_ab (on a* and b* only) **T_boot** of either PASS frame's sample, with L* from 25 below the darker sample's to 25 above the lighter sample's, and a chroma at least half the sample's (so the shaded far boot is found, and the black outline, whose chroma is near zero, is not). Their connected components with at least 0.4 % of the figure's box area are boots.
   Built as columns (no closing, which merged the passing boots): per column of the bottom 0.35 U, the body's runs from the bottom up; a run whose bottom 0.04 U holds boot colour is a **ground** column when it is the lowest run and ends within **T_ground** of the frame's lowest row (the 3/4 view puts the far foot up to 0.02 U higher), an **air** column when it ends between T_lift and T_lift_max above it. Neighbouring columns (gap at most 0.02 U) group into boots; ground groups under 0.02 U wide are dropped.
   - CONTACT frames: two ground boots, their centres at least **T_apart** U apart. Else `CONTACT 1: FEET NOT APART`.
   - PASS frames: one boot touching the ground, and a second boot whose lowest row is at least **T_lift** U and at most **T_lift_max** U above the feet line (a passing foot clears the ground by a few native px, never by a third of the height; T_lift_max is the mannequin's lifted ankle height from the layout json plus 0.05 U, about 0.15 U), not within 0.05 U of the mannequin's free-hand and weapon-hand positions for that key (layout json, scaled to the figure: a hanging glove is not a foot), at least **T_air_width** U wide, not a static shape (a boot-coloured air group at the same place, within 0.03 U of x and 0.02 U of height, in **both** CONTACT frames: a hem or glove; a contact's raised back heel shows in one only), and the ground boots not a stride apart (spread under T_apart: both feet planted is a contact pose). Else `PASS 1: NO FOOT LIFTED`. A hem, a shadow or a back heel cannot pass this: it needs a boot-coloured blob off the ground that the contact frames do not have.
6. **Bob (a rigid upper-body shift).** Two spans far apart are matched separately, each by a 2D search (dy from -0.08 U to +0.08 U, dx from -0.05 U to +0.05 U) for the highest IoU of each CONTACT frame's span against each PASS frame's: the torso span (from `bob_split_U` - 0.26 to `bob_split_U`, columns within 0.14 U of the torso centre) and the top span (from `bob_split_U` + 0.02 to the figure's top, hat included); `bob_split_U` is 0.555 U for a hatted class (the top span holds brim and cone together, so a moving hat tip cannot slide the match along a bare cone) and 0.70 U otherwise. Ties in IoU go to the smallest shift (a band filled across, a robe's skirt, matches any dy and must measure nothing). Each dy is the IoU-matched shift of the whole span, so a hat tip that moves a few px between frames barely changes it; no top-row height is compared. Pass needs, for every PASS-CONTACT pair: both best IoUs at least **T_match**; the torso dy upward by at least **T_bob** U; and the two dy values equal within 1 native px. Else `NO BOB` or `BODY STRETCHED, NOT RAISED`. **Guarantee (as measured):** the IoU match weights each span by its area, so the top span's shift is the brim and head's (about 0.65 U), about 0.22 U above the torso span's centre: a vertical stretch from the feet line of 8 % or more is refused; a smaller stretch can fake at most about 0.025 U of bob, which the user's eye (checklist item 4) judges. The negative self-test uses an 8 % stretch (5 % passed the rigidity test), and the dressed-mannequin positive (with its ±2 px hat-tip jitter) must pass, which checks that the jitter does not trip the rigidity test.
7. **The free arm swings.** The free hand is the largest boot-coloured blob (the glove) at arm height (0.25-0.62 U), at least 0.00015 U² in area, away from the weapon mask dilated by 0.03 U (the weapon hand). Its x moves between C1 and C2 by at least **T_arm** U. Else `ARMS DO NOT SWING`. (A silhouette XOR cannot see it: the torso's turn and the robe move the outline as much; the frozen-arm negative gave a larger XOR than the positive.) Where no glove is found (a class whose hands are not the boot colour), the XOR of the arm band (0.35-0.70 U, weapon removed) x 0.6 is compared instead, with a note.
8. **Leg roles (where the shading allows).** The far boot is drawn darker (W3). In CONTACT 1 the forward boot, in PASS 1 the lifted boot, in CONTACT 2 the back boot and in PASS 2 the standing boot are the near leg's or the far leg's as in the frame table; the gate compares the boots' mean L* in each frame. If the darker boot is the far leg's in every frame by at least 6 L*: pass. If it is the near leg's in any frame by at least 6 L*: `LEGS IN THE WRONG ORDER` (the legs would swap in the loop). If any frame's difference is under 6: `LEG ORDER UNSURE`, which is not a failure but is put on top of the user's checklist (W8).
9. **Result.** `PASS` only if 1-7 pass and 8 is not a failure. The JSON record `{stem}.walk_check.json` holds the drawn and marker files' sha256, every measured value, each failure with its plain-words fix-up line (W6), and `retry: drawing | size | marker`.

**Thresholds (calibrated 2026-12-16 on the self-test below; 27 of 27 cases hold).** Each is the gate's value; "positives" is the worst value over the eight positive cases, "margin" its distance from tripping over the threshold's own distance.

| Threshold | Value | Positives (worst) | Margin | Nearest negative |
|---|---|---|---|---|
| T_leg (neighbour leg-band IoU, at most) | 0.80 | 0.60 | 0.25 | v2 walk 0.73-0.76, rev 4 0.85 (both also copies) |
| T_copy (opposite-pair colour IoU, at most) | 0.80 | 0.37 | 0.54 | v2 walk 0.90-0.91, rev 4 1.0 |
| T_size (head-band width off the median) | 0.10 | 0.018 | 0.82 | one frame 15 % larger |
| T_apart (contact boots apart, U) | 0.09 | 0.12 | 0.33 | one frame four times |
| T_ground (a ground boot's bottom over the frame's lowest, U) | 0.045 | 0.02 (the far back toe) | 0.55 | |
| T_lift / T_lift_max (lifted boot, U) | 0.05 / 0.15 | 0.0625 | 0.25 | glove lowered to 0.30 U |
| T_air_width (lifted boot width, U) | 0.04 | 0.07 | 0.75 | |
| T_boot (a*, b* distance) | 18 | | | |
| T_match (span IoU) | 0.55 | 0.74 | 0.35 | |
| T_bob (torso rise, U) | 0.018 | 0.027 | 0.49 | PASS sunk 1.5 px: below 0 |
| T_rigid (torso and top rise equal within) | 1 native px | 0.94 px | 0.06 | 8 % stretch: 1.2-2.4 px |
| T_arm (free hand x shift, U) | 0.06 | 0.08 | 0.32 | frozen arm: 0.035 |
| T_marker_len (marker length / expected) | 0.55 | 0.85 | 0.55 | |

T_rigid is the one value without the 25 % margin: the tolerance is set by the stretch guarantee, not by noise, and the shifts are whole work px (1 native px = 4.3 work px, so a 0.94 px difference is 4 work px). Its worst positives are the clean mannequins (whose head lean and shoulder turn are real, not noise); the dressed positives' worst is 0.71 px (margin 0.29). The first real sheet will show whether it needs a sub-pixel match.

**Self-test cases** (`--selftest`; all must hold):

Positive (PASS):
- the mannequin's four frames: plain, `--robe`, `--robe --hat --weapon staff` (with its weapon marker made in code);
- the **dressed mannequin**, built the way AI output arrives: `--robe --hat --weapon staff` rendered at native size (a 60 px figure) in the black mage's own palette (blue coat and hat, the same brown for boots, gloves and staff, the far side 20 L* darker), with 1 px dark outlines; pixelized (one colour per native px); each frame given its own seeded jitter (hat tip ±2 native px, hem edge ±1 px, gloves ±1 px) and its robe hem moving only half as far as the plain coat; upscaled by 3.45 with nearest-neighbour; each box scaled by a random factor in 0.99-1.01 (under 1 native px; see step 3: a wobble of 3 % is as large as the bob and would pulse in the game); saved as JPEG at quality 80. This is the realistic positive (a 38 % hat, an ankle robe, one brown for boots, gloves and staff, a shaded far boot, outlines, JPEG, size jitter). The calibrated thresholds must pass it with margin: every measured value at least 25 % of its threshold's distance from failing;
- once the user approves a real walk sheet, it is added as a permanent positive.

Negative (FAIL, each with the failure it must give):
- rev 4's pilot walk (`$TF_WIP_DIR/packs/gemini-bm-v2/out/s2loco-staff-3.jpeg`, boxes WALK A and WALK B laid out as A, B, A, B): copies, no foot lifted, no bob;
- the old v2 sheet 2 walk pair (`$TF_WIP_DIR/packs/gemini-bm-v2/out/s2-staff.jpeg`, its WALK A and WALK B boxes from `layout.json`) laid out the same way: the same failures;
- one frame used four times: copies;
- the dressed mannequin with both PASS frames replaced by its CONTACT frames: no foot lifted, no bob;
- the dressed mannequin with each PASS frame = a CONTACT frame stretched 8 % vertically from the soles: body stretched, not raised (and no foot lifted);
- the dressed mannequin with a CONTACT frame's hem raised 5 % used as PASS: no foot lifted;
- the dressed mannequin with its PASS upper body shifted down 1.5 native px: no bob;
- the dressed mannequin's PASS frames with both feet planted and the free hand lowered to 0.30 U (the glove the same brown as the boots): no foot lifted;
- the dressed mannequin with one frame scaled 15 %: different sizes;
- the dressed mannequin rendered with the free arm frozen (the renderer gives the free arm CONTACT 1's angles in every key) and the staff rotated 15 degrees in CONTACT 2: arms do not swing;
- the dressed mannequin with PASS 1 and PASS 2 swapped (the legs would swap in the loop): legs in the wrong order;
- a marker copy shifted 30 px: marker invalid (a marker retry);
- a marker copy that also paints the weapon-hand glove: marker invalid;
- a marker copy that also paints the weapon arm: marker invalid;
- the dressed mannequin mirrored in one frame only: facing mixed;
- the dressed mannequin with a dark magenta shadow ellipse under each figure, and with its box borders drawn: shadow or guide lines (this replaces the shadow case above).

More positive cases (PASS):
- the dressed mannequin mirrored in all four frames (it faces right): pass, after mirroring;
- the dressed mannequin with its far boot 20 L* darker still (40 below the near one): the boot is still found;
- the dressed mannequin with wide dark soles on both contact boots: not flagged as a shadow;
- a marker copy shifted 3 px: registered, valid.

**A pilot sheet the user judges good but the gate fails is a threshold bug**: it goes back to calibration (and becomes a positive case), not to a retry.

### W6. Retries

- Up to **3 drawing tries** per sheet in one chat. A failed try gets one fix-up message built from the gate's failure lines, in W3's words (for example "In box 2 both boots are on the ground: lift his right boot off the ground, knee bent forward, passing his left ankle; his standing left leg is straight and its foot stays on the ground line."). No fix-up line ever says "draw him higher" or "move him up".
- A `size` retry ("draw all four at the same size") does not count as a drawing try; once per sheet. A marker retry: 2 per drawing.
- After 3 failed tries, fall back to **per-key edits**: keep the best try's passing keys, and for each failed key ask for "a copy of image {GOOD_KEY} re-posed to the mannequin in box {KEY}" (W1's one anchor exception), then build the sheet with `walk_check.py --assemble` (which places each key in its box at the drawn scale) and re-run the gate on it, its copy test included. Up to 2 edits per key. Still failing: stop and report to the user with the GIFs (`--gif --fail`, W7).

### W7. Import and what the user sees

The user always sees the walk as the game will play it. `walk_check.py --gif DRAWN OUT_DIR` builds it through the import placement. It runs on a PASS record with a matching sha256; with `--fail` it runs on a FAIL record too and stamps FAIL and the failure lines on every frame (for W6's report):

- one scale for all four keys, from features that do not change between poses, each measured on the class's approved battle sheet (its static keys) and as the median over the four drawn keys: the torso-band width (W5 step 3), the widest row of the head band (the hat brim for a hatted class) and the face band width (the rows of the eyes or face colour). The scale is the median of the three ratios; if any two ratios differ by more than 5 %, `SCALE UNSURE` stops the GIF and the record names the features. So the bob survives and READY's crouch does not skew it;
- each key placed with its feet line on native feet row 76 and its torso centre (W5 step 3) on the class's READY torso centre x, so the figure neither jitters sideways nor loses its bob;
- the class palette applied as the importer does;
- the import keeps the measured bob within 1 native px of the sheet's (checked and printed).

It writes the loop at 250 ms on magenta at native size and at 3x, the same loop over the battle background at battle scale, and the mannequin GIF beside it at the same 250 ms.

The approved keys import as `walk_c1`, `walk_p1`, `walk_c2`, `walk_p2`. The engine's ATB frame list today names only `walk_a` and `walk_b` (`src/scenes/battle/weapon/heroFrames.ts`). Two keys of a four-key cycle would not step through, so they are not mapped onto those two names; the engine change to a 4-key walk is a separate task for the user to schedule.

### W8. The user's checklist (sent with every walk GIF)

1. Leg order (first when the gate says `LEG ORDER UNSURE`): does each leg step through in turn, without the legs swapping places between frames?
2. Do the legs step: apart at contact, together at passing?
3. Does one boot leave the ground in each passing frame?
4. Does the body bob, lowest at contact, with the feet staying on the ground?
5. Does the free arm swing, opposite the forward leg?
6. Does the hem follow the legs?
7. Is the weapon in the same hand in all four keys?
8. Is it still the same character (face, hat, colours) in all four?

### W9. Weapon variants (after the user's OK)

The rod (or other weapon) version is an edit of the approved walk sheet that changes only the weapon. `walk_check.py --same DRAWN VARIANT --weapon-marker M` requires a PASS record for DRAWN with a matching sha256, a PASS of its own, and, per figure with both weapons masked, an IoU with DRAWN of at least 0.90 in the leg band and at least 0.85 in the arm and torso bands (so an edit that also redraws the arms fails).

### W10. Pipelines

- **Gemini web (now):** the user's Chrome session through the playwright-chrome MCP; attachments: hero, weapon reference, the sheet-1 anchor, the walk model sheet the user approved.
- **ChatGPT via Drive (later):** the same walk sheet as one Drive job, the marker copy as a second job, the gate run on the fetched renders, the fix-up as a `-fixN` job.
- **`packs/build_hero_jobs.py` (later, with the user's OK):** emits the walk sheet, its prompt and the marker job for every class.

## Order of work and hard stops

1. The user approved the outline (2026-12-16). Momus reviews each revision until OKAY, judging also whether a passing sheet would read as walking.
2. Build the mannequin, the gate and its self-test (all cases above passing as stated), and calibrate the thresholds into this spec.
3. **Hard stop: the user sees the mannequin** as GIFs, plain, `--robe`, and `--robe --hat --weapon staff` in the walk carry, the dressed mannequin at yaws 30, 40 and 50 beside the class's READY key, and the exact model sheet image that will be attached to the request. The user confirms the walk carry and picks the yaw. Nothing goes to Gemini until the user says the mannequin walks.
4. Pilot: the black mage walk sheet in Gemini, the marker copy, the gate, the import GIF with the checklist. **Hard stop: the user judges the GIF.**
5. Only then: the rod variant and the other sheets. **Every class's walk GIF goes to the user** with the checklist, not only the pilot's.

## User decisions at the mannequin stop (2026-12-16)

The mannequin walks ("it's perfect"). The one-hand walk carry is accepted (staff upright in the right hand, left arm swinging). Yaw 40 degrees. The mannequin keeps its adult proportions (not the hero's chibi build).

## Build notes (Momus round 4 concerns, settled in the build)

1. `SCALE UNSURE` goes to the user with the three ratios and a GIF at the torso-ratio scale, labelled UNSURE.
2. The self-test adds a `FACING UNSURE` case (a symmetric, hatless frontal figure) and a `SCALE UNSURE` case (one feature skewed 8 %).
3. The hand exclusion uses the mannequin's hand positions; the T_lift_max cap does the real work. T_lift_max is never widened in calibration without re-running the lowered-glove negative.
4. Step 1's order: assign components to the quarters, pick each quarter's figure, register the marker, build the weapon mask, then the thin-component and shadow tests.
5. Every record prints each threshold's margin (how far the measured value was from tripping), so the first real sheet shows the true margins.
7. **Mannequin changes in calibration (2026-12-16), shown to the user in `$TF_WIP_DIR/review/walk-v6/v5_vs_v6.gif`:** the contact dip is deeper (IK reach 0.94 of the leg, was 0.985: the weakest PASS-CONTACT pair rose only 0.011 U, under 1 native px, and in 3/4 the depth offset of the feet takes from one pair); the camera tilt is 6 degrees (was 10: at 10 the far back toe stood 0.046 U above the near heel, so a contact read as one foot in the air); the passing ankle lifts 0.09 (was 0.075); the hat brim has a 0.03 rim (at 6 degrees it thinned to 1 native px and vanished in the JPEG); the weapon hand is drawn over the shaft (it grips it).
8. `walk_gif.py` measures its three scale features (torso width, brim width, hat height: top to the brim row) on the approved sheet's READY and VICTORY keys. It refuses (`SCALE UNSURE`) a sheet whose figure is not the class (the dressed mannequin's hat is half the black mage's brim), which is right. Its round trip on the approved READY placed four times: scale exact, bbox exact, 1.6 % of alpha and 3 % of colours off (the work canvas's resample).
6. Order of work, steps 2 and 3: the mannequin goes to the user as soon as it is drawn (it is what the gate is calibrated on, so the user's changes come first); the gate is built and calibrated on the approved mannequin; nothing goes to Gemini before both are done.

## Out of scope

Run (next, by the same method), the engine's 4-key walk playback, field walk sheets (their 3-frame walk has its own puppet in-betweens).
