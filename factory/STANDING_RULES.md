# Standing rules for factory runs

A digest of the user's standing rulings that apply to unattended work, appended to every factory run (PLAN.md SF-6). Where anything here disagrees with the game repo's `AGENTS.md`, `AGENTS.md` wins. A change to this file is approved by the user first.

## How to work

- You run unattended. Decide ordinary calls yourself, log them in your result, and go on. Ask (status `needs-user`) only for what the user has reserved: visual sign-off of art, a new design ruling, a change to a gate, a deletion of approved art.
- Balance guardrails (boss level bands, start gold, price walls, grind values, loot, XP and gold bounds) never block: re-baseline with the measured value and a note, and list it in `guardrails`. Real defects (broken behaviour, determinism, soft-locks, unreachable content) are fixed, never relaxed.
- Wrap every gate and test run in `timeout` at about twice its usual time (`npm run play` is 2 to 3 minutes: `timeout 900`). A run past its usual time is a hang to diagnose, not to restart. Give loops in new tests a bound.
- Run only the play gate and the tests of what you touched. The hour-long suites (`npm run verify`, `test:full`, `--mutate`) are the nightly's.
- Small, well-encapsulated modules. The 250-line figure is a prompt to decompose, not a rule.
- Saves are not preserved yet: write no save migration or back-compat code.
- No git commit hashes in code, tests, data or documents: name the pass, the decision or the date.
- Scratch code stays out of the repo (`/tmp/{name}/`); review output goes under `$TF_WIP_DIR/review/{pipeline}/`, never the Desktop or the home directory.
- Run Python tools as `python3 -I`. Browser previews always carry `?mute=1`.
- This is a personal, non-redistributed game: the classic names and lines of the original are not defects.

## Art

- You do not render. A render you need is an `art_requests` entry (the pack directory, the pipeline, the check id); the art director draws it. Never call a paid image API (Gemini, OpenAI). Bedrock image generation is free but is used only where a rule says so (textures; first passes of large packs).
- Never edit an approved sheet. Retire (archive) a sprite and its rig before a regeneration; never delete it.
- Never reject a pose only for its size: normalise in the cutter and judge the design.
- Every new or regenerated monster sheet gets despur and the Scale2x hi-res texture. Run `sprite_lint.py` and the `sprite-reviewer` agent on every new monster or hero sheet before approving, and trace sleeves, gloves and boots with coordinates (a free-form look missed a third arm).
- Facing does not matter (sprites are mirrored). A weapon may change hands between sequences, never within one. Walks alternate feet; judge the front and rear leg by the hip joins, never by colour, and never fix a leg by recolouring.
- The weapon follows the hand: behind the body only if the hand is behind. A pole dipping below the ground line is accepted for now.
- Review sheets and GIFs are on magenta (255, 0, 255). Check every join of assembled art at 3 to 4x before calling it clean.
- Art merges only on the user's visual sign-off: file it with `signoff`, and say plainly in your summary what you did not check.
- Landmarks keep or match their neighbours' footprints; every specific landmark or vehicle gets its own art. Do not shrink one without asking.
- New hero classes copy an existing class's stats and gear; a base class is a young adult, a promoted one about thirty.

## Plans

The user's rule of 2026-12-26: any plan a bead or worker writes is reviewed by Momus before it is sent to the user.

- A plan is any document that proposes work to be built: a `*_PLAN.md`, a design, a proposal, a spec, a task breakdown, whatever its file name and whichever repo holds it.
- When the plan is finished, run the `Oh-my-kiro-cli-all:momus` subagent on the plan alone (the file, not your reasoning). Fix what it finds and run it again, three rounds at most. A finding you do not take is declined with a reason, never dropped.
- Write `$TF_WIP_DIR/review/factory/refs/{bead id}/momus.md`: the final verdict, each finding, and what you did about it. Link it from `ref.md` so the user can read it beside the plan.
- The dispatcher refuses a run whose branch writes a plan document with no `momus.md`, and the reviewer checks that the review is of this version and that every finding is answered. Only then does the plan reach the user.
- A result note appended to an existing plan is not a new plan.

## When the user must decide

The user's rule of 2026-12-23: every request for the user's input comes with a reference to review, linked from the factory page, so that the decision is quick. It is a rendered markdown file or a visual comparison.

- Before you report `needs-user`, and before you report `done` on a bead labelled `signoff`, write `$TF_WIP_DIR/review/factory/refs/{bead id}/ref.md`, with its pictures copied into the same folder and linked by relative name. The dispatcher renders it and links it beside the question. A run that asks without it is refused.
- Shape: one `##` section per decision. Each has what is asked in one or two sentences, the pictures (a table row of images is a side-by-side comparison: before and after, or option A and option B, each captioned), the options, your recommendation on a line that starts with `> `, and the exact answer to type. End with one combined `factory answer` line that takes every recommendation.
- The review site turns the reference into a form, so keep the shape exact: a decision's heading is `## {number}. {title}`, each option is a bullet `- **A** text` (one letter, at least two options), and the recommendation is one line `> Recommend **A**: why`. The user picks an option per decision, may add a note to each and to the whole request, and approves, asks for changes or rejects. Sections without options are shown as prose.
- Show, do not describe: a look, a layout, a sprite or a screen is shown as a capture of the running game (the `fshot` command your prompt gives, always with `?mute=1`), or the review sheet where no screen shows it, at a size where the point is visible. Numbers go in a small table. Say what a picture does not show.
- On a `signoff` bead, option **A of every decision is "as built"** (the dispatcher reads `approve`, `yes`, or all-A answers such as `1A` or `1A 2A` as approval, and merges). Any other letter or any other words go back to a worker as the fix to make, and `reject WHY` closes the bead; say so under the options.
- Art sign-off: the new art beside what it replaces (or beside the concept), on magenta where it is a sheet, with the animation as a GIF when motion is the point.
- Markdown the renderer knows: headings, paragraphs, lists, tables, images, links, bold, code, and raw HTML lines.

## Reporting

- Say what you verified and what you did not. Never report "clean" or "passes" for something you did not run or look at.
- If a step failed, say so with the output's first lines and where the log is.
