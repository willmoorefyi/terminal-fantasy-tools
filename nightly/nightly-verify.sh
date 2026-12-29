#!/bin/bash
# The nightly `npm run verify` (the game repo's docs/TEST_SPEED_PLAN_2.md 6.4), started by the launchd agent
# dev.terminalfantasy.verify (nightly/nightly-install.sh). It runs only on AC power, under caffeinate, in its own worktree
# `.claude/worktrees/nightly` of the game repo, detached at mainline, with its own node_modules; it never touches the
# main checkout, its node_modules/.vite or port 5173 (the verify suite starts no dev server; `--walk` is not used
# here). Results: $TF_WIP_DIR/verify/ (report.md per run, latest.txt, nightly.txt, nightly.log) and a macOS notification.
#
#   nightly/nightly-verify.sh [--now]      --now: skip the power check (a manual run)
#
# The game checkout is TF_GAME_REPO and the results root is $TF_WIP_DIR/verify (config.sh). TF_WIP_DIR is exported
# to the game repo's scripts/verify.sh, which writes its reports under $TF_WIP_DIR/verify too.
set -u
. "$(cd "$(dirname "$0")/.." && pwd)/config.sh"
# The state root, log and notify come first, so that a missing or wrong TF_GAME_REPO below is recorded in nightly.log
# and posted as a notification (before, only launchd's stderr log had it).
ROOT="$TF_WIP_DIR/verify"
mkdir -p "$ROOT"
log() { echo "$(date '+%Y-%m-%d %H:%M:%S') $*" >> "$ROOT/nightly.log"; }
notify() { osascript -e "display notification \"$2\" with title \"Terminal Fantasy verify\" subtitle \"$1\"" 2>> "$ROOT/nightly.log" || log "notify failed"; }
# the main checkout, also when TF_GAME_REPO names one of its worktrees
REPO=$(cd "$TF_GAME_REPO" && git rev-parse --path-format=absolute --git-common-dir | sed 's|/\.git$||')
if [ -z "$REPO" ] || [ ! -d "$REPO" ]; then
  echo "nightly-verify: $TF_GAME_REPO is not a git checkout" >&2
  log "stop: TF_GAME_REPO=$TF_GAME_REPO is not a git checkout (set TF_GAME_REPO, then nightly/nightly-install.sh install)"
  # the path stays out of the notification: it would be quoted into the AppleScript
  notify RED "TF_GAME_REPO is not a git checkout: see nightly.log"; exit 1
fi
WT="$REPO/.claude/worktrees/nightly"

if [ "${1:-}" != "--now" ] && [ -z "${TF_NIGHTLY_AWAKE:-}" ]; then
  pmset -g ps | grep -q "AC Power" || { log "skip: on battery"; exit 0; }
fi
if [ -z "${TF_NIGHTLY_AWAKE:-}" ]; then
  export TF_NIGHTLY_AWAKE=1
  exec caffeinate -i -s "$0" "$@"
fi

LOCK="$ROOT/.nightly.lock.d"
if ! mkdir "$LOCK" 2> /dev/null; then
  pid=$(cat "$LOCK/pid" 2> /dev/null)
  if [ -n "$pid" ] && kill -0 "$pid" 2> /dev/null; then log "skip: run $pid still going"; exit 0; fi
  log "stale lock of $pid taken over"; rm -rf "$LOCK"; mkdir "$LOCK" || exit 1
fi
echo $$ > "$LOCK/pid"
trap 'rm -rf "$LOCK"' EXIT

# A quiet machine (the red nightly of 2026-12-24 was load: a factory batch gate, two workers and reviews ran beside
# it). With the lock above held the factory starts no new batch; one that started just before is given up to
# TF_NIGHTLY_BATCH_WAIT seconds (30 minutes) to end, then the nightly runs anyway and says so. The batch is the `batch`
# record of the factory's state.json (its pid); no factory, or no live batch, is no wait.
batch_pid() {
  python3 -I -c 'import json, sys
try:
    b = json.load(open(sys.argv[1])).get("batch") or {}
except (OSError, ValueError):
    b = {}
print(b.get("pid") or "" if b.get("status", "running") == "running" else "")' "$TF_WIP_DIR/factory/state.json" 2>> "$ROOT/nightly.log"
}
waited=0
while bp=$(batch_pid) && [ -n "$bp" ] && kill -0 "$bp" 2> /dev/null; do
  if [ "$waited" -ge "${TF_NIGHTLY_BATCH_WAIT:-1800}" ]; then log "factory batch $bp still live after ${waited}s: starting beside it"; break; fi
  [ "$waited" -eq 0 ] && log "waiting for the factory's batch $bp (up to ${TF_NIGHTLY_BATCH_WAIT:-1800}s)"
  sleep "${TF_NIGHTLY_BATCH_POLL:-30}"; waited=$((waited + ${TF_NIGHTLY_BATCH_POLL:-30}))
done
[ "$waited" -gt 0 ] && log "waited ${waited}s for the factory's batch"

if [ ! -d "$WT" ]; then
  git -C "$REPO" worktree add --detach "$WT" mainline >> "$ROOT/nightly.log" 2>&1 || { log "worktree add failed"; exit 1; }
fi
cd "$WT" || exit 1
# $WT must be the nightly's own linked worktree: there .git is a file. In a plain directory of that name (a worktree
# removed by hand and re-made with mkdir, a copy without its .git) git would resolve upward to the main checkout, and
# the reset, clean and checkout below would hit the main checkout. Stop before any of them.
if [ ! -f .git ]; then
  log "stop: $WT is not a linked git worktree (no .git file): remove that directory and run git worktree prune, the next run re-creates it"
  # the path stays out of the notification: it would be quoted into the AppleScript
  notify RED "the nightly worktree is not a git worktree: see nightly.log"; exit 1
fi
git reset -q --hard && git clean -qfd && git checkout -q --detach mainline || { log "checkout of mainline failed"; exit 1; }
# Then whatever a clean checkout of mainline would not have under assets-src goes too: the ignored files (-X: old
# clones of the untracked render cache assets-src/gen/cache and of assets-src/gen/refs, which stays ignored on
# mainline: a leftover clone of it is removed by this -X clean) and, with mainline's .gitignore now in force, the
# untracked ones (the clean above ran under last night's rules, so a file mainline no longer ignores is still there).
# A render the gates read but mainline does not track must turn the nightly red, not be served by a leftover. Only
# assets-src: the ignored files elsewhere (node_modules, the build and test caches) are the worktree's own and stay.
git clean -qfd -- assets-src && git clean -qfdX -- assets-src || { log "clean of assets-src leftovers failed"; exit 1; }
sha=$(git rev-parse --short=8 HEAD)
if [ -f "$ROOT/last-green" ] && [ "$(cut -d' ' -f1 "$ROOT/last-green")" = "$sha" ] && [ "${1:-}" != "--now" ]; then
  log "skip: $sha already green"; exit 0
fi
# A mainline from before the game repo's branch temp-closeout: its verify.sh writes to the old scratch root, so this
# script would find no report under $ROOT. Stop with a clear message (README "Cutover").
if ! grep -q TF_WIP_DIR scripts/verify.sh; then
  log "stop: scripts/verify.sh at $sha does not read TF_WIP_DIR (merge temp-closeout into mainline first)"
  notify RED "$sha: verify.sh does not read TF_WIP_DIR"; exit 1
fi

lock_sha=$(shasum package-lock.json | cut -d' ' -f1)
if [ ! -d node_modules ] || [ "$(cat node_modules/.ff-lock-sha 2> /dev/null)" != "$lock_sha" ]; then
  log "npm ci ($sha)"
  npm ci --no-audit --no-fund >> "$ROOT/nightly.log" 2>&1 || { log "npm ci failed"; notify RED "npm ci failed"; exit 1; }
  echo "$lock_sha" > node_modules/.ff-lock-sha
fi
# No copy of the main checkout's assets-src/gen/cache or gen/refs any more: since temp-closeout everything the gates
# read is tracked, so the worktree at mainline is complete on its own.

log "verify $sha start"
# The report folder is named here and handed to verify.sh (--out), so this script knows its own report: the newest
# line of latest.txt may be another run's (every verify.sh run under the verify root appends there: a worker's, the
# factory's integrate step, on any branch and with any --only).
for attempt in 1 2; do
  report="$ROOT/$(date +%Y-%m-%dT%H%M)-$sha"
  bash scripts/verify.sh --out "$report" > "$ROOT/nightly-run.log" 2>&1
  rc=$?
  [ $rc -eq 144 ] && [ $attempt -eq 1 ] && { log "exit 144 (the Mac slept): once more"; continue; }
  break
done
if [ $rc -eq 0 ]; then result=GREEN; else result=RED; fi
# The nightly's own verdict, one line per run in latest.txt's format. Only this script writes nightly.txt, and it is
# the one file the factory's intake reads (factory/PLAN.md 8): a side run can neither file a red-nightly bead nor
# lift `--ignore-nightly`.
echo "$(date '+%Y-%m-%d %H:%M') $result $sha $report" >> "$ROOT/nightly.txt"
if [ $rc -eq 0 ]; then log "verify $sha GREEN $report"; notify GREEN "$sha: every check passed"
else log "verify $sha RED (rc $rc) $report"; notify RED "$sha: see $report/report.md"; fi
exit $rc
