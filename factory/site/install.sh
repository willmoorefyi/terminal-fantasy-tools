#!/bin/bash
# The review site's launchd agent `dev.terminalfantasy.factory-site`: the loopback server of factory/site, kept alive.
#
#   factory/site/install.sh install | uninstall | status
#
# It listens on 127.0.0.1 only (src/server.ts fixes the host). Run `install` from a normal terminal: the agent gets
# that shell's PATH so that node, python3 and bd resolve; run it again after a tool moves or the site's code changes.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
. "$HERE/../../config.sh"
LABEL=dev.terminalfantasy.factory-site
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
OUT="$TF_WIP_DIR/factory"
PORT="${FACTORY_SITE_PORT:-4747}"

case "${1:-status}" in
  install)
    mkdir -p "$OUT" "$HOME/Library/LaunchAgents"
    for tool in node npm bd python3; do
      command -v "$tool" > /dev/null || { echo "install: $tool is not on PATH" >&2; exit 1; }
    done
    (cd "$HERE" && npm ci --no-audit --no-fund > /dev/null) || { echo "install: npm ci failed" >&2; exit 1; }
    cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array><string>$(command -v node)</string><string>--disable-warning=ExperimentalWarning</string><string>$HERE/src/server.ts</string></array>
  <key>WorkingDirectory</key><string>$HERE</string>
  <key>KeepAlive</key><true/>
  <key>RunAtLoad</key><true/>
  <key>ThrottleInterval</key><integer>10</integer>
  <key>EnvironmentVariables</key>
  <dict>
    <key>PATH</key><string>$PATH</string>
    <key>HOME</key><string>$HOME</string>
    <key>TF_GAME_REPO</key><string>$TF_GAME_REPO</string>
    <key>TF_WIP_DIR</key><string>$TF_WIP_DIR</string>
    <key>FACTORY_SITE_PORT</key><string>$PORT</string>
  </dict>
  <key>StandardOutPath</key><string>$OUT/site.out.log</string>
  <key>StandardErrorPath</key><string>$OUT/site.err.log</string>
</dict>
</plist>
EOF
    launchctl bootout "gui/$(id -u)/$LABEL" 2> /dev/null
    launchctl bootstrap "gui/$(id -u)" "$PLIST" && echo "installed: http://127.0.0.1:$PORT/ (logs in $OUT/site.*.log)"
    ;;
  uninstall)
    launchctl bootout "gui/$(id -u)/$LABEL" 2> /dev/null
    rm -f "$PLIST"
    echo "uninstalled"
    ;;
  status)
    launchctl print "gui/$(id -u)/$LABEL" 2> /dev/null | grep -E "state =|last exit code" || echo "not installed"
    lsof -nP -iTCP:"$PORT" -sTCP:LISTEN 2> /dev/null | tail -n +2
    ;;
  *) echo "usage: $0 install | uninstall | status" >&2; exit 2 ;;
esac
