# Hero battle sprites through the ChatGPT web UI (rev 3.3, 2026-12-18)

How to draw a hero class's battle sheets with ChatGPT through playwright-chrome, and how to prove each render is right before it is imported. It is the art half of pass HW (`terminal-fantasy/docs/HERO_WEAPON_PLAN.md`): it produces the drawn keys and the weapon-marker copies that `hero_hw.py` imports. Section 9 compares what this process draws with what the HW plan requires.

## 0. Rev 3.2 rulings (user, 2026-12-17 evening; they override anything below that disagrees)

1. **Rods replace the solver for every hero.** The solver hold tables (`hero_hw_hold/`, the sword / staff / haft groups) are not used for a class once its rod copies are imported; the code stays on `hw` unused until the knight import shows what the bridges need.
2. **One rod copy per weapon type the class can equip, never shared.** Every weapon-holding sheet (S1, S2, walk, run as well as the attack sheets) gets a rod copy for each rod type the class's gear reaches (`npm run hero-profiles` lists the families). The rod types:
   - short blade: knife;
   - slashing blade: sword, katana;
   - stabbing / fencing blade: rapier;
   - heavy: great sword, axe, hammer;
   - pole: staff;
   - special: nunchaku.
   Claw has no rod: it plays the punch keys. Per non-attack sheet: warrior / knight 5, ninja 6, thief 3, monk / master 3, white mages 3, black mages 3, red mages 5 (188 rod copies over the 12 classes' four sheets; rev 3.1 assumed 48). In the game the rod's green and cyan are made transparent and the real weapon is drawn there. This supersedes 9.3 item 5 ("one carry for every weapon") and section 2's one rod copy per sheet.
3. **Body once, grips many (approved by the user 2026-12-17).** The hero's body is cut from one rod copy (the sword one); the other rod copies of the same drawing give only grip, angle and length. The non-attack keys (stand, defend, evade, hurt and the like) keep the sword's hand and angle for every type; only the rod's length and grip point change (knife short, staff held at one third), and each type's own attack sheet carries its motion. Knight pilot (16 copies, `packs/chatgpt-knight/PROMPT_<sheet>_rod_<type>.md`, tracked under `user_art/knight/hwc/rods/`): pose change 0.9-6.5 % (the replies come back at about 63 % of the drawing's size, which inflates it), so the 2 % check is a flag here, not a gate. Lessons: say "the fist is NOT at the end of the rod" for a staff or it is held at the butt (sheet 2's staff still is); a leftover sliver of the old weapon is erased by hand, not re-rendered; a rod passing behind the body shows two gaps, so the importer must take the gap nearest the sword copy's grip; send and wait in one playwright call (`kr_<sheet>_<type>.js`: `fix.js` + `wait_save_new.js`).
4. **A rod copy is always made from the adopted drawing.** The importer cuts the rod copy, so after any fix, recolour or frame swap of a drawing its rod copies are made again (`classes/mkrod.sh`, a new chat with the adopted sheet attached). The thief's run rod still had the old dark legs after the recolour.
5. **The hip line decides which leg leads (replaces 6.3's "which thigh crosses in front").** The near hip hides the far hip, so follow the line that leaves the tunic into a thigh: if it proceeds FORWARD the near leg is the forward leg; if it proceeds DOWN AND BACK into the trailing leg, the forward leg is the far leg. Blind test on the thief run (5 frames): this rule matched the user on 4 and was "unclear" on 1 (a stride whose hem covers both hip joins), never contradicting; the thigh-overlap rule got one wrong. Confidence was 0.3-0.6, so the trace is a first pass:
   - **flag for the user's manual review** any walk / run frame under 0.6, any disagreement between reviewers, and any cycle whose confident frames do not alternate; show the traced line on the frame;
   - prompts ask for the tunic hem to stop above the hip join on walk and run sheets, so the line is drawn.
6. **One frame per chat fixes a leg (10.1, proven on the thief run's FLIGHT B).** Attach the frame to redraw, the mannequin box whose legs are wanted (cropped, no caption), one frame of the same hero where that leg arrangement already shows, and the look sheet; say only the legs change and describe both thighs by where they join the pelvis. The upper body and the weapon came back unchanged at the first try; the figure is scaled back by the canvas ratio and pasted at the old figure's top-left (`/tmp` scripts of the session; write `classes/assemble.py` from them at the next use). Do not ask for thicker legs in a follow-up: the redraw fused both legs into one mass (rejected by the user).

## 1. Why ChatGPT, and what was learned

Pilot, 2026-12-17: the knight's slash, heavy, thrust and punch sheets, the rod copies of slash, heavy, thrust and run, and the warrior's staff walk. Every knight sheet was right at the first try. On the same day Gemini refused the same request twice with "image tool unavailable", copied the walk into the run once, and needed back-offs for "overloaded". The user picked ChatGPT ("we have our winner").

What made it work:

- **A strict prompt of about 1,000 words** per sheet: every outfit part named with its hex colours, the style rules, the hand rule by screen side, a pose description per figure, and an anatomy check the model runs on itself. Short prompts get copied frames and swapped hands (memory: gemini-detailed-prompts).
- **Five reference images with stated roles**: the look, the weapon, the shield, a pose guide drawn on another character, and the hero already drawn from this angle. The prompt says what to copy from each and what not to copy. Walk and run attach a sixth (rev 3): the mannequin skeleton (`hw/webui/classes/skel/`), for joints only.
- **The prompts** for the classic classes are generated by `hw/webui/prompts/cg_classes.py <class> ...`: it writes `$TF_WIP_DIR/packs/chatgpt-<class>/PROMPT_<sheet>[_rod].md` and the playwright senders `terminal-fantasy/.playwright-mcp/cl/<class>_<sheet>_{send,rod}.js`. The helpers of the thief / ninja round are `hw/webui/classes/` (README there).
- **GPT-6.2 with medium thinking.** Check the picker before every new chat.
- **A rod copy in the same chat, straight after each drawing.** The model edits its own last image, so the figures stay put.
- **Validation by tracing joints, not by eye or by silhouette.** The leg swap between two contact frames shows only in which hip each thigh joins and in the near and far shading. I once called correct frames copies by reading the outline; the user corrected me.

## 2. What one class needs

The sheets below are per class (base and promoted are separate classes, drawn in separate chats, each from its own look sheet). Box layouts are those of the pose guides in `$TF_WIP_DIR/packs/gemini-knight/guides/`.

| Sheet | Layout | Keys (HW names) | Weapon | Rod copy |
|---|---|---|---|---|
| S1 static | 3 x 3 | READY, CAST, HURT, DOWN, VICTORY, KNEEL, READY_GAUGE, VICTORY_B, DEFEND | in every gripping key; DOWN: on the floor; HURT: none | yes |
| S2 actions | 2 x 2 | OFFHAND, CHANT_B, ITEM, EVADE | OFFHAND and EVADE hold it; ITEM stows it; CHANT_B as the class's CAST | yes |
| Walk | 2 x 2 | CONTACT 1, PASS 1, CONTACT 2, PASS 2 (`specs/walk_cycle.md`) | one-hand carry in the class's carry hand | yes |
| Run | 2 x 2 | the run's lift and flight keys, legs alternating | the class's carry hand, as the walk | yes |
| One per drawn profile | 3 in a row | `<profile>_wind / _strike / _follow` (slash), `_raise / _strike / _follow` (heavy), `_draw / _lunge / _recover` (thrust), `_chamber / _jab / _recover` (punch), `_wind / _whirl / _snap` (flail) | the family's weapon | yes, except punch |
| Staff swing (the six mage classes only) | 3 in a row | `staff_wind / _strike / _follow`, two-handed (the black mages' S3) | staff | yes |

**Each key is drawn once.** S2 has no walk or run cells any more (rev 1 of the HW job layout, A2, had WALK_A / WALK_B / RUN_A / RUN_B there): the walk and run sheets are the only source of locomotion. On the four classes already drawn, the walk and run cells of their 3 x 3 S2 sheets are simply not imported (their `layout.json` lists only OFFHAND, CHANT_B, ITEM and EVADE). Nothing is redrawn.

**The carry hand.** Each class picks one carry hand, near or far, at its first walk sheet (the warrior carries his sword in the far hand, the mages their staves in the near hand). The walk, the run and their rod copies all use it, and the class's `palette.md` records it. Which hand it is does not matter; it must not change between those sheets.

A class's drawn profiles come from `npm run hero-profiles` in the game repo: never work them out by hand. Bridges and in-betweens are made by `hero_drawn.py`, never drawn.

Count per class: 4 base sheets + 4 rod copies (S2's rod copy marks OFFHAND and EVADE) + one sheet per drawn profile + one rod copy per weapon profile (+ 2 for a mage's staff swing). That is 15 renders for a warrior or knight (slash, heavy, thrust, punch). It is 13 for a class with three drawn profiles (slash, thrust, punch, like a thief), 15 for a black mage (with the staff swing), and 17 for a ninja (adding flail).

### 2.1 Every battle state and the key it plays

Every Tier 1 state of `specs/atb_art_framework.md` 3 plays from exactly one drawn source. Tier 3 status looks are overlays and tints on these frames, with no new key.

| State | Plays | From |
|---|---|---|
| Idle (gauge filling) | READY + breathing tween | S1 |
| Ready (gauge full) | READY_GAUGE | S1 |
| Step forward / back | the 4-key walk cycle | Walk |
| Fight | the weapon family's profile keys + bridges; unarmed and claw: punch; staff on a mage: staff swing | profile sheets |
| Off-hand strike | OFFHAND | S2 |
| Chant | CAST and CHANT_B, looped | S1, S2 |
| Release | a tween off CAST | (tween) |
| Item | ITEM | S2 |
| Defend | DEFEND | S1 |
| Hurt | HURT + recoil tween | S1 |
| Evade / block | EVADE | S2 |
| Weak, sleep, stun | KNEEL + bridges | S1 |
| KO / revived | DOWN; the kneel bridge reversed to get up | S1 |
| Run away | the 4-key run cycle | Run |
| Victory | VICTORY and VICTORY_B, looped | S1 |
| Stone, stop, paralysis | the current frame, frozen and greyed | (any) |

The field walk sheets are separate (field art, `field_user.py`) and are not part of this process. Allow one or two fix renders per class.

## 3. Inputs per sheet

Build these once per class, in `$TF_WIP_DIR/packs/chatgpt-<class>/`:

1. `1_hero.png`: the look sheet, the class's approved battle keys labelled, on magenta. It is the only authority for the look; the prompt says to ignore what the hero holds in it.
2. `2_<weapon>.png`: the weapon reference for this sheet (sword, axe, rapier, staff, knife, nunchaku), drawn at the hero's scale, facing as it will be held.
3. `3_shield.png`, for shield classes only.
4. `4_pose_guide.png`: the same sheet already finished for another class (the warrior's for the knight), or the walk mannequin (`packs/walk_model.py`) for walk and run. The prompt says copy only the layout, the positions, the limbs, the lean and where the weapon and shield are held, and nothing of the look.
5. `5_<class>_view.jpeg`: this class already drawn in the battle view (its approved walk or S1). It gives the 3/4 angle, the size and the armour from that side. The first sheet of a new class uses its old approved sheet here.

**The palette.** Count the colours of `1_hero.png`, excluding magenta and the outline, then group them by part: hair, skin, eyes, scarf, armour light, mid and dark, trim, sleeves, gloves, belt, tunic, cape, trousers and boots. Write each part's two or three hex values into the prompt. `/tmp/gbm/cgk.py` shows the knight's values. Keep them in the class's pack as `palette.md`, so every sheet of the class uses the same values.

## 4. The prompt

Build each prompt from a generator, never by hand, so the shared parts are identical for every sheet of a class. `/tmp/gbm/cgk.py` is the working example: it writes `PROMPT_<sheet>.md` and the paste and type scripts. Plain text, no markdown tables. The sections, in order:

1. **Opening line**: what to draw, and how many figures in what layout. For example: "Draw ONE image: a three-figure SWORD SLASH of my KNIGHT, left to right, in one row. Five images are attached; read every rule below before drawing."
2. **ATTACHED IMAGES**: one numbered line per file, by filename, with its role and what to take or ignore from it.
3. **THE CHARACTER, WHICH MUST NOT CHANGE**: one bullet per part with its hex values. Then the outline colour, and "use only these colours, no new colours, gradients, glows or soft shading". Say what each part is never: "the armour is silver, never gold-coloured, never blue".
4. **THE STYLE, WHICH MUST NOT CHANGE**:
   - the pixel size of images 1 and 5, with crisp square pixels and no anti-aliasing or blur;
   - light from the upper left;
   - facing LEFT, in a 3/4 view;
   - the proportions (about 5 heads tall), the same height as the figures in image 5.
   - Define LEFT-side and RIGHT-side once: the hand, arm, leg or foot nearer that edge of the image.
5. **THE LAYOUT**: where each figure stands, as in the guide, with every foot on one ground line.
6. **THE FIGURES**: one bullet per figure, named by key. Each bullet covers:
   - the feet and stance: which foot is forward, the knees, the weight;
   - the torso lean;
   - each arm by side: where the fist is, relative to the head, chest or hip;
   - the weapon: which hand, where, its angle and where its tip points;
   - what the other hand or arm holds (the shield);
   - what makes this figure different from its neighbours.

   Start the section with the hand rule in one sentence: "The sword is in his LEFT-side hand in all three figures and the shield on his RIGHT-side forearm in all three. The sword never changes hands."
7. **ANATOMY CHECK**: "do this for every figure before you finish":
   - exactly two arms, each from its own shoulder;
   - exactly two legs and two boots, both boots visible;
   - the weapon and shield where this prompt names them;
   - every outfit part matching image 1;
   - no figure a copy of another.
8. **BACKGROUND AND OUTPUT**: flat pure magenta `#FF00FF`, the same shape as image 4. No text, labels, box or grid lines, ground line, shadows, motion lines, dust or effects.

**The rod copy.** Sent in the same chat, as the next message after the drawing is accepted:

"Make a copy of the image you just drew with ONE change only. This copy is a placeholder for my game: the weapon will be drawn over it later by code, so the rod must sit exactly where the weapon was."

It then asks for:
- the whole weapon replaced by a perfectly straight, flat pure green `#00FF00` rod, about 3 px thick, from the same butt end to the same tip, at the same length and angle;
- the last 3 px at the tip end pure cyan `#00FFFF`;
- the rod in the same hand or hands, with the fingers drawn over it, so it shows on both sides of the fist;
- nothing else changed.

For a sheet drawn elsewhere (Gemini), attach the image and say "make a copy of this attached image". ChatGPT redraws the figures, but they come back as they were.

## 5. Running it (playwright-chrome, the user's Chrome)

Rules:
- **Never raise the window.** No `bringToFront()`. Get the tab with `page.context().pages().find(x => x.url().includes('chatgpt'))` and act on it in the background.
- **One browser session at a time.** If a sign-in, CAPTCHA or usage-limit message appears, stop and tell the user.
- **Downloads.** Never delete anything in `~/Downloads` that I did not download.

Steps:

1. **New chat per sheet** (rev 2: a class-long chat drifted; one chat holds a sheet's drawing, its fixes and its rod copy). Open `https://chatgpt.com/` in the ChatGPT tab. Click the "Medium" control by the input, then its "Medium >" label, and check that GPT-6.2 is ticked. The thinking slider must be on Medium.
2. **Attach the images.** Clipboard paste: a `DataTransfer` of the base64 files, dispatched as a `paste` event on `[contenteditable=true]` (`cgk_paste_<sheet>.js`). `setInputFiles` does not work on ChatGPT's hidden inputs.
3. **Type and send.**
   - Clear the box first (`execCommand('selectAll')` then `delete`): leftover text gets prefixed to the prompt.
   - Insert the text with `document.execCommand('insertText')`.
   - Click the send button (`button[aria-label="Send"]`; the old `data-testid="send-button"` is gone). Pressing Enter in the expanded box does not send.
   - Set `document.title` to a short label after sending, so a long prompt does not flood the tab list.
   - Take a screenshot and check that the message and its thumbnails are in the chat.
4. **Wait** 20-70 s (rev 2). Poll until the chat holds N images `main img[alt^="Generated image"]` with `naturalWidth > 300` (N = 1 for the drawing, then one more per fix or rod copy) and no Stop button shows; stop on a limit message (`wait<N>.js`). The messages carry no `data-message-author-role` any more.
5. **Download (rev 3.1: the viewer's Download button is gone).** ChatGPT now often returns two variants of one request as thumbnails ("Show generated image N"). Run `hw/webui/classes/js/save_imgs.js`: it opens each variant, fetches its `src` and saves it through an anchor download as `~/Downloads/cgimg_<N>.png`. Then `classes/take2.sh <class> <name>` moves each to `out/<name>_<a|b>.png` and crops the figures (`figs.py`); `classes/rodin.sh <class> <drawing>` takes a rod copy to `out/<drawing>-rod.png` and runs `rodcheck.py`. Judge both variants; keep both files.
   - **Modals.** A "Chat and Work, all in one place" announcement appeared on 2026-12-17 and blocked the send click: close it ("Close dialog") and resend. It also said Plus now has one shared usage meter for higher reasoning, so Medium renders draw it down faster.
   - **Rod copies in a new chat.** When the drawing came from an earlier chat or was edited, `classes/mkrod.sh <class> <sheet> <image>` opens a new chat with the picked image pasted and the rod prompt reworded to "a copy of the attached image".
6. **Validate** (section 6). Accept it, or send a fix (section 7). Then go on to the rod copy, then the next sheet.

## 6. Validation: every render, before the rod copy and before import

### 6.1 Joint trace (anatomy and limbs)

Crop each figure by its bounding box, never by equal grid columns: a neighbour's weapon spilling in reads as a loose part. Scale the crop 4x nearest onto magenta. Order the crops by row clusters of the boxes' vertical centres, then by x (rev 2: grouping by the box top put a crouching lunge after the figure to its right).

**Every sheet is traced, every time (rev 2, user catch 2026-12-17).** A look at the whole sheet is not a trace: the thief walk's top-left figure had three arms (a raised fist, the sword hand and a fist at the hip) and passed a by-eye review. The trace runs on the drawing before its rod copy, and again on any fixed sheet.

A fresh reviewer, a sprite-reviewer agent with no hint of what is wrong, lists with coordinates:
- every sleeve tube: shoulder root, elbow, cuff;
- every glove and fist;
- every trim or cuff band;
- every thigh: which hip it joins, knee, boot.

A figure passes only with exactly 2 arms, 2 hands, 2 legs and 2 boots, each limb joined to its own shoulder or hip. Draw the traces over the crop and keep that sheet with the render.

**The skeleton (rev 3).** The reviewer also marks a skeleton on every figure: shoulder, elbow and wrist of each arm, hip, knee and ankle of each leg, and the line of the weapon. Every judgement of motion and hands is made on that skeleton, never on colour, shading or which fist is nearer the weapon's head on screen:
- **The weapon hand** is found by following the arm that grips it back to its shoulder (front shoulder or back shoulder). The thief's slash still swaps hands between figures, and a reading by screen position missed it.
- **Two-handed weapons:** name which shoulder's hand is nearer the head in each figure. A swap there is logged, not failed on its own (6.6): the ninja's heavy_v1 swaps, every redraw swapped too, and the swap hides as the hands meet at the strike.
- Keep the skeleton overlay with the render; the before/after of any fix (section 7) shows both skeletons.

- **Hidden control.** Every batch includes one known-bad crop (`$TF_WIP_DIR/review/limb-calib/a.png`, three arms), unlabelled. If the reviewer passes it, the whole batch is looked at by eye as well.
- **Hands.** Each hand is named by screen side. The weapon is in the hand the prompt names, the same hand in every figure of one sequence. A swap between sequences (idle to chant) is allowed; a swap inside one is a failure. The walk and run must use the class's carry hand (section 2).
- **Claws.** On a claw class (ninja, knight, black wizard, red wizard), check on the punch sheet that each jabbing fist is closed and clear of the body, so the hand model can find it and fix the claw to it (the D-HW23 probe, which passed on the knight).
- **Facing.** A figure facing right is not a failure: the importer mirrors it (`mirror: [<key>]`).

### 6.2 Pose against the guide

For each figure, compare with the guide's figure in the same place, one item at a time:
- which foot is forward, and the knees;
- the lean;
- where the weapon fist is: above the head, at the chest or at the hip;
- the weapon's line and where its tip points: up-back, down-left, level-left or down-right;
- where the shield is.

Write one line per figure: "F2 lunge: left knee forward, right leg back, sword low-left from the left-side fist, shield tucked right: matches."

### 6.3 Walk and run legs: judged by the skeleton, never by colour

**Rev 3 (user review of the thief and ninja, 2026-12-17). Rev 2's colour method is withdrawn.** Rev 2 named the far leg by a dark hex colour set and gated on a colour diff (`pairdiff.py`). Both went wrong:
- the user's pick, thief walk3_a, has legs that truly trade places at the hips, but its outline barely changes, so the colour diff and a by-eye outline check called it a copy and it was "fixed";
- a fix asking for "the dark leg in front" was met by recolouring the same legs: the later thief walks, the thief run and the ninja run have identical legs in different colours;
- the hex far leg is near-black, so in the frames where it leads, the leg nearest the light is the darkest one (the user: "unnatural").

The rules now:
- **The legs are told apart by where they join the body.** The near thigh starts at the front of the pelvis and is drawn over the far thigh where they cross; the far thigh starts at the back and is partly hidden. A leg swap changes which thigh crosses in front, and where each knee and ankle sits against the torso. Outline alone does not show it: a true swap in a side view keeps nearly the same silhouette.
- **Natural light on both legs.** Both legs keep the class's own colours, lit from the upper left. The far leg is at most one step cooler, the same in every frame. No hex far-leg set, and no prompt or fix that colours a leg to mark it.
- **The skeleton guide.** Every walk and run prompt attaches the user-approved mannequin (`packs/walk_model.py`, image 6) and says to copy only its joints; its light and dark limbs label its sides and are not to be copied as colours (`cg_classes.loco`, `SKEL`).
- **Per figure** the prompt still names which leg leads, which is planted or lifted and where the free fist is, in joint terms, and keeps the two-arm pendulum rule ("exactly two arms; when the free fist is forward there is no fist at the back").
- **The check is a skeleton trace** (6.1): for each figure the reviewer marks hip, knee and ankle of both legs and says which thigh crosses in front at the pelvis, then compares with the mannequin's figure in the same place. CONTACT 1 / CONTACT 2 (STRIDE A / B) must lead with different legs, and so must PASS 1 / 2 (FLIGHT A / B). Colour is never evidence; `pairdiff.py` is retired as a gate.
- **A leg fix describes joints, never colours.** "Bottom-left: the far thigh now angles forward from the back of the pelvis, partly hidden behind the near thigh, which angles back to the toe" and never "the dark leg in front". A colour-only edit (to calm an over-dark leg) is checked afterwards by tracing both versions: no joint may move.
- **Run weapon (rev 3.1).** Every ninja run so far (v1, v2, the recolour, and run4_a, a fresh chat with the new prompt) failed the same way, so treat it as the known failure of a 2 x 2 run: the katana hand moves between shoulders from frame to frame, the grip or blade passes behind or through the forward thigh in a FLIGHT frame (the user's catch: "the sword goes through his thigh"), and the forward thigh is drawn over the trailing one in all four frames, so one leg leads every step. The prompt now says the weapon arm is the same shoulder in every frame, does not swing, and that the whole weapon stays clear of the legs (`cg_classes.py`, the walk / run carry text); run4_a shows that wording alone does not fix it. See section 10 for the experiments.
- The run's view reference must not be the walk (the thief's first run copied it): attach the old run keys. If a run differs from its walk by less than the walk-to-walk distance (the knight's run-bad: diff 6.7 against a real run's 26.5), it is a copy of the walk.

### 6.4 Proportions and look

For each figure, measure the bounding-box height, the head height (helm or hat top to chin) and the feet row:
- The figure height must be within 10 % of the same class's view reference (image 5), scaled to the same box. Size alone never rejects a render: the cutter normalises it (memory: resize-not-regenerate). A head-to-height ratio off by more than 15 % is a design failure (chibi or stretched).
- **Palette.** Map every pixel to the nearest locked class colour. A part whose colour lands more than 6 steps away (5-bit Euclidean) is a colour drift: a gold breastplate, a blue sleeve. Report it per part.
- **Identity.** The look must stay close to the old sheet (U4). Put each new key beside the old one with `hero_identity.py`; the user judges it.

### 6.5 The rod copy

- **Nothing else changed.** Diff the copy against its drawing outside a 20 px band round the rod and the old weapon: under 2 % of pixels over 60 levels, and only 1-px outline flicker in the diff map. Any changed limb or moved figure is a failure.
- **Rev 2.** A copy is sometimes re-rendered about 5 % larger: the pixel diff then reads 70-90 % although the poses are the same, and a scale-normalised diff is still 15-30 % from resampled outlines. When the diff is high, compare pose by pose in the trace (legs and their colours, arms, the rod on the weapon's line, in the same hand). A copy that is a new drawing (the ninja walk's first copy: new poses, the rod in the other hand) is refused: paste the drawing back into the chat and ask again, "change ONLY the weapon, every other pixel stays".
- **A weapon lying on the ground** (DOWN) is replaced by a plain rod with no hand drawn on it (the thief's DOWN grew a fist on it).
- **Rod placement.** In every figure:
  - the rod is in the same hand or hands as the weapon, passing through the fist (green on both sides of it, apart from a rapier's short grip);
  - it follows the weapon's line within about 5 degrees, at its length within about 15 %;
  - it is cyan only at the tip end;
  - it is straight and 3 px thick, with no outline.
- A cyan butt end as well as the tip is a known slip (knight slash, figure 1). The importer takes the tip as the end farther from the fist, so it is not a failure; log it.

### 6.6 Judging a render as a whole (rev 3)

A fix re-renders the whole sheet (the heavy and thrust fixes changed 3-8 % of the figures not named), so it can break what was good: the heavy's redraws twisted the axe handle, the walks lost their real leg swap. Before sending a fix:
- **List every defect of the render**, not just the first one found.
- **Fix only a defect that is visible in play**: a wrong limb count, a weapon in the wrong hand within a sequence, a copied pose, a floating weapon. A slight defect that every attempt shows and that hides in motion (the heavy's grip swap) is logged and accepted.
- **A style nit is the user's call**, never a redraw on its own (the heavy's "hammer-like" axe head).
- **After a fix, compare the result with its source on every figure** (skeleton and look). A fix that adds a defect anywhere is refused and the source kept. When the trade-off is unclear, both go to the user.
- **Keep every version** (`<sheet>_v<N>.png`) and its rod copy; never overwrite a render.

## 7. Fixes

- **One fix per problem.** In the same chat, name the figure, what is wrong and what it must be, in the same per-figure format as section 4.6. Also say which figures stay exactly as they are. Re-attach the guide if the problem is pose drift; the knight's run copied the walk until the run guide was pasted again.
- **At most 2 fix rounds per sheet**, then a new chat with the corrected prompt. After 3 failures it goes to the user as an open item.
- **Every miss the user catches becomes a check here** (HW 11.1, step 5).
- **Attach the source.** A fix or a colour-only edit pastes the picked render into the message ("edit the attached image") so ChatGPT works from it, not from a later rod copy. Name what stays: "keep every other figure and every joint exactly as it is".
- **Wording.** Describe limbs by joints and shoulders or hips. Never ask for a colour to mark a limb. Avoid words a safety filter misreads: the ninja run fix with "katana ... driving ... fist" was refused as harassment; the same fix in neutral terms ("sword", "hand", "leading leg") went through.
- **The user's review (rev 3).** When a class pair's sheets are all drawn, build the comparison page (`hw/webui/check/compare_all.py`: every version of every sheet side by side, the current pick framed, each labelled with what the trace said) and stop for the user's picks before committing. The user picks; the agent never replaces a pick without showing the before and after.

## 8. Import and review

The accepted drawing and its rod copy go to `hero_hw.py` with a `layout.json` (the boxes, the key names, the scale 3.45, the 80 x 80 cell, feet row 76, and each key's grip kind: `front`, `back`, `two_hand`, `drop` or `none`). Then the HW review loop (plan 11.1) runs:
1. the import gates;
2. the weapon lint, W1 to W10;
3. the sprite-reviewer closed loop on every frame strip;
4. one summary page per class for the user.

**The importer reads the full-length rod** (D-HW41 in the HW plan; game repo branch `hw-rod`). Record each rod copy with its drawing:

`python3 -I assets-src/gen/hero_hw.py record <class> <job> out/<sheet>-rod.png <layout.json> --marker rod --drawing out/<sheet>.png`

`gen/hero_grip_rod.py` then reads it:
- only rod pieces touching the key's own figure count, so a long weapon may reach past its guide box;
- a fist is a 3-12 px gap along the rod; a longer gap is the rod behind the figure;
- the tip is the cyan end farther from the fist;
- the rod over the body is filled from both sides, so the torso behind a weapon held in front is whole;
- the measured angle is kept, and the hand fit only slides the grip along the rod to the fist (a rod over 45 degrees off the hand solver's angle is logged for review);
- every grip records the rod's length, a check against the weapon sprite's.

Renders recorded without `--marker rod` keep the half-rod marker of HW 2.4.

## 9. Against the specification: is every pose there for every weapon?

Sources: `terminal-fantasy/docs/HERO_WEAPON_PLAN.md` 2.2-2.6 (the profiles, the class x profile matrix, the job layout) and 11 (D-HW20 to D-HW30); `specs/atb_art_framework.md` 3 (the Tier 1 states); `specs/walk_cycle.md` (the 4-key walk); `npm run hero-profiles` (run 2026-12-17).

### 9.1 How a weapon reaches a pose

Each weapon has a family in `items.yaml`, and `weapon-motion.yaml` maps the family to a profile:

| Family | Profile |
|---|---|
| sword, katana | slash |
| great sword, axe, hammer | heavy |
| rapier, knife (and spear) | thrust |
| staff | bludgeon |
| nunchaku | flail |
| claw, and unarmed | punch |
| bow, gun | bow, gun (Remix) |

A class draws the profiles its gear can reach. Bludgeon draws nothing and plays the slash keys with the staff overlaid. Claw plays the punch keys with the claw fixed to the fist. Every other key (S1, S2, walk, run) has one grip that every weapon is drawn at. So the weapon combinations are covered when every class has:
- its S1, S2, walk and run, with rods;
- one drawn sheet per drawn profile, with a rod for every profile but punch.

### 9.2 The classic 12

| Class | Must draw (`hero-profiles`) | Reaches by gear | Status 2026-12-17 |
|---|---|---|---|
| warrior | slash, heavy, thrust, punch | + bludgeon (staff) | **complete** (Gemini): S1, S2 (S2 v2 plus the offhand and chant fix), walk, run (2 renders), slash, heavy, thrust, punch, all with rods; plus ChatGPT's staff walk test |
| knight | slash, heavy, thrust, punch | + bludgeon, punch with claw | **complete**: S1, S2, walk, run (Gemini); slash, heavy, thrust, punch, rods for run, slash, heavy and thrust (ChatGPT) |
| black mage | slash, thrust, punch | + bludgeon | **complete** (Gemini): S1, S2, walk, run, S3 (two-hand staff swing), knife thrust, slash, punch. The walk rod is the old thick marker and needs a thin-rod redo |
| black wizard | slash, thrust, punch | + bludgeon, punch with claw | **complete** (Gemini): S1, S2, S3, walk, run, knife, slash, punch, with rods. The first knife figure's rod has a small kink |
| thief | slash, thrust, punch | | **complete for the slashing rod, user-approved, on `hw`** (ChatGPT): s1, s2, walk (walk3_a), run (the recolour with FLIGHT B redrawn alone, far leg leading; whole-sheet rod copy), slash (slash3_b), thrust, punch. Knife and fencing rod copies of S1, S2, walk and run still to make (section 0.2) |
| ninja | slash, heavy, thrust, flail, punch | + bludgeon, claw | **committed** on `hw` ca522104 (user-approved): s1, s2, walk (walk_a), slash, heavy (heavy_v1), thrust, flail (F3 fix), punch, with rods. **Run open**: every render fails (6.3); claw check on punch not yet done |
| monk / master | slash, flail, punch | + bludgeon | not started (15 each) |
| white mage / white wizard | slash, heavy, punch | + bludgeon | not started (15 each, with the staff swing) |
| red mage / red wizard | slash, heavy, thrust, punch | + bludgeon; red wizard + claw | not started (17 each, with the staff swing) |

About 94 renders are left for the six classes not started (monk and master 30, white mages 30, red mages 34), plus the ninja run and fixes. The thief / ninja round took about three renders per sheet once fixes and rod copies are counted, not one. At the pilot's pace (about 4 minutes a render, every one right first time) that is roughly 8-9 hours of ChatGPT time, paced by its usage limits.

### 9.3 Decisions and open items

1. **Walk and run keys (decided 2026-12-17).** Each key is drawn once: S2 is a 2 x 2 of OFFHAND, CHANT_B, ITEM and EVADE; the 4-key walk and run sheets are the only locomotion (section 2, table 2.1). The HW plan's job A2 needs this change.
2. **The marker (done 2026-12-17, D-HW41).** `hero_hw.py record --marker rod` reads the full rod through `gen/hero_grip_rod.py` (section 8); on branch `hw-rod`, not yet merged.
3. **The carry hand (decided 2026-12-17).** Near or far, chosen per class, the same in its walk and run (warrior: far; mages: near). The walk spec's "far hand" default becomes "the class's carry hand".
4. **Staff swing (decided 2026-12-17: keep).** A drawn two-handed `staff` profile for the six mage classes, through a class override (`classes.<id>.override: {staff: staff}`); the black mages' S3 is its first use. The other staff users play staves on the slash keys.
5. **One carry for every weapon: superseded by section 0.2** (a rod copy per equippable rod type on every weapon-holding sheet).
6. **Claw grips.** Checked on every claw class's punch sheet (section 6.1); passed on the knight; still to do for the ninja, black wizard and red wizard.
7. **The nunchaku's rod.** The rod marks only the stick in the hand, because the importer places the weapon as one rigid sprite by a grip point and one angle; the chain and the swinging stick are already in the weapon's own drawn frames (HW 2.5), and a bent chain has no single line to measure. This is how the rod is drawn, not a limit on the pose.
8. **Hurt.** Our S1 sheets draw a weapon in HURT; the importer stows it there (`stow: true`).
9. **Not in scope here.** The 52 user-rendered classes (HW P5), Remix's bow, gun and spear profiles (P6), Tier 2 command poses, and the weapon sprites themselves (HW 2.5).

### 9.4 Verdict

For the classic 12, this process draws every key HW requires. The class x profile matrix maps every reachable weapon family to a drawn profile, plus bludgeon on the slash keys and claw on the punch keys. Under the spec's own rules, every weapon combination is covered.

The importer reads the full rod (9.3 item 2, branch `hw-rod`). The decisions are recorded in 9.3.

## 10. Next steps and open experiments (2026-12-17)

Where the work stands: the thief and ninja are drawn; the user picks from `$TF_WIP_DIR/review/chatgpt-classes/compare/index.html` (built by `hw/webui/check/compare_all.py`; add each new version's trace result to its `NOTES`). Ninja committed except its run; thief waits for sign-off on its new slash and recoloured run. The six classes left (monk, master, white mage, white wizard, red mage, red wizard) wait for the user's go-ahead and use rev 3.

### 10.1 Experiment A: the run drawn one figure per chat (worked on the thief's FLIGHT B, section 0.6; next the ninja run)

Why: in a 2 x 2 sheet ChatGPT draws one pose four times with small changes, so hand and leg rules per figure are not kept (6.3). Rewording has not helped in five renders.

1. Make four prompts from the run prompt, one per figure (STRIDE A, FLIGHT A, STRIDE B, FLIGHT B). Each attaches the hero, the katana, the view reference and only that figure's skeleton (crop `classes/skel/run_near.png` to its quarter), and spells the hip layering for that figure in joints ("this figure: the RIGHT-side thigh starts at the front of the pelvis and is drawn over the other").
2. Each in a new chat; one figure on magenta at the size of image 5.
3. Assemble the four into the 2 x 2 at the guide's places with the feet on each row's ground line (write a small `classes/assemble.py`; scale so every figure is the same height as the class's walk figures).
4. Skeleton-trace each figure (sprite-reviewer, with the 6.3 questions: weapon shoulder, weapon clear of the legs, which thigh is on top, the free fist) and the set as a cycle.
5. The rod copy per figure (paste the assembled sheet; or one figure per chat if it redraws).
6. Pass criterion: the same weapon shoulder in all four, nothing through a leg, STRIDE A / B and FLIGHT A / B led by different thighs at the hip, the look the same in all four (palette and size, 6.4). If it passes, use it for every run (and any walk that fails the same way); write the outcome back into 6.3.

### 10.2 Experiment B: fall-backs if A fails

- **B1, pose on the skeleton.** Attach the skeleton figure as the only pose authority and the pose guide not at all (the guide's warrior may be what is being copied).
- **B2, weapon off the legs.** Carry the katana held back along the forearm, blade trailing behind the body and above the knees (a common ninja run), so it cannot cross a thigh; this changes the carry, so ask the user first (the walk carries it low-forward).
- **B3, Gemini web** for the run only (the warrior's runs came from Gemini); the user accepted Gemini's walk once over a gate-passing ChatGPT one (memory: walk-pilot-gemini-accepted).
- After three failures the run goes to the user as an open item (section 7).

### 10.3 Carry-overs

- Thief: done (section 9.2). `classes/commit_class.py` appends a second `<class>:` block to `hwc_renders.yaml` when the class is already there: merge it by hand (a duplicate key).
- Order agreed with the user: the ninja run; the knight imported end to end with per-type rods (its 16 missing rod copies first); monk and master; the four mages; the per-type rod backfill of warrior, thief, ninja and the black mages; import all 12; integrate.
- Ninja: claw check on its punch sheet (6.1 Claws).
- Earlier: the black mage walk's thin-rod redo; the knight thrust's 84 px lunge; white_wizard G14 (staff / haft); the ninja S1 / S2 blade clipping its cell; the DEFEND rod split.
- Nothing of this is recorded in `hero_hw.yaml` yet (section 8 import), and the tools repo changes (`cg_classes.py`, this spec, `check/compare_all.py`, `classes/`) are uncommitted: ask the user before committing the tools repo.

## 11. The new classes: the rod-first route (rev 3.3, 2026-12-18)

The 52 new classes (each a `copyOf` one classic class) are not drawn by sections 2 to 4. Their route is `terminal-fantasy/docs/HERO_NEW_CLASS_ART_PLAN.md` (its section 0, the user's decisions N1 to N5, wins) and its tooling is `hw/webui/newclass/` (README there). What differs from the classic route:

- **No real-weapon drawing (N4).** The first render of a sheet is the rod drawing: the hero holds the marker rod of the class's base type (sword or pole, the model's recipe), at a length and fist place stated in the prompt, since there is no drawn weapon to measure it against (a departure from 0.4 and 6.5). The second render, in the same chat, is the bare copy (every rod removed, fists closed). The body of every key comes from the bare copy and the grips from the rod drawing.
- **Sheets:** A (3 x 3 static, section 2's S1), W (2 x 2 walk), C (3 x 3, three attack profiles, one per row), D (the four action keys, plus the punch row for a class with four or more drawn profiles), E (the flail row of a ninja copy). No run sheet (N5): the run keys play the walk keys faster.
- **A rod copy per weapon type (N1, 0.2 stands)** on sheets A, W and D: a copy of the rod drawing with only the rod's length and grip changed (0.3). A promoted class may drop types on its card, never the slashing blade.
- **The promoted class is drawn from the base's accepted drawing (N2):** "the same figures, the same poses, redrawn"; the keys the base does not draw take their pose from the promoted class's own model.
- **The per-pair card** (`newclass/cards/<base>.yaml`, `card.py`) is agreed with the user before the renders: model, profiles, rod types, personality lines, motion overrides, painted props, the signature weapon kept or dropped (N3), the cell size, what the promoted class changes.
- **Inputs:** `guide.py` composes the pose guide from the classic model's approved hw cells with rods drawn at the recorded grips, the layout and the look image; `prompt.py` writes the prompts and the senders.
- **Checks before the next render:** `checks.py layout` (count, boxes, feet within 6 px), `checks.py rods` (one straight rod per holder, none on HURT and punch; the length against the stated one is printed, a NOTE past 15 %, never a FAIL since 2026-12-25), `checks.py bare` (the copy scaled to the drawing by nearest, at most 2 % changed outside the rod band and fist boxes, no green or cyan left, boxes within 2 px). Sections 5 to 7 (running it, the joint trace, the hip line, judging a render whole, fixes) apply unchanged.

**Rev 3.4 (2026-12-20, pass RA; `terminal-fantasy/docs/REMIX_ATTACK_PLAN.md` 3, 5.1, 5.3).** For the variant pairs the bullets above change as follows; `hw/webui/newclass/README.md` is the reference:
- **Moves, not profiles.** Sheet C holds one row of three keys per move of the pair's card (`MV_<ID>_K1..K3`, a fourth move on sheet E); the pose paragraphs are the card's.
- **Sheet D** is always the four action keys as a 2 x 2: no punch row.
- **A copy per hold group, not per weapon type**, on sheets A, W, D and the attack sheet; on an attack sheet only for the rows whose move serves the group. New groups: longgun, bow, object, float, mount.
- **Dual:** a `place: dual` class carries two rods in one drawing, the second in a second marker pair (orange `#FF8000`, blue `#0000FF` tip, or the card's own); `checks.py rods` counts and measures both.
