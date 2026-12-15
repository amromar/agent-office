#!/bin/sh
# Stop the always-on service and remove it from login.
launchctl bootout gui/$(id -u)/io.agent-office.monitor 2>/dev/null
rm -f "$HOME/Library/LaunchAgents/io.agent-office.monitor.plist"
echo "Agent Office stopped."
