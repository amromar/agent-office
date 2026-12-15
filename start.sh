#!/bin/sh
# Install Agent Office as an always-on background service and open it.
# macOS: LaunchAgent. Linux: systemd user service. Windows: use start.ps1.
DIR="$(cd "$(dirname "$0")" && pwd)"
PY="$(command -v python3)"
[ -n "$PY" ] || { echo "python3 not found. Install Python 3.9 or newer."; exit 1; }
[ -f "$DIR/config.json" ] || cp "$DIR/config.example.json" "$DIR/config.json"
APP="$HOME/.agent-office/app"
mkdir -p "$APP"
# Run an installed copy: macOS blocks background services from reading ~/Documents.
cp "$DIR/server.py" "$DIR/index.html" "$DIR/config.json" "$APP/"
rm -rf "$APP/sprites" && cp -R "$DIR/sprites" "$APP/sprites"
PORT="$("$PY" -c "import json;print(json.load(open('$APP/config.json')).get('port',7317))" 2>/dev/null || echo 7317)"
URL="http://localhost:$PORT"

case "$(uname)" in
Darwin)
  PLIST="$HOME/Library/LaunchAgents/io.agent-office.monitor.plist"
  cat > "$PLIST" <<P
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
 <key>Label</key><string>io.agent-office.monitor</string>
 <key>ProgramArguments</key><array><string>$PY</string><string>$APP/server.py</string></array>
 <key>RunAtLoad</key><true/><key>KeepAlive</key><true/>
 <key>StandardErrorPath</key><string>$HOME/.agent-office/server.log</string>
 <key>StandardOutPath</key><string>$HOME/.agent-office/server.log</string>
</dict></plist>
P
  launchctl bootout gui/$(id -u)/io.agent-office.monitor 2>/dev/null
  launchctl bootstrap gui/$(id -u) "$PLIST"
  sleep 1; open "$URL" ;;
Linux)
  command -v systemctl >/dev/null || { echo "No systemd found. Run instead: python3 $APP/server.py"; exit 1; }
  UNIT="$HOME/.config/systemd/user/agent-office.service"
  mkdir -p "$(dirname "$UNIT")"
  cat > "$UNIT" <<U
[Unit]
Description=Agent Office (pixel-art monitor for Claude Code)

[Service]
ExecStart=$PY $APP/server.py
Restart=always
StandardOutput=append:$HOME/.agent-office/server.log
StandardError=append:$HOME/.agent-office/server.log

[Install]
WantedBy=default.target
U
  systemctl --user daemon-reload
  systemctl --user enable agent-office.service >/dev/null 2>&1
  systemctl --user restart agent-office.service
  sleep 1; (xdg-open "$URL" >/dev/null 2>&1 &) ;;
*)
  echo "On Windows run start.ps1 instead (see README)."; exit 1 ;;
esac
echo "Agent Office running at $URL (run start.sh again after editing files)"
