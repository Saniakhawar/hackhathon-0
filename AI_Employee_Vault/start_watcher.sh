#!/bin/bash
# AI Employee - Start File System Watcher (Bronze Tier)
# This script starts the file system watcher that monitors the Inbox folder

cd "$(dirname "$0")"

echo ""
echo "========================================"
echo " AI Employee - File System Watcher"
echo " Bronze Tier - Foundation"
echo "========================================"
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed or not in PATH"
    echo "Please install Python 3.11+"
    exit 1
fi

# Check if watchdog is installed
if ! python3 -c "import watchdog" &> /dev/null; then
    echo "Installing watchdog dependency..."
    pip3 install watchdog
fi

echo "Starting watcher..."
echo "Watching: $(pwd)/Inbox"
echo "Action files: $(pwd)/Needs_Action"
echo ""
echo "Press Ctrl+C to stop"
echo ""

# Start the watcher
python3 watchers/filesystem_watcher.py "$(pwd)"
