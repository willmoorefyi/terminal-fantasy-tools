#!/bin/bash
# The factory's launchd agent `dev.terminalfantasy.factory`: one dispatcher tick every 2 minutes (PLAN.md 4).
#
#   factory/install.sh install | uninstall | status
#
# The agent runs on AC or battery and stops only for `factory pause` (the user's ruling 4). It gets the PATH of the
# shell that installs it, so that bd, claude, git, node and npm resolve as they do for the user: run `install` from
# a normal terminal, and again after a tool moves.
#
# ProcessType is Interactive, never Background (and no LowPriorityIO): every worker and gate inherits it, and a
# background process runs on the efficiency cores only. Found by the factory's own bead tf-i3e on 2026-12-23: the
# play tests took 406 to 510 s against 21 s and failed on timeouts. The nightly's installer records the same lesson.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
. "$HERE/../config.sh"
LABEL=dev.terminalfantasy.factory
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
OUT="$TF_WIP_DIR/factory"
PY="$(command -v python3)"

case "${1:-status}" in
  install)
    mkdir -p "$OUT" "$HOME/Library/LaunchAgents"
    for tool in bd claude git npm caffeinate; do
      command -v "$tool" > /dev/null || { echo "install: $tool is not on PATH" >&2; exit 1; }
    done
    cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array><string>$PY</string><string>-I</string><string>$HERE/dispatch.py</string></array>
  <key>StartInterval</key><integer>120</integer>
  <key>RunAtLoad</key><true/>
  <key>EnvironmentVariables</key>
  <dict>
    <key>PATH</key><string>$PATH</string>
    <key>HOME</key><string>$HOME</string>
    <key>TF_GAME_REPO</key><string>$TF_GAME_REPO</string>
    <key>TF_WIP_DIR</key><string>$TF_WIP_DIR</string>
  </dict>
  <key>StandardOutPath</key><string>$OUT/launchd.out.log</string>
  <key>StandardErrorPath</key><string>$OUT/launchd.err.log</string>
  <key>ProcessType</key><string>Interactive</string>
  <key>AbandonProcessGroup</key><true/>
</dict>
</plist>
EOF
    launchctl bootout "gui/$(id -u)/$LABEL" 2> /dev/null
    launchctl bootstrap "gui/$(id -u)" "$PLIST" && echo "installed: $PLIST (a tick every 120 s; logs in $OUT)"
    ;;
  uninstall)
    launchctl bootout "gui/$(id -u)/$LABEL" 2> /dev/null
    rm -f "$PLIST"
    echo "uninstalled (live runs are not ended: factory stop does that)"
    ;;
  status)
    launchctl print "gui/$(id -u)/$LABEL" 2> /dev/null | grep -E "state =|last exit code|run interval" || echo "not installed"
    tail -n 5 "$OUT/factory.log" 2> /dev/null
    ;;
  *) echo "usage: $0 install | uninstall | status" >&2; exit 2 ;;
esac
