# Factory: an expired sign-in stops the factory quietly (plan)

- **Status.** Draft 4 for the user's review, 2026-12-26. Momus rejected draft 1 (22 findings) and draft 2 (14), and passed draft 3 (OKAY, on one condition and seven optional points, all taken in this draft). The lists and their answers are in section 9. **Built 2026-12-27** on the user's go-ahead ("build it, don't auto-commit": a cut-off run's uncommitted files are not committed for it); what was built and where it differs from this text is section 11.
- **Owner of the change.** An interactive session (it changes `factory/`, which the factory itself runs from).

## 1. What happened (2026-12-26)

The user's Midway session expired at about 18:36. Every headless run is `claude --aws-profile wlmmoor -p ...`; the launcher refused at once with, on stderr:

```
claude: warning: Midway session expired but stdin is not a terminal; skipping interactive prompt
claude: error: AWS profile 'wlmmoor' is not valid or has no credentials. ...
```

and wrote nothing on stdout. The factory read that as "the run's output is not JSON", an ordinary failed run. Until the user signed in again at about 22:03:

| Effect | Count |
|---|---|
| Runs started and failed | 144 |
| Tasks that used up their run limit and asked the user a question | 69 (32 code, 37 render) |
| Real questions among those | 0 |

(A second fault, a result applied again every tick, multiplied the render tasks; it is fixed separately and is not part of this plan.)

## 2. Goal

An expired sign-in costs **no counted failure and no question**, leaves every task **where it was**, and produces **one notice**. When the sign-in is back the factory goes on by itself. Measured by the tests of section 6.

Not in scope: renewing the sign-in (it needs the user's security key), and the ChatGPT / Gemini web sign-in (the art lane already pauses and asks for that one, by design).

## 3. Terms

- **Sign-in**: what the launcher needs before it can call the model: a valid Midway session and, from it, credentials for the AWS profile (`ada credentials print --profile=wlmmoor`, the profile's `credential_process`).
- **Auth failure**: a run that ended with no structured result and a sign-in error in its output (4.1).
- **Auth hold**: a state in which the factory starts nothing, set and lifted by the factory itself. It is separate from the user's `factory pause`: lifting one never lifts the other.
- **Probe**: a command list that answers "would a run start now?" without starting one (4.4).

## 4. Design

### 4.1 Recognise an auth failure (in `frun_child.py`)

`frun_child.py` runs as `python3 -I` and imports only the standard library, so it cannot read `fconfig`. `fruns.start` writes the pattern list into `job.json` as `auth_patterns` (from `cfg["auth_patterns"]`, whose default is in `fconfig.DEFAULTS`, so `config.json` or a test may override it); the child reads it from there.

The check runs in the child after its main `try` / `except` and before `result.json` is written, so a run whose parse succeeded but whose later step raised is still classified. A run is an auth failure when **both** hold:

1. `result.get("structured") is None` (the key is absent when `out.json` is empty or the run raised before `parse()`; the same test for every kind: worker, reviewer, art, triage), and
2. one of `auth_patterns` (case-insensitive) is found in the last 16 KB of `err.log`, or in the `result` string of `out.json` when `out.json` parses and has `is_error: true` (`parse()` is changed to keep that string as `result["error_text"]`; today it is thrown away).

The child then sets `"auth": true` and `"auth_line"` (the matched line, 300 characters at most) in `result.json`.

First patterns:

| Pattern | Source |
|---|---|
| `Midway session expired` | the launcher, 2026-12-26 |
| `is not valid or has no credentials` | the launcher, 2026-12-26 |
| `ExpiredToken` | AWS, a session that expires part-way |
| `security token included in the request is expired` | AWS |
| `Unable to locate credentials` | AWS SDK |

For the 2026-12-26 case `out.json` is empty, `parse()` returns only `{"error": ...}`, and it is the `err.log` branch that matches; `parse()` is not changed to always emit `structured`.

Condition 1 keeps a run that finished its work from being thrown away because a tool it ran printed one of these lines.

### 4.2 An auth failure puts the task back (a new path, `fstate.auth_failed`)

This is a new path. The existing "free" branch of `fapply.worker` (exit 144, `factory stop`) is not reused and not changed by this plan: it always sets `rework` and writes a failure text, and the other kinds have no such branch at all (a stopped art run today counts a failure and asks; that is a separate defect, noted in section 7).

**Recording the state before a run.** Each caller records the bead's phase label and status immediately before it marks the bead running, and passes them to `fruns.start`, which stores them in the child's state entry as `before: {bead id: {"phase": label or "", "status": status}}`:

| Kind | Caller | Phase before | Status before | Phase while running |
|---|---|---|---|---|
| worker | `dispatch.fill` | none (ready), `rework`, `waiting-user`, `blocked`, `deferred` | `open` | `running` |
| reviewer | `dispatch.review` | `review` | `in_progress` | `review` (unchanged) |
| art | `fart.maybe_start` | none, `rework`, `waiting-user`, `deferred` | `open` | `running` |
| triage | `fintake.maybe_start` | none, for each bead of `child["beads"]` | `open` | `running` |

**Restoring.** In `dispatch.reap`, before `apply` (where the `stopped` and exit-144 checks live, in `fapply.worker` and `fart.apply`; so auth wins when a run is both): a result with `auth`, whose child has a `before` entry, calls `fstate.auth_failed(cfg, q, bid, child, res)` (`bid` is the state key; for triage the first bead of the batch). The call sits inside the same `try` / `except` as `apply`: an exception leaves the child in `state["children"]` for the next tick; on success the child is deleted from `state["children"]` and the state saved, as after `apply`. A child started before this change is deployed has no `before`: its result is applied as an ordinary result. For every bead id of `child["before"]`, `auth_failed`:

- restores the status (`q.reopen` for `open`; a reviewer's bead stays `in_progress`) and the phase (`q.set_phase` for a label; for "none" the `phase:` label is removed, as `fintake._back` does);
- moves no failure counter (`fails`, `review_fails`) and makes no gate;
- writes `auth_fails` (a count of consecutive auth failures of this bead, reset to 0 by `fapply.worker`, `fapply.reviewer`, `fart.apply` and `fintake.apply` on any other result);
- for a worker only, writes `auth_note`: `"The last run was cut off at HH:MM because the sign-in expired. Its commits on the branch are kept; anything it had not committed is gone. Go on from the branch."` `fapply.context` returns it for every phase, including a bead with no phase (where it returns `""` today, so the prompt would have no re-entry section), after the phase's own text, and clears it in the same call;
- for `kind == "art"`, calls `fart.release(cfg)` (the browser lock, which `fart.apply` would have released); `fart` is imported inside the function, since `fart` imports `fstate`;
- leaves a worker's branch as it is. Uncommitted files in the slot are not kept: the next run's `prepare_slot` resets and cleans whichever slot it lands in, as for any re-entry (see the open point in section 7);
- returns the line `tf-x: the sign-in expired; not counted`, which `reap` logs as it logs the line `apply` returns.

A restored `waiting-user` bead is seen again by the dispatcher's waiting-user loop (`fapply.rejected`, `fhouse.answered`); both are safe to run twice (`fhouse.answered` clears `housekeeping` after acting).

**The loop guard.** Checked in `reap` before `auth_failed` is called, on the bead `bid` (for triage, the lead bead): if its stored `auth_fails` + 1 >= 3 **and** the probe's last result is a pass (`(state.get("auth") or {"ok": False, "at": 0, "out": ""})["ok"]`; with an empty probe there is no result, the guard is off, and the hold stays until `factory auth clear`, so nothing can loop) (the probe says the sign-in is fine, yet the run keeps dying with an auth line), the result is not treated as an auth failure: `auth` is dropped from it, its `error` becomes `"3 runs in a row ended on a sign-in error while the sign-in probe passes: " + auth_line`, and the whole result goes to the kind's ordinary `apply` (`fintake.apply` for a triage batch), which counts it.

### 4.3 The auth hold

`fstate.auth_failed` also sets the hold through `fstate.auth_set`, which writes the file only when it does not exist (a second auth result in the same hold changes nothing, so the hold's time is fixed): a file `$TF_WIP_DIR/factory/AUTH`, JSON `{"since": epoch seconds, "line": cause, "alerted": false}` (`fstate.auth_held(cfg)` returns that dict or `None`; `alerted` is set when the first held alert is appended), the cause being: the `auth_line` of the run for a hold set by a run, or the failing probe command and the last 300 characters of its stderr for a hold set by the probe.

**Order in `dispatch.tick`** (a real tick; `--dry-run` returns before all of it): `reap` (which may set the hold) -> the probe step of 4.4 (which may set or lift it) -> the existing steps -> `held = fstate.auth_held(cfg)` read once, beside `quiet_for_nightly` -> the five starts, skipped when held. So a hold set by `reap` can be lifted by a passing probe in the same tick, and the loop guard reads the probe result of the previous tick. The probe step and the held notice also run when the factory is paused or stopped (`stop_reason` set): the hold must be noticed and lifted whatever else is on. One string is used everywhere, `HELD = "held: the sign-in expired at HH:MM. Run mwinit; the factory goes on by itself."`: `tick` returns it while held (it wins over the nightly's `QUIET`), and `status` and `--dry-run` print it. When `stop_reason` is set (a pause, a stop, a `bd` version mismatch) and the factory is held, the stop reason comes first and the held line after it, joined by `; `. Tests 6 and 14 assert `held: the sign-in expired at`.

The hold is modelled on `quiet_for_nightly`, not on `stop_reason`: it skips the five starts (`review`, `fintegrate.maybe_start`, `fintake.maybe_start`, `fart.maybe_start`, `fill`) and everything else still runs (reaping, sign-offs, rejections, answered housekeeping, the nightly intake, the backup, the page). A batch already running is left alone; a new batch is deliberately not started while held, although the integrator makes no model call, so that a held factory changes nothing on `mainline` unseen.

`factory status`, `factory tick --dry-run` (which reads the hold file only and runs no probe) and the review site say: `held: the sign-in expired at HH:MM. Run mwinit; the factory goes on by itself.` `fpage.data()` gains `held: {since, line} | null` for the site's banner.

`factory auth clear` removes the hold by hand; `factory auth` prints the hold and the probe's last result (`p.add_argument("action", nargs="?", choices=["clear"])`, so a test calls `cmd_auth(cfg, q, Namespace(action="clear"))`).

### 4.4 The probe

`cfg["auth_probe"]` is a list of commands (each a list of arguments). `fstate.auth_probe(cfg)` runs them in order, each under a 20 s timeout; all must exit 0. An empty list means "no probe": nothing is probed, a hold is set only by a failed run and lifted only by `factory auth clear`. The result is kept in `state["auth"] = {ok, at, out}` (`out`: the failing command and its stderr tail).

The probe runs in `tick` at the place 4.3 gives (never in `--dry-run`) when `auth_probe` is not empty and `time.time() - auth["at"] >= cfg["auth_probe_every"]`, where `auth = state.get("auth") or {"ok": False, "at": 0, "out": ""}`:

- **held and the probe passes**: the hold file is removed, the log says `the sign-in is back after N min`, and the same tick goes on to its starts;
- **not held and the probe fails**: the hold is set (cause: the probe) and the tick starts nothing.

Defaults: `auth_probe_every: 0` (every tick, 120 s), so an expiry is seen within one tick whether or not work is waiting, and costs at most the runs live at that moment.

**Step 0 fixes the default `auth_probe`** by trial, because it is not known today which free command agrees with the launcher. With the sign-in valid, and again after the user removes the Midway session once (`mwinit --delete-cookie` if `mwinit --help` lists that flag on this machine, else moving `~/.midway/cookie` aside), record the exit code of each candidate and of the launcher (`claude --aws-profile wlmmoor -p ok --max-turns 1`):

1. `ada credentials print --profile=wlmmoor`
2. `aws sts get-caller-identity --profile wlmmoor` (a read-only call)
3. `python3 -I factory/fmidway.py` (new, 20 lines: exits 0 when `~/.midway/cookie` holds a session cookie whose expiry is in the future)

The default is the smallest set of candidates whose pass / fail matches the launcher's in both states; it goes into `fconfig.DEFAULTS["auth_probe"]`, and the table of measured exit codes is appended to this plan as section 10. If no set matches, the default probe is the launcher command above with `auth_probe_every: 600`; test 10's bound then reads "within 10 minutes plus one tick". No other part of the plan changes with that outcome, and there is no second way of lifting the hold.

### 4.5 One notice

`fpage.notify` keys a notice by its exact text and forgets keys that leave the list. So: while held, `tick` appends one notice with fixed text, `Factory held: the sign-in expired at HH:MM. Run mwinit.` (the time is the hold's, so the text is constant for the whole hold) on every tick; on lifting, it appends `Factory running again: the sign-in is back.` for that one tick, and only if a held alert was appended on an earlier tick of this hold (a hold set by `reap` and lifted by the probe in the same tick sends nothing). Both go in a new list `alerts`, passed to `fpage.notify` with `notices` but not drawn under "Needs you" on the static page and not counted there: it is not a decision. The static page and the site show the hold as a banner line instead (4.3).

### 4.6 What the user does

Run `mwinit`. Nothing else: no resume, no re-queue.

## 5. Changes, by file

| File | Change |
|---|---|
| `fconfig.py` | `DEFAULTS`: `auth_patterns`, `auth_probe`, `auth_probe_every` |
| `fmidway.py` | new, only if step 0 picks candidate 3 |
| `frun_child.py` | `parse()` keeps `error_text`; classify the ended run (4.1) |
| `fruns.py` | `start` takes `before` and stores it in the child entry; writes `auth_patterns` into `job.json` |
| `dispatch.py` | `fill`, `review` pass `before`; `reap` handles `auth` first; the hold skips the five starts; the probe step; the two notices |
| `fart.py`, `fintake.py` | `maybe_start` passes `before`; `apply` resets `auth_fails` |
| `fapply.py` | `worker`, `reviewer` reset `auth_fails`; `context` appends and clears `auth_note` |
| `fstate.py` | `auth_held`, `auth_set`, `auth_clear`, `auth_failed`, `auth_probe` |
| `fpage.py` | `data()["held"]`; `notify` takes `alerts`; the static page's banner line |
| `factory` | the held line in `status` and `tick --dry-run`; `factory auth`, `factory auth clear` |
| `site/src/factory.ts`, `views.ts`, `site.test.ts` | the banner and its test |
| `tests/fake_claude.py` | a step may write stderr text and exit 1 with no output |
| `tests/test_factory.py` | `setUp` sets `auth_probe=[]` (so no existing test depends on the live sign-in); the tests of section 6 |
| `PLAN.md`, the game repo's `docs/agents/factory.md` | a short section pointing here; what the user sees and does |

## 6. Acceptance

Tests of `tests/test_factory.py` unless said. "Auth step" = a fake run that exits 1 with `Midway session expired` on stderr and no stdout. Tests that need a probe set `auth_probe` to `[["true"]]` or `[["false"]]`. Tests of the `factory` script (6, 14) call its functions in-process: the script is loaded once with `importlib.machinery.SourceFileLoader` and `cmd_status`, `cmd_pause`, `cmd_resume`, `cmd_auth` are called with the test's `cfg`, `q` and an `argparse.Namespace`, their output captured with `contextlib.redirect_stdout`.

1. Worker, auth step, from a ready bead: afterwards the bead has status `open`, no assignee, no `phase:` label, `fails` unchanged, no gate, `auth_fails == 1`; the hold file exists; the log has the "not counted" line; after `auth_clear`, the next run's prompt contains the `auth_note` text once and the bead's `auth_note` is then empty.
2. Worker, auth step, from `rework`: phase `rework` again, the old `failure` text unchanged, and the next run's prompt contains the `auth_note` text once.
3. Reviewer, auth step: status `in_progress`, phase `review`, `review_fails` unchanged, no gate.
4. Art, auth step: status `open`, phase as before, metadata `fails` unchanged, no gate, not deferred, and the browser lock is free (`fart.holder(cfg)` is empty).
5. Triage, auth step, three notes in the batch: each has status `open`, no `phase:` label, `fails` unchanged.
6. While held (probe `[]`), a tick with a ready bead, a bead in `review`, an approved bead and an open render starts nothing; `factory status` prints the held line; an answered sign-off is still processed in that tick.
7. Probe `[["false"]]`, not held: one tick sets the hold with the probe as its cause and starts nothing; no run directory is created.
8. Held, then the probe set to `[["true"]]`: the next tick removes the hold and starts the ready bead.
9. The send moves into a new seam `fpage._send(key, text)`; the test sets `notify=True` and patches it with `mock.patch.object(fpage, "_send")` (patching `subprocess.run` would break every `bd` and git call of the tick). Across "probe `[[\"false\"]]` sets the hold, three held ticks, the probe switched to `[[\"true\"]]` lifts it" exactly one "held" and one "running again" call are made. (`factory auth clear` sends nothing.)
10. A run whose tool output contains `ExpiredToken` but which returns a structured `done` result is applied as done.
11. A run that exits 1 with no output and stderr without a pattern is counted as a failure, as today.
12. A run that is both stopped (`factory stop`) and an auth step is handled as an auth failure.
13. The loop guard: with the probe `[["true"]]` and three auth steps in a row for one bead, the third is counted (`fails == 1`) and its failure text names the sign-in line; a `done` result between them resets `auth_fails`.
14. `factory pause` set during a hold is still set after the hold lifts; `factory resume` during a hold leaves the hold file; `factory auth clear` removes it.
15. 15a: probe `[]`, `code_slots=2`, ten ready beads with ten different areas (as `F5Case` does, so two can run at once), every run an auth step, eight ticks: zero gates, every `fails` is 0, exactly 2 worker runs were started (both in the first tick) and none after. 15b: the same beads with probe `[["false"]]`: zero runs of any kind. Budget: under 90 s for the pair.
16. Site (`site/src/site.test.ts`): with `held` set, the review page shows the banner text; without it, none.
17. By hand, once, after the build: the user deletes the Midway cookie; within one tick (or the bound step 0 gives) the factory is held with one notification; after `mwinit` it goes on within the same bound; `factory status` shows no new question.
18. `python3 -I factory/tests/test_factory.py` (the suite's parallel runner), `python3 -I factory/tests/test_fqueue.py`, and `npm test` and `npm run check` in `factory/site` all pass.

## 7. Risks and notes

| Risk | Answer |
|---|---|
| A pattern matches a failure that is not the sign-in | Condition 1 of 4.1 limits it to runs with no result, and the loop guard of 4.2 (test 13) counts the third in a row while the probe passes. |
| The probe passes while the launcher still refuses (cached credentials) | Step 0 measures exactly this and picks a probe that agrees with the launcher, or the launcher itself. Should it still happen in use, the loop guard turns it into ordinary counted failures after three, so it cannot loop silently. |
| The sign-in expires during a long worker run with uncommitted work | Its commits are kept; uncommitted files are lost when the slot is prepared for the next run, as for any interrupted run today. `auth_note` says so (tests 1, 2). **Open point for the user:** keeping them would mean the child commits the slot's uncommitted files as a `wip:` commit on the branch when it classifies an auth failure. It is not in this plan; say if it should be. |
| The hold is set and never lifted because the probe is wrong | `factory auth` shows the probe's last output; `factory auth clear` lifts it (test 14). |
| Cost of the fallback probe | Only if step 0 finds no free probe: one launcher call of one turn per 10 minutes, under 150 calls a day. The per-call cost is measured in step 0 from that call's `total_cost_usd` and written into section 10; no figure is claimed here. |

Noted, not fixed by this plan: a run ended by `factory stop` is counted as a failure for reviewer, triage and art runs, and an art run then asks the user at once. It is filed as its own task after this plan is approved. (Fixed since, 2026-12-27: `fstate.was_interrupted` / `fstate.interrupted`, called from `dispatch.reap`, put the beads of a stopped or slept reviewer, triage or art run back where they were, uncounted and unasked; tests `StopCase`.)

## 8. Order of work

1. Step 0: the probe trial (needs the user for one `mwinit --delete-cookie` and one `mwinit`); section 10 written.
2. 4.1, 4.2 and the hold file of 4.3 (set only), with tests 1 to 5, 10 to 13.
3. The rest of 4.3 (the tick, status, `factory auth`) and 4.5, with tests 6, 9, 14, 16.
4. 4.4 with tests 7, 8, 15.
5. The by-hand check (test 17), the documents, the suites (test 18).

## 9. Momus review of draft 1 (REJECT, 22 findings) and what changed

| # | Finding | Answer in draft 2 |
|---|---|---|
| 1 | The "free path" does not restore the phase; other kinds count a stop as a failure | 4.2 is a new path; the free branch is left alone; the stop defect is noted in section 7 |
| 2 | No child record holds the phase; wrong phase list; "none" needs the label removed; statuses differ by kind | 4.2 "Recording the state before a run", with the table |
| 3 | A triage child holds several beads | `auth_failed` loops over `child["beads"]`; test 5 |
| 4 | The art browser lock is not released | `fart.release` in 4.2; test 4 |
| 5 | `frun_child.py` cannot import `fconfig` | patterns travel in `job.json` (4.1) |
| 6 | `out.json`'s error text is thrown away; where the check runs | `error_text` kept by `parse()`; the check's place stated (4.1) |
| 7 | Condition 1 undefined for other kinds | `structured is None` for every kind (4.1) |
| 8 | The 3-in-a-row guard needs a counter and a test | `auth_fails`, its reset, the probe state read at apply time (4.2); test 13 |
| 9 | A second way of lifting the hold, untested | removed; one way only (4.4) |
| 10 | The re-entry note is impossible with no metadata | `auth_note`, read and cleared by `fapply.context` (4.2); test 2 |
| 11 | `factory auth clear` and the probe's output missing | 4.3, 4.4 (`state["auth"]["out"]`), section 5; test 14 |
| 12 | Probe defaults would make every existing test depend on the live sign-in; empty probe undefined | `auth_probe: []` defined; `setUp` sets it (4.4, section 5) |
| 13 | Candidate 3 is not a command; where step 0's result goes | `fmidway.py`; `fconfig.DEFAULTS`; section 10 (4.4) |
| 14 | "Within one tick" did not hold | the probe runs every tick by default; the fallback's bound is stated (4.4, test 17) |
| 15 | A probe-set hold has no matched line | the hold file's cause for each case (4.3) |
| 16 | How the notice is sent once; test could not see it | fixed text, appended each held tick; test 9 patches `fpage` (4.5) |
| 17 | Where the hold sits in `tick`; dry-run; batches | modelled on `quiet_for_nightly`; dry-run reads the file only; the batch rule stated (4.3) |
| 18 | Site data and test commands | `data()["held"]`, `site.test.ts`; commands named (test 18) |
| 19 | Test 9 unclear, wrong slot count | split into 9a and 9b with `code_slots=2` (test 15) |
| 20 | Tests 1 and 2 incomplete; order of work | tests 1 to 5 spelled out; the hold file moved into step 2 |
| 21 | Auth against `factory stop` | auth wins (4.2); test 12 |
| 22 | Cost figures without a rate | no figure claimed; measured in step 0 (section 7) |

### Round 2 (REJECT, 14 findings) and what changed in draft 3

| # | Finding | Answer in draft 3 |
|---|---|---|
| 1 | `result["structured"]` raises when the key is absent | `result.get("structured") is None` (4.1) |
| 2 | A bead with no phase gets no re-entry context, so no `auth_note` | `fapply.context` returns the note for every phase and clears it (4.2); test 1 |
| 3 | `state["auth"]` does not exist until a probe has run | the default record, and the guard off with an empty probe (4.2, 4.4) |
| 4 | The notice was drawn under "Needs you"; a second auth result could change the hold's time | `alerts`, not drawn there (4.5); `auth_set` never rewrites an existing hold (4.3) |
| 5 | The order of probe, reap and starts; behaviour while paused | "Order in `dispatch.tick`" (4.3) |
| 6 | "Nothing is discarded" is false: `prepare_slot` resets the slot | the note and the risk row say what is kept and lost; the open point (4.2, section 7) |
| 7 | `auth_failed` had no bead id; children running at deploy | `bid` passed, `child["before"]` iterated; no `before` = ordinary result (4.2) |
| 8 | What `reap` does after `auth_failed` | same `try` / `except`, child deleted and state saved (4.2) |
| 9 | The loop guard for a triage batch; "reaches 3" | lead bead, stored count + 1 >= 3, checked before the call, whole result to `fintake.apply` (4.2) |
| 10 | `auth_note` written for kinds that never read it | worker only (4.2) |
| 11 | Patterns read from `DEFAULTS`, ignoring overrides | `cfg["auth_patterns"]` (4.1) |
| 12 | No harness for the `factory` script | in-process calls through `SourceFileLoader` (section 6) |
| 13 | Test 15 ran one worker at a time; no time budget | ten different areas, eight ticks, 90 s (test 15) |
| 14 | What `tick` and `--dry-run` print when paused and held | stated (4.3) |
| opt | Where the stop checks live; the `mwinit` flag | wording fixed (4.2); both ways of removing the session named (4.4) |

### Round 3 (OKAY on one condition) and what changed in draft 4

| # | Point | Answer in draft 4 |
|---|---|---|
| 1 (condition) | Patching `subprocess.run` in `fpage` would break the whole tick; how the test lifts the hold | the `fpage._send` seam; the probe lifts it (test 9) |
| 2 | A hold set and lifted in one tick would send a lone "running again" | sent only after a held alert of the same hold (4.5, `alerted` in the hold file) |
| 3 | The log line would be written twice or as `None` | `auth_failed` returns it, `reap` logs it (4.2) |
| 4 | Return strings: stop reasons, the nightly's quiet, which string tests assert | one `HELD` string and its order (4.3) |
| 5 | The hold file's format | JSON, named (4.3) |
| 6 | `factory auth`'s argument | named (4.3) |
| 7 | Import cycle `fstate` / `fart` | imported inside the function (4.2) |
| 8 | Which branch matches the real case | stated (4.1) |

## 10. Step 0 result: the probe trial (2026-12-26, 23:33)

The factory was paused with no live run. The Midway cookie file was moved aside for six seconds and moved back by a guarded script; the user did not sign out. Exit codes:

| Check | A: signed in | B: cookie moved aside | C: cookie restored |
|---|---|---|---|
| The launcher (`claude --aws-profile wlmmoor -p ok --max-turns 1`) | 0 | 0 | 0 |
| `ada credentials print --profile=wlmmoor` | 0 | 0 | 0 |
| `aws sts get-caller-identity --profile wlmmoor` | 0 | 0 | 0 |
| The cookie check (`fmidway.py`) | 0 | **1** | 0 |

What it shows:

- The launcher does not read the Midway cookie. It takes credentials from the profile's `credential_process` (`ada`), and `ada` goes on handing out its cached credentials while the cookie is away. So the launcher fails only when `ada` can no longer produce credentials, which is what the launcher's own message of 2026-12-26 says ("AWS profile ... has no credentials").
- `ada credentials print` and the `sts` call agree with the launcher in every state measured; the cookie check does not (it fails while runs would still start).
- **Default probe: `[["ada", "credentials", "print", "--profile=wlmmoor"]]`** with its output discarded, `auth_probe_every: 0`. It is the same command the launcher depends on, it is free, and it makes no network call of its own when the cache is warm. The cookie check is not part of the probe (it would hold the factory up to an hour early); `fmidway.py` is not built.
- Not measured: `ada`'s exit code once its cache has run out with no valid session (that needs the cookie away for up to an hour, which would break the user's other tools). The launcher's message makes a non-zero exit the expected behaviour. If it turned out otherwise, the hold would still be set by the first failed run (4.2) and the loop guard (test 13) would surface it after three; the probe is then switched to the launcher command by config.
- Cost of the launcher as a probe, for the record: 0.41 USD for the first call (it writes the prompt cache) and 0.010 USD for each later one. Not used.

## 11. Built (2026-12-27)

Built as designed, with these differences from the text above:

- **`before` is attached by the caller.** Each starter (`dispatch.fill`, `dispatch.review`, `fart.maybe_start`, `fintake.maybe_start`) adds `before` to the child record that `fruns.start` returns; `fruns.start` takes no new argument.
- **`auth_fails` is reset in one place.** `dispatch.reap` sets it to 0 before any ordinary result is applied, for every bead of the run; the four apply functions are unchanged.
- **`fpage._send(cfg, key, text)`** takes `cfg` (it needs the site's port).
- **The site's banner is on the home page** (`views.home`), tested through the view: the server caches `factory data` for five seconds, so a test through the route would wait on the cache.
- **Test 6 uses an answered sign-off** made by two real runs before the hold; the review, approved, render and note beads beside it are put in their phases by hand.
- **Test 15 has no time assertion.** It takes 78 s alone and 135 s beside five other shards in the parallel suite, so a wall-clock bound would fail on load, not on behaviour; the count of runs started (2) is what it asserts.
- **Tests 7 and 8 are one test**; test 13 is two (the guard, and the reset by a result between failures).

Results: the full suite passes (80 tests, 1225 s over 6 processes; its one failure in that run was test 15's time bound, since removed, and the test passes alone); the site's 16 tests and `tsc` pass; `tests/test_fqueue.py` passes. Live, the probe passes and no hold is set. Test 17 (by hand, with the user) is still owed. `ada`'s exit code once its cached credentials have run out is still unmeasured (section 10): if it stays 0, the first failed run sets the hold instead of the probe, at the cost of at most one run per kind.
