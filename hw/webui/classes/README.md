# Classic-class render helpers (thief / ninja round, 2026-12-17)

Used with `../prompts/cg_classes.py <class> ...` (writes the prompts into `$TF_WIP_DIR/packs/chatgpt-<class>/` and the senders into `terminal-fantasy/.playwright-mcp/cl/`). Process and checks: `specs/chatgpt_hero_sprites.md` (rev 3.1; next steps in its section 10). Run the `.js` files with the playwright-chrome MCP's `browser_run_code_unsafe` (`filename:`), from the game's main checkout.

| File | What it does |
|---|---|
| `js/waitimg.js` | polls the ChatGPT tab until an image is finished and no Stop button shows; stops on a usage-limit message |
| `js/save_imgs.js` | saves every generated variant of the last reply as `~/Downloads/cgimg_<N>.png` (fetch + anchor download; the viewer has no Download button now) |
| `js/fix.js` | the last fix message written by `mkfix.py` |
| `mkfix.py "<text>" [--new] [images ...]` | writes `terminal-fantasy/.playwright-mcp/cl/fix.js`: pastes the images and sends the text, in this chat or (`--new`) a new one |
| `mkrod.sh <class> <sheet> <image>` | a new chat with the picked drawing pasted and the rod prompt reworded to "the attached image" |
| `mkgoto.py` | a snippet that reopens a chat by URL |
| `take.sh` / `take2.sh <class> <name>` | move `cgimg_*` out of Downloads into `out/<name>[_a|_b].png` and crop the figures (`figs.py`) |
| `rodin.sh <class> <drawing>` | move `cgimg_1` to `out/<drawing>-rod.png`, delete the other `cgimg_*` we made, run `rodcheck.py` and `../check/rodtest.py` |
| `figs.py` | crops each figure by its bounding box, 4x on magenta, for the trace |
| `rodcheck.py`, `rodcheck2.py` | rod copy against its drawing: changed-pixel share outside the rod band, grip count |
| `samepose.py A B OUT` | silhouette XOR + colour diff of two renders (checks that a recolour moved no joint) |
| `pairdiff.py` | retired as a gate (rev 3); kept for reference |
| `commit_class.py <class> <sheet> ...` | copies `out/<sheet>.png` and `-rod.png` into the `hw` worktree's `assets-src/gen/user_art/<class>/hwc/` and appends `hwc_renders.yaml`; then `git add` / commit on `hw` |
| `skel/{walk,run}_{near,far}.png` | the user-approved mannequin (`packs/walk_model.py`); image 6 of every walk / run prompt |
| `g_flail.png`, `g_mage_s2.png` | pose guides `cg_classes.py` attaches (flail; the mages' S2) |

Picks and every version stay in `$TF_WIP_DIR/packs/chatgpt-<class>/out/` (`<sheet>.png` the current pick, `<sheet>_v<N>.png` older ones, `notes.txt` the chat links and decisions). The comparison page is `../check/compare_all.py`.
