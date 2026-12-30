# SF: the software factory (plan)

- **Status.** Draft 3, approved by the Momus review on 2026-12-23 after two rejections (section 15); approved by the user on 2026-12-23 with the rulings of section 13. Nothing is built. Building starts after the art passes in flight (`ra`, `ra-engine`, `ra-import`, `rg-art`, `rw-weapons`) are merged to `mainline`.
- **Goal.** Work on the game is tracked in one queue and taken from it by agents without the user dispatching each task: intake, build, review, merge and art rendering run unattended, and the user sees one page of the things only they can decide.
- **Not a goal.** A general platform, a web service, a second machine, any Amazon system (the game is a personal project), or a change to the gates (`npm run play`, `npm run verify`).
- **Decisions** are SF-n (section 12). The user's rulings are in section 13.
- **Home.** The factory is tooling round the game, so its code is in the tools repo under `factory/`. Its untracked output is under `$TF_WIP_DIR/factory/` (runs, logs, locks, batch records) and `$TF_WIP_DIR/review/factory/` (the user's page). The game repo gets one guide, `docs/agents/factory.md`, and one row in `AGENTS.md` (28.2 KB today, so the row is one line).
- **Names.** `$REPO` is the game repo's main checkout. A "run" is one headless `claude -p` process. A "bead" is one item of the queue.

## 1. What exists and what is missing

| Exists | Where |
|---|---|
| The per-merge gate and the nightly | `npm run play`; the launchd agent `dev.terminalfantasy.verify`, reports in `$TF_WIP_DIR/verify/` |
| Worktrees and the integrator's batch steps | `.claude/worktrees/`, `docs/agents/test-tiers.md` "Who runs what" |
| Per-area guides an agent reads before work | `docs/agents/*.md` |
| The Drive art queue ("dot", every 30 min) | `jobs/gdrive_jobs.py`, `jobs/jobs.json` |
| Web-UI render scripts | `hw/webui/` (heroes, ChatGPT and Gemini), `items/` (item cards), driven through the `playwright-chrome` MCP in Chrome Profile 3 |
| Pack builders, importers, sprite lint, the `sprite-reviewer` agent | `packs/`, the game repo's `assets-src/gen/` |

Missing: a machine-readable queue with dependencies; a dispatcher; one owner of the browser (today two sessions share it by messaging each other); automatic intake; one page for the user.

## 2. Components

```
intake ──> queue (beads) ──> dispatcher ──┬─> code worker (worktree slot) ─> reviewer ─> integrate step ─> mainline
  ^                              │        ├─> art director (the browser lock's holder) ─> renders
  │                              │        └─> triage
  └── nightly, inbox             └─> the user's page (needs-user items, status)
```

| Component | What it is | Runs as |
|---|---|---|
| Queue | A beads database (`bd` 1.5.0, embedded Dolt; schema v75 since 2026-12-30) | `$REPO/.beads/`, stealth (section 3) |
| Dispatcher | `factory/dispatch.py`: one tick reads the queue, starts and reaps runs, applies results, integrates batches, polls Drive jobs | launchd agent `dev.terminalfantasy.factory`, under `caffeinate -i`, on AC or battery |
| Code worker | A run on one bead in a worktree slot | child of the dispatcher |
| Reviewer | A fresh run that sees only the bead and the diff | child of the dispatcher |
| Integrate step | A script (no model) that does the batch steps of `test-tiers.md`; a diagnosis run only when a batch fails and the failing branch is not obvious | inside the dispatcher |
| Art director | A run that holds the browser lock and is the only run given the `playwright-chrome` MCP | child of the dispatcher, one at a time |
| Triage (F4) | A run that turns raw notes into ready beads | child of the dispatcher |
| The user's page | `$TF_WIP_DIR/review/factory/index.html`, rebuilt each tick | static file |
| CLI | `factory/factory`: `status`, `add`, `answer`, `art submit`, `claim`, `release`, `browser take`, `browser release`, `prio`, `drop`, `pause`, `resume`, `stop`, `tick --dry-run` | by the user or any Claude session |

## 3. The queue: beads

**Why beads over task YAML files (SF-1).** It is the same idea with the parts a hand-made queue would have to grow already built: typed dependencies and a blocker-aware `bd ready`; `bd gate` (a `human` gate keeps a bead out of `ready` until `bd gate resolve`); `--defer` (hidden from `ready` until a time, which fits quota resets); labels, `bd set-state` dimensions and JSON metadata; `--json` on every command; history. Its database is not in git's tree, so queue churn makes no commits.

**Measured (2026-12-23, scratch repos in `/tmp`).** Embedded-mode `bd init`; 8 `bd create` in parallel all landed; 4 parallel `bd ready --claim` got 4 different beads; a worktree finds the main checkout's database; `--stealth` leaves `git status` clean; a human gate on a bead keeps it out of `ready`. No server process is needed.

**Set-up (SF-2).** In `$REPO`: `bd init --stealth --skip-agents --skip-hooks --non-interactive -p tf`, then `bd config set metrics.disabled true`, and the backup of SF-3. Beads sends usage metrics to an outside endpoint by default. That setting is per machine (`~/.config/bd/config.yaml`), so it turns metrics off for every use of `bd` by this user, and it is the user's file: it is changed at F0 (done 2026-12-23, ruling 6), and the dispatcher refuses to run while `bd config show` reports `metrics.disabled = false`. Stealth keeps `.beads/` out of commits through `.git/info/exclude`; `AGENTS.md` and the git hooks are not touched. No gate reads the queue, so a clean checkout still passes every gate.

**Backup (SF-3).** `bd backup init "$TF_FACTORY_BACKUP"` (default `$HOME/.local/share/tf-factory/beads-backup`, `backup_dir` of the config; a folder of its own because the wip folder is deletable by rule, and outside `~/personal` so no sibling folder appears there), and `bd config set backup.enabled true`. With that set beads backs up by itself after writes (every 15 minutes at most); the dispatcher's daily `bd backup sync` is the backstop. Restore, in a checkout set up as in SF-2, is `bd backup restore --force "$TF_FACTORY_BACKUP"` (without `--force` it refuses because the database exists). This is the Dolt-native backup: gates, history and state are kept. `bd export` is not used (it is not a full backup and drops gates by default).

**Actors (SF-13).** `BEADS_ACTOR` is `factory` for the dispatcher, `factory-cli` for the CLI, `worker-{slot}`, `reviewer`, `art-director` and `triage` for runs. The user's own `bd` commands keep the git name. Every status change in history therefore says who made it.

**Not used.** The beads Claude plugin stays disabled (it is switched off in `.claude/settings.json` today). Leases, `bd heartbeat` and `bd reclaim` are not used (section 3.2). Molecules, swarms, federation and `bd remember` are not used.

**Pinned.** The dispatcher refuses to run on a `bd` whose major.minor is not the tested one and raises a needs-user item (a `brew upgrade` must not change the queue's behaviour unnoticed).

### 3.1 The bead contract

| Field | Use |
|---|---|
| type | `task`, `bug`, `epic`; art requests are `task` with `lane:art` |
| priority | 0 a red nightly or broken play; 1 the user's playtest findings; 2 default; 3-4 later |
| description | What and why, with file pointers. Enough for an agent with no other context |
| acceptance | Commands and observable results. A bead without it is never dispatched |
| labels | `lane:code` / `lane:art` / `lane:triage`; one or more `area:{name}`; `signoff` (needs the user's visual approval before merge); `ask` (section 9); `user-claim` (section 10); `phase:{name}` (section 3.2, set with `bd set-state`) |
| metadata | `guide` (the `docs/agents/` file to read), `branch`, `base` (the `mainline` commit the branch was cut from), `runs` (count per phase), `run` (the last run directory), `answer` (the user's last answer), `findings` (the reviewer's), art fields (section 7) |
| deps | `blocked-by` for order; `discovered-from` for work found during another bead |

### 3.2 States and transitions

One writer (SF-4): the dispatcher makes every status, phase and metadata change, with the commands below. Runs are allowed only `bd show`, `bd list` and `bd ready` (section 5.1), and the audit below catches anything that gets round that. The CLI creates beads and resolves gates, nothing else: `factory answer` passes the user's text as `bd gate resolve {gate} --reason "{text}"`, and the dispatcher copies it into `metadata.answer`.

There are no leases (SF-14). The dispatcher is the only claimer and knows its children's pids, so "is this bead being worked on" is "does `state.json` name a live pid for it". A bead held by the factory is `in_progress` with assignee `factory`, set by a plain `bd update` (which takes no lease), so nothing can expire under a bead that is waiting for review, a batch or the user.

| Phase | beads status | Meaning | Entered by (dispatcher command) |
|---|---|---|---|
| (none) | `open`, in `bd ready` | Ready to start | `factory add`, triage, or a blocker closing |
| `running` | `in_progress` | A worker run is live | `bd update {id} --status in_progress -a factory`; `bd set-state {id} phase=running` |
| `review` | `in_progress` | The worker returned `done`; a reviewer run is queued or live | `bd set-state {id} phase=review` |
| `approved` | `in_progress` | The reviewer approved; waiting for a batch (and, with `signoff`, for the user) | `bd set-state {id} phase=approved`; for a `signoff` bead also `bd gate create --type=human --blocks {id} --reason "sign-off: {review page}"` |
| `batch` | `in_progress` | In the integrate step | `bd set-state {id} phase=batch` |
| `rework` | `open`, in `bd ready` | Returned by the reviewer (findings), by a batch (a conflict or a gate failure), or by a failed run that has a retry left | cause stored with `bd update {id} --metadata` (`findings` or `failure`); `bd update {id} --status open -a ""`; `bd set-state {id} phase=rework` |
| `waiting-user` | `open`, blocked by a human gate | A question or a stop | `bd gate create --type=human --blocks {id} --reason "{question}"`; `bd update {id} --status open -a ""`; `bd set-state {id} phase=waiting-user` |
| `blocked` | `open`, blocked by its new deps | The worker needs other beads first | `bd dep add {id} {blocker}`; `bd update {id} --status open -a ""`; `bd set-state {id} phase=blocked` |
| `deferred` | `deferred` | Art waiting for a quota reset or a Drive job | `bd update {id} --defer {time} -a ""`; `bd set-state {id} phase=deferred`. When it wakes into `bd ready` it is a re-entry: the pack is sent again |
| (closed) | `closed` | Merged, or art delivered, or dropped by the user | `bd close {id} --reason "{batch or render}"` |

`bd set-state` also files a closed child bead of type `event` for each change (`{id}.1`, `{id}.2`, ...). They stay out of `bd ready` and `bd list` and do not stop a close; they are the bead's phase history.

**Two kinds of human gate.** A *question* gate (a worker's question, a stop, an `ask` bead before it starts) puts the bead back to `open` in phase `waiting-user`; when it is resolved the bead re-enters and a run starts. A *sign-off* gate leaves the bead `in_progress` in phase `approved`; it starts no run. The integrate step reads the bead's dependencies (`bd show {id} --json`) and treats an `approved` bead with an open gate as not eligible; once `factory answer {id} approve` resolves the gate, the next trigger batches it.

**Re-entry.** A bead in `bd ready` whose phase is `rework`, `waiting-user` or `blocked` (a `blocked` one only when every bead of its `metadata.waits_on` is closed and merged into `mainline`, section "Blocked on work another bead does") is resumed, not restarted: the dispatcher checks out the existing branch `f/{id}` in whichever slot is free, and starts a **fresh** run whose prompt adds what happened (the user's answer from `metadata.answer`, the reviewer's findings, the batch's failure text, or "your blockers are closed"). Sessions are never resumed, so a slot change between runs does not matter. When `mainline` has moved past `metadata.base`, the worker is told to merge `mainline` into its branch first. A bead in `bd ready` with no phase is new.

**Art beads** use the same table without a branch: `running` while the art director has the request, `deferred`, `rework` (a failed run with a retry left: the pack is sent again and earlier attempts are kept), `waiting-user`, closed. They never enter `review`, `approved` or `batch`.

**Run limits.** `metadata.runs` counts runs per phase. A bead gets at most 2 worker runs for the same cause (the first, and one retry with the failure text) and at most 2 review rounds; the next failure makes it `waiting-user` with the evidence. An exit 144 (the Mac slept) or a kill by `factory stop` does not count. A worker's bead goes to `rework` (`fapply.worker`); the beads of a reviewer, triage or art run go back to the status and phase they had before the run, with no failure counted and no gate opened, and the art run's browser lock is freed (`fstate.interrupted`, from `dispatch.reap`). A run of those three kinds that had already reported when it was stopped is applied as usual.

**Dead or missing children.** `state.json` names the child (worker, reviewer, art director, batch gate) of every bead that has one, whatever its phase. Each tick the dispatcher checks each against the live pids. A dead child with no result is a failed run of its kind: a worker or art-director death follows the run limits through `rework`; a dead reviewer is started again (twice, then `waiting-user`); a dead batch gate returns the batch's beads to `approved` and the batch is rebuilt.

**The audit.** Each tick the dispatcher lists the beads updated since the last tick (`bd list --json`, filtered by `updated_at` against a last-seen time in `state.json`) and reads each one's events (`bd history {id} --events --json`, which names the actor); a status or phase change whose actor is not `factory` (or a creation or gate resolution not by `factory`, `factory-cli` or the user's git name) raises a needs-user item naming the bead and the actor.

### 3.3 Areas (SF-5)

`factory/areas.json` (JSON: the factory uses the standard library only) maps each `area:{name}` to path globs (`battle`, `scenes`, `field`, `world`, `maps`, `data`, `art-heroes`, `art-monsters`, `art-items`, `ui`, `tests-infra`, `docs`, `tools`) and names shared resources (`port-5199` for `npm run sites:walk`). The dispatcher starts a bead only if none of its areas or resources is held by a bead in phase `running` or by a `user-claim` bead. `area:world` also holds `maps` and `data` (the quest gate reads all three). When a worker's diff leaves its bead's areas the reviewer is told; it is not refused. Beads past `running` hold no area: the integrate step's merge is the backstop for overlap.

## 4. The dispatcher

One tick (every 2 minutes; a tick takes `$TF_WIP_DIR/factory/.tick.lock.d` as the nightly does, and exits if another tick holds it). A tick never waits on a child: it starts processes and returns; long steps (a batch's `npm run play`) are children reaped by later ticks.

1. Stop if `$TF_WIP_DIR/factory/PAUSE` exists (the user's `factory pause`; only `factory resume` removes it), or on a `bd` version mismatch. Nothing else stops it: not battery, not the hour, not spend (the user's rulings, section 13). The nightly does not stop it either, but holds its starts ("Quiet while the nightly runs" below).
2. Reap finished children: read each result file, apply it to the bead (section 3.2), free the slot and the areas. A child past its time limit is killed and recorded as a failed run.
3. Intake: if `$TF_WIP_DIR/verify/nightly.txt` (the nightly script's own record, section 8) changed since the last tick, run the verify intake (section 8). Poll the factory's Drive jobs (section 7.3).
4. Integrate: start a batch when section 6's trigger holds; finish one whose gate has ended.
5. Fill free capacity from `bd ready --json`, priority first, re-entries before new beads, per lane limits: code N slots (1 until F5), reviewer 1, art 1, triage 1.
6. Rebuild the user's page; post a macOS notification for each new needs-user item.

Rules it keeps: every child has a `timeout` (about twice the usual time for its kind); every child is under `caffeinate -i`. **Quiet while the nightly runs.** While the nightly holds `$TF_WIP_DIR/verify/.nightly.lock.d` (`fstate.nightly_running`: the directory exists and the pid in it is alive; a lock with no pid file counts as held, a lock whose holder is dead does not), a tick starts no child of any kind: no worker, review, triage, art-director run and no batch (`dispatch.quiet_for_nightly`). Everything that starts no child goes on: runs already live finish and are reaped and applied, a live batch is finished, answers and sign-offs are read, the page is rebuilt with a notice, and the hold is logged once when it begins and once when it ends. Starts resume on the first tick after the lock is gone. The nightly's side: `nightly/nightly-verify.sh` takes its lock, then waits up to 30 minutes (`TF_NIGHTLY_BATCH_WAIT`) for a batch that was already live (the `batch` record of `state.json`) before it starts `verify`. The earlier design (workers told to pass `-- --maxWorkers=2 --minWorkers=1` to `npm run play`) was never built and is dropped: the nightly takes about 45 minutes on a quiet machine, and the night of 2026-12-24, with a batch gate, two workers, reviews and the art director beside it, went red on timeouts alone (the game repo's `docs/agents/test-tiers.md`, "A red nightly: rule out machine load first"). Not covered: a worker that started before the nightly runs on, with its own `npm run play`, until it ends. State that is not in beads (pids, slots, area holds, the day's spend) is in `$TF_WIP_DIR/factory/state.json`, rebuilt from the process table and the queue when it is missing.

**One queue read per tick.** A tick holds one `fqueue.Queue` and enters `Queue.cached()` under the `TickLock`: until the tick ends, `listing`, `ready`, `open_gates` and `version` run `bd` once per set of arguments, and any write through that Queue drops every entry, so a read after a write is fresh (a `bd` process is about 0.5 s; a tick ran `bd list` and `bd ready` a dozen times). `bd show` is not cached. A write by another process during the tick (the CLI, the site) is seen by the next tick. Outside a tick nothing is cached. Tests: `factory/tests/test_fqueue.py` (no `bd`).

Language: Python 3.12, standard library only, run as `python3 -I`. Small modules (queue access, runs, lanes, integrate, page, intake), with tests that use a temporary beads database, a temporary git repo and a fake `claude` executable.

## 5. Code workers

### 5.1 The run

**Slots (SF-11).** `.claude/worktrees/f-slot-{n}`: reusable worktrees, each with its own `node_modules` (`npm ci` only when `package-lock.json` changed), reset and cleaned before each bead as the nightly's worktree is, with the same check that `.git` is a file before any reset. A new bead gets branch `f/{id}` cut from `mainline`; a re-entry checks out the existing `f/{id}`.

**The command** (worker; cwd is the slot):

```
BEADS_ACTOR=worker-{n} timeout {limit} caffeinate -i claude --dangerously-skip-permissions --aws-profile wlmmoor -p "{prompt}" \
  --output-format json --json-schema "$(cat factory/schema/result.json)" \
  --setting-sources project --settings {factory/settings/worker.json} \
  --strict-mcp-config --no-chrome \
  --append-system-prompt-file {factory/STANDING_RULES.md} \
  --model {model} --fallback-model {fallback} \
  --session-id {uuid} --name "f {id}" < /dev/null
```

- `--output-format json` gives the structured result and the run's cost; both are saved in the run directory `$TF_WIP_DIR/factory/runs/{id}/{n}/` with the full log.
- `--setting-sources project` keeps the user's global rules, persona and plugins out of unattended runs; the project's `AGENTS.md` still loads. F0 checks that sign-in still works with it. If it does not, the fallback is `user,project` with the plugins switched off in `worker.json`, and F0 records which was used.
- `--strict-mcp-config` with no `--mcp-config`, plus `--no-chrome`: no MCP server and no Chrome tool. F0 proves it from the `init` event of a `--output-format stream-json` run, which must list no `mcp__*` tool.

**Permissions (`worker.json`).** Runs start with permissions skipped (ruling 8), so allow rules mean nothing and only deny rules bind; they were shown to hold in that mode (F0). Denied, as patterns: `Bash(git push:*)`, `Bash(git worktree:*)`, `Bash(git branch -D:*)`, `Bash(git checkout mainline:*)`, `Bash(git -C:*)`, `Bash(bd update:*)`, `Bash(bd close:*)`, `Bash(bd reopen:*)`, `Bash(bd set-state:*)`, `Bash(bd gate:*)`, `Bash(bd dep:*)`, `Bash(bd delete:*)`, `Bash(bd create:*)`, `Bash(rclone:*)`, `Bash(aws:*)`, `Bash(curl:*)`, `Bash(brew:*)`, `Bash(launchctl:*)`. Everything a worker wants filed goes in its result (section 5.2). A `bd` write spelled another way, or made from inside a script, is not caught by these patterns: the per-tick audit (section 3.2) is what catches it. The settings file also carries the model and Bedrock keys copied from the user's settings (F0).

**Write roots (enforced, F0).** The run's settings carry Claude Code's sandbox: `{"sandbox": {"enabled": true, "failIfUnavailable": true, "allowUnsandboxedCommands": false, "autoAllowBashIfSandboxed": true, "filesystem": {"allowWrite": ["$REPO/.git", "$REPO/.beads", "$TF_WIP_DIR", "/tmp", "/private/tmp", "~/.npm"]}, "network": {"allowedDomains": [], "allowLocalBinding": true}}}`. A worker's Bash can then write only its slot and those roots, and has no network (`npm ci` for a slot is run by the dispatcher, outside the sandbox). The art director's run is not sandboxed for the network (it drives the browser) but keeps the deny rules.

**Standing rules (SF-6).** A run in a slot has a different project path, so it does not load the user's auto-memory. `factory/STANDING_RULES.md` is a hand-reviewed digest of the rulings that apply to unattended work (art routes, review rules, no hashes, timeouts, balance guardrails), built from the memory directory's files, not only the index. Where a memory disagrees with `AGENTS.md` (some name the retired `~/temp/ff-game`), `AGENTS.md` wins. It is committed in the tools repo. When `MEMORY.md` changes, the dispatcher files an `ask` bead "regenerate the standing rules"; the new digest is used only after the user approves its diff.

**What the worker must do.** Read the guide; make the change; run `timeout 900 npm run play` and the tests of what it touched; commit on its branch; never merge to `mainline`, never push.

### 5.2 The result contract

```json
{"status": "done | blocked | needs-user | failed",
 "summary": "what changed and why",
 "gate": {"play": "pass | fail", "tests": ["paths run"], "log": "path"},
 "new_beads": [{"title": "...", "description": "...", "acceptance": "...", "areas": ["..."], "blocks_me": true}],
 "art_requests": [{"pack": "path", "pipeline": "...", "check": "check id", "route": "optional"}],
 "question": {"text": "...", "options": ["..."]},
 "guardrails": ["balance values re-baselined, with the note"]}
```

The dispatcher applies it: `done` with a passing gate -> `review`. `blocked` -> files `new_beads` and `art_requests`, adds those with `blocks_me` as blockers -> `blocked`. `needs-user` -> `waiting-user` with the question. `failed`, or `done` with a failing gate -> one retry, then `waiting-user`. `new_beads` without `blocks_me` are filed as `discovered-from` (ready if they carry acceptance and areas; `lane:triage` otherwise, from F4).

### 5.3 Review

A fresh run (cwd a detached checkout of `f/{id}` in the reviewer's own worktree `.claude/worktrees/f-review`; the worker's command with `settings/reviewer.json`, which allows no edits) gets the bead and `git diff mainline...f/{id}`, not the worker's transcript. Its result is `{"verdict": "approve | findings", "findings": [...]}`. Findings are stored in `metadata.findings` and the bead re-enters as in section 3.2. Sprite work is reviewed by the `sprite-reviewer` agent and `sprite_lint.py` as today, inside the import bead's own run.

## 6. The integrate step

A script inside the dispatcher (SF-15); the steps are those of `test-tiers.md` "Who runs what", unchanged.

**Trigger.** At least one bead is `approved` and eligible, no batch is live, the nightly is not running, and either 3 are waiting or the oldest has waited 30 minutes. Eligible means: no open sign-off gate among the bead's dependencies (section 3.2), and the red-nightly rule below. A bead returned by a step below goes to `rework` with the text in `metadata.failure`.

**Steps.**
1. In the fixed worktree `.claude/worktrees/f-int` (own `node_modules`, reset as a slot is): cut `int-{batch}` from `mainline`; record that commit as the batch base.
2. Merge each eligible branch. A conflict aborts that merge, returns the bead to its worker with the conflict text, and drops it from the batch.
3. When the batch touches the world: re-run `world.py` and the touched layouts, the full compile, `build_map.py --check-determinism --changed --base {batch base} overworld`, `mode7_atlas.py --check-determinism overworld`, and `git diff --exit-code assets assets-src/maps`.
4. `timeout 1800 npm run play` as a child process.
5. On a failure: if the batch has one branch it is returned with the log. Otherwise the script re-runs the gate with the branches merged one at a time in order until the failing one is found (a diagnosis run reads the log first and names the likely branch, to try it first); that branch is returned, the rest form the batch again.
6. The fast-forward (SF-7), run by the dispatcher itself: only if `$REPO` is on `mainline`, `git -C $REPO status --porcelain` is empty (untracked files count) and `mainline` still equals the batch base, `git -C $REPO merge --ff-only int-{batch}`. A running dev server is not a reason to wait (it reloads). If `mainline` moved, the batch is rebuilt from step 1. If the checkout is on another branch or not clean, the batch waits and a needs-user item says which.
7. Record `$TF_WIP_DIR/factory/batches/{batch}.json` (beads, branches, the gate's time, the base and the result; this is step (4)'s "record the figures"), close the beads, and delete the merged branches and `int-{batch}` (the slots and `f-int` are detached first, so no branch is checked out when it is deleted). It never pushes (ruling 2).

**A red nightly.** The verify intake files one priority 0 bead per red check, labelled `nightly:{check}`. While any is open, only batches made entirely of such beads are eligible, and for them step 4 also runs `npm run verify -- --only {check}`; when it passes and the batch merges, the bead closes and normal batches resume without waiting for the next night. The user can lift the hold with `factory resume --ignore-nightly`.

## 7. The art director

### 7.1 One holder of the browser (SF-8)

- **The lock.** `$TF_WIP_DIR/factory/browser.lock.d/` holding `pid` and `who`. The art director run takes it at start and the dispatcher removes it at reap; a stale pid is taken over. `factory browser take "{who}"` and `factory browser release` take and free it for an interactive session; while a session holds it the art lane does not start.
- **The tool.** The art director gets the browser through `--mcp-config {file}` (a copy of the `playwright-chrome` definition in `$HOME/.config/tf-factory/playwright-chrome.json`, mode 600, outside both repos because it holds the extension token). No other run has any MCP server.
- **Interactive sessions.** The guide's rule: an interactive session sends art through `factory art submit` and does not drive the browser; if the user asks it to, it runs `factory browser take` first. At the end of F3, with the user's consent (ruling 5), the local-scope registration of `playwright-chrome` for `$REPO` is removed, so that an interactive session can only reach the browser by loading the same config file under the lock. Until then the lock is the rule, kept by instruction.
- **A run per batch, not a session kept open.** The browser's state is in Chrome; the agent's context is not worth keeping. Each run takes up to 6 requests or 90 minutes, then exits.
- **The command.** cwd `$REPO` (uploads and snapshots must be under the repo; it writes only `.playwright-mcp/`, which is ignored); the worker's command with `BEADS_ACTOR=art-director`, `--mcp-config {file}`, and `settings/art.json` (allows the MCP's tools, the render scripts, `python3 -I`, moving files from `~/Downloads` to `$TF_WIP_DIR`; denies git writes and edits to tracked files).
- **If a headless run cannot use the extension** (F0 tests it): the fallback is one interactive session the user starts with the same config file, prompt and lock, which the dispatcher feeds through the queue.

### 7.2 An art request

A request is a `lane:art` bead whose metadata holds: the pack directory (`$TF_WIP_DIR/packs/{pipeline}/{job}/` with `prompt.txt`, the reference images and `layout.json`, as today), the pipeline, an optional route, a **check id**, and the render limit (default 3 renders). It is filed by the dispatcher from a worker's `art_requests`, or by `factory art submit {pack} --pipeline {name} --check {id} [--route chatgpt|gemini|drive|bedrock] [--for {bead}]` from the user or an interactive session.

Checks are named, not free text: `factory/art_checks.yaml` maps a check id to a command of the tools repo or the game repo (`items/icheck.py`, the rod reader `hw/webui/check/rodtest.py`, a layout check). Exit 0 is a pass. A request with an unknown id is refused.

The usual chain for one sheet is four beads: **build the pack** (code lane) -> **render** (art lane) -> **import** (code lane: record, cut, lint, `sprite-reviewer`, the review page) -> the **sign-off** gate on the import bead (art merges only on the user's visual approval). A pass the user has put under a standing self-approve order is filed without `signoff`.

### 7.3 What happens to a request

1. **Route (SF-9).** The bead's route if given; else by pipeline from `factory/art_routes.yaml` (heroes and monsters: ChatGPT with the strict prompt, Gemini as the fallback; item cards: Gemini with the style reference; textures: Bedrock; large tranches with no hurry: the Drive queue). The paid Gemini and OpenAI APIs are never used.
2. **Drive route: no run.** The dispatcher submits with `TF_JOBS_MANIFEST=factory/jobs.json jobs/gdrive_jobs.py submit`, defers the bead 30 minutes at a time, and on `status` done fetches, runs the check and closes or re-files. Only jobs in the factory's manifest are touched. The manifest is committed with `git commit -- factory/jobs.json`, and only when the tools repo is on `main`, so the user's staged work there is never swept up.
3. **Browser routes: the art director.** It checks the quota ledger `$TF_WIP_DIR/factory/art/quota.json`; a provider that refused is recorded with its reset time, and a request that can only go there is returned as `deferred` to that time, the others take the fallback. It renders with the existing scripts (`hw/webui/` for heroes, `items/` for item cards; F3 gives the scripts it uses a pack-directory argument in place of the old scratch paths their README names), under the standing rules: no `bringToFront`, no new tab (navigate the existing one), ChatGPT chats from the "game" project page, uploads through `.playwright-mcp/up/`, only its own files moved out of `~/Downloads`.
4. **Check.** Normalise (resize to the guide; never reject for size), run the check. On a failure re-render with a targeted prompt, up to the limit. Every attempt is kept.
5. **Deliver.** Renders go to `$TF_WIP_DIR/renders/{pipeline}/{job}/` with one line per attempt in `ledger.jsonl` (route, chat URL, prompt sha256, check result). The result names the best passing attempt, or says failed; the dispatcher closes the bead (which unblocks the import bead) or makes it `waiting-user`.

The art director does not judge design, cut, import or approve.

**Stops.** A sign-in prompt, a CAPTCHA, Chrome not running or the extension not connected each make one needs-user item and pause the art lane only (`$TF_WIP_DIR/factory/PAUSE.art`).

### 7.4 Sign-off answers

`factory answer {id} {verb} ["{text}"]` on a sign-off:

| Answer | Effect |
|---|---|
| `approve` | The gate is resolved; the import bead, still `approved`, is eligible for the next batch (no run starts) |
| `pick {attempt}` | The gate is resolved; the dispatcher moves the import bead to `rework` with "import attempt {n} instead"; after the re-import and review a new sign-off gate is made |
| `fix "{notes}"` | The gate is resolved; a new render bead (a fix job with the notes as the targeted prompt, job name `{job}-fix{n}`) is filed and the import bead moves to `blocked` on it; it re-enters when the render closes, and a new sign-off gate is made after the re-import and review |
| `reject "{why}"` | The import bead is closed as dropped, its branch kept for 7 days; the build-pack bead is reopened with the reason only if the text says to redo the design |

For a plain question, `factory answer {id} "{text}"` resolves the gate with the text as its reason; the dispatcher copies it to `metadata.answer` and the bead re-enters.

## 8. Intake

| Feed | How | Result |
|---|---|---|
| The nightly | The dispatcher sees `$TF_WIP_DIR/verify/nightly.txt` change and reads its newest line's report. `nightly/nightly-verify.sh` alone writes that file, one line per run of its own (it names its report folder with `--out`). `latest.txt` is not read: every `scripts/verify.sh` run under the verify root appends there, and on 2026-12-29 a worker's red side run was filed as a red nightly. A side run, red or green, files nothing and does not lift `--ignore-nightly` | One priority 0 `bug` per red check, labelled `nightly:{check}`; no second bead while one with that label is open; it carries the commit range and the log path |
| Direct (F1 on) | `factory add "{title}" --desc ... --acceptance ... --area ... [--guide ...] [--priority n] [--signoff] [--ask]` | A ready bead. Without `--acceptance` and `--area` the command refuses until F4 |
| The inbox (F4) | `factory add "{text}"` with no other fields, or lines appended to `$TF_WIP_DIR/factory/inbox.md` | A `lane:triage` bead per note |
| Triage (F4) | A run per batch of triage beads: reads the code, proposes description, acceptance, areas, guide, deps; splits or merges. Its result is a list of beads the dispatcher files | Ready beads; anything it judges larger than a day is filed `ask` with "needs a plan" for the user |
| Discovered work | A worker's `new_beads` | Ready or triage beads |

### 8.1 How the user sends work

| When | How |
|---|---|
| Before F1 exists | `factory/backlog.md` in the tools repo: one `## {title}` per task with `### Description`, `### Acceptance`, `### Area`, `### Priority` (and `### Signoff` for art). The user, or any Claude session on the user's word, appends to it. The sessions finishing the art passes write their remaining tasks there instead of a hand-off note. At F1 it is imported once with `bd create -f factory/backlog.md` and the file is retired |
| F1 to F3 | Tell any Claude session "file this with the factory": it writes the fields and runs `factory add`. Or run `factory add` in a terminal. Art: `factory art submit` (F3) |
| F4 on | The same, or a bare note: `factory add "{anything}"`, or a line in `$TF_WIP_DIR/factory/inbox.md`; triage writes the fields. Nightly failures and work found by workers arrive by themselves |
| Always | Changing priorities: `factory prio {id} {0-4}`. Dropping: `factory drop {id}`. Seeing everything: the page, or `factory status` |

## 9. The user's page and autonomy

`$TF_WIP_DIR/review/factory/index.html`, plain HTML, rebuilt each tick:

1. **Needs you**: open human gates, oldest first. Each has the question, the options, the links (review page, diff, log) and the exact `factory answer` command.
2. **In flight**: bead, phase, slot, elapsed, last line of the log.
3. **Merged**: the last batches with their beads, and the guardrails re-baselined in them.
4. **Art**: queue length, the lock's holder, quota state and reset times, the last renders.
5. **Health**: the nightly, the runs and their reported cost today, pauses and why.

**What runs without asking (SF-10).** A bead runs to `mainline` unless it has `signoff` (a gate before merge) or `ask` (a gate before it starts). `ask` is set by whoever files the bead, and always for: a change to a gate or to a bound that is not a balance guardrail; a change to the factory itself or the standing rules; a deletion or retirement of approved art. Balance guardrails are re-baselined and logged by the worker and listed on the page, never asked (the standing rule).

## 10. Limits and safety

- **Spend.** The runs bill to Bedrock, which the user does not cap (ruling 3): no budget flag, no daily cap. The run limits of 3.2 and the time limit per run still bound a single bead. The reported cost of each run is kept in its run directory and summed on the page for information. The only real limits are the art director's: the ChatGPT and Gemini web quotas, handled by the quota ledger (7.3).
- **Blast radius.** Runs cannot push, cannot change the queue, have no browser (except the art director) and no cloud credentials. Only the dispatcher moves `mainline`, and only by fast-forward to a branch that passed `npm run play`. Nothing in the factory deletes an unmerged branch (except a rejected one after 7 days), a render, or anything on the Drive.
- **The user's own sessions.** `factory claim {area} "{what}"` files a `user-claim` bead (`in_progress`, assigned to the user, never dispatched) that holds the area until `factory release {id}` closes it. The page lists claims older than a day. Without a claim, the integrate step's conflict handling is the backstop.
- **Off switch.** `factory pause` (the `PAUSE` file) stops new runs; `factory stop` also ends the live ones (not counted as failures); `factory/install.sh uninstall` removes the launchd agent.
- **Recovery.** Everything needed to continue a bead is in the bead and its branch; `state.json` is disposable; the queue has the daily backup.

## 11. Phases

Each phase is merged and used before the next starts.

| Phase | Builds | Accepted when |
|---|---|---|
| **F0** spikes (in a scratch clone of the game repo under `/tmp`; results written into this plan) | The set-up of SF-2; one worker run; one art-director run; the sandbox test | After init `git status --porcelain` is empty, `git diff --stat` is empty and `.git/hooks` is unchanged; `bd config show` reports `metrics.disabled = true` and names `~/.config/bd/config.yaml` as its source; a worker run accepts `--append-system-prompt-file` and the inline `--json-schema`; `bd ready` works from a worktree; the worker's stream-json `init` event lists no `mcp__*` and no Chrome tool; a worker told to `git push` and to `bd close` is refused both; `--setting-sources project` signs in (or the fallback is recorded); the sandbox result is recorded; a headless art-director run fetches one Gemini render with Chrome never frontmost (or the fallback of 7.1 is chosen); the account and the meaning of the cost field are recorded |
| **F1** queue, dispatcher, one worker | `dispatch.py` (tick, reap, one code slot, the state machine), the CLI's `status` / `add` / `pause` / `stop` / `tick --dry-run`, the result schema, `STANDING_RULES.md`, `worker.json`, the launchd agent, the tests | The factory's tests pass (`python3 -I -m unittest` in `factory/`), covering every transition of 3.2 with the fake `claude`; three real small beads filed with `factory add` (a bug, a data change, a test) each reach phase `review` with a passing `npm run play` log and a result file, with no input from the user; after `kill -9` of a worker its bead is retried on the next tick and is `waiting-user` after the second death; a bead left in `review` for an hour is still in `review` |
| **F2** review, integrate, gates, the page | The reviewer run, the integrate step, human gates, `factory answer`, the page, notifications, the backup | Three beads go from `factory add` to `mainline` unattended; a branch seeded with a failing test is dropped from its batch and re-enters with the log; a `signoff` bead stays out of batches until `factory answer {id} approve`; an answered question reaches the next run's prompt and the same branch; with an untracked file in `$REPO` the batch waits and the page says so; a commit made on `mainline` during a batch causes a rebuild, not a failure; in a scratch clone, the SF-2 set-up followed by `bd backup restore --force` shows the open gates; a `bd close` run by hand under another actor name raises the audit's needs-user item |
| **F3** art director | `factory art submit`, the art lane, the lock, routes, checks, the quota ledger, the render ledger, Drive jobs, sign-off answers | One item-card sheet and one hero sheet go pack -> render -> import -> sign-off -> `mainline` through the queue; a check forced to fail re-renders and both attempts are on disk and in the ledger; a quota file with a future reset defers the bead to that time; two requests filed together render one after the other; with `factory browser take` held the lane starts nothing; `fix` and `pick` each produce the beads of 7.4; a Drive job is submitted, fetched and checked with no run started |
| **F4** intake | The verify intake, the inbox, triage | With a temporary `TF_WIP_DIR` holding a fixture red report and the nightly's `nightly.txt`, two ticks produce exactly one priority 0 bead; a red report recorded only in `latest.txt` (a side run) files none, and a green one there leaves `IGNORE_NIGHTLY` in place; with that bead open an ordinary approved bead is not batched and a `nightly:{check}` bead is, running `verify --only {check}`; five raw notes become ready beads the user accepts with at most one edit |
| **F5** parallel lanes | Slots 2..N, the area and resource locks, `factory claim` | Two beads in disjoint areas run at once and merge in one batch; two beads in one area run in turn; a claimed area starts nothing; `npm run play` times with 1, 2 and 3 slots are recorded here and N is set from them |
| **F6** documents | `docs/agents/factory.md`, the `AGENTS.md` row, the tools README | `AGENTS.md` under 30 KB; `tests/data/` guards pass; a fresh session files, answers and pauses from the guide alone |

**Later, not in this plan:** an interactive review site for the user (ruling 11); a planner lane that writes plan documents; a one-time import of the open items in `docs/TODO.md` and the passes' issue files (the user files what they want worked through `factory add` or the inbox); pushing to `origin`.

## 12. Decisions

| # | Decision | Why |
|---|---|---|
| SF-1 | Beads is the queue | Dependencies, gates, deferral, states and history exist and were measured to work in parallel |
| SF-2 | The database is in the game repo, stealth, no hooks, no agent files, metrics off | Every worktree finds it; no commits; no gate reads it; nothing leaves the machine |
| SF-3 | The Dolt-native backup, daily, to a folder of its own | It keeps gates and history; the wip folder is deletable |
| SF-4 | The dispatcher is the only writer of status; queue writes by runs are denied and audited | A dead run cannot leave a half-applied state |
| SF-5 | Area labels as locks, held only while a worker runs | Cheap, visible, and the merge catches what they miss |
| SF-6 | A reviewed digest of the standing rulings for headless runs; `AGENTS.md` wins | Runs in slots do not load the user's memory |
| SF-7 | The dispatcher fast-forwards, only in a clean main checkout on `mainline` | The user plays from it |
| SF-8 | A browser lock, and the browser MCP given to the art director only | One holder, including against interactive sessions |
| SF-9 | Routes by pipeline, with a quota ledger; Drive jobs need no run | The user's rulings on which model draws what |
| SF-10 | Runs to `mainline` by default; gates for sign-offs and `ask` | The "decide, log, report" rule, with the cases the user has reserved |
| SF-11 | Reusable worktree slots | `npm ci` per bead would cost more than most beads |
| SF-12 | Serial first (F1-F4), parallel last (F5) | The bead descriptions must be proven before lanes multiply mistakes |
| SF-13 | A named actor per role | The history says who did what |
| SF-14 | No leases; liveness is the dispatcher's pid table | One claimer; nothing expires under a waiting bead |
| SF-15 | Integration is a script; a model only diagnoses a failed batch | The steps are mechanical |
| SF-16 | A re-entry is a fresh run on the existing branch | No dependence on a session or a slot |

## 13. The user's rulings

Answered by the user on 2026-12-23:

1. **Merging.** The factory merges reviewed code beads into the local `mainline` without asking. Art still waits for the sign-off gate.
2. **Pushing** to `origin` stays manual.
3. **Spend.** No restriction on the Bedrock runs. Only the art director has real constraints (the web quotas).
4. **Hours.** Any time, on AC or battery. It stops only when the user says stop and resumes only when the user says resume.
5. **The browser.** At the end of F3 the local `playwright-chrome` registration is removed, so the browser is reachable only under the lock; the art director may use Chrome Profile 3 at any hour (a background tab, never raised).
6. **Beads metrics** are off for this machine (set 2026-12-23).
7. **Models.** Every run uses Fable 5.2, with Opus 5.5 as the fallback (`model` and `fallback` in the defaults of `factory/fconfig.py`, overridable by `factory/config.json` and then by the file `FACTORY_CONFIG` names, passed as `--model` and `--fallback-model`).
8. **Launch.** Runs start the way the user starts Claude: `claude --dangerously-skip-permissions --aws-profile wlmmoor`, on the AWS account of the user settings' profile. The deny rules and the sandbox are what bound a run.
9. **Standing rules.** `factory/STANDING_RULES.md` is approved as written (2026-12-23). Its art section is art-specific; more rules will be appended later.
10. **The backlog** (`factory/backlog.md`) is imported after F2 is complete, not before.
11. **Reviewing work.** The user wants an interactive medium (a website or the like) for reviewing the factory's work, built in a later phase. F2's static page is the stopgap.

12. **A reference with every request for input (2026-12-23).** Any time the user must provide input, the page links a reference to review: a rendered markdown file or a visual comparison. A run writes `$TF_WIP_DIR/review/factory/refs/{bead}/ref.md` with its pictures beside it (`STANDING_RULES.md`, "When the user must decide"); `fpage.reference` renders it with `fmd.py` and links it in the item; a `needs-user` result, or a `done` on a `signoff` bead, without one is refused as a failed run; for a question the dispatcher itself raises, the page generates a reference from the queue.

## 14. Risks

| Risk | Answer |
|---|---|
| A headless run cannot drive the extension | F0 tests it first; the fallback is a named interactive art session under the same lock |
| Beads changes behaviour on upgrade | Version pin, the daily backup, the factory's tests run against the real `bd` |
| Thin beads produce wrong work | Acceptance is required; F1-F3 take only fully written beads; triage is a phase of its own |
| Web UIs change | The art director is an agent with the scripts as tools, and a failure is a needs-user item, not a loop |
| A bad merge passes `play` | The nightly, the priority 0 bead and the batch hold |
| The machine sleeps | `caffeinate`, the 144 rule, no leases to expire |
| A bead loops | The run limits, the time limit per run, the off switch |
| Bash writes outside the allowed roots | The deny list, the sandbox if F0 shows it works, and no push right in any case |
| The user's interactive sessions collide with workers | `factory claim`, the browser lock, the merge's conflict handling |

## 15. Review record

Momus, draft 1, 2026-12-23: rejected. Its findings and where draft 2 answers them:

| Finding | Answer |
|---|---|
| No state machine; `reclaim` would re-dispatch waiting beads; gates on `in_progress` beads | 3.2: phases, commands, no leases, gated beads returned to `open`, re-entry on the same branch |
| "No writes outside the slot" is false and unenforced | 5.1: the write roots, real deny patterns, the sandbox test, the honest statement |
| The `claude` command underspecified; built-in Chrome; permission prompts; global settings | 5.1, 7.1: the full commands |
| One browser holder not achieved against interactive sessions | 7.1: the lock, `factory browser take`, removal of the local registration |
| A red nightly deadlocks | 6: the `nightly:{check}` exemption with `verify --only` |
| F2 and F4 acceptance impossible | 8, 11: `factory add` makes ready beads from F1; the fixture test |
| The integrator's worktree, fast-forward, "clean", `mainline` moving, branch deletion | 6: steps 1, 6, 7 |
| Backup commands wrong; tools-repo commits | SF-3; 7.3 step 2 (path-limited, on `main` only) |
| Telemetry; actors | SF-2; SF-13 |
| Nightly contention; non-blocking ticks | 4 |
| Resume, existing branches, the meaning of attempts | 3.2: re-entry and run limits |
| Workers filing art beads against SF-4 | 5.2: `art_requests` in the result |
| Art details (item scripts, old paths, manifest, check allowlist, Drive without a run) | 7.2, 7.3 |
| Rejected sign-offs | 7.4 |
| `STANDING_RULES.md` provenance | 5.1 |
| Spend meaning | 10 |
| F0's browser check vague | 11: the stream-json `init` event |
| Intake trigger | 4 step 3, 8 |
| `sites:walk` port | 3.3 resources |
| Over-engineering: leases, planner, backlog import, a model integrator, two backups, session resume | All dropped or deferred (SF-14, "Later", SF-15, SF-3, SF-16) |

Momus, draft 2, 2026-12-23: rejected on three points of the state machine, with six corrections. Draft 3:

| Finding | Answer |
|---|---|
| No rows for review findings, a batch's return, or review approval; re-entry undefined for `in_progress` beads | 3.2: the `rework` and `approved` rows with commands; re-entry defined by phase |
| The sign-off gate contradicted itself | 3.2 "Two kinds of human gate"; 6 trigger; 7.4 |
| Dead children checked only in `running`; art phases unnamed | 3.2 "Dead or missing children", "Art beads" |
| Restore needs `--force`; the backup is automatic | SF-3; F2 acceptance |
| The metrics setting is per machine | SF-2; Q-6; F0 acceptance |
| `--json-schema` takes inline JSON; `--append-system-prompt-file` unlisted | 5.1; F0 acceptance |
| "Enforced by deny rules" overstated | 3.2 the audit; 5.1 the `bd` allowlist; SF-4 reworded |
| `factory answer` wrote metadata | 3.2: the answer travels as the gate's reason |
| Deferred art beads kept their assignee | 3.2 `deferred` row |

## 16. F0 results

Run 2026-12-23 in a scratch clone under `/tmp` (its `origin` pointed at a scratch bare repo), after all five art branches were found merged to `mainline`.

| Check | Result |
|---|---|
| SF-2 set-up leaves the checkout alone | Pass: `git status --porcelain` and `git diff --stat` empty, `.git/hooks` unchanged, the excludes written to `.git/info/exclude` |
| Metrics off, with its source | Pass: `metrics.disabled = true` from `~/.config/bd/config.yaml` |
| The queue from a worktree | Pass: `bd ready --json` in `.claude/worktrees/f-slot-1` lists the bead made in the main checkout |
| No MCP or Chrome tool in a worker | Pass: the stream-json `init` event lists 22 tools, none `mcp__*` or Chrome, `mcp_servers` empty (`--output-format stream-json` needs `--verbose`) |
| Denied commands | Pass: `git push` and `bd close` refused (the bead stayed `open`, nothing reached the scratch origin); `bd show` ran |
| `--setting-sources project` | Pass: it signs in; the user's persona and global rules are not loaded |
| `--append-system-prompt-file`, inline `--json-schema` | Pass: the run read the appended file and returned the structured result |
| `--permission-mode dontAsk --permission-prompts none` | Pass: the run finished with no prompt |
| Cost field | Present (`total_cost_usd`, 0.17 for this 5-turn run); informational only (ruling 3) |
| Models | With `--setting-sources project` alone, `--model us.anthropic.claude-fable-5-2` was refused ("restricted by your organization's settings") and the run fell to `claude-opus-5-6`: the user's settings hold the model keys. Fixed and re-tested: the factory's settings file copies `env`, `model`, `fallbackModel`, `availableModels`, `enforceAvailableModels` and `modelOverrides` from `~/.claude/settings.json` (the dispatcher refreshes the copy at start). The run then used Fable 5.2 with no persona and no Amazon rules. `user,project` also gives Fable but loads the persona, the global rules, 20 plugins and 48 agents, so it is not used. A run waits 3 s for stdin unless given `< /dev/null` |
| The user's launch flags | Ruling 8: runs start as `claude --dangerously-skip-permissions --aws-profile wlmmoor`. Tested with Fable 5.2: the mode is `bypassPermissions`, the `wlmmoor` profile is used, and the deny rules still hold (`git push` and `bd close` refused, `bd show` ran). Allow rules mean nothing in this mode, so the `bd` write commands are denied by name |
| The sandbox test (confining Bash writes) | Pass. With the `sandbox` block below in the run's settings: writes to the home directory and to the real game checkout were refused (`Operation not permitted`, checked on disk); writes to the wip folder, a commit in the slot and `bd show` worked; Bash had no network; `npm run build` passed; in `npm run play` all 497 test files, travel and sites passed. The one failure was the spike's own shortcut: its `node_modules` was a symlink to the main checkout, so vitest could not write `node_modules/.vite`. A real slot has its own `node_modules` inside the slot; F1's acceptance re-runs the gate in one |
| The backup round trip | Not yet run (it is F2's acceptance) |
| A headless art-director render | Works: with `--mcp-config` the run connected to Chrome Profile 3, reused the existing tab, and `wait_img.js` and `rg_dl.js` ran unchanged; one 2048 x 2048 Gemini render in 82 s, first attempt (`$TF_WIP_DIR/factory/f0-art/spike.jpeg`). It ran on Opus 5.6 (before the model fix above) |
| Chrome never frontmost | Pass: the user confirmed they had switched to Chrome themselves during the run |
| Moving the download | The run's `mv`, `ls` and `stat` on `~/Downloads` were refused under `dontAsk` although allowed by pattern (paths outside the working directory). F3: the run reports the downloaded file's name and the dispatcher moves it, checking its time |

## 17. F1 and F2 results (2026-12-23)

| Check | Result |
|-------|--------|
| The factory's own tests (`python3 -I factory/tests/test_factory.py`, real `bd`, a fake `claude`) | 31 pass (about 17 minutes): the F1 transitions, review approve / findings / two-round limit, the sign-off gate and its answers, a batch merged and fast-forwarded, a failing branch dropped and returned, a conflicting branch returned, a checkout that is not clean holding the fast-forward, mainline moving during a batch (rebuilt), the audit notice |
| First real batch | `tf-7e5` and `tf-9gf` reviewed, merged, gated (`npm run play`: 497 files, build / tests / travel / sites ok) and fast-forwarded to local `mainline` unattended; `tf-1ft` conflicted with `tf-7e5` and went back to its worker by itself |
| launchd `ProcessType` | Must be `Interactive`: `Background` pinned the runs to the efficiency cores and the play tests timed out (found by the factory's own beads) |
| Backlog import | The 41 remaining tasks of `backlog.md` filed: 14 `lane:code` (2 of them behind a question), 14 `lane:art` (a render is owed: they wait for F3), 12 `lane:tools` (the tools repo: no lane takes them yet), 1 `lane:triage` |

Known gaps carried forward: the world steps of the integrate step have not run on a real world change; a run killed at its time limit after it reported is counted as a failure; the diagnosis run of a failed batch is not built; the tools repo has no worker lane; the red-nightly exemption and `nightly:{check}` beads are F4.

## 18. The review site (the user's ruling of 2026-12-23, built the same day)

The user's words: the CLI "isn't working that well"; an approval website on a TypeScript server, whose pages let the user approve or reject the whole request or individual choices, with rich text boxes and selection options, and whose answers go back into the factory. It replaces `factory answer` as the way to answer (the command stays and is what the site calls).

- **Where.** `factory/site/`: Node 24+ running TypeScript directly (type stripping, no build step), Hono with `@hono/node-server`, `marked` for the references. `site/install.sh install` keeps it alive as the launchd agent `dev.terminalfantasy.factory-site` on `http://127.0.0.1:4747/` (`site_port`).
- **One writer still.** The site never touches the queue. It reads `factory data` (JSON from `fpage.data`) and writes through `factory answer {bead} -` (the answer on stdin), then starts a tick so the dispatcher acts at once. SF-4 holds.
- **Pages.** `/` what needs the user (cards), in flight, merged; `/queue` the ready list by lane; `/review/{bead}` the form; `/refs/{bead}/{file}` the reference's pictures and sound.
- **The form.** `refdoc.ts` reads `refs/{bead}/ref.md` in the standing rules' shape: each `## N. title` section with `- **A** text` bullets is a decision (its options as radio buttons, the recommended one marked, plus "none of these"), with a rich-text note (bold, italic, list, code; kept as markdown); then a note on the whole request and three buttons: approve (or submit answers), request changes, reject. A reference with no decisions still gets the note and the buttons.
- **The answer.** `answer.ts` checks the form against the reference (every decision answered unless rejecting, "none of these" and a rejection need a note, the gate id must be the open one so a stale page is refused) and composes the gate's text: first line `approve: 1A 2A`, `answered: 1A 2B`, `changes requested: ...` or `reject`, then one line per decision with the option's text and the user's note. On a sign-off any choice but the first option makes it a change request, never an approval. The form is also kept as `refs/{bead}/answer-{gate}.json`.
- **Exposure.** Loopback only: the host is fixed in `server.ts` with no override. There is no sign-in, so every request must carry this site's own Host (refuses DNS rebinding), every write must come from this site's own Origin as JSON (refuses another page posting to localhost), files are served only from inside the bead's folder (resolved paths), queue text is escaped, and the content policy runs no inline script (a reference's own HTML cannot script the page).
- **Tests.** `npm test` in `factory/site` (9: the parser, the answer text, the guards against a stand-in CLI); `npm run check` type-checks.
- **Follow-ups (built 2026-12-24).** `/new` files a task (`factory add -`, JSON on stdin; with no acceptance or area it is a bare note for triage, section 21); `/history` lists the answers given, newest first, from the `answer-{gate}.json` files; a task that only waits its turn behind another shows as `queued`, not `blocked`; a notification carries the site's address as its subtitle. Tests: 12.
- **Not built.** Notifications that open the page on a click (needs `terminal-notifier`, which is not installed); the dispatcher's own questions as structured forms (they get the note and the buttons).

## 19. The tools-repo lane (2026-12-24)

Work on the tools repo (packs, importers, cards) used to be refused; now a bead labelled `repo:tools` (or one whose areas are tools areas) gets a second worktree.

- **The run.** `frun_child.prepare_tools` makes `{tools_repo}/.claude/worktrees/{slot}` on branch `f/{id}` from `tools_mainline` (`main`) and names it in the prompt; `.claude/` is in the tools repo's `.git/info/exclude`. The sandbox's write roots gain that worktree. A result counts as work when either repo's branch is ahead (`tools_ahead`).
- **The merge.** After the game batch lands, `fintegrate.merge_tools` fast-forwards or merges each bead's tools branch into `main`. It refuses, and says so on the page on every tick until the branch is merged (section 24), when the tools checkout is not on `main`, the merge conflicts, or the branch touches `factory/` (the factory never rewrites itself; that is the user's or an interactive session's work).
- **No gate.** The tools repo has no `play`; the reviewer reads the diff of both repos.
- **Tests.** `ToolsCase` (3): a tools commit merges with its game bead; a branch that touches `factory/` is held and named until the hand merge; only a bead closed as merged is listed (section 24).

## 20. Captures by workers (2026-12-24)

A worker has no browser tool and its sandbox blocks Chrome's Mach services, so "look at it in a running battle" tasks could not be done. `factory/fshot URL OUT.png [--wait ms] [--size WxH] [--click x,y ...]` takes the picture.

- **How.** `fshot` runs `fshot.ts` on the site's `playwright-core` with its own headless shell (no profile, no sign-in, nothing of the user's Chrome). It is the single entry of the worker's `sandbox.excludedCommands`, so it alone runs outside the sandbox; the entry must match the whole call, so a worker cannot chain another command onto it.
- **Its own limits.** The URL must be `http://127.0.0.1` or `localhost` and carry `mute=1`; the page's requests are held to loopback; the picture is written only under `$TF_WIP_DIR` or `/tmp`.
- **Proved** in a real sandboxed headless run: the picture was written, and in the same run a write outside the allowed roots was refused.
- **Rule.** A reference for a visual sign-off uses `fshot` captures (STANDING_RULES, "When the user must decide").

## 21. F3 to F6 results (2026-12-24)

**F3, the art director.** `fart.py`: one browser holder (`browser.lock.d`, `factory browser take|release|status`), named checks (`art_checks.json`: `image`, `icheck`; a request with an unknown check is normalised to `image` with the requester's wording kept as a note), renders and the ledger under `$TF_WIP_DIR/renders/{pipeline}/{job}/`, the dispatcher's own re-run of the check before it closes the bead, deferral on quota (`quota.jsonl`, `--defer`), and the lane pause (`PAUSE.art` plus one needs-user item) when the browser needs the user. The local `playwright-chrome` registration was removed (ruling 5); the definition with the token lives outside both repos (`browser_mcp`).
- Real runs: the proof request (an item sheet, nine pictures on magenta) rendered and passed `icheck` in about 6 minutes; the first worker-filed request (instrument sheet w28c) rendered and passed; a third was running at the time of writing.
- Deviations from 7.3 / 7.4, all deliberate: the art director moves its own files out of `~/Downloads` (as 7.3 says; the dispatcher only checks that `best` is inside the render folder); routes are in the prompt, not `art_routes.yaml`; the **Drive route is not built** (the browser routes carry the load; `jobs/gdrive_jobs.py` stays a hand tool); **`pick` and `fix` are not verbs**: the review site's "request changes" sends the user's notes to the import bead's worker, which re-imports another attempt or files a fix render through `art_requests`.
- Not yet seen end to end: a hero sheet from pack to sign-off to `mainline` (the first ones are in the queue now).
- Tests: `F3Case` (5).

**F4, intake.** `fintake.py`. The nightly: a red newest line of `verify/nightly.txt` (the nightly script's own runs; a side run's line in `latest.txt` is not read) makes one priority 0 bug per failing check (`nightly:{check}`, area `tests-infra`); while one is open only `nightly:*` beads are batched, and their batch also runs `npm run verify -- --only {check}`; a green report of the nightly, or `factory resume --ignore-nightly`, lifts the hold. Triage: a bare note (`factory add "text"`, or the site's form with no acceptance) is `lane:triage`; a read-only run turns up to five at a time into full beads, drops duplicates, or asks. The plan's `inbox.md` is replaced by the site's New task page.
- Real runs: the red report of 2026-12-23 (`tests`: a hook timeout in `hwBatchD.test.ts`) became a P0 bead on the first tick, was fixed, reviewed and batched within 15 minutes; triage dropped one stale note.
- Tests: `F4Case` (3).

**F5, parallel slots.** Slots 2..N, area locks and `factory claim AREA` / `unclaim` are built; `F5Case` (2) shows two disjoint beads running at once and merging in one batch, and two beads of one area running in turn. `npm run play` (quest step off) with 1, 2 and 3 runs at once on this machine: 88 s alone, 100 and 104 s for two, 135 s each for three (all pass; the live factory was working at the same time). Set: `code_slots` 2: two runs cost 16 % each, three cost 53 %, and the reviewer, the batch gate and the art director share the same cores (`factory/config.json`).

**F6, documents.** `docs/agents/factory.md` and its `AGENTS.md` row are on the game's `mainline` (`AGENTS.md` 28.4 KB); the tools README has the `factory/` row.

**Suite.** `python3 -I factory/tests/test_factory.py`: 35 tests, about 30 minutes; the full run of 2026-12-24 found one real fault (bd reads a `YYYY-MM-DD HH:MM` defer date as natural language and lands in the past, so a deferred render restarted at once; `fart.apply` now passes the full ISO form), fixed, after which `F3Case` passes 5 of 5 and the other 30 had passed. Site: `npm run check` clean, `npm test` 12 of 12.

**Risks added.** The worker's deny list and the CLI guard are guard rails, not a boundary: a worker has Python and loopback (`allowLocalBinding`), so it could write the queue through `bd` in a script or post to the review site. Answer: the audit names any queue write by an actor other than the dispatcher's, no worker has a push right, and merges go through the reviewer and the gate. A site token for writes is the next step if a worker ever does it.

**`already-done` (the user's request, 2026-12-24).** A duplicate task whose work was already on mainline had no honest result: `done` with no commit counted as a failure, twice, and then asked the user. A worker now reports `already-done` (no commit, no uncommitted file, or it is a failure); the bead goes to the reviewer with a prompt of its own (check each acceptance point on mainline, not the worker's word); the reviewer's approval closes the bead with nothing merged and no batch, its findings send the bead back to the worker. Tests: two in `F2Case`.

**Requests in the user's words (the user's request, 2026-12-24).** The site's New task page is one text box. The request is filed as a note labelled `draft`; triage reads the code and writes the task; the write-up is not queued but kept as `metadata.draft` behind a gate, and the site shows it as a Draft task: the request (and every later remark), the fields filled in and editable, and three buttons. Approve files the task as the fields read (`factory draft ID -`, `fintake.draft_answer`); Revise sends the remark to triage, which gets its earlier draft back and writes a new one; Reject closes it. A request the agent would drop (a duplicate, already done) comes back with the reason, never closed unseen. The form with every field is still at `/new/manual`; `factory add "note"` from a shell is queued without review, as before. Tests: three in `F4Case`, one on the site (13).

**Nothing is asked twice (the user's instruction, 2026-12-25).** What sent a bead back to the user without a decision to make, and what answers it now:
- *The answer was lost on the way round.* Only the run straight after an answer saw it; a run after review findings or a batch return did not, and asked again. Every worker and reviewer prompt now carries all the user's answers on the bead, and on the bead it was filed from (`fapply.rulings`, `metadata.parent`), with the rule that they stand.
- *The same question again.* A worker's question whose text the user has already answered on that bead opens no gate: the bead goes back with the answer (`_same_question`).
- *A sign-off after a batch return.* Asked once (`metadata.signed`); only the user's own change request asks again.
- *"Blocked" on work another bead does.* The result has `waits_on` (ids of existing beads); the dispatcher adds the dependency and the bead re-enters when they close. With no `waits_on` the ids named in the summary are used; if they are closed by then the bead goes straight back to work. Since 2026-12-29 the wait holds whatever edge already links the two beads: `bd` keeps one edge per pair and refused the blocking edge beside a `discovered-from` one (a bead blocked on the bead that filed it ran again five times in fifteen minutes), so `fqueue.dep_add` replaces that edge by the blocking one; the held ids are kept in `metadata.waits_on` and `dispatch.candidates` starts no `blocked` bead while one of them is open; a blocker the queue refuses as a cycle is kept in `metadata.not_held`, and the re-entry text then names it as still open instead of saying the blockers are closed.

- *"Blocked" on work another bead does.* The result has `waits_on` (ids of existing beads); the dispatcher adds the dependency and the bead re-enters when they close. With no `waits_on` the ids named in the summary are used; if they are closed by then the bead goes straight back to work. **When the wait is over (2026-12-27, tf-nv65).** The waited beads are kept in the blocked bead's `metadata.waits_on`, and the dispatcher, not the queue, decides: a bead in phase `blocked` is run again only when every bead of `waits_on` is closed and its branch `f/{id}` is merged into `mainline` (a branch the batch deleted counts as merged; `fwait.wait_over`, `fwait.still_waiting`, checked in `dispatch.candidates`). A bead that is `in_progress` in phase `approved` is not over: its work is not on `mainline`. The re-entry note names the beads and is written only then. The cause of the rule: `bd dep add` refuses a `blocks` link on a pair that already has a `discovered-from` link, which every follow-up has to the bead that filed it; the dispatcher took the refusal for a cycle, kept phase `blocked` with no blocking link, and `bd ready` listed the bead at once (tf-1nuf was run five times on 2026-12-27 while tf-u9v2 was approved and unmerged, each run told "the beads that blocked you are closed"). A blocked bead that waits on a closed bead whose branch never reached `mainline` (rejected, or closed by hand) is not run and has a notice on the page.
- *A change under `factory/`.* The user gave the same answer four times (the worker writes it on the tools branch, the integrator holds it, it is merged by hand); it is now the rule in the prompt, not a question.
- *Review rounds.* Three before the user is asked (`max_reviews`).
- *A bead that came back in another slot* failed twice on "branch already used by worktree" and asked: `frun_child.free_branch` detaches the idle slot first.
- *A duplicate.* `already-done`, checked by the reviewer. *A rejected question* closes the bead.
Still asked, on purpose: a run that fails `max_fails` times, a reviewer that fails, the review limit, a real question.


## 22. Approved housekeeping: worktrees and branches (2026-12-25)

A bead asked the user whether to remove two merged worktrees; the user said yes, and the worker run again still could not do it: its sandbox keeps `.git/worktrees` read-only apart from its own slot, and `Bash(git worktree:*)` is denied (5.1). The user had to type the commands. The dispatcher runs outside the sandbox, so it carries out such an approved removal itself.

- **The result field.** A worker reports `needs-user` with `housekeeping`: `{"remove": [{"repo": "game" | "tools", "worktree": absolute path, "branch": name}], "close": bool}`. A removal names a worktree, a branch or both. With any other status the field is a failed run.
- **Before the question** (`fhouse.ask_refusal`, from `fapply.worker`): the shape and every removal are checked, nothing is changed. A removal that would be refused fails the run with the reason, so the user is never asked for something the factory will not do. The gate's text gets the dispatcher's own list of what a yes removes, and the request is stored in `metadata.housekeeping` with that gate's id: only that gate's answer can approve it.
- **At the answer** (`fhouse.answered`, in the tick's pass over answered `waiting-user` beads, before slots are filled): the first line of the answer must be `approve`, `yes`, `ok` or option A of every decision (`answered: 1A`, `approve: 1A 2A`); so option A of the reference is "remove". Each removal is checked again and carried out whole or not at all: `git worktree remove PATH`, then `git branch -d NAME`. Never `--force`, never `-D`.
- **Refused, with the reason:** a path that is not a registered worktree of the configured repo, the main checkout, a factory worktree (`f-*`), a worktree with a changed or untracked file, a worktree or branch whose commits are not all on the repo's mainline, a branch checked out in another worktree, the mainline itself, a name git does not take as a branch name.
- **Afterwards.** `metadata.housekeeping_result` holds one line per removal (`removed ...` or `REFUSED: ...`) and is added to the re-entry's context. With `close` and every removal done the bead is closed and no run starts; otherwise the worker is run again. Any other answer removes nothing and reaches the worker as an answer does; `reject...` closes the bead as before.
- **Tests.** `HouseCase` (7): approved and closed; approved and run again; another answer; dirty and unmerged refused before the question; dirtied after the question and refused at the answer; the main checkout, `f-*`, the mainline and a bad name; the field outside a question.

### Follow-ups picked at a sign-off (2026-12-26)

Any bead files follow-up work through its result, never by a queue write. `new_beads` are filed at once. `on_answer` (`{decision, option, bead}`) holds follow-ups that depend on the user's pick: `fapply.signoff` files the entries whose option the answer gives for that decision (a plain `approve` picks every A), once. An answer of letters alone, whose letters other than A all sit on decisions that only choose follow-ups, counts as approval: the bead merges and the user is not asked again. Any other answer is still a fix request; the picks it names are filed all the same.

A follow-up may carry `signoff: true` and `guide` (2026-12-27, both for `new_beads` and for the bead of an `on_answer` entry): `fapply._file_new` then files it with the `signoff` label and the guide in its metadata, as `factory add --signoff --guide` does. Without them a follow-up is an ordinary bead that merges with no question (SF-10), so a worker sets `signoff` on every follow-up that changes art or a look.

### Plans are reviewed by Momus first (2026-12-26)

The user's rule: a plan a bead writes is reviewed by Momus before the user sees it (STANDING_RULES.md "Plans"). Three places hold it: the worker's prompt (run Momus on the finished plan, fix, write `refs/{bead}/momus.md`), `fapply.momus_refusal` (a `done` or `needs-user` result whose branch adds a `*PLAN*.md`, or adds 40 lines or more to one, with no `momus.md`, is a failed run), and the reviewer's prompt (the review is of this version and every finding is answered; this also covers plans under other file names, which the dispatcher cannot tell).

### Priorities are the user's (2026-12-26)

Every new task starts at priority 4, the lowest: `factory add`, a request drafted by triage, a worker's `new_beads` and `on_answer` beads. Only a nightly red check (0) and a follow-up that blocks its parent (the parent's priority) differ. The user raises a task from the review site: a priority box on each row of the queue and of "In flight", and on a review page (`POST /api/prio/:id` -> `factory prio`). Workers take the highest priority first, then re-entries, then the oldest. Priority 1 is the user's for urgent work; agents never set 1 to 3.

### An expired sign-in holds the factory (2026-12-27)

A run that ends with no result and a sign-in line on stderr (`auth_patterns`) is not a failed run: its beads go back where they were, nothing is counted, nobody is asked, and the factory sets a hold (`$TF_WIP_DIR/factory/AUTH`) that skips the same five starts as the nightly's quiet time. Each tick probes the sign-in (`auth_probe`, default `ada credentials print --profile=wlmmoor`); a failing probe sets the hold before any run starts, a passing one lifts it. The hold is separate from the user's pause, is shown by `factory status`, `factory auth`, the page and the site, and is notified once when set and once when lifted. `factory auth clear` lifts it by hand. Three sign-in failures in a row for one bead while the probe passes are counted as an ordinary failure. Design, tests and the trial: `AUTH_EXPIRY_PLAN.md`.

### An approval given as an answer is the sign-off (2026-12-27)

The user approves a thing once. A worker on a `signoff` bead that had its decisions ruled on through a question (`needs-user`) and then only records the ruling sets `signoff_answered: true` on its `done` result; `fapply.worker` checks the bead's last answered question (`answered_signoff`: the user's "approve", or option A of every decision; a draft's approval does not count) and marks the bead signed, so the reviewer's approval opens no second sign-off. Any other answer still gets the sign-off. The worker's prompt also says: finished work that needs rulings is reported `done`, not `needs-user`; and a dev server it could not stop is not the user's to stop.

## 23. The slot catches up with mainline before the run (2026-12-25)

A worker's sandbox keeps parts of its slot's `.claude/` read-only (`.claude/agents`, `.claude/skills`, `.claude/hooks`, the settings files). When mainline changed a tracked file there (the rename pass, `.claude/agents/sprite-reviewer.md`), a worker's own `git merge mainline` wrote most of the tree and stopped on "unable to unlink old ...: Operation not permitted": a half-updated tree, and a stale file that failed the play gate's rename guard. The deny list stays as it is; the dispatcher's side, which runs outside the sandbox, does the merge.

- **Who updates the protected files** (tf-er7q, 2026-12-26): the dispatcher's side, before every run, never a worker. A worker that needs mainline's version of one reports it; it does not merge mainline itself during a run.
- **A new bead** was never affected: `frun_child.worktree` resets and cleans the slot and the branch is cut from mainline, both outside the sandbox. The reset also puts right a slot that an earlier run left with a stale file.
- **Index marks** (tf-er7q, 2026-12-26): `git reset --hard` leaves a file marked assume-unchanged or skip-worktree as it is on disk, so a worker that hid a stale protected file from `git status` that way would keep it stale through every later start. `frun_child.unpin` clears both marks before the reset, in both repos.
- **A re-entry** (`frun_child.catch_up`, from `prepare_slot` and `prepare_tools` after the checkout of an existing branch): `git merge --no-edit mainline` into the bead's branch, a fast-forward when the branch has no commit of its own. The worker starts with mainline's content under `.claude/` and a clean status, and its prompt no longer tells it to merge.
- **A conflict** is the worker's, as in a batch: the merge is aborted and a section naming the files is added to the end of the run's prompt. A conflict in a file under `.claude/` itself cannot be resolved in the sandbox; the worker reports `failed` naming it, and it is the user's.
- **Not covered:** mainline moving during a run. The worker's merge then still stops on a `.claude/` change; the next start of the bead does the merge.
- **Tests.** `F2Case`: a slot cut before a change to `.claude/agents/` starts at mainline's content, clean, and a stale file is reset; a conflicting branch is left unmerged and the worker is told. Through the dispatcher and in both repos (tf-auzb): a bead that reported `blocked` with no commit and left a half-merged tree is run again after mainline changed a file under `.claude/`; the fake worker records what it finds at its start (`probe`): the bead's branch, a clean status, no commit of mainline missing, mainline's text of the file, and a prompt that says the merge was done.
- **Why it still happened after tf-gfo6 closed (tf-auzb, 2026-12-25).** The fix was complete but not live: its branch `f/tf-gfo6` changed `factory/`, which the integrate step leaves unmerged for the user (section 19), and the bead closed with the notice on the page. The dispatcher went on running the old `frun_child.py`, so the next re-entry (tf-op0, then tf-auzb itself) was handed over behind mainline and told to merge. A closed bead whose change is under `factory/` is not in force until that hand merge; tf-auzb's branch contains `f/tf-gfo6`, so merging it brings both.
- **The slots on 2026-12-26 (tf-er7q).** `.claude/agents/sprite-reviewer.md` was compared with mainline's in every factory worktree of the game repo; the result is in the bead's summary. Test: `test_an_index_mark_on_a_stale_file_does_not_survive_the_start_of_a_run`.

## 25. The branches of closed beads (2026-12-25)

Merged `f/{id}` branches collected in both repos: a bead closed outside a batch (an `already-done`, an approved housekeeping, a hand close) kept its branch, and a tools branch held for `factory/` stayed after the user merged it by hand. A bead had to ask the user to delete fifteen. The batch's own clean-up also deleted a bead's branch with `git branch -D`, which does not ask whether it is merged.

- **The sweep** (`fbranch.sweep`, every tick that is not stopped, after the batch is applied): for each local `f/*` branch of the game repo and of the tools repo, the bead of that id is looked up. A branch whose bead is closed is deleted through the housekeeping routine of section 22 (`fhouse.carry`): `git branch -d` only, never `-D`, never a remote branch, no push. The log says `{id}: closed and merged, deleted branch f/{id} ({repo} repo)`.
- **Left in place, with the reason logged** once (again only when the reason changes; `state["branch_kept"]`): a branch that is not an ancestor of `mainline` (game) or `main` (tools), so a tools branch that waits for the hand merge stays until that merge and goes on the tick after it; a branch checked out in a worktree; a closed bead that still has a live run; a bead that is open again after it was closed or merged (it may run again). A branch of a bead in flight that was never closed, and an `f/` branch that names no bead, are left without a line.
- **The factory's own idle worktree.** A slot keeps its last bead's branch checked out until its next run. For a merged branch of a closed bead, `fhouse.release` detaches the `f-*` worktrees under the repo's `.claude/worktrees` first (as the batch's clean-up did); a worktree of anyone else is never touched, and its branch is refused as checked out.
- **The batch** (`fintegrate`) no longer deletes a bead's branch: `_cleanup` forces only its own `int-*` branch (an abandoned batch's is not merged), and `merge_tools` leaves the merged tools branch to the sweep of the same tick.
- **Cost.** No `bd` call beyond the tick's cached open and in-progress lists, except one read of the closed list on a tick that sees a branch whose bead is in neither and was not seen closed before (`state["branch_closed"]`).
- **Tests.** `BranchCase` (4): merged and deleted in both repos with the log lines; unmerged and left with one line, then deleted after the hand merge; checked out in the user's worktree, a bead in flight, a branch that names no bead and a bead open again; no forced or remote deletion in the route's code.

## 24. A closed bead whose tools branch is not merged (2026-12-25)

A bead with a change under `factory/` closes when its game batch lands, and its tools branch waits for the user's hand merge (section 19; the ruling stands: the factory never merges a `factory/` change). On 2026-12-25 a bead closed that way, its branch was never merged, the dispatcher kept running the old code, and the same failure was met and filed again. The notice was written once at the batch into `state["tools_unmerged"]`, was one line among others on a page the user does not open (the review site showed none of it), and stayed after a merge. (Section 23 is on a branch that waits for such a merge.)

- **Read from git on every tick** (`ftools.waiting`, from `dispatch.tick` after the integrate step): every `f/{bead}` branch of the tools repo with commits that are not in `tools_mainline`, whose bead is closed with a reason that begins `merged in batch`. A branch of an open bead (its run, review or batch is not over), of a bead closed another way (rejected) or of no bead is not listed. Nothing is kept from the batch, so branches left before this pass are listed too, and a branch leaves the list on the tick after it becomes an ancestor of the tools mainline. `state["tools_unmerged"]` is gone.
- **What is shown.** Each row has the bead, the branch, its commit count, the time since the bead closed, why it was left (`factory/`, or a merge that was not possible at the batch) and the command (`git -C {tools_repo} merge --no-ff f/{bead}`). The static page counts the rows in "Needs you" and shows them in one red block; `factory data` carries them as `tools_waiting` and the review site shows a red "Closed but not in force" block above "Needs you". One notification per branch (its text does not change between ticks).
- **The close reason.** `ftools.close_reason`: `merged in batch {id}; NOT IN FORCE YET: its tools-repo branch ... waits for a hand merge into the tools mainline (why)`. The merge of the tools branch is tried before the close, so the reason is true when it is written.
- **Not done.** The factory does not merge, retry a merge or delete a branch here. A merged `f/*` branch that is left behind is housekeeping (section 22).

### A blocked bead is run again only when what it waits on is closed (2026-12-28)

The cause of the repeated runs of tf-0qa3 (thirteen by the time it was read, about 0.3 USD each, each told "The beads that blocked you are closed"): tf-0qa3 was filed by tf-hvv2, so the pair already had a `discovered-from` link. When its worker reported `blocked` with `waits_on: ["tf-hvv2"]`, `bd dep add tf-0qa3 tf-hvv2` was refused ("already exists with type discovered-from (requested blocks)"), `fapply.worker` took every refusal for a cycle, printed "is not added as a blocker" and parked the bead as `blocked` all the same. With no blocking dependency, `bd ready` listed it on the next tick and it was resumed with the re-entry note. That tf-hvv2 was gated played no part: any bead that waited on the bead it was discovered from looped.

Fixed in three places. `Queue.dep_add` replaces a link of another type by the blocking one (`metadata.parent` still names the parent). `fapply.worker` writes the beads that hold a blocked bead to `metadata.waits_on`, and `dispatch.candidates` (and the page's "queued") skip a bead of phase `blocked` while one of them is not over, whatever `bd ready` says. A worker blocked only on beads that cannot block it (a true cycle: the named bead waits on this one) is recorded in `metadata.not_held` and run again, told that the bead is still open and not to report blocked on it again (the hand merge of 2026-12-29 kept this from tf-79kn in place of a question to the user). Tests: `test_a_bead_waiting_on_an_open_gated_bead_it_was_discovered_from_is_not_run_again_until_that_closes` and the two after it.

**One branch for the three reports (2026-12-29, tf-wcf4).** The same loop was reported three times: tf-1nuf waiting on tf-u9v2 (2026-12-27, fixed on branch `f/tf-nv65`), tf-0qa3 waiting on tf-hvv2 (2026-12-28, fixed on `f/tf-5er4`) and tf-ts0w waiting on tf-7syu (2026-12-29: six runs in fifteen minutes while tf-7syu was `in_progress` at phase `approved`, each told "The beads that blocked you are closed"). The cause was the same each time, and it came back because neither fix branch had been merged into the tools repo's `main` (a change under `factory/` waits for the hand merge), so the live dispatcher still ran the old code. Branch `f/tf-wcf4` merges both branches and replaces them: one rule in `factory/fwait.py` (`wait_over`: closed and the branch `f/{id}` merged into `mainline`, a deleted branch counting as merged; `still_waiting`), read by `dispatch.candidates`, the re-entry note (`fapply._context`, which names the beads and says they are closed only when they are) and the page (`fpage.data`); the closed-only copy that `f/tf-5er4` put in `fqueue.py` is gone. Added test: `test_a_blocked_bead_is_no_candidate_at_any_state_of_what_it_waits_on_until_that_is_closed`. Merge `f/tf-wcf4` alone; `f/tf-nv65` and `f/tf-5er4` are contained in it.

**The hand merge (2026-12-29).** `f/tf-wcf4` was merged after tf-79kn, which had fixed the same loop on `main` with a closed-only rule. Kept from tf-wcf4: `fwait.py` (closed and merged), its use in `dispatch.candidates`, the re-entry note and the page. Kept from tf-79kn: `Queue.dep_add` putting the old link back when the blocking one is refused, `metadata.not_held`, and the cycle handled without a question (`fapply.open_blockers` now reads `not_held` only). tf-wcf4's test of the question was dropped; tf-79kn's two tests that tf-wcf4's cover were dropped.
