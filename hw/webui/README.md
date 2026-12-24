# HW web-UI automation (ChatGPT preferred, Gemini fallback)

The scripts of the 2026-12-15..17 pilot that drew the hero-with-weapon sheets in the user's own ChatGPT and Gemini web sessions (Chrome Profile 3, driven by the playwright-chrome MCP). The process, the prompt rules and the checks are `specs/chatgpt_hero_sprites.md`; the accepted renders are tracked in the game repo (`assets-src/gen/user_art/<class>/hwc/`, manifest `assets-src/gen/hwc_renders.yaml`, branch `hw`).

- `prompts/`: the prompt generators (`cgk.py` the ChatGPT strict prompts, `kn_prompts.py`, `wk_prompts.py`, `bw_prompts.py`, `poses.py` / `layouts.py` / `packs*.py` the pose guides and pack layouts) and the prompt texts sent (`*.txt`).
- `chatgpt/`: the playwright snippets run through `browser_run_code_unsafe` (paste the guide images, type the prompt, check the reply, download the image) and `cgrab.sh` (moves the download out of `~/Downloads` into the pack's `out/`).
- `gemini/`: `grab.sh`, the same for Gemini's JPEG downloads.
- `classes/` (the thief / ninja round, 2026-12-17; README there): the helpers used with `prompts/cg_classes.py`, the run / walk mannequin skeletons `skel/`, and the generic playwright snippets `js/` (`waitimg.js`, `save_imgs.js`, `fix.js` as written by `mkfix.py`).
- `newclass/` (2026-12-18; README there): the rod-first route for the 52 new classes (`terminal-fantasy/docs/HERO_NEW_CLASS_ART_PLAN.md`): the per-pair cards, the pose-guide composer, the prompt and sender generator and the layout / rod / bare-copy checks.
- `check/`: the reply checks (`rodtest.py` the rod reader on a render, `gaps.py` fist gaps, `mklay.py` a layout from a render, `cut.py`, `cmp.sh` side-by-side review strips on magenta).

Rules: never call `page.bringToFront()` (it pulls Chrome over the user's windows); stop and ask on a sign-in prompt or CAPTCHA; move only our own files out of `~/Downloads`. The scripts still name their old scratch paths (`/tmp/gbm/`, `terminal-fantasy/.playwright-mcp/`): pass the pack directory under `$TF_WIP_DIR/packs/` when reusing them.
