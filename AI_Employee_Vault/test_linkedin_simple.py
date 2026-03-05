"""
Simple LinkedIn Test - Just open browser and check login status
"""

import time
import sys
import codecs
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Playwright not installed!")
    exit(1)

vault_path = Path(__file__).parent
session_path = vault_path / '.linkedin_session'
session_path.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("  LINKEDIN SESSION TEST")
print("=" * 60)
print()
print("This will:")
print("  1. Open a browser window")
print("  2. Go to LinkedIn.com")
print("  3. Wait 2 minutes for you to log in")
print("  4. Check if login was successful")
print("  5. Save the session")
print()
print("Starting in 3 seconds...")
time.sleep(3)

try:
    with sync_playwright() as p:
        # Open visible browser
        browser = p.chromium.launch_persistent_context(
            str(session_path),
            headless=False,
            args=[
                '--disable-gpu',
                '--no-sandbox',
                '--start-maximized'
            ]
        )
        
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        print("\n✓ Browser opened!")
        print("✓ Going to: https://www.linkedin.com")
        print()
        
        # Go to LinkedIn
        page.goto('https://www.linkedin.com', timeout=60000)
        
        # Wait for page load
        time.sleep(5)
        
        print("Waiting for you to log in (2 minutes)...")
        print()
        print(">>> LOOK AT THE BROWSER WINDOW NOW!")
        print(">>> If you see login page, enter your email and password")
        print()
        
        # Wait and check for login
        start = time.time()
        timeout = 120  # 2 minutes
        logged_in = False
        
        while time.time() - start < timeout:
            try:
                # Check for logged-in indicators
                if page.query_selector('[data-control-name="nav.settings"]'):
                    print("\n✓ DETECTED: Settings menu (you're logged in!)")
                    logged_in = True
                    break
                    
                if page.query_selector('[data-control-name="nav.home"]'):
                    print("\n✓ DETECTED: Home navigation (you're logged in!)")
                    logged_in = True
                    break
                
                # Check if on login page
                login_field = page.query_selector('#session_key')
                if login_field:
                    print("⚠ Login page detected - please enter credentials")
                
            except Exception as e:
                pass
            
            time.sleep(3)
        
        # Final check
        if not logged_in:
            # One more check
            if page.query_selector('[data-control-name="nav.settings"]') or page.query_selector('[data-control-name="nav.home"]'):
                logged_in = True
        
        print()
        print("=" * 60)
        if logged_in:
            print("  SUCCESS! You are logged in to LinkedIn")
            print("=" * 60)
            print()
            print("Session saved to: .linkedin_session\\")
            print()
            print("Next steps:")
            print("  1. Close this browser (or keep it open)")
            print("  2. Run: python linkedin_auto_post_login.py")
            print("  3. It will now auto-post!")
        else:
            print("  NOT LOGGED IN - Session not saved")
            print("=" * 60)
            print()
            print("Reasons:")
            print("  - You didn't see the browser window")
            print("  - You didn't complete login in time")
            print("  - Network issue")
            print()
            print("Try again: python test_linkedin_simple.py")
        
        browser.close()
        
except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()
    input("Press Enter to exit...")
