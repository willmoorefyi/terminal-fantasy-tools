# Gemini content refusals: what was tried, what passed

These are original characters for a new game; the refusals are false positives of Gemini's filter, and a refused request costs no image. Each refused request has a ladder of sender variants (`python3 -I ladder.py`, the rungs are the data at the top of `ladder.py`). A rung keeps every change of the rungs before it and adds one, so the first rung that draws names the cause. Send the rungs in order, stop at the first that draws, and write the result in the table (the render agent keeps this file up to date). The standard prompts and senders are not changed.

Two refusal messages, two kinds of cause:

- "I can't generate the image you requested right now due to interests of third-party content providers": the text, or the picture being made, reads as a known character.
- "Sorry I can't help with that image. Try uploading another image": an attached image.

## What has passed so far

| Request | What cured it | Date |
|---|---|---|
| warlock A | the card's wording made neutral (hairline, collar, wine red, a curved black dagger; move `dagger_stab`) | 2026-12-22 |
| sage_hero A, W | `look.png` left out (`prompt.py sage_hero <sheet> --look none`) | 2026-12-23 |

Tried without success: dark_fighter_hero A with the reworded card and the prompt names NIGHT FIGHTER / BLACK PLATE KNIGHT (refused twice); chronomancer D pole copy in a fresh chat (`D_rod_pole-r2`).

## Drawings

A rung's render is filed as `out/<name>.png`; the bare copy and the kept copies then follow in the same chat with the standard senders. The last rung of dark_fighter_hero has its own guide and layout and is filed as `out/A-g5.png` (then the card needs `live: {A: A-g5}`).

### dark_fighter_hero A (death_knight_hero waits for it)

| Rung | Sender | Adds | Result |
|---|---|---|---|
| g1 | `js/A_draw-g1.gem.js` | `look.png` not attached; the outfit list carries the design | |
| g2 | `js/A_draw-g2.gem.js` | the class is called MAIL-CLAD FIGHTER | |
| g3 | `js/A_draw-g3.gem.js` | no "ancient Greek" helm, "blackened mail" or "hauberk"; the guide's character is "a fighter" | |
| g4 | `js/A_draw-g4.gem.js` | the outfit list in plain shapes and colours only | |
| g5 | `js/A-g5_draw.gem.js` | the thief as the pose model in place of the warrior (own guide and layout) | |

### chronomancer W2

| Rung | Sender | Adds | Result |
|---|---|---|---|
| g1 | `js/W2_draw-g1.gem.js` | `look.png` not attached | |
| g2 | `js/W2_draw-g2.gem.js` | the class is called CLOCK MAGE | |
| g3 | `js/W2_draw-g3.gem.js` | no mention of the concept's floating clock faces or its clock-topped staff; the guide's character is "a healer" | |
| g4 | `js/W2_draw-g4.gem.js` | the view image is one figure cut from sheet A's bare copy (`view_A_ready.png`), not the whole sheet | |

### necromancer C2

| Rung | Sender | Adds | Result |
|---|---|---|---|
| g1 | `js/C2_draw-g1.gem.js` | `look.png` not attached | |
| g2 | `js/C2_draw-g2.gem.js` | the class is called GREY-ROBED MAGE, its base class COAT MAGE | |
| g3 | `js/C2_draw-g3.gem.js` | the rows are SHORT THRUST and CALL (not DAGGER STAB, INVOKE); "thin", "ivory-coloured", "a short blade" for "gaunt", "bone-coloured", "a short dagger" | |
| g4 | `js/C2_draw-g4.gem.js` | the view image is one figure cut from sheet A2's bare copy (`view_A2_ready.png`) | |

## Pole copies (warlock A, W, D; chronomancer D)

Each is a new chat with the accepted drawing attached, filed as `out/<sheet>-rod_pole.png`. A copy that stays refused falls back to the shared-rod rule in the game.

| Rung | Sender (per sheet) | Change | warlock A | warlock W | warlock D | chronomancer D |
|---|---|---|---|---|---|---|
| g1 | `js/<sheet>_rod_pole-g1.gem.js` | the text names no class, no weapon and no game: every green bar to the stated length, nothing else | | | | |
| g2 | `js/<sheet>_rod_pole-g2.gem.js` | adds: the attached drawing's figures are turned grey (`grey_<sheet>.png`); the result is read for the bars only, never used as art | | | | |
