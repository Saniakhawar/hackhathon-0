"""
LinkedIn Auto Post - DEBUG VERSION
This will show what elements are available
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
except ImportError:
    print("Playwright not installed!")
    sys.exit(1)

# Fix Windows console
if sys.platform == 'win32':
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

vault_path = Path(__file__).parent
session_path = vault_path / '.linkedin_session'

# Sample post content
post_content = """💡 The Future of AI in Business

✓ AI adoption increased 270% in the past 5 years
✓ Companies using AI see 40% productivity gains
✓ Human + AI collaboration is the key to success
✓ Start small: automate one process this month

👉 What's your experience with AI? Share below!

#Business #Entrepreneurship #Growth"""

print("=" * 60)
print("  LINKEDIN AUTO POST - DEBUG MODE")
print("=" * 60)
print()

try:
    with sync_playwright() as p:
        # Launch with saved session
        browser = p.chromium.launch_persistent_context(
            str(session_path),
            headless=False,
            args=['--disable-gpu', '--no-sandbox']
        )
        
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        print("Going to LinkedIn...")
        page.goto('https://www.linkedin.com', timeout=60000)
        time.sleep(5)
        
        # Check if logged in
        if page.query_selector('[data-control-name="nav.settings"]'):
            print("OK: You are logged in!")
        else:
            print("WARNING: May not be logged in")
        
        print()
        print("Clicking 'Start a post' button...")
        
        # Find and click start post button
        start_btn = page.query_selector('button[aria-label*="Start a post"]')
        if not start_btn:
            start_btn = page.query_selector('[data-control-name="post-v2"]')
        
        if start_btn:
            start_btn.click()
            print("OK: Post composer should be opening...")
            time.sleep(5)
            
            # DEBUG: Show all elements on the page
            print()
            print("DEBUG: Scanning page for editors...")
            print()
            
            # Get all textareas
            textareas = page.query_selector_all('textarea')
            print(f"Found {len(textareas)} textarea elements")
            
            # Get all contenteditable divs
            editable_divs = page.query_selector_all('div[contenteditable="true"]')
            print(f"Found {len(editable_divs)} contenteditable divs")
            
            # Get all textboxes
            textboxes = page.query_selector_all('[role="textbox"]')
            print(f"Found {len(textboxes)} textbox elements")
            
            # Get all buttons
            buttons = page.query_selector_all('button')
            print(f"Found {len(buttons)} buttons")
            
            # Try to find the editor by various selectors
            print()
            print("Trying to find post editor...")
            
            selectors = [
                '[aria-label*="What do you want"]',
                '[aria-label*="Share what"]',
                '[data-placeholder*="What"]',
                '.editor-content',
                '.share-box-feed-entry__trigger',
                '[id*="ember"][aria-label]',
            ]
            
            editor = None
            for sel in selectors:
                try:
                    el = page.query_selector(sel)
                    if el:
                        print(f"  FOUND: {sel}")
                        editor = el
                        break
                except:
                    pass
            
            if not editor:
                # Try all textboxes
                if textboxes:
                    editor = textboxes[0]
                    print(f"  Using first textbox as editor")
                elif editable_divs:
                    editor = editable_divs[0]
                    print(f"  Using first contenteditable div as editor")
                elif textareas:
                    editor = textareas[0]
                    print(f"  Using first textarea as editor")
            
            if editor:
                print()
                print("Entering post content...")
                try:
                    editor.fill(post_content)
                    print("OK: Content entered!")
                    time.sleep(2)
                    
                    # Find and click Post button
                    print()
                    print("Looking for Post button...")
                    
                    post_btn = page.query_selector('button[aria-label*="Post"]')
                    if not post_btn:
                        # Try buttons with text "Post"
                        for btn in buttons:
                            try:
                                if btn.inner_text().strip() == 'Post':
                                    post_btn = btn
                                    print("Found Post button by text")
                                    break
                            except:
                                pass
                    
                    if post_btn:
                        print("CLICKING POST BUTTON...")
                        post_btn.click()
                        time.sleep(3)
                        print()
                        print("=" * 60)
                        print("  SUCCESS! Post should be published!")
                        print("=" * 60)
                    else:
                        print("Could not find Post button")
                        print("Buttons found:", len(buttons))
                        
                except Exception as e:
                    print(f"Error entering content: {e}")
            else:
                print("  NO EDITOR FOUND!")
                print()
                print("The post composer may not have opened properly.")
                print("Keep the browser open - you can post manually.")
            
        else:
            print("ERROR: Could not find 'Start a post' button")
            print("Make sure you're on LinkedIn homepage")
        
        print()
        print("Keeping browser open for 30 seconds...")
        print("You can close it manually or wait.")
        time.sleep(30)
        browser.close()
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
    input("Press Enter to exit...")
