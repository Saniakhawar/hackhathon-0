# LinkedIn Watcher - First Run Instructions

**Status**: LinkedIn Watcher is running but needs manual login for first time setup.

---

## Current Situation

The LinkedIn Watcher has started successfully but is showing:
```
LinkedIn not loaded properly, may need login
```

This is **NORMAL** for the first run - the watcher needs you to log in to LinkedIn manually.

---

## Solution: First Time Login

### Option 1: Run with Visible Browser (Recommended)

The LinkedIn watcher has been updated to show a visible browser window on first run.

**Stop the current watcher** (Press `Ctrl+C` in the terminal), then restart:

```bash
start_linkedin_watcher.bat
```

A **browser window will open** - you should see LinkedIn.com loading.

**Steps**:
1. Browser window opens automatically
2. LinkedIn login page appears
3. Enter your email and password
4. Complete any 2FA if enabled
5. Once logged in, the watcher will save the session
6. Browser will close automatically
7. Future runs will be headless (invisible) using saved session

---

### Option 2: Manual Session Setup

If the browser doesn't open automatically:

1. **Open Chrome/Edge manually**
2. **Go to** https://www.linkedin.com
3. **Log in** with your credentials
4. **Keep browser open** while running the watcher
5. The watcher will use the existing session

---

## What to Expect

### First Run (Now)
```
👁️  LinkedInWatcher starting...
💼 Monitoring LinkedIn
📱 First time setup:
   1. Run watcher once
   2. Log in to LinkedIn when browser opens
   3. Session will be saved for future runs
```

**Browser window opens** → You log in → Session saved

### Subsequent Runs
```
👁️  LinkedInWatcher starting...
💼 Monitoring LinkedIn
⏱️  Check interval: 300s (5 minutes)
```

**No browser window** (headless) → Uses saved session → Works automatically

---

## Troubleshooting

### Issue: Browser doesn't open

**Solution**: The session folder might be corrupted. Delete and retry:

```bash
# Delete session folder
rmdir /s /q AI_Employee_Vault\.linkedin_session

# Run watcher again
start_linkedin_watcher.bat
```

### Issue: "Playwright not installed"

**Solution**:
```bash
pip install playwright
playwright install
```

### Issue: LinkedIn page doesn't load

**Possible causes**:
- Internet connection issue
- LinkedIn servers down
- Browser blocked by firewall

**Solution**: Check internet connection and try again.

### Issue: Session expires

LinkedIn sessions can expire after some time.

**Solution**: Just log in again when prompted - the watcher will save the new session.

---

## How It Works

### Architecture

```
┌─────────────────────────────────────────────────────────┐
│  FIRST RUN                                              │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  1. Watcher starts → Browser opens (visible)            │
│                                                         │
│  2. You see LinkedIn login page                         │
│                                                         │
│  3. You enter email + password (manual)                 │
│                                                         │
│  4. LinkedIn saves cookies in:                          │
│     .linkedin_session/Default/Cookies                   │
│                                                         │
│  5. Browser closes automatically                        │
│                                                         │
│  6. Session ready for future runs                       │
│                                                         │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  SUBSEQUENT RUNS                                        │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  1. Watcher starts → Browser opens (headless/invisible) │
│                                                         │
│  2. Loads saved cookies from .linkedin_session/         │
│                                                         │
│  3. Automatically logged in to LinkedIn                 │
│                                                         │
│  4. Checks for notifications/messages/jobs              │
│                                                         │
│  5. Creates action files for new events                 │
│                                                         │
│  6. Closes browser, waits 5 minutes, repeats            │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## Session Location

**Saved Session**: `AI_Employee_Vault\.linkedin_session\`

This folder contains:
- Browser cookies (including LinkedIn authentication)
- Local storage
- Cache

**DO NOT DELETE** this folder unless you want to re-login.

---

## Security Notes

### What is Saved?
- ✅ LinkedIn session cookies
- ✅ Browser authentication tokens
- ✅ Local storage data

### What is NOT Saved?
- ❌ Your password (never stored)
- ❌ 2FA codes (never stored)
- ❌ Personal data (only session cookies)

### Is It Secure?
- ✅ Session stored locally (not uploaded anywhere)
- ✅ Only accessible on your computer
- ✅ Encrypted by browser's cookie encryption
- ✅ Can be deleted anytime to force re-login

---

## What Happens After Login?

Once you're logged in, the watcher will:

1. **Check every 5 minutes** for:
   - Unread notifications
   - New messages
   - Job opportunities
   - Connection requests

2. **Create action files** in `Needs_Action/` folder:
   - `LINKEDIN_MSG_*.md` - New messages
   - `LINKEDIN_NOTIF_*.md` - New notifications
   - `LINKEDIN_JOB_*.md` - Job opportunities

3. **Track processed items** to avoid duplicates

4. **Run continuously** in background

---

## Next Steps

1. **Press Ctrl+C** to stop current watcher

2. **Run again**:
   ```bash
   start_linkedin_watcher.bat
   ```

3. **Wait for browser to open** (may take 10-30 seconds)

4. **Log in to LinkedIn** when page loads

5. **Wait for automatic logout** (browser closes)

6. **Watcher is now running** - check logs for activity

7. **Check Needs_Action folder** for any detected events:
   ```bash
   dir Needs_Action\LINKEDIN_*.md
   ```

---

## Monitoring

### Check if Running
```bash
# Look for python process
tasklist | findstr python
```

### Check Logs
The watcher logs all activity:
```
2026-03-01 22:41:54 - LinkedInWatcher - INFO - Starting LinkedInWatcher
2026-03-01 22:41:54 - LinkedInWatcher - INFO - Session path: ...
2026-03-01 22:42:33 - __main__ - WARNING - LinkedIn not loaded properly, may need login
```

### Stop Watcher
Press `Ctrl+C` in the terminal window.

---

## Contact/Support

If you continue to have issues:
1. Check `WATCHERS_TEST_REPORT.md` for detailed test results
2. Run `python watchers\test_watchers_quick.py` to verify setup
3. Check LinkedIn.com manually to ensure account is working
4. Try different browser (Chrome/Edge)

---

*Generated: 2026-03-01*  
*Silver Tier - LinkedIn Watcher Setup*
