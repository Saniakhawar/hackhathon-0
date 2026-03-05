"""
Debug LinkedIn Post - Test posting with detailed logging
"""

import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

def debug_linkedin_post():
    """Test LinkedIn posting with detailed debug info"""
    
    print("=" * 60)
    print("  LinkedIn Post - Debug Mode")
    print("=" * 60)
    print()
    
    vault_path = Path(__file__).parent
    session_path = vault_path / '.linkedin_session'
    
    # Check session
    print("[1] Checking LinkedIn session...")
    if not session_path.exists():
        print("    [ERROR] Session folder not found!")
        print("    Run: python linkedin_login.py")
        return False
    
    # Check for cookies database
    cookies_file = session_path / 'Default' / 'Cookies'
    if not cookies_file.exists():
        cookies_file = session_path / 'Cookies'
    
    if cookies_file.exists():
        print(f"    [OK] Cookies found: {cookies_file.name}")
        import os
        size = cookies_file.stat().st_size
        print(f"    [INFO] Cookie file size: {size} bytes")
        if size < 1000:
            print("    [WARN] Cookie file is small - may not be logged in")
    else:
        print("    [ERROR] No cookies found!")
        print("    Run: python linkedin_login.py")
        return False
    
    # Read post content
    print(f"\n[2] Reading approved post...")
    approved_folder = vault_path / 'Approved'
    approved_files = list(approved_folder.glob('LINKEDIN_POST_*.md'))
    
    if not approved_files:
        print("    [ERROR] No approved posts found!")
        return False
    
    approved_file = sorted(approved_files, key=lambda f: f.stat().st_mtime)[-1]
    print(f"    [OK] {approved_file.name}")
    
    content = approved_file.read_text(encoding='utf-8')
    
    # Extract post content
    import re
    content_match = re.search(r'## Post Content\n\n```\n(.*?)\n```', content, re.DOTALL)
    if not content_match:
        print("    [ERROR] Could not extract post content")
        return False
    
    post_text = content_match.group(1)
    print(f"    [INFO] Post length: {len(post_text)} characters")
    
    # Try to post
    print(f"\n[3] Opening LinkedIn with saved session...")
    
    try:
        with sync_playwright() as p:
            print("    [INFO] Launching browser...")
            
            # Launch browser with saved session
            browser = p.chromium.launch_persistent_context(
                str(session_path),
                headless=False,  # Show browser for debugging
                args=[
                    '--disable-gpu',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled'
                ]
            )
            
            page = browser.pages[0] if browser.pages else browser.new_page()
            
            # Enable debugging
            page.set_viewport_size({'width': 1920, 'height': 1080})
            
            print("    [INFO] Navigating to LinkedIn...")
            page.goto('https://www.linkedin.com', timeout=60000)
            time.sleep(5)
            
            # Check if logged in
            print("    [INFO] Checking login status...")
            
            try:
                # Look for various indicators of being logged in
                is_logged_in = (
                    page.query_selector('[data-control-name="nav.home"]') or
                    page.query_selector('[aria-label*="Me"]') or
                    page.query_selector('.nav-item__link--profile') or
                    page.url.contains('feed')
                )
                
                if is_logged_in:
                    print("    [OK] Logged in!")
                else:
                    print("    [WARN] May not be logged in")
                    print(f"    [INFO] Current URL: {page.url}")
                    
                    # Wait for user to manually log in
                    print("    [INFO] Waiting 30 seconds for manual login...")
                    time.sleep(30)
                    
            except Exception as e:
                print(f"    [WARN] Could not verify: {e}")
            
            # Take a screenshot for debugging
            screenshot_path = vault_path / 'linkedin_debug.png'
            page.screenshot(path=str(screenshot_path))
            print(f"    [INFO] Screenshot saved: {screenshot_path.name}")
            
            # Try to find "Start a post" button
            print("\n[4] Looking for 'Start a post' button...")
            
            # Try multiple selectors
            selectors = [
                'button[aria-label*="Start a post"]',
                '[data-control-name="post-v2"]',
                'button:has-text("Start a post")',
                '.share-box-feed-entry__trigger'
            ]
            
            start_post_button = None
            for selector in selectors:
                try:
                    start_post_button = page.query_selector(selector)
                    if start_post_button:
                        print(f"    [OK] Found with selector: {selector}")
                        break
                except:
                    continue
            
            if not start_post_button:
                print("    [ERROR] Could not find 'Start a post' button")
                print("    [INFO] Available buttons on page:")
                
                # List all buttons
                buttons = page.query_selector_all('button')
                for i, btn in enumerate(buttons[:10]):
                    try:
                        text = btn.inner_text()[:50]
                        aria = btn.get_attribute('aria-label') or ''
                        if text or aria:
                            print(f"      - {text or aria}")
                    except:
                        pass
                
                browser.close()
                return False
            
            # Click the button
            print("    [INFO] Clicking 'Start a post'...")
            start_post_button.click()
            time.sleep(3)
            
            # Take screenshot
            page.screenshot(path=str(vault_path / 'linkedin_step2.png'))
            
            # Find the text editor
            print("\n[5] Finding text editor...")
            
            editor_selectors = [
                '[role="textbox"][aria-label*="post"]',
                '[role="textbox"][aria-label*="Post"]',
                '.editor-container textarea',
                '[data-placeholder*="What do you want to share?"]'
            ]
            
            editor = None
            for selector in editor_selectors:
                try:
                    editor = page.query_selector(selector)
                    if editor:
                        print(f"    [OK] Found editor")
                        break
                except:
                    continue
            
            if not editor:
                print("    [ERROR] Could not find text editor")
                browser.close()
                return False
            
            # Type the post
            print("    [INFO] Typing post content...")
            editor.fill(post_text)
            time.sleep(2)
            
            # Take screenshot
            page.screenshot(path=str(vault_path / 'linkedin_step3.png'))
            
            # Click Post button
            print("\n[6] Clicking Post button...")
            
            post_selectors = [
                'button[aria-label*="Post"]',
                'button:has-text("Post")',
                '.ml2 button'
            ]
            
            post_button = None
            for selector in post_selectors:
                try:
                    post_button = page.query_selector(selector)
                    if post_button:
                        print(f"    [OK] Found post button")
                        break
                except:
                    continue
            
            if post_button:
                post_button.click()
                time.sleep(5)
                
                # Take screenshot
                page.screenshot(path=str(vault_path / 'linkedin_step4.png'))
                
                print("    [OK] Post submitted!")
            else:
                print("    [WARN] Could not find Post button")
            
            browser.close()
            
    except Exception as e:
        print(f"    [ERROR] {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print()
    print("=" * 60)
    print("  Debug Complete!")
    print("=" * 60)
    print()
    print("Check the screenshots:")
    print("  - linkedin_debug.png (homepage)")
    print("  - linkedin_step2.png (after clicking Start a post)")
    print("  - linkedin_step3.png (post content typed)")
    print("  - linkedin_step4.png (after clicking Post)")
    print()
    print("If posting failed, review the screenshots to see what went wrong.")
    print()
    
    return True

if __name__ == '__main__':
    success = debug_linkedin_post()
    sys.exit(0 if success else 1)
