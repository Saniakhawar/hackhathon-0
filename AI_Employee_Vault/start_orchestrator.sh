#!/bin/bash
# AI Employee - Start Orchestrator (Bronze Tier)
# This script processes all pending items in Needs_Action folder

cd "$(dirname "$0")"

echo ""
echo "========================================"
echo " AI Employee - Orchestrator"
echo " Bronze Tier - Foundation"
echo "========================================"
echo ""

# Check if Qwen CLI is available
if ! command -v qwen &> /dev/null; then
    echo "ERROR: Qwen CLI is not installed or not in PATH"
    echo "Please ensure Qwen Code is installed"
    exit 1
fi

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed or not in PATH"
    echo "Please install Python 3.11+"
    exit 1
fi

echo "Processing pending items..."
echo ""

# Run orchestrator once
python3 orchestrator.py "$(pwd)" --qwen qwen

echo ""
echo "Done."
