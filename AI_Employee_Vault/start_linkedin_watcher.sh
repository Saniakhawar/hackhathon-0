#!/bin/bash
# Start LinkedIn Watcher - Silver Tier
# This script starts the LinkedIn watcher to monitor for notifications and messages

echo ""
echo "========================================"
echo "  AI Employee - LinkedIn Watcher"
echo "========================================"
echo ""

cd "$(dirname "$0")"

echo "Starting LinkedIn Watcher..."
echo "Vault: $(pwd)"
echo "Session: $(pwd)/.linkedin_session"
echo ""
echo "NOTE: First run will require LinkedIn login"
echo "Session will be saved for future runs"
echo ""

python3 watchers/linkedin_watcher.py "$(pwd)"

if [ $? -ne 0 ]; then
    echo ""
    echo "LinkedIn Watcher exited with error."
    echo "Check the logs above for details."
fi
