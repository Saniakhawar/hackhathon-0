# AI Employee - Quick Command Reference

**For Qwen Code Users**

---

## Essential Commands (Copy & Paste)

### 1. Navigate to Vault
```bash
cd C:\FTE_AI_Employee\AI_Employee_Vault
```

### 2. Start File Watcher (Terminal 1)
```bash
start_watcher.bat
```
**Keep this terminal open!**

### 3. Drop a File (Terminal 2)
```bash
echo My document content > Inbox\myfile.txt
```

### 4. Process with Qwen Code (Terminal 2)
```bash
start_orchestrator.bat
```

### 5. Check Results
```bash
dir Needs_Action
dir Done
notepad Dashboard.md
```

---

## Complete Workflow Example

```bash
# Terminal 1: Start watcher (keep running)
cd C:\FTE_AI_Employee\AI_Employee_Vault
start_watcher.bat

# Terminal 2: Drop file and process
cd C:\FTE_AI_Employee\AI_Employee_Vault
echo Invoice from client > Inbox\invoice.pdf
start_orchestrator.bat

# Check results
notepad Dashboard.md
```

---

## Command Reference Table

| Command | What It Does |
|---------|-------------|
| `cd C:\FTE_AI_Employee\AI_Employee_Vault` | Navigate to AI Employee folder |
| `start_watcher.bat` | Start file monitoring (keep terminal open) |
| `start_orchestrator.bat` | Process all pending items with Qwen Code |
| `python process_inbox.py` | Manually process Inbox files (if watcher misses) |
| `python verify_bronze_tier.py` | Verify everything is working |
| `dir Inbox` | Check files waiting to be processed |
| `dir Needs_Action` | Check pending action items |
| `dir Done` | Check completed items |
| `notepad Dashboard.md` | View status dashboard |
| `notepad Company_Handbook.md` | View rules of engagement |

---

## Troubleshooting Commands

### Watcher Not Detecting Files?
```bash
# Manually process Inbox
python process_inbox.py
```

### Check Qwen Code is Working?
```bash
qwen --version
qwen "hello"
```

### Verify Installation?
```bash
python verify_bronze_tier.py
```

### Check Python?
```bash
python --version
pip install watchdog
```

---

## Stop Watcher

Press **Ctrl+C** in the watcher terminal window.

---

## Daily Workflow

| Time | Action | Command |
|------|--------|---------|
| Morning | Start watcher | `start_watcher.bat` |
| All day | Drop files in Inbox | Copy to `Inbox\` folder |
| Evening | Process all items | `start_orchestrator.bat` |
| Before bed | Check Dashboard | `notepad Dashboard.md` |

---

## File Locations

```
C:\FTE_AI_Employee\AI_Employee_Vault\
├── Inbox\              ← Drop files here
├── Needs_Action\       ← Pending processing
├── Done\               ← Completed items
├── Dashboard.md        ← Status view
├── Company_Handbook.md ← Rules
└── start_*.bat         ← Run these scripts
```

---

**Quick Start**: Just run these 3 commands:

```bash
cd C:\FTE_AI_Employee\AI_Employee_Vault
start_watcher.bat
# (in another terminal)
start_orchestrator.bat
```

That's it! 🎉
