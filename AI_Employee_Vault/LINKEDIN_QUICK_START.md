# LinkedIn Auto-Poster - Quick Start Guide

## ✅ What Works

- ✅ Generate LinkedIn posts automatically
- ✅ Approval workflow (Pending_Approval → Approved → Done)
- ✅ Browser automation for posting
- ✅ Session persistence

## 🚀 Quick Commands

### 1. Generate a Post
```bash
cd C:\Users\hp\Desktop\FTE_AI_Employee\AI_Employee_Vault
python test_linkedin_auto_poster.py
```

### 2. Approve the Post
```bash
move "Pending_Approval\LINKEDIN_POST_*.md" Approved\
```

### 3. Post to LinkedIn
```bash
python test_linkedin_post_now.py
```

## 📋 Complete Workflow

```
1. Generate Post → Pending_Approval/
   ↓
2. Review & Approve → Move to Approved/
   ↓
3. Auto-Post → Posts to LinkedIn
   ↓
4. Archive → Moved to Done/
```

## 🔧 Troubleshooting

### Session Expired
```bash
python linkedin_login.py
```

### Playwright Not Installed
```bash
pip install playwright
playwright install chromium
```

## 📝 Example

### Generate Post
```bash
python test_linkedin_auto_poster.py
```

Output:
```
🎉 AI Employee System - Automating Business Tasks

✓ Just completed our AI Employee system
✓ Automating emails, LinkedIn, and business tasks
✓ Saving 20+ hours per week on routine work
✓ Ready to help businesses scale with AI

Want to automate your business? DM me!

#AI #Business #Automation
```

### Approve
```bash
move "Pending_Approval\LINKEDIN_POST_20260303_*.md" Approved\
```

### Post
```bash
python test_linkedin_post_now.py
```

Result: Post published to LinkedIn! ✅

---

**Current Status**: Session refresh in progress
