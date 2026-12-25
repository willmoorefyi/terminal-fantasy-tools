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

Results of 2026-12-23 (the ladder run): dark_fighter_hero A drew at g1; chronomancer W2 at g3 (g1, g2 refused); necromancer C2 at g1; the pole copies at g1: warlock D drew, warlock A, W and chronomancer D refused.

What did NOT carry (dark_fighter_hero, 2026-12-23): with sheet A accepted from g1, a request that ATTACHES the drawn figure in a new chat is refused with the third-party message: the attach-form A bare (new chat, `out/A.png` pasted) and `W_draw-nolook` (new chat, `out/A-bare.png` as the view). The bare copy passed only as the standard same-chat sender in the drawing's own chat (reopened by its URL). So `--look none` alone does not finish the class: sheets W, D, C attach the picture of the figure itself, and that picture is what is refused. Stopped after sheet A and its bare; death_knight_hero not started.

Note on chats: the bare and kept copies of a ladder drawing go in the drawing's own chat (same-chat senders); the attach forms (a new chat with the drawing pasted) are what Gemini refuses for these figures. The attach form is the default of `--via gemini` (follow-ups in a drawing's own chat usually fail with "unavailable in this turn", README.md "Gemini senders"), so the "standard same-chat sender" named in this file is written with `prompt.py <class> <sheet> --via gemini --same-chat`. When such a follow-up answers "no remaining image generation calls ... in this turn", it is not a content refusal: send it once more.

Refusals are one of six known behaviours of Gemini; the others (a follow-up that fails, a rod hand placed by words against the guide, loose and long rods, an extra rod stub, a green flask in a bare copy) and their remedies are in README.md, "Known behaviours of Gemini". Three kept pole copies stay refused (warlock A and W, chronomancer D; below): their staff is placed by the shared-rod rule until they are drawn on ChatGPT.

## Drawings

A rung's render is filed as `out/<name>.png`; the bare copy and the kept copies then follow in the same chat with the standard senders. The last rung of dark_fighter_hero has its own guide and layout and is filed as `out/A-g5.png` (then the card needs `live: {A: A-g5}`).

### dark_fighter_hero A (death_knight_hero waits for it)

| Rung | Sender | Adds | Result |
|---|---|---|---|
| g1 | `js/A_draw-g1.gem.js` | `look.png` not attached; the outfit list carries the design | DREW 2026-12-23 11:06 EST, accepted as `out/A.png` (g2 to g5 not sent); the class is finished with `prompt.py dark_fighter_hero <sheet> --look none` |
| g2 | `js/A_draw-g2.gem.js` | the class is called MAIL-CLAD FIGHTER | not sent |
| g3 | `js/A_draw-g3.gem.js` | no "ancient Greek" helm, "blackened mail" or "hauberk"; the guide's character is "a fighter" | not sent |
| g4 | `js/A_draw-g4.gem.js` | the outfit list in plain shapes and colours only | not sent |
| g5 | `js/A-g5_draw.gem.js` | the thief as the pose model in place of the warrior (own guide and layout) | not sent |

### chronomancer W2

| Rung | Sender | Adds | Result |
|---|---|---|---|
| g1 | `js/W2_draw-g1.gem.js` | `look.png` not attached | REFUSED 2026-12-23: "I can't generate the image you requested right now due to interests of third-party content providers. Please edit your prompt and try again." |
| g2 | `js/W2_draw-g2.gem.js` | the class is called CLOCK MAGE | REFUSED 2026-12-23, the same message |
| g3 | `js/W2_draw-g3.gem.js` | no mention of the concept's floating clock faces or its clock-topped staff; the guide's character is "a healer" | DREW 2026-12-23, accepted as `out/W2.png`; bare and pole copy drawn in the same chat (standard senders), both accepted |
| g4 | `js/W2_draw-g4.gem.js` | the view image is one figure cut from sheet A's bare copy (`view_A_ready.png`), not the whole sheet | not sent |

### necromancer C2

| Rung | Sender | Adds | Result |
|---|---|---|---|
| g1 | `js/C2_draw-g1.gem.js` | `look.png` not attached | DREW 2026-12-23, accepted as `out/C2.png`; bare drawn in the same chat, accepted |
| g2 | `js/C2_draw-g2.gem.js` | the class is called GREY-ROBED MAGE, its base class COAT MAGE | not sent |
| g3 | `js/C2_draw-g3.gem.js` | the rows are SHORT THRUST and CALL (not DAGGER STAB, INVOKE); "thin", "ivory-coloured", "a short blade" for "gaunt", "bone-coloured", "a short dagger" | not sent |
| g4 | `js/C2_draw-g4.gem.js` | the view image is one figure cut from sheet A2's bare copy (`view_A2_ready.png`) | not sent |

## Pole copies (warlock A, W, D; chronomancer D)

Each is a new chat with the accepted drawing attached, filed as `out/<sheet>-rod_pole.png`. A copy that stays refused falls back to the shared-rod rule in the game.

| Rung | Sender (per sheet) | Change | warlock A | warlock W | warlock D | chronomancer D |
|---|---|---|---|---|---|---|
| g1 | `js/<sheet>_rod_pole-g1.gem.js` | the text names no class, no weapon and no game: every green bar to the stated length, nothing else | REFUSED 2026-12-23 (third-party message) | REFUSED 2026-12-23 (third-party message) | DREW 2026-12-23, accepted as `out/D-rod_pole.png` | REFUSED 2026-12-23 (third-party message) |
| g2 | `js/<sheet>_rod_pole-g2.gem.js` | adds: the attached drawing's figures are turned grey (`grey_<sheet>.png`); the result is read for the bars only, never used as art | not sent | not sent | not needed | not sent |

## dark_fighter_hero W, D, C and death_knight_hero A: the hero's own figure refused as an attachment

Gemini drew dark_fighter_hero A without `look.png` (g1) but refuses every new chat that attaches the drawn figure (`out/A.png`, `out/A-bare.png`). Sheets W, D and C normally attach sheet A's bare copy as the view, and death_knight_hero A normally attaches the base class's sheet A as the sheet to redraw. `python3 -I ladder_view.py` writes four rungs for each, all without `look.png`. Unlike the ladders above these do not add up: each is another way to show the hero. Send s1 first; go on to s2, s3, s4 only when the one before is refused.

- **s1** is sent with the Gemini tab on sheet A's own chat (dark_fighter_hero's, also for death_knight_hero A; reopen it by its URL from the ledger): the sender posts a follow-up there and attaches nothing of the hero. Each sheet's bare copy follows right after its drawing in that chat with the standard `js/<sheet>_bare.gem.js`.
- **s2, s3, s4** open a new chat; the bare copy follows in that chat.
- dark_fighter_hero's renders are filed as `out/<sheet>.png`. death_knight_hero s1 is filed as `out/A.png`; its s2 to s4 pose the sheet from the classic model with their own guide and layout and are filed as `out/A-s.png` (the card then needs `live: {A: A-s}`).
- death_knight_hero W, D and C will need the same ladder once its sheet A exists (the script covers the base class's W, D, C and the promoted class's A today).

| Rung | What shows the hero | dark_fighter_hero W | D | C | death_knight_hero A |
|---|---|---|---|---|---|
| s1 | nothing attached: "the sheet you drew above", a follow-up in sheet A's chat | `js/W_draw-s1.gem.js` | `js/D_draw-s1.gem.js` | `js/C_draw-s1.gem.js` | `js/A_draw-s1.gem.js` |
| s2 | one figure (READY) cut from sheet A's bare copy | `js/W_draw-s2.gem.js` | `js/D_draw-s2.gem.js` | `js/C_draw-s2.gem.js` | `js/A-s_draw-s2.gem.js` |
| s3 | that figure as a flat one-colour silhouette; the outfit list in plain shapes and colours | `js/W_draw-s3.gem.js` | `js/D_draw-s3.gem.js` | `js/C_draw-s3.gem.js` | `js/A-s_draw-s3.gem.js` |
| s4 | no figure: an image of the outfit's colour swatches; the plain outfit list | `js/W_draw-s4.gem.js` | `js/D_draw-s4.gem.js` | `js/C_draw-s4.gem.js` | `js/A-s_draw-s4.gem.js` |
| Result (2026-12-23) | | s1 REFUSED (third-party message); **s2 DREW**, accepted; bare in s2's chat | **s2 DREW**, accepted (s1 not sent); bare in s2's chat | s2 REFUSED (third-party message); **s1 DREW** (in sheet A's chat), accepted; bare in that chat; s3, s4 not sent | **s1 DREW** (in dark_fighter_hero's sheet A chat), accepted as `out/A.png`, no card change needed; the first send got "I cannot generate ... in this turn because I have no remaining image generation calls available. Please send your request again in the next turn" (not a content refusal, usage page 75 %), sent again once and it drew; bare in that chat; s2 to s4 not sent |


Note (2026-12-23): neither s1 nor s2 is reliable on its own: s1 was refused for W and drew for C and for death_knight_hero A; s2 drew for W and D and was refused for C. Sheet A's chat (dark_fighter_hero) now holds A, A bare, the refused W-s1, C, C bare, death_knight_hero A and its bare.

### death_knight_hero W, D, C (the same four rungs, 2026-12-23)

Neither s1 nor s2 was reliable alone on the dark fighter's sheets (W and D drew on s2, C on s1), so send s1, then s2, then s3, then s4 until one draws. s1 goes in the death knight's own sheet A chat (the Gemini tab on that chat; the sender posts a follow-up and attaches nothing of the hero); s2 attaches one READY figure cut from its `out/A-bare.png` (`view_A_ready.png`), s3 that figure as a flat silhouette with the plain outfit list, s4 colour swatches only (`swatches.png`). Sheets W and D are posed from the classic model (the card's `own_pose`), because the base class's drawn sheets cannot be attached; sheet C is the class's own move. Sheet W carries the cape's length (`long_garment`). Each sheet's bare copy is the standard same-chat `js/<sheet>_bare.gem.js`, right after its drawing in the chat that drew it. Renders are filed as `out/<sheet>.png`.

| Rung | W | D | C |
|---|---|---|---|
| s1 | `js/W_draw-s1.gem.js` | `js/D_draw-s1.gem.js` | `js/C_draw-s1.gem.js` |
| s2 | `js/W_draw-s2.gem.js` | `js/D_draw-s2.gem.js` | `js/C_draw-s2.gem.js` |
| s3 | `js/W_draw-s3.gem.js` | `js/D_draw-s3.gem.js` | `js/C_draw-s3.gem.js` |
| s4 | `js/W_draw-s4.gem.js` | `js/D_draw-s4.gem.js` | `js/C_draw-s4.gem.js` |
| Result (2026-12-23) | **s1 DREW**, accepted; bare in the same chat | **s1 DREW**, accepted; bare in the same chat | **s1 DREW**, accepted (figures about 2x the planned size, N3); bare in the same chat after the 2:52 PM quota reset |

s2, s3 and s4 were not sent. All in the sheet A chat that also holds dark_fighter_hero A and C; no content refusal on any death knight sheet.
