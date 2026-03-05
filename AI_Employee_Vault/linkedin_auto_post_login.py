"""
LinkedIn Auto Post - With Automatic Login

This script:
1. Opens LinkedIn with visible browser
2. Waits for you to log in (first time only)
3. Automatically posts the approved content
4. Saves session for future automatic posts
"""

import os
import sys
import time
import re
import codecs
from pathlib import Path
from datetime import datetime

try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Playwright not installed. Run: pip install playwright && playwright install")
    sys.exit(1)

# Vault path
vault_path = Path(__file__).parent
session_path = vault_path / '.linkedin_session'
approved_folder = vault_path / 'Approved'
done_folder = vault_path / 'Done'

# Ensure folders exist
for folder in [session_path, approved_folder, done_folder]:
    folder.mkdir(parents=True, exist_ok=True)


def find_approved_post():
    """Find an approved post ready to publish."""
    for filepath in approved_folder.iterdir():
        if filepath.is_file() and filepath.suffix == '.md' and 'LINKEDIN_POST' in filepath.name:
            content = filepath.read_text(encoding='utf-8')
            # Skip if already posted
            if '*Posted*' in content or '*Success*' in content or '*Failed*' in content:
                continue
            return filepath
    return None


def extract_post_content(filepath):
    """Extract post content from approval file."""
    content = filepath.read_text(encoding='utf-8')
    code_match = re.search(r'```\n(.*?)\n```', content, re.DOTALL)
    if code_match:
        return code_match.group(1).strip()
    return None


def post_to_linkedin(post_content):
    """
    Post to LinkedIn with visible browser for login, then auto-post.
    """
    print("\n" + "=" * 60)
    print("  LINKEDIN AUTO POSTER")
    print("=" * 60)
    print()
    print("Opening LinkedIn...")
    print()
    
    try:
        with sync_playwright() as p:
            # Launch browser - VISIBLE for login
            browser = p.chromium.launch_persistent_context(
                str(session_path),
                headless=False,  # Visible so you can log in
                args=[
                    '--disable-gpu',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled',
                ]
            )
            
            page = browser.pages[0] if browser.pages else browser.new_page()
            
            # Go to LinkedIn
            print(">>> Navigate to: https://www.linkedin.com")
            print(">>> If not logged in, please log in now!")
            print()
            page.goto('https://www.linkedin.com', timeout=60000)
            
            # Wait for page to load
            print("Waiting for LinkedIn to load...")
            try:
                page.wait_for_selector('[data-control-name="nav.home"], [data-control-name="nav.settings"]', timeout=30000)
                print("✓ LinkedIn loaded!")
            except Exception:
                print("⚠ LinkedIn may not be fully loaded yet...")
            
            # Give user time to log in if needed
            print()
            print(">>> IF YOU SEE LOGIN PAGE: Log in now!")
            print(">>> (Waiting 90 seconds for login...)")
            print(">>> The script will auto-detect when you're logged in")
            print()
            
            # Wait for login (up to 90 seconds)
            login_start = time.time()
            login_timeout = 90
            while time.time() - login_start < login_timeout:
                # Check if logged in
                if page.query_selector('[data-control-name="nav.settings"]') or page.query_selector('[data-control-name="nav.home"]'):
                    print("✓ Login detected!")
                    break
                time.sleep(2)
            else:
                print("⚠ Timeout - proceeding anyway (you may need to log in manually)")
            
            # Now try to post
            print("Attempting to post...")
            print()
            
            # Click "Start a post" button
            start_post_button = page.query_selector('button[aria-label*="Start a post"]')
            if not start_post_button:
                start_post_button = page.query_selector('[data-control-name="post-v2"]')
            if not start_post_button:
                # Try alternative selector
                buttons = page.query_selector_all('button')
                for btn in buttons:
                    try:
                        label = btn.get_attribute('aria-label')
                        if label and 'post' in label.lower():
                            start_post_button = btn
                            break
                    except:
                        pass
            
            if start_post_button:
                start_post_button.click()
                print("✓ Opened post composer")
                time.sleep(5)  # Wait longer for composer to open
            else:
                print("✗ Could not find 'Start a post' button")
                print("  Make sure you're logged in to LinkedIn!")
                browser.close()
                return False
            
            # Find the text editor and type the post
            # Try multiple selectors for LinkedIn's editor
            editor = None
            selectors_to_try = [
                '[role="textbox"][aria-label*="post"]',
                '[aria-label*="What do you want to talk about"]',
                '[aria-label*="Share what you think"]',
                'div[contenteditable="true"]',
                '.editor-content[contenteditable="true"]',
                '[data-placeholder*="What"]',
            ]
            
            for selector in selectors_to_try:
                editor = page.query_selector(selector)
                if editor:
                    print(f"✓ Found editor with: {selector}")
                    break
            
            if editor:
                editor.fill(post_content)
                print("✓ Post content entered")
                time.sleep(3)
            else:
                print("✗ Could not find post editor")
                print("  Available selectors on page:")
                # Debug: show what's available
                try:
                    editors = page.query_selector_all('[contenteditable="true"]')
                    print(f"  Found {len(editors)} contenteditable elements")
                    editors = page.query_selector_all('[role="textbox"]')
                    print(f"  Found {len(editors)} textbox elements")
                except:
                    pass
                browser.close()
                return False
            
            # Click Post button
            post_button = page.query_selector('button[aria-label*="Post"]')
            if not post_button:
                # Try alternative
                buttons = page.query_selector_all('button')
                for btn in buttons:
                    try:
                        text = btn.inner_text()
                        if text.strip() == 'Post':
                            post_button = btn
                            break
                    except:
                        pass
            
            if post_button:
                post_button.click()
                print("✓ Post submitted!")
                time.sleep(3)
            else:
                print("✗ Could not find Post button")
                browser.close()
                return False
            
            browser.close()
            return True
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def main():
    """Main entry point."""
    if sys.platform == 'win32':
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
    
    print()
    print("=" * 60)
    print("  LINKEDIN AUTO POSTER - WITH LOGIN")
    print("=" * 60)
    print()
    
    # Find approved post
    filepath = find_approved_post()
    
    if not filepath:
        print("No approved posts ready to publish.")
        print()
        print("To create a post:")
        print("  python mcp_servers\\linkedin_auto_poster.py --generate")
        print()
        print("Then move the file from Pending_Approval/ to Approved/")
        return 1
    
    print(f"Found approved post: {filepath.name}")
    print()
    
    # Extract content
    post_content = extract_post_content(filepath)
    
    if not post_content:
        print("✗ Could not extract post content")
        return 1
    
    print("Post content:")
    print("-" * 60)
    print(post_content[:200] + "..." if len(post_content) > 200 else post_content)
    print("-" * 60)
    print()
    
    # Post to LinkedIn
    success = post_to_linkedin(post_content)
    
    # Update file with result
    if success:
        content = filepath.read_text(encoding='utf-8')
        result_content = content + f'\n\n## Posted\n\n**Status**: ✅ Success\n**Posted at**: {datetime.now().isoformat()}\n'
        dest = done_folder / filepath.name
        dest.write_text(result_content, encoding='utf-8')
        filepath.unlink()
        
        print()
        print("=" * 60)
        print("  SUCCESS! Post published to LinkedIn")
        print("=" * 60)
        print()
        print(f"File moved to: Done/{filepath.name}")
    else:
        content = filepath.read_text(encoding='utf-8')
        result_content = content + f'\n\n## Failed\n\n**Status**: ❌ Failed\n**Time**: {datetime.now().isoformat()}\n**Error**: See logs above\n'
        filepath.write_text(result_content, encoding='utf-8')
        
        print()
        print("=" * 60)
        print("  FAILED - Please check the errors above")
        print("=" * 60)
        print()
        print("Common issues:")
        print("  1. Not logged in to LinkedIn")
        print("  2. LinkedIn session expired")
        print("  3. Network connection issue")
        print()
        print("The file remains in Approved/ for retry.")
    
    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())
