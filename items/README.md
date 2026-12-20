# items/ (pass IA, item art)

The pack tools for the item card's pictures: 114 card-only pictures on 17 sheets (weapons `pw1`..`pw8`, other items `pi1`..`pi9`). The plan is the game repo's `docs/ITEM_ART_PLAN.md`; the game-side guide is `docs/agents/item-art.md`. The briefs and the sheet of each item live in the game's `assets-src/gen/item_art.yaml`; these tools only read it.

Run every tool as `python3 -I`, with `TF_GAME_REPO` pointing at the game checkout (a worktree) whose `item_art.yaml` and built pictures should be used.

| Tool | What |
|------|------|
| `ilayout.py <sheet> [--items a,b,c] [--out DIR]` | `guide.png` and `layout.json` of a sheet. A weapon sheet has up to 6 rows: the solid green silhouette of the weapon's present card picture, its numbered name to the right. An item sheet is a 3 x 3 grid of 512 x 341 cells: a 40 px name strip, and at least 24 px below it a box with a green hatched placeholder 150 px tall. `--items` makes a redo sheet (`pi5b`) of only the named items. |
| `iprompt.py <sheet> [--items a,b,c] [--out DIR]` | `PROMPT.md`: the whole message for the sheet, plain markdown with no hard wraps. Style D in words, the rule to replace every green placeholder at the same size and place, and the per-item briefs by name. |
| `icheck.py <render.png> <layout.json> [--guide guide.png]` | The measured checks of a render, one line per cell, exit 1 on any failure. Run it before the game's `item_portrait.py record`. |
| `icommon.py`, `ishapes.py` | Shared tables and the placeholder silhouettes. |

Output goes to `$TF_WIP_DIR/packs/item-art/<sheet>/` unless `--out` is given.

## One sheet, start to finish

```sh
export TF_GAME_REPO=<the game worktree>
python3 -I items/ilayout.py pi1
python3 -I items/iprompt.py pi1
# look at $TF_WIP_DIR/packs/item-art/pi1/guide.png, then send PROMPT.md with guide.png attached, in a new chat of the "game" project:
python3 -I hw/webui/classes/mkfix.py --new "$(cat "$TF_WIP_DIR/packs/item-art/pi1/PROMPT.md")" "$TF_WIP_DIR/packs/item-art/pi1/guide.png"
python3 -I hw/webui/classes/mkjob.py fix.js
# save the render as $TF_WIP_DIR/renders/item-art/pi1_a1.png, then:
python3 -I items/icheck.py "$TF_WIP_DIR/renders/item-art/pi1_a1.png" "$TF_WIP_DIR/packs/item-art/pi1/layout.json"
# when it passes and the contact sheet looks right, record it in the game repo:
cd "$TF_GAME_REPO" && python3 -I assets-src/gen/item_portrait.py record pi1 "$TF_WIP_DIR/renders/item-art/pi1_a1.png" "$TF_WIP_DIR/packs/item-art/pi1/layout.json"
python3 -I assets-src/build_assets.py item_portraits
```

A picture that fails goes on a redo sheet with its own id: `ilayout.py pi1b --items soft,tent`, `iprompt.py pi1b --items soft,tent`, then `record pi1b ...`. A recorded sheet is never recorded again. At most two redo rounds per sheet; then the best attempt is kept and listed for the owner.

## What icheck measures

Each cell is cut exactly as the game cuts it (it imports the game's `assets-src/gen/portrait_cut.py`).

- Every cell: the drawing is not clipped by the cut (it stays inside its box grown by 12 px, so it cannot reach a neighbour's box); no name is inside a cut; no part-transparent pink pixel after the cut; at most 10 % of the cut's pixels within 30 (RGB distance) of the placeholder green `#3CB043`.
- Item sheets: at least 2,000 pixels of drawing; the drawing's height or width is 70 % to 130 % of the placeholder's.
- Weapon sheets: the drawing's length is within 15 % of the placeholder's; at least 35 % of the box's drawn pixels differ from the guide by more than 40 (RGB distance). Under that the placeholder was copied.

Not measured, checked by eye on the game's contact sheet (`item_portrait.py review`): each picture is the item its name says (a swap passes every measured check), no two pictures of a sheet are confusable at shop size, the style is style D, the names were kept.

A guide run through `icheck.py` fails every cell (the placeholders are still there). That is the quickest test that the tool and the game checkout agree.

## Remix gear (pass RG, 2026-12-20)

`icommon.items()` also reads the game's `assets/data/remix/items.yaml` (133 records, sheets `rw1`..`rw19` and `ri1`..`ri6`). A Remix weapon has no present card picture, so `ilayout.py` draws a plain placeholder of its family's size (`ishapes.WEAPONS`); a Remix armour piece takes its placeholder from its `line` (`ishapes.LINES`). These sheets were rendered with Gemini (guide plus a recorded classic sheet as the style reference), three rows or fewer for long or chained weapons.
