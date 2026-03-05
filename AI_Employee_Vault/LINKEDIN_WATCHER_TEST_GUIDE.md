# LinkedIn Watcher - First Run Test Guide

**Goal**: Test LinkedIn Watcher and complete first-time login successfully.

---

## Quick Start

### Run the Test

```bash
test_linkedin_first_run.bat
```

This will:
1. Open a **visible browser window**
2. Navigate to LinkedIn.com
3. You log in manually
4. Session is saved automatically
5. Watcher starts monitoring

---

## Step-by-Step Instructions

### Step 1: Stop Current Watcher

If you have LinkedIn Watcher running, **stop it first**:

**Press `Ctrl+C`** in the terminal where it's running.

You should see:
```
^C
LinkedInWatcher stopped by user
```

### Step 2: Delete Old Session (If Any)

```bash
rmdir /s /q AI_Employee_Vault\.linkedin_session
```

This ensures a clean start.

### Step 3: Run First Run Test

```bash
cd AI_Employee_Vault
test_linkedin_first_run.bat
```

### Step 4: Wait for Browser

The script will:
- Count down from 3 seconds
- Open a browser window
- Navigate to LinkedIn.com

**Wait time**: 10-30 seconds

### Step 5: Log In to LinkedIn

When browser opens:

1. **You'll see**: LinkedIn login page
2. **Enter**: Your email address
3. **Enter**: Your password
4. **Complete**: Any 2FA if enabled
5. **Wait**: LinkedIn homepage loads

**Important**: Keep the browser window open!

### Step 6: Watcher Takes Over

After you log in:

1. Watcher detects successful login
2. Saves session cookies
3. Starts checking for notifications/messages
4. Browser runs in background

**Console will show**:
```
LinkedInWatcher - INFO - Starting LinkedInWatcher
LinkedInWatcher - INFO - Session path: ...\AI_Employee_Vault\.linkedin_session
LinkedInWatcher - INFO - Keywords: ['message', 'connection', ...]
```

### Step 7: Verify It's Working

Watch the console logs. You should see:

**If working correctly**:
```
LinkedInWatcher - INFO - Check interval: 300s
[No errors for 1-2 minutes]
```

**If LinkedIn not loaded**:
```
__main__ - WARNING - LinkedIn not loaded properly, may need login
```

### Step 8: Stop the Watcher

After confirming it works (wait 1-2 minutes):

**Press `Ctrl+C`** in the terminal.

Session is saved for future runs!

---

## Expected Console Output

### Successful First Run

```
========================================
  AI Employee - LinkedIn Watcher
========================================

Starting LinkedIn Watcher...
Vault: C:\...\AI_Employee_Vault
Session: C:\...\AI_Employee_Vault\.linkedin_session

👁️  LinkedInWatcher starting...
💼 Monitoring LinkedIn
📝 Action files: C:\...\AI_Employee_Vault\Needs_Action
🔑 Keywords: message, connection, job, opportunity...
⏱️  Check interval: 300s (5 minutes)

📱 First time setup:
   1. Run watcher once
   2. Log in to LinkedIn when browser opens
   3. Session will be saved for future runs

Press Ctrl+C to stop

2026-03-01 23:15:00 - LinkedInWatcher - INFO - Starting LinkedInWatcher
2026-03-01 23:15:00 - LinkedInWatcher - INFO - Session path: ...
2026-03-01 23:15:05 - LinkedInWatcher - INFO - LinkedIn page loaded successfully
2026-03-01 23:15:10 - LinkedInWatcher - INFO - Session saved
2026-03-01 23:15:10 - LinkedInWatcher - INFO - Check interval: 300s
[Watcher is now running - wait for next check cycle]
```

### If There's an Issue

```
2026-03-01 23:15:00 - LinkedInWatcher - INFO - Starting LinkedInWatcher
2026-03-01 23:15:30 - __main__ - WARNING - LinkedIn not loaded properly, may need login
```

**This means**: Browser opened but LinkedIn didn't load.

**Solutions**:
1. Check internet connection
2. Try manual LinkedIn login in another browser tab
3. Restart the test script

---

## Troubleshooting

### Issue 1: Browser Doesn't Open

**Symptoms**: Script runs but no browser window

**Solution**:
```bash
# Check if Playwright is installed
pip show playwright

# If not installed:
pip install playwright
playwright install chromium

# Try again
test_linkedin_first_run.bat
```

### Issue 2: "Playwright not available"

**Solution**:
```bash
pip install playwright
playwright install
playwright install chromium
```

### Issue 3: LinkedIn Page Doesn't Load

**Symptoms**: Browser opens but shows blank/error

**Possible Causes**:
- Internet connection issue
- LinkedIn servers down
- Firewall blocking

**Solution**:
1. Check internet: Open another website
2. Try LinkedIn manually: https://www.linkedin.com
3. Check firewall/antivirus settings
4. Retry the test

### Issue 4: Login Fails

**Symptoms**: Can't log in to LinkedIn

**Possible Causes**:
- Wrong credentials
- 2FA required
- Account locked

**Solution**:
1. Verify credentials by logging in manually first
2. Complete 2FA if prompted
3. Wait 15 minutes if account temporarily locked

### Issue 5: Session Not Saved

**Symptoms**: Have to log in every time

**Check**:
```bash
# Session folder should exist
dir AI_Employee_Vault\.linkedin_session\Default\Cookies
```

**If folder doesn't exist**:
- You didn't complete login
- Browser closed before saving
- Try the test again

---

## What the Watcher Does

### Check Cycle (Every 5 Minutes)

```
1. Open browser (headless after first login)
2. Navigate to LinkedIn.com
3. Check for:
   - Unread notifications (notification bell badge)
   - Unread messages (messaging icon badge)
   - New job opportunities (job feed)
4. For each new item:
   - Create action file in Needs_Action/
   - Track ID to avoid duplicates
5. Close browser
6. Wait 5 minutes
7. Repeat
```

### Action Files Created

When watcher detects something:

**New Messages**:
```
Needs_Action/LINKEDIN_MSG_20260301_231500.md
```

**New Notifications**:
```
Needs_Action/LINKEDIN_NOTIF_20260301_231500.md
```

**Job Opportunities**:
```
Needs_Action/LINKEDIN_JOB_20260301_231500.md
```

---

## After Successful Test

### 1. Check Session Saved

```bash
dir AI_Employee_Vault\.linkedin_session
```

Should show:
```
03/01/2026  11:15 PM    <DIR>    .
03/01/2026  11:15 PM    <DIR>    ..
03/01/2026  11:15 PM    <DIR>    Default
```

### 2. Run Normal Watcher

Now you can use the regular script:

```bash
start_linkedin_watcher.bat
```

It will run **headless** (no visible browser) using saved session.

### 3. Monitor for Activity

Check for created action files:

```bash
dir Needs_Action\LINKEDIN_*.md
```

### 4. Integrate with Orchestrator

When action files are created, orchestrator will process them:

```bash
start_orchestrator.bat
```

Qwen Code will:
- Read the LinkedIn action file
- Suggest responses/actions
- Create approval requests if needed
- Update Dashboard

---

## Test Checklist

Use this checklist to verify everything works:

- [ ] Stopped any running watcher
- [ ] Deleted old session folder
- [ ] Ran `test_linkedin_first_run.bat`
- [ ] Browser window opened
- [ ] LinkedIn.com loaded
- [ ] Logged in successfully
- [ ] Browser stayed open (didn't crash)
- [ ] Console shows "Check interval: 300s"
- [ ] No errors in console for 2 minutes
- [ ] Pressed Ctrl+C to stop
- [ ] Session folder exists with cookies

**If all checked**: ✅ LinkedIn Watcher is working!

---

## Next Steps After Successful Test

1. **Let it run** in background:
   ```bash
   start_linkedin_watcher.bat
   ```

2. **Check periodically** for action files:
   ```bash
   dir Needs_Action\LINKEDIN_*.md
   ```

3. **Process files** with orchestrator:
   ```bash
   start_orchestrator.bat
   ```

4. **Monitor Dashboard** for updates:
   Open `Dashboard.md` in Obsidian

---

## Security Notes

### What's Saved

- ✅ LinkedIn session cookies (encrypted)
- ✅ Browser local storage
- ✅ Authentication tokens

### What's NOT Saved

- ❌ Your password
- ❌ 2FA codes
- ❌ Personal messages content

### Is It Secure?

- ✅ Stored locally only (not uploaded)
- ✅ Encrypted by browser
- ✅ Only accessible on your computer
- ✅ Can delete anytime: `rmdir /s /q .linkedin_session`

---

## Contact/Support

If test fails after trying all troubleshooting:

1. Check `WATCHERS_TEST_REPORT.md` for component status
2. Run quick test: `python watchers\test_watchers_quick.py`
3. Try manual LinkedIn login to verify account works
4. Check Python version: `python --version` (need 3.11+)

---

*Generated: 2026-03-01*  
*Silver Tier - LinkedIn Watcher First Run Test*  
*AI Employee Project*
