# New-class battle sheets through ChatGPT (the rod-first route)

The tooling of `ff-game/docs/HERO_NEW_CLASS_ART_PLAN.md` (its section 0, the user's decisions N1 to N5, wins over the rest): the 52 new hero classes get their `@hw` battle keys from two renders a sheet, the **rod drawing** (the hero drawn holding the green / cyan marker rod) and its **bare copy** (the same sheet with every rod removed), plus one rod copy per further weapon type on sheets A, W and D. The process, the browser rules and the review rules are `specs/chatgpt_hero_sprites.md` (section 11 points here).

Run everything as `python3 -I <script>` from any directory. The scripts read the game's main checkout (`TF_GAME_REPO`, default `~/personal/ff-game`) and never write to it; every output goes to `$TF_WIP_DIR/packs/chatgpt-<class>/` (default `~/personal/terminal-fantasy-wip`). Only the cards are tracked here. None of the scripts opens a browser.

## Order of work for one pair

1. `card.py new <base>`, then fill the card's TODO lines with the user and `card.py check <base>`.
2. Base class, sheet A: `guide.py <class> A`, `prompt.py <class> A`; send `js/A_draw.js`; file the picked render as `out/A.png`; run `checks.py layout` and `checks.py rods` on it; send `js/A_bare.js`; file `out/A-bare.png`; run `checks.py bare`; then each `js/A_rod_<type>.js` (file `out/A-rod_<type>.png`, `checks.py rods --type <type>`).
3. Sheets W, C, D (and E for a ninja copy) the same way; their drawing sender needs `out/A-bare.png`, so run `prompt.py` for them after sheet A's bare copy is accepted.
4. The promoted class after the base is accepted: run `guide.py` and `prompt.py` again, so its guide is cut from the base's `out/<sheet>.png` and its prompt takes the "same figures, same poses, redrawn" form (N2).

The senders are run with the playwright-chrome MCP's `browser_run_code_unsafe` (`filename:`), one call a render: it pastes the images, sends the text, waits for the image and saves every variant as `~/Downloads/cgimg_<N>.png` (`../classes/take2.sh` moves them into `out/`). A new chat always opens from the "game" project page.

## Files

| File | What it does |
|---|---|
| `card.py new <base> [--force]` | Writes `cards/<base>.yaml`, the pair's draft action plan (plan 5). Filled in from the game: the model class (`copyOf`), the drawn profiles and weapon families (`npm run -s hero-profiles`), the rod types (every type the class can equip, spec 0.2), the base rod (the model's recipe `base`: sword or pole), the rod type of each attack row, the sheets and their keys, the pair sheet's palette per row. Left as TODO text: age, outfit lines, personality lines, the signature weapon, the cell note, what the promoted class changes. An existing card is not overwritten without `--force`. |
| `card.py check <base> [--strict]` | Validates a card against the game data (model, profiles, base rod, rod types within what the class can equip, the slashing blade always kept, a base class listing every type, sheets, key names, outfit colours within the palette) and lists the TODO lines. Exit 1 on an error (`--strict`: also on a TODO). |
| `cards/<base>.yaml` | One card per pair, base class first. The fields are explained in the file's header. |
| `guide.py <class> <sheet>` | Composes `guide_<sheet>.png` (sheet A 3 x 3, W 2 x 2, C three attack rows, D the four action keys plus the punch row where the class draws four or more profiles, E the flail row of a ninja copy) from the classic model's approved hw cells, x4 nearest on magenta, with the rod drawn at each frame's recorded grip (`approved/<model>/hw/battle.json` `grips`: hand point, angle, the fist's px kept over the rod; length and fist place from the key's rod type). Writes `layout_<sheet>.json` (the importer's render-row fields `canvas`, `keys`, `boxes`, `grips`, `scale`, `heights`, `k_groups`, plus `newclass`: planned feet lines, rod lengths, each figure's source and pose facts) and `look.png` (the class's row of the pair sheet, x8 nearest). It prints which figures got a rod from the atlas and which did not. A promoted class takes every key its base also draws from the base's accepted `out/<sheet>.png` (else from the base's model cells, with a note) and the rest from its own model: a ranger's sheet C is the hunter's slash and thrust rows with the classic ninja's heavy row between them, its sheet D the hunter's four actions and punch row. |
| `prompt.py <class> <sheet> [--attach]` | Writes `PROMPT_<sheet>.md` (the rod drawing: attached images with their roles, the character with the card's outfit lines and the pair sheet's hex colours, style rules, the layout, the rod with its stated length and fist place, the hand rule by screen side, one pose paragraph per figure from the guide's recorded grip plus the card's personality lines, the anatomy check, for sheet W the hip and hem rules), `PROMPT_<sheet>_bare.md` (the proven bare text with "rod" for "weapon" and the ITEM / CAST clauses), `PROMPT_<sheet>_rod_<type>.md` for each further rod type of the card on sheets A, W and D, and the senders `js/<sheet>_draw.js`, `js/<sheet>_bare.js`, `js/<sheet>_rod_<type>.js`. A TODO line of the card becomes a `{placeholder}` and is listed. A sender is written only when every image it attaches exists. `--attach`: the copy senders open a new chat with `out/<sheet>.png` pasted, for a drawing picked or fixed outside its own chat. |
| `poses.py` | The pose words: one body line per key, the walk text, who each classic model is, the bare copy text. |
| `checks.py layout <render> <layout.json>` | Figure count; each figure inside its box; feet within 6 render px of the row line (the layout's planned line, else the median of the row). |
| `checks.py rods <rod drawing> <layout.json> [--base sword\|pole] [--type <type>]` | One rod per rod-holding figure, none on the keys that must have none (HURT, the punch keys), green and cyan nowhere off a rod's line, each rod straight, its length within 15 % of the stated length (or of the stated length less the butt stub, when the butt ends inside the fist), cyan at the tip. |
| `checks.py bare <rod drawing> <bare copy> <layout.json>` | Scales the copy to the drawing by nearest when the sizes differ; at most 2 % of a figure's px changed outside its rod band and fist boxes; no green or cyan left; the figure's box within 2 px. |
| `checks.py recipe-layout <classic class> <job> <out.json>` | A classic class's render-row layout from `hero_hw.yaml` as a layout.json, to try the checks on its renders. |
| `common.py` | Locations, the game data readers, the sheet plan from a class's drawn profiles, the rod types and their lengths (the weapon atlas's level frames), the pixel masks. |

Every check prints PASS or FAIL per figure with its numbers and exits 1 on any FAIL.

## Choices made where the plan leaves room

- **Attack rows carry their own rod type** (slash: sword; heavy: heavy; thrust: fencing, or knife for a class without a fencing blade; flail: nunchaku), set per class in the card's `attack_rods`. The non-attack sheets use the base type and get the per-type copies (N1).
- **Stated rod lengths** are the weapon atlas's level frames in native px (sword 34, knife 21, fencing 37, heavy 46, pole 57; the nunchaku's held stick 16), x4 in the guide; the prompt gives them as a share of the standing height and in guide px.
- **The hand named in a pose paragraph** is the screen side of the recorded fist against the figure's centre; inside an attack row the first figure's hand is used for all three (a crossed arm reads on the wrong side). `pose_overrides` in the card replaces a paragraph.
- **The two extra bare clauses** (ITEM, CAST) are worded from the plan's summary; the exact sentences of the pass-HW bare round were typed on the command line and not kept.
- **Senders live in the pack** (`js/`), not in `ff-game/.playwright-mcp/cl/` as the classic generator's do.
