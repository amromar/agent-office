#!/bin/sh
# Install Agent Office as an always-on background service (macOS LaunchAgent) and open it.
[ "$(uname)" = "Darwin" ] || { echo "start.sh is for macOS. On Linux run: python3 server.py"; exit 1; }
DIR="$(cd "$(dirname "$0")" && pwd)"
PLIST="$HOME/Library/LaunchAgents/io.agent-office.monitor.plist"
APP="$HOME/.agent-office/app"
mkdir -p "$APP"
# macOS blocks background services from reading ~/Documents, so run an installed copy.
[ -f "$DIR/config.json" ] || cp "$DIR/config.example.json" "$DIR/config.json"
cp "$DIR/server.py" "$DIR/index.html" "$DIR/config.json" "$APP/"
rm -rf "$APP/sprites" && cp -R "$DIR/sprites" "$APP/sprites"
cat > "$PLIST" <<P
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
 <key>Label</key><string>io.agent-office.monitor</string>
 <key>ProgramArguments</key><array><string>$(command -v python3)</string><string>$APP/server.py</string></array>
 <key>RunAtLoad</key><true/><key>KeepAlive</key><true/>
 <key>StandardErrorPath</key><string>$HOME/.agent-office/server.log</string>
 <key>StandardOutPath</key><string>$HOME/.agent-office/server.log</string>
</dict></plist>
P
launchctl bootout gui/$(id -u)/io.agent-office.monitor 2>/dev/null
launchctl bootstrap gui/$(id -u) "$PLIST"
sleep 1
open "http://localhost:7317"
echo "Agent Office running at http://localhost:7317 (re-run start.sh after editing files)"
