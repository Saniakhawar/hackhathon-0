"""
Simple LinkedIn Login Script

This script opens a browser window and keeps it open for 5 minutes
so you can manually log in to LinkedIn. The session will be saved.
"""

import time
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Playwright not installed. Run: pip install playwright && playwright install")
    exit(1)

# Session path
vault_path = Path(__file__).parent
session_path = vault_path / '.linkedin_session'

print("=" * 60)
print("  LINKEDIN LOGIN - MANUAL SETUP")
print("=" * 60)
print()
print("A browser window will open in 3 seconds...")
print()
print("STEPS:")
print("  1. Browser opens (visible window)")
print("  2. Go to https://www.linkedin.com")
print("  3. Log in with your email and password")
print("  4. Complete any 2FA if required")
print("  5. Wait until you see your LinkedIn feed")
print("  6. This script will close automatically after login")
print()
print("The session will be saved for future automatic logins.")
print()
print("Starting in 3 seconds...")
time.sleep(3)

try:
    with sync_playwright() as p:
        # Launch browser with visible window
        browser = p.chromium.launch_persistent_context(
            str(session_path),
            headless=False,  # Visible browser
            args=[
                '--disable-gpu',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-blink-features=AutomationControlled',
                '--start-maximized'
            ]
        )
        
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        print("\n✓ Browser opened!")
        print("✓ Navigate to: https://www.linkedin.com")
        print()
        print("Waiting for you to log in...")
        print("(Browser will stay open for 5 minutes)")
        print()
        
        # Navigate to LinkedIn
        page.goto('https://www.linkedin.com', timeout=60000)
        
        # Wait for user to log in (up to 5 minutes)
        print(">>> LOG IN NOW: Enter your email and password on the page")
        print()
        
        # Keep browser open and check for login
        start_time = time.time()
        timeout_seconds = 300  # 5 minutes
        logged_in = False
        
        while time.time() - start_time < timeout_seconds:
            try:
                # Check if logged in by looking for profile menu
                if page.query_selector('[data-control-name="nav.settings"]'):
                    print("\n✓ Login detected!")
                    logged_in = True
                    time.sleep(2)  # Wait for session to save
                    break
                
                # Also check for feed
                if page.query_selector('[data-control-name="nav.home"]'):
                    print("\n✓ LinkedIn feed loaded!")
                    logged_in = True
                    time.sleep(2)  # Wait for session to save
                    break
            except Exception:
                pass
            
            time.sleep(2)
        
        if logged_in:
            print("\n" + "=" * 60)
            print("  SUCCESS! LinkedIn session saved.")
            print("=" * 60)
            print()
            print("You can now:")
            print("  1. Run start_linkedin_watcher.bat to monitor LinkedIn")
            print("  2. Run python mcp_servers\\linkedin_auto_poster.py to auto-post")
            print()
        else:
            print("\n" + "=" * 60)
            print("  Timeout: Login not completed in 5 minutes")
            print("=" * 60)
            print()
            print("Please run this script again to retry.")
        
        browser.close()
        
except Exception as e:
    print(f"\n✗ Error: {e}")
    print()
    print("Troubleshooting:")
    print("  1. Close any open Chrome/Edge browsers")
    print("  2. Delete the session folder: .linkedin_session")
    print("  3. Run this script again")
    print()
    input("Press Enter to exit...")
