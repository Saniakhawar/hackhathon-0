# Getting Started with AI Employee - Bronze Tier

**5-Minute Quick Start Guide**

---

## Step 1: Verify Prerequisites (1 minute)

### Check Python
```bash
python --version
# Should show: Python 3.11.x or higher
```

### Check Claude Code
```bash
claude --version
# Should show Claude Code version
```

If Claude Code is not installed: https://claude.com/claude-code

---

## Step 2: Install Dependencies (1 minute)

```bash
cd AI_Employee_Vault
pip install watchdog
```

That's it! All other dependencies are already configured.

---

## Step 3: Start the Watcher (1 minute)

**Windows:**
```bash
start_watcher.bat
```

**Mac/Linux:**
```bash
./start_watcher.sh
```

You should see:
```
========================================
 AI Employee - File System Watcher
 Bronze Tier - Foundation
========================================

Starting watcher...
Watching: C:\...\AI_Employee_Vault\Inbox
Action files: C:\...\AI_Employee_Vault\Needs_Action

Press Ctrl+C to stop
```

**Leave this terminal running!**

---

## Step 4: Test with a File (1 minute)

### Drop a test file:
```bash
echo "This is a test document for processing" > Inbox/test_document.txt
```

### Watch the magic happen:
1. FileSystemWatcher detects the new file
2. Creates action file in `Needs_Action/`
3. File ready for Claude Code processing

Check it worked:
```bash
ls Needs_Action/
# Should see: FILE_*_test_document.txt.md
```

---

## Step 5: Process with Claude (1 minute)

**Open a NEW terminal** (keep watcher running in first one)

```bash
cd AI_Employee_Vault
start_orchestrator.bat
```

You should see:
```
========================================
 AI Employee - Orchestrator
 Bronze Tier - Foundation
========================================

Processing pending items...

🤖 AI Employee Orchestrator
📁 Vault: ...
🤖 Claude: claude

Processing item: FILE_*_test_document.txt.md
[Claude Code processes the item...]
✅ Successfully processed: FILE_*_test_document.txt.md

Results:
   Processed: 1
   Succeeded: 1
   Failed: 0
```

---

## Step 6: Check Results

### View Dashboard:
```bash
cat Dashboard.md
```

You should see updated activity:
```markdown
## Recent Activity
- **2026-02-24T...**: Processed 1 items (1 succeeded, 0 failed)
```

### Check Done folder:
```bash
ls Done/
# Should see: FILE_*_test_document.txt.md
```

---

## Success! 🎉

Your AI Employee Bronze Tier is now **fully operational**!

---

## What You Built

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   PERCEPTION    │     │    REASONING    │     │     ACTION      │
│                 │     │                 │     │                 │
│  File Watcher   │────▶│   Claude Code   │────▶│  Vault Updates  │
│  (watchdog)     │     │   (Brain)       │     │  (File System)  │
│                 │     │                 │     │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

---

## Next Steps

### Try Real Files

1. **Drop a business document** in `Inbox/`
2. **Run orchestrator**: `start_orchestrator.bat`
3. **Check results** in `Dashboard.md`

### Customize Rules

Edit `Company_Handbook.md` to add your rules:
```markdown
## My Custom Rules

1. Flag emails from VIP clients as high priority
2. Track expenses over $100
3. Create tasks for deadlines within 7 days
```

### Review Documentation

- `README.md` - Full documentation
- `Company_Handbook.md` - Rules of engagement
- `BRONZE_TIER_COMPLETE.md` - Implementation summary

---

## Troubleshooting

### Watcher not detecting files?

```bash
# Check if watchdog is installed
pip install watchdog

# Restart watcher
# Ctrl+C in watcher terminal, then run again
```

### Claude CLI not found?

```bash
# Install Claude Code
# Visit: https://claude.com/claude-code
```

### Need help?

1. Check `README.md` for detailed docs
2. Run verification: `python verify_bronze_tier.py`
3. Review logs in terminal output

---

## Commands Reference

| Command | Purpose |
|---------|---------|
| `start_watcher.bat` | Start file monitoring |
| `start_orchestrator.bat` | Process pending items |
| `python verify_bronze_tier.py` | Verify installation |
| `cat Dashboard.md` | View status |

---

## Wednesday Research Meetings

**When**: Every Wednesday, 10:00 PM  
**Where**: Zoom  
**Link**: https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1

First meeting: January 7th, 2026

---

**Congratulations!** 🏆

You now have a working AI Employee foundation ready to automate your tasks!
