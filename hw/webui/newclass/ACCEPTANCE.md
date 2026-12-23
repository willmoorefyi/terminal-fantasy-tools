# Acceptance rules for hero sprite renders

This file is the one authority for accepting or rejecting a render of a hero sheet, a copy or a fix. `checks.py`, `fix.py`, `prompt.py` and `send.py` point here. The rules are the user's rulings; each carries its date. Read it before rejecting a render, before spending another request on a sheet and before preparing a fix pack.

## NOT a defect: never spend a render or a fix pack on it

- N1. The weapon is in a different hand in a separate pose or sequence than in READY (idle): CAST, CHANT, CHANT_B, ITEM, an attack move, the victory poses. Each sequence may have its own weapon hand. (First ruling 2026-12-16, restated 2026-12-21.)
- N2. A figure faces the other way: the importer mirrors it. (2026-12-16)
- N3. A figure's size or a rod's length is off: both are normalised in the cutter. Judge the design only. (2026-12-16)
- N4. A pole or a long rod dips below the ground line. (2026-12-20)
- N5. Walk contact frames whose legs read as alternating by the hips (the hip joins and which thigh overlaps), even when the two legs' colours are close. (2026-12-17)
- N6. A weapon, fan, whip, blade or rod drawn across the hero's face or head: never a reason to reject, re-render or flag a figure (the user: "I don't care about weapons covering faces"). (2026-12-23)

## IS a defect

- D1. The weapon changes hands INSIDE one sequence: between the keys K1..Kn of one move, or between walk frames. (2026-12-16, restated 2026-12-21)
- D2. A rod held by no fist: in the air, leaning on the body or lying beside the figure, where the figure is meant to hold it. (2026-12-21)
- D3. A third arm or hand, or two arms from one shoulder. (2026-12-17)
- D4. A walk that does not alternate feet. (2026-12-17)

## How to judge

- J1. Judge the render whole. A fix re-renders everything it touches, so fix only defects that show in play. (2026-12-17)
- J2. A defect that every attempt shares is a wording problem: fix the wording (the card, `poses.py`, `words.py`), do not re-roll. (2026-12-17, restated 2026-12-21)
- J3. Style nits go to the user; keep every version, the user picks from the compare page. (2026-12-17)
- J4. A sheet costs two images, the drawing and its bare copy. No weapon-group copies for knife, sword, fencing, nunchaku / whip, heavy, object, or a pole group that holds only spear / polearm / harpoon: the game places those weapons from the one base rod by a per-family data rule (the user could not tell the drawn copies from the base rod's hold). Two copies are KEPT, on the non-attack sheets A, W and D only: the `pole` copy of a class whose families include `staff` and whose base group is not `pole`, and the `longgun` copy of a class whose base group is not `longgun`. No copies on sheet C in any case. No single-figure fix renders unless the defect breaks play, and then batched; nothing prepares fix packs by default. (2026-12-21)

## How the tools follow these rules

- `checks.py skeleton` does not fail a figure for N1: where the rod's fist sits at the pose model's other hand, the `place` and `arm` lines are read against that hand and say so, and the one-arm `sequence` line is asked only of the walk, the victory pair and each move's own keys. Its `fist` line is the coarse reading of D2. Lengths and sizes (N3) are reported by `checks.py rods` and `layout` as numbers; they are not reject reasons.
- `fix.py` refuses a fix of separate poses only (CAST, CHANT, CHANT_B, ITEM, VICTORY, VICTORY_B) whose stated reason (`--reason "..."` and the card's `corrections` for those keys) is only a hand that differs from READY's. `--force` overrides and prints why it should not be needed.
- The prompts ask for one weapon arm inside each attack and inside the walk (D1), for a closed fist on the rod and for exactly two arms (D2, D3). They do not ask a separate pose to use READY's hand.
- `prompt.py` and `fix.py` write the drawing, its bare copy and only the copies J4 keeps, chosen from the card's `families` and `base_group` (`copies.kept_groups`). `--copies` is the opt-in for every group's copy, for a later exception. On an attack sheet each move's row keeps its own rod, at its family's length.

## Redraws the user ordered (2026-12-22)

Rule J4 (no fix renders by default) is lifted for exactly this list, each a drawing and its bare copy, plus the kept pole copy where the plan keeps one. Whole sheets are second versions (`prompt.py <class> <sheet> --as <name>`), single figures are fix packs (`fix.py ... --tag u1 --reason`); nothing accepted is overwritten.

- chronomancer sheet W (`W2`): the robe floor-length as on sheet A.
- druid sheet A (`A2`): branching stag antlers, as on W, D and C.
- valkyrie turn strike K2: the shield and the weapon on the same arms as K1, K3, K4, K5. Reworked 2026-12-23 (`-u2`): the shield punch came back with the arms swapped in every attempt, so K2 is now a jab by the weapon arm with the shield held against the body.
- sky captain swoop cut K1: the weapon in the arm of K2 and K3.
- blade dancer sheet D (`D2`): the low braid only, the cape to the knee.
- paladin CHANT_B: the shield on the arm.
- ranger throw K1: two arms, one from each shoulder; the spear arm is K2's.
- apothecary WALK_C: the legs opposite to WALK_A.
- necromancer, all sheets (`A2`, `W2`, `C2`, `D2`, `E2`), nearer the concept; the other sheets attach `A2`'s bare copy (`--view A2`) once it is accepted.
- abyssal knight, a new row `drill_punch` (sheet E): released 2026-12-23; the gauntlet becomes the concept's conical drill in the contact figure only, a gauntlet before and after; no marker rod on the sheet.
- beastmaster and summoner `cut`: cancelled 2026-12-23; the user drops the knife and the axe from both classes (beastmaster: whip, claw; summoner: whip, staff, claw) and the cards no longer hold the move.
