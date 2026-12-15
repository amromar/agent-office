#!/bin/sh
# Stop the always-on service and remove it from login.
case "$(uname)" in
Darwin)
  launchctl bootout gui/$(id -u)/io.agent-office.monitor 2>/dev/null
  rm -f "$HOME/Library/LaunchAgents/io.agent-office.monitor.plist" ;;
Linux)
  systemctl --user disable --now agent-office.service 2>/dev/null
  rm -f "$HOME/.config/systemd/user/agent-office.service"
  systemctl --user daemon-reload 2>/dev/null ;;
esac
echo "Agent Office stopped."
