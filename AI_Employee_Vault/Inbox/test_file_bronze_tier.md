---
type: test_file
created: 2026-02-24
purpose: Bronze Tier verification
---

# Test File for Bronze Tier Verification

This file is used to test the AI Employee Bronze Tier implementation.

## Test Instructions

1. **File Drop Test**: This file should be detected by the FileSystemWatcher
2. **Action File Creation**: An action file should be created in Needs_Action
3. **Processing Test**: Orchestrator should process this file
4. **Completion Test**: File should be moved to Done after processing

## Expected Workflow

1. Copy this file to `Inbox/` folder
2. FileSystemWatcher detects the file
3. Action file created in `Needs_Action/`
4. Run orchestrator: `python orchestrator.py`
5. Claude Code processes the action item
6. File moved to `Done/` folder

## Verification Checklist

- [ ] FileSystemWatcher running
- [ ] File detected in Inbox
- [ ] Action file created in Needs_Action
- [ ] Orchestrator processes item
- [ ] Dashboard updated
- [ ] File moved to Done

---

*This is a test file. Safe to delete after verification.*
