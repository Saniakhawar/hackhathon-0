"""
LinkedIn Login - Save session for auto-posting
"""

import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

def login_linkedin():
    """Login to LinkedIn and save session"""
    
    print("=" * 60)
    print("  LinkedIn Login - Session Setup")
    print("=" * 60)
    print()
    
    vault_path = Path(__file__).parent
    session_path = vault_path / '.linkedin_session'
    
    # Clean old session
    print("[1] Preparing session folder...")
    if session_path.exists():
        import shutil
        # Delete old session to start fresh
        try:
            shutil.rmtree(session_path)
            print("    [INFO] Cleaned old session")
        except:
            pass
    
    session_path.mkdir(parents=True, exist_ok=True)
    print("    [OK] Session folder ready")
    
    print("\n[2] Opening browser...")
    print()
    print("=" * 60)
    print("  IMPORTANT: Complete these steps in the browser window")
    print("=" * 60)
    print()
    print("  1. LinkedIn will open in a new window")
    print("  2. Enter your email and password")
    print("  3. Complete any verification (if asked)")
    print("  4. Wait until you see your LinkedIn HOME FEED")
    print("  5. Wait 10 more seconds for cookies to save")
    print("  6. The browser will close automatically")
    print()
    print("=" * 60)
    print()
    print("  Opening browser now...")
    print()
    
    try:
        with sync_playwright() as p:
            # Launch browser with persistent context
            browser = p.chromium.launch_persistent_context(
                str(session_path),
                headless=False,  # Show browser
                args=[
                    '--disable-gpu',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled'
                ],
                timeout=120000
            )
            
            page = browser.pages[0] if browser.pages else browser.new_page()
            
            # Go to LinkedIn login
            print("[3] Opening LinkedIn login page...")
            page.goto('https://www.linkedin.com/login', timeout=60000)
            
            print("[4] Waiting for login...")
            print()
            print("  >>> Please log in now... <<<")
            print()
            
            # Wait for login - check every 5 seconds
            max_wait = 120  # 2 minutes
            waited = 0
            
            while waited < max_wait:
                time.sleep(5)
                waited += 5
                
                # Check if we're on the feed (logged in)
                current_url = page.url
                
                if 'feed' in current_url or '/mynetwork' in current_url or current_url == 'https://www.linkedin.com/':
                    # Check for feed indicator
                    if page.query_selector('[data-control-name="nav.home"]') or page.query_selector('.feed-shared-update-v2'):
                        print()
                        print(f"  [OK] Login detected! URL: {current_url}")
                        print("  [INFO] Waiting 10 seconds for cookies to save...")
                        time.sleep(10)
                        break
                
                # Show progress
                if waited % 20 == 0:
                    print(f"  [INFO] Still waiting... ({waited}/{max_wait}s)")
                    print(f"  [INFO] Current URL: {current_url[:80]}")
            
            # Verify cookies
            print()
            print("[5] Verifying session...")
            
            cookies = page.context.cookies()
            linkedin_cookies = [c for c in cookies if 'linkedin' in c.get('domain', '')]
            
            if linkedin_cookies:
                print(f"    [OK] Saved {len(linkedin_cookies)} LinkedIn cookies")
                
                # Check for auth cookie
                auth_cookies = [c for c in linkedin_cookies if 'li_at' in c.get('name', '')]
                if auth_cookies:
                    print(f"    [OK] Authentication cookie found!")
                else:
                    print(f"    [WARN] No auth cookie found - may need to re-login")
            else:
                print(f"    [WARN] No LinkedIn cookies saved")
            
            browser.close()
            
    except Exception as e:
        print(f"[ERROR] {e}")
        return False
    
    print()
    print("=" * 60)
    print("  LinkedIn Session Saved!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("  1. Run: python test_linkedin_post_now.py")
    print("  2. The post will be published automatically")
    print()
    
    return True

if __name__ == '__main__':
    success = login_linkedin()
    sys.exit(0 if success else 1)
