# Orchestrator rulings for the sword pass (they override the design and WP reports where they differ)

R1. Rubric: the frozen judge rubric is hw/sword_eval/rubric.md of terminal-fantasy-tools (revision 4; scratch copy
$TF_WIP_DIR/hw/sword-v1/tools/rubric.md, first at ~/temp/ff-game/hw/sword-v1/tools/rubric.md).
    Its numbers are the acceptance numbers: a sword tip at most 2 px under the ground line; the blade visible
    from the fist outward (depth rule); at impact the blade reaches toward the enemy on the line of the arm.
R2. G6 guard clause (guard at least 50 % showing on `front`): REPORT-ONLY, not a hard limit and not a solver
    limit. Reason: it fails correct holds of shapes whose guard lies under the fist (sabre 27/81, short sword
    37/52) and made 81 provisional rows infeasible. The handle clause (at least 4 px of handle under the fist)
    and the blade clauses stay hard.
R3. G8 mask size: max 121 px (a 9 px box grown 1 px), not 81. Colour share 0.30 as WP4 calibrated.
R4. G11: a hold row is one placement for every art shape and for every animation that shows the frame. Where
    today's placement of an in-scope frame differs between art shapes (ground rule) or between animations
    (monk and master `ready`: back in the walk, front in idle), the difference is allowed and listed; `keep`
    is judged against the reference shape (the longest blade the class can equip) in the idle animation.
R5. Layer of `ready` for monk and master: one layer in every animation (no flicker between idle and walk). Take
    the layer D-HW40 gives the idle hand; if that hides the sword (G6 or G15 fail), propose `front`.
R6. Thief `defend`: the user has not answered which hand. Keep the solver's result; list it as an open question.
R7. `can_hold: false` on the weapon hand (open or pointing hand): order of remedies is (1) another angle or
    point if the gates pass with the hand as drawn and a blind judge accepts it, (2) the other hand where D-HW40
    allows, (3) a fist transplant through the native patch layer, (4) a ChatGPT redraw, last, in one batch.
R8. Hero-art leftovers (marker stubs at the hands): only those that still show with the sword drawn are in
    scope for this pass; they are erased through the native patch layer when a judge flags them.

## Added after WP5 (first integration)

R9.  Hand names. The labellers named the fists by image position (`lead` = left-most). `weaponHands` names the
     arms. Where today's sword grip sits in a labelled fist box that the record calls the other hand (heroes drawn
     facing right on run frames; the sword arm cocked back across the body on wind-up frames; the rear arm swung
     across to the front on thief strike frames; knight `run_a`), the weapon fist is the labelled fist that holds
     today's grip. Record it as such (exchange the two hands in the record with `crossed: true` and a note); do
     not edit the answer files.
R10. Two-hand grip. When the answers put both hands on one box (master `slash_wind`, `slash_follow`, `slash_b3`),
     that box is the weapon fist; the record may give both hands the same box.
R11. Mask pieces. The fist mask keeps only the connected piece that contains (or is nearest to) the fist centre;
     stray hand-colour pixels of a neighbouring part at the box edge are dropped. G8 then requires one piece.
R12. G11 on `keep` rows: the allowed region is the union of the fist box grown 1 px and the old fist patch's
     bounding box (the old patch reached past the fist).
R13. Kneel with a planted fist. When the weapon fist of a kneel frame rests on the ground (its box bottom within
     3 px of row 77), the intent is "the sword lies along the ground from the planted hand": preferred 0, window
     337.5 to 22.5 (blade toward the enemy, flat on the ground, at most 2 px under the line). The "tip on the
     ground in front" window applies only to a fist held above the ground.
R14. Lock rows. Where the solver has a pick that meets the frame's own limits and breaks only continuity with a
     neighbour (G5), write it as a `lock` row with that `why`. G5 stays hard for unlocked rows; for a locked row a
     G5 excess is listed (report-only) and the blind judges rule on the strip.
R15. Loose hands. `can_hold: false` on the weapon hand no longer makes a row infeasible. The row is solved under
     the same limits (in the fist, wrist, intent, ground, visible, depth) and flagged `loose_hand: true`; a blind
     judge decides whether the hand as drawn reads as holding. A hidden weapon hand stays `back`, no mask.
R16. Anything still infeasible after R9 to R15 keeps today's placement, is listed, and goes to the fix rounds.

## Added after fix round 1 (placement)

R17. Two-hand grips. On a frame whose two labelled fists touch or overlap and both hold the sword (wind-ups of
     monk, ninja, black_mage and the like), the row may carry `two_hand: true` with an `over_extra` rect on the
     second fist. For such a row, G15 allows that rect to cover the weapon and measures `start` from the far edge
     of the second fist (the blade must be visible from the outer fist outward). G8 counts each fist as a piece.
R18. Test H8 (`weaponHands.test.ts`) accepting a hand-set lock row's layer for a blade is confirmed: it states
     what gate G9 already allows. A lock row's layer exception needs `lock` plus `why`.
R19. Harness. Round 1's judges saw frames drawn by a renderer that did not draw the fist mask, so its Q4 ("hilt
     over the fingers") findings on front holds are void. The renderer is fixed (tools/compose.py; 0 px differ
     from the game's twin over 612 frames). Every later round re-checks that parity before packets are built.

## Added after fix round 1 (stubs)

R20. G13 box clause. A patch that only ERASES pixels may shrink the figure's bounding box by up to 8 px on a side
     (a stub is often the figure's extreme); a patch may never grow the box by more than 2 px.
R21. `assets-src/gen/hero_hw.yaml` may be edited BY HAND, minimally and keeping every comment, for two things
     only: (i) locking a class's `hand_colours` to the set it has before the stub patches, so erasing grey or gold
     stubs does not shift the hand fit and move grips of other weapons (red_wizard); (ii) re-marking a locked grip
     that sat on an erased fragment (white_wizard `slash_follow`), onto the fist. `hero_hw.py record` stays banned.
R22. Other weapons after the stub patches: a recorded grip of a non-sword frame may move only where the stub it
     sat on was erased (list each: class, frame, old and new point); everything else must be unchanged (G11).

## Families (after F0)

R23. Hammers and axes (`haft`): the carry grip (D-HW39) is retired; the hand is on the lower haft, the head away
     from the hand, on every frame. Idle is a ready hold (head up and forward or resting low in front), not level
     and stiff; the walk stays within 45 degrees of `ready`. Kneel frames agree with each other (one hold through
     kneel_in2, kneel, kneel_b): the head rests on the ground in front, the hand on the haft.
R24. Staffs: the user's rules stand (full-length pole; idle and kneel upright and planted; elsewhere gripped at the
     middle, rotating about the hand, never end for end; never hidden). Priority when they collide with the layer
     rule: the pole must show on both sides of the fist and read as held. Per frame choose, in this order: the mid
     grip on the hand's own layer if it passes; a `front` hold with the fist mask when the weapon fist is drawn in
     front of or free of the torso; for walk and run, an upright carried pole (walking-staff hold) if the mid grip
     cannot show; never a `front` hold from a fist that is drawn behind the body. Thresholds F0 set by guess
     (`share`, `sideMin`) may be re-measured against holds that read as held by eye, with the evidence stated.
R25. Family work happens on branch `hw-fam` (and side branches cut from it), never on `hw-sword`; `hw-sword` is
     merged INTO the family branch when the sword fix round lands.
