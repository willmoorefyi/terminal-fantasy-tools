#!/bin/bash
# Installs, removes or shows the nightly verify job (the game repo's docs/TEST_SPEED_PLAN_2.md 6.4): a launchd user
# agent `dev.terminalfantasy.verify` that runs nightly/nightly-verify.sh of this repo at 02:30 every night (launchd starts a
# missed run at the next wake). The job itself skips on battery, keeps the Mac awake and works in its own worktree
# of the game repo. The label was renamed in pass RN (2026-12-25): `install` does not replace an agent loaded under
# the older label, which is booted out by hand first (launchctl bootout "gui/$(id -u)/<old label>", then its plist removed).
#
#   nightly/nightly-install.sh install       write ~/Library/LaunchAgents/dev.terminalfantasy.verify.plist and load it
#   nightly/nightly-install.sh uninstall     unload it and remove the plist (turns the nightly off)
#   nightly/nightly-install.sh status        is it loaded, and the last results
#   nightly/nightly-install.sh run           start it now (`launchctl kickstart`)
#   nightly/nightly-install.sh print-plist   print the plist `install` would write (writes and loads nothing)
#
# TF_GAME_REPO and TF_WIP_DIR (config.sh) as they are at install time are written into the agent's environment, so
# the nightly uses the same game checkout and results root ($TF_WIP_DIR/verify) as this shell.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
. "$HERE/../config.sh"
LABEL=dev.terminalfantasy.verify
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
REPO=$(cd "$TF_GAME_REPO" 2> /dev/null && git rev-parse --path-format=absolute --git-common-dir | sed 's|/\.git$||')
ROOT="$TF_WIP_DIR/verify"
DOMAIN="gui/$(id -u)"

# A value as XML text: & < > escaped (a PATH entry or a folder name may hold one; the plist must stay well-formed).
xml() { printf '%s' "$1" | sed -e 's/&/\&amp;/g' -e 's/</\&lt;/g' -e 's/>/\&gt;/g'; }

# No ProcessType=Background and no LowPriorityIO key: they kept the run on the efficiency cores (4 h instead of
# 1 h 20 min) and tripped two test timeouts.
plist() {
  cat << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array><string>/bin/bash</string><string>$(xml "$HERE/nightly-verify.sh")</string></array>
  <key>StartCalendarInterval</key>
  <dict><key>Hour</key><integer>2</integer><key>Minute</key><integer>30</integer></dict>
  <key>EnvironmentVariables</key>
  <dict><key>PATH</key><string>$(xml "$PATH")</string><key>HOME</key><string>$(xml "$HOME")</string><key>TF_GAME_REPO</key><string>$(xml "$TF_GAME_REPO")</string><key>TF_WIP_DIR</key><string>$(xml "$TF_WIP_DIR")</string></dict>
  <key>StandardOutPath</key><string>$(xml "$ROOT/launchd.out.log")</string>
  <key>StandardErrorPath</key><string>$(xml "$ROOT/launchd.err.log")</string>
</dict>
</plist>
EOF
}

case "${1:-status}" in
  install)
    [ -n "$REPO" ] || { echo "$TF_GAME_REPO is not a git checkout (set TF_GAME_REPO)" >&2; exit 1; }
    mkdir -p "$ROOT" "$HOME/Library/LaunchAgents"
    plist > "$PLIST"
    launchctl bootout "$DOMAIN/$LABEL" 2> /dev/null
    launchctl bootstrap "$DOMAIN" "$PLIST" && echo "installed $PLIST (02:30 nightly; turn off: $0 uninstall)"
    ;;
  uninstall)
    launchctl bootout "$DOMAIN/$LABEL" 2> /dev/null
    # REPO is empty when TF_GAME_REPO is not a git checkout: name the worktree relative to the game repo then
    if [ -n "$REPO" ]; then wt="$REPO/.claude/worktrees/nightly"; else wt=".claude/worktrees/nightly of the game repo"; fi
    rm -f "$PLIST" && echo "removed $LABEL (the worktree $wt stays; git worktree remove it to free the disk)"
    ;;
  status)
    if launchctl print "$DOMAIN/$LABEL" > /dev/null 2>&1; then echo "$LABEL loaded ($PLIST)"; else echo "$LABEL not loaded"; fi
    [ -f "$ROOT/nightly.txt" ] && tail -3 "$ROOT/nightly.txt"
    [ -f "$ROOT/nightly.log" ] && tail -3 "$ROOT/nightly.log"
    exit 0
    ;;
  run) launchctl kickstart "$DOMAIN/$LABEL" ;;
  print-plist) plist ;;
  *) echo "usage: $0 install|uninstall|status|run|print-plist" >&2; exit 2 ;;
esac
