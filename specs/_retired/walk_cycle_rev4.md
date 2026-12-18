# Walk-cycle spec: alternating feet in generated hero sheets (rev 4)

New files: this spec, `packs/walk_model.py` (the pose model) and `packs/walk_check.py` (the gate, with `--selftest`).

## Problem

Every AI-rendered hero sheet so far shuffles in its walk and run frames: in WALK A and WALK B the **same leg leads**, so the loop slides instead of stepping. The evidence:

- Pass HW: walk_a / walk_b leg IoU is 0.44 to 0.83 across all 12 classic classes, with the same leg leading in each.
- Field sheets: the monk's step_left and step_right are 0.89 IoU.
- Gemini v2, sheet 2 (black mage, 2026-12-16). Its stride is wide (about 0.43 of the figure's height), so the failure is which leg leads, not the stride.

Three causes:

1. **The pose models were shuffles themselves.** They were HW cells, or a thin stick diagram drawn inside a nine-box static sheet. That stick diagram already used blue and red legs, so colour coding alone did not fix it.
2. **Nothing gave the near and far legs a different look.** Two boots that look alike make a shuffle and a real step look the same.
3. **Nothing measured the result.**

## Goal and rulings

Both WALK frames, and both RUN frames, are **contact poses**: one boot planted clearly in front of the other. **The leg that leads in A is the trailing leg in B.** That is visible in the drawn image because the far leg is drawn darker, in shadow.

A script checks this on the drawn image itself. A render that fails goes to neither the rod step nor the import.

These are user rulings, not checked here:

- Facing is free, because the cutter mirrors.
- The weapon may change hands between sequences.
- The weapon must stay in the same hand between A and B of one sequence. The gate's reviewer looks for this, but it is not measured.

## The method (every future hero sheet, Gemini or ChatGPT)

### M1. A locomotion sheet of its own

Walk and run never share a sheet with static poses. They get a **locomotion sheet** of 2 x 2 boxes:

- Row 1: WALK A, WALK B.
- Row 2: RUN A, RUN B.

It uses the same box size and scale as the other sheets (`layout.json`: 276-px boxes, scale 3.45, feet row 76, so the ground line is 262 px into the box). The static sheets drop these boxes. RUN now faces the same way as WALK; under the facing ruling it no longer needs to face right as it "flees".

**Anchors.** No identity anchor attached to a locomotion request may contain a walk or run frame, so a shuffle can't be copied. Use the hero image plus a static sheet, sheet 1 for example.

### M2. Pose model: a code-drawn profile mannequin

`packs/walk_model.py OUT.png --layout OUT.json` draws a grey artist's mannequin in each box. It has a head with a nose showing the facing, a torso, arms at the sides, thighs, shins and boots with toes.

- **Size.** The mannequin is 207 px tall, which is about a 60-px native hero at 3.45. Its hip is at 0.50 of its height.
- **Legs.** Both legs are near full length: a real contact stride, not a crouch. The legs are drawn in two colours:
  - the near leg in blue, on top;
  - the far leg in a darker red, drawn behind the body, because it is in shadow.
- **WALK.** The boots are 0.40 x the height apart. The front heel is down and the back heel is raised, toe on the ground. WALK B is a new drawing with the legs swapped, not a mirror.
- **RUN.** The front boot is on the ground line, the back leg kicks up behind, and the stride is 0.40 x the height. Only the front foot must touch the ground.

### M3. Prompt wording

Each box's note gives the leg three ways:

- **by colour:** "BLUE leg forward";
- **by body side, for a left-facing figure:** "his LEFT leg, the one nearest the viewer". A figure facing screen-left shows his left side;
- **by picture:** "one boot a full stride in front of the other, front heel down, back toe pushing off".

The locomotion prompt also says the following:

- **Not a mirror.** "B is not a mirror of A: he faces the same way and only the legs change places."
- **Shading.** "Draw his far leg and far boot darker, in shadow, partly behind the near leg, exactly as pixel artists do, so the two legs can be told apart."
- **Robes.** For a robed or skirted hero: "the hem parts with the stride so that both boots show, one clearly in front of the other."
- **The diagram.** "The blue and red colours and the grey mannequin are only a diagram: keep his own colours and boots, and the same three-quarter angle as in image 3."
- **Weapon.** "The weapon is in the same hand in all four boxes."

### M4. The marker copy (it only finds the boots)

In the same chat or job, right after the drawing, request a marker copy:

> Make a copy of image `{DRAWN}` with one change only: paint the whole of both of his boots flat pure `{MARK}`, the full boot from the ankle down. Change nothing else.

`{MARK}` is green #00FF00 by default. The builder picks green, cyan #00FFFF or yellow #FFFF00, whichever is farthest from the class palette, and passes it to the gate as `--marker-colour`.

The marker copy is used **only to find where the boots are**. Its colour carries no near/far meaning. The gate never trusts the model's sense of which leg is which: it reads that from the drawn pixels.

### M5. The gate

```
python3 -I packs/walk_check.py --drawn DRAWN --marker MARKER [--ref REF_FIGURE.png]
```

The script works through these steps:

1. **Normalise.** Both images are brought to the drawn image's size. The background is magenta and its JPEG halo: R > 170, B > 170, G < 110.
2. **Find the figures.** Take the foreground of the drawn image, close gaps by 2 % of the image width, and keep the four largest components. Smaller pieces, such as specks or a broken-off staff tip, are ignored; the boots lie inside the figures. The two figures with the highest centres are row 1 and the other two are row 2, each ordered left to right: WALK A, WALK B, RUN A, RUN B. Fewer than four is a failure.
3. **Check the marker matches.** For each figure, compare the drawn image's silhouette with the marker copy's, counting marker pixels as foreground. All three tests below must hold. If any fails, the result is `MARKER INVALID`, which counts as a marker retry, not a drawing failure:
   - the IoU over the whole figure is at least **0.85**;
   - the IoU inside the foot band (see step 4), where the gate reads, is at least **0.80**;
   - at least **80 %** of the marker pixels in the foot band fall on the drawn figure, so green spilled onto the background cannot fake a boot.
4. **Mask the boots.** Boot pixels are those that are within 90 of the marker colour in the marker copy, **and** changed from the drawn image by more than 60 (RGB distance), **and** on the drawn figure's foreground, inside the bottom 35 % of the figure (the foot band). So a hero's own green, or spill on the background, is never counted. The JSON records each boot's top above the feet. The 35 % band is checked on the pilot against RUN's kicked-up boot. The mask must cover at least 0.4 % of the figure's box area.
   - Split the mask into two boots by x (2-means on the columns).
   - If the boots overlap or one of them is missing, the failure is `ONE BOOT HIDDEN / FEET TOGETHER`.
5. **Measure the stride.** Stride is the horizontal distance between the boots' centroids divided by the figure's height. It must be at least **0.12**. A hat inflates the height, so this floor is conservative: the shuffling v2 sheet measured about 0.43, and feet together come out under about 0.08. Below 0.12 the failure is `FEET TOGETHER`.
6. **Check facing.** Facing is the same within a pair when the upper 60 % of A's silhouette overlaps B's better than it overlaps the mirror of B. If not, the failure is `A AND B FACE DIFFERENT WAYS`.
   - With `--ref`, the script also reports each figure's facing against a reference figure: `same`, `mirrored`, or `unsure` when the two IoUs differ by less than 0.05. It compares only the top 25 % of the silhouette, the head and hat.
   - The reference is sheet 1's READY figure. The agent running the pass crops it to `ref_ready.png` in the pack folder.
   - The cutter mirrors a `mirrored` sequence on its own. It never mirrors an `unsure` one automatically; a reviewer decides those.
7. **Check that the legs swap (the core test).** For each boot, take the drawn image's mean colour under its mask, in CIELAB.
   - **Distinguishable.** In each frame the front and back boots must differ by ΔE of at least **12**. Below that, the failure is `BOOTS LOOK ALIKE` (the alternation can't be seen in play, whatever the pose).
   - **Swapped.** The pair passes when appearance follows the leg and not the position:

     `ΔE(frontA, backB) + ΔE(backA, frontB) < ΔE(frontA, frontB) + ΔE(backA, backB)`

     with a margin of at least 6. If it fails, the failure is `SAME LEG LEADS`. The test is symmetric in left and right, so it uses the screen-left and screen-right boots and needs no facing. That is why step 6 only checks that A and B face the same way.

The thresholds (0.85, 0.80, 80 %, 0.12, ΔE 12, margin 6) are provisional. They are calibrated on the pilot: the script prints the measured values, and the pilot report records them. The user's look at the A/B GIF is the final check for the pilot.

The output is one line per frame with its measures, and one `PASS` or `FAIL {reason}` line per pair. Exit 0 only when both pairs pass. Every result is written to `{drawn stem}.walk_check.json` beside the drawing, one record per drawing, so earlier tries are kept for the report. The record holds:

- the drawn and marker paths with their sha256;
- the marker colour;
- the measures and each pair's reasons;
- `retry: marker | drawing | null`, which M6's counting reads.

When one pair needs a marker retry and the other a drawing retry, the sheet's `retry` is `drawing`. The next round's fix-up then gets a fresh marker copy, and no marker try is spent.

### M6. Fix-ups and retries

- **The fix-up message.** It is made from the failure and does not depend on facing. For `SAME LEG LEADS`: "Keep everything else exactly the same, but redo `{B}`: the leg that is in front in `{A}` must be the back leg in `{B}`, and the other leg in front. His far leg is darker. One boot a full stride in front of the other." There are similar fixed lines for `BOOTS LOOK ALIKE` (draw the far leg darker, in shadow), `FEET TOGETHER` and `ONE BOOT HIDDEN` (part the hem).
- **Counting.**
  - At most **3 drawing tries per locomotion sheet**: the first drawing plus 2 fix-ups.
  - At most **2 marker tries per drawing**.
  - After every fix-up, all four boxes are re-gated, and the drawn file is re-attached by name.
  - When the tries run out, report the sheet, its marker copy and `walk_check.json` to the user. Nothing is faked.

### M7. Rod step and import

Only a passing drawing goes on. The rod edit attaches **that drawn file by name**. Then:

```
python3 -I packs/walk_check.py --same DRAWN ROD
```

This compares the bottom 30 % of each silhouette, ignoring the rod's green and cyan, and needs IoU of at least 0.90, so the legs did not move. It needs four figures. It refuses, with exit 1, when the drawing's record is missing or its `drawn_sha256` is not the DRAWN file's. It adds its result, with the rod file's sha256, to that record under `same`.

The cutter imports a render only when all of the following hold:

- the record's `pass` and `same.pass` are true;
- the sha256 of the drawing it imports equals `drawn_sha256`;
- the rod file's sha256 equals `same.rod_sha256`.

### M8. Pipelines

- **Gemini UI, by hand or with playwright-chrome.** One chat: the drawing, then the marker copy, then the gate run locally, then fix-ups in the same chat, then the rod. The file names are listed in the pack's PROMPT.md.
- **ChatGPT through Drive (`gdrive_jobs.py`).** The chain is separate jobs, each attaching its input render explicitly:
  1. `loco-draw` (the hero, a static anchor, the locomotion model);
  2. after fetch, `loco-marker` (attaching the fetched drawing);
  3. the agent that fetched runs the gate locally;
  4. on failure, `loco-fix-<n>` (the drawing and the fix line), then a new `loco-marker`;
  5. on a pass, `loco-rod`.

  The gate runs at fetch time, by the agent running the pass.
- **`build_hero_jobs.py`.** After the pilot passes, and with the user's OK, it gains a locomotion job per class:
  - the sheet from `walk_model.py`;
  - the M3 prompts;
  - the M4 and M6 follow-up prompt templates;
  - the class's walk and run keys removed from the other jobs;
  - a gate entry in the pack's manifest.

## Pilot: black mage, Gemini UI

1. Build `4_sheet_loco_poses.png` and `layout_loco.json`, and look at them.
2. New chat. Attach `1_hero.png`, `2_staff.png`, `out/s1-staff.jpeg` (anchor; it has no locomotion frames) and the model. Send the M3 prompt and save `out/s2loco-staff.jpeg`.
3. Run the M4 marker edit, save `out/s2loco-marker.jpeg`, and run the gate. Follow M6 if it fails.
4. Report to the user:
   - the drawn sheet;
   - the marker copy;
   - the gate output;
   - an A/B GIF of the walk and of the run on magenta;
   - whether the weapon stayed in the same hand within each pair, checked by eye.

   Wait for the user's word before the rod step.

## Out of scope

- Field (overworld) walk sheets. They are a later use of the same gate.
- Engine changes.
- Cutting to the native grid, which comes after the rod step.
