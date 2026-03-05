"""
LinkedIn Auto Post - ALL IN ONE
1. Opens browser
2. You log in
3. Auto-posts
4. Saves session
"""

import sys
import time
import codecs
from pathlib import Path

if sys.platform == 'win32':
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Playwright not installed!")
    sys.exit(1)

vault_path = Path(__file__).parent
session_path = vault_path / '.linkedin_session'
session_path.mkdir(parents=True, exist_ok=True)

# Post content from approved file
post_content = """💡 The Future of AI in Business

✓ AI adoption increased 270% in the past 5 years
✓ Companies using AI see 40% productivity gains
✓ Human + AI collaboration is the key to success
✓ Start small: automate one process this month

👉 What's your experience with AI? Share below!

#Business #Entrepreneurship #Growth #AI #ArtificialIntelligence #MachineLearning #FutureOfWork"""

print("=" * 60)
print("  LINKEDIN AUTO POST - ALL IN ONE")
print("=" * 60)
print()
print("STEP 1: Browser will open")
print("STEP 2: You log in to LinkedIn")
print("STEP 3: Script auto-posts when you're logged in")
print()
print("Starting in 3 seconds...")
print("WATCH YOUR SCREEN FOR THE BROWSER!")
time.sleep(3)

try:
    with sync_playwright() as p:
        # Open browser with persistent session
        browser = p.chromium.launch_persistent_context(
            str(session_path),
            headless=False,
            args=['--disable-gpu', '--no-sandbox', '--start-maximized']
        )
        
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        print("\n[1/4] Going to LinkedIn...")
        page.goto('https://www.linkedin.com', timeout=60000)
        time.sleep(3)
        
        # Wait for login
        print("[2/4] Waiting for you to log in...")
        print("      >>> LOOK AT BROWSER AND LOG IN NOW <<<")
        print("      (You have 3 minutes)")
        
        logged_in = False
        for i in range(180):  # Wait up to 3 minutes
            if i % 30 == 0 and i > 0:
                print(f"      Still waiting... ({i//60}:{i%60:02d})")
            try:
                if page.query_selector('[data-control-name="nav.settings"]'):
                    logged_in = True
                    print("      Login detected!")
                    break
                if page.query_selector('[data-control-name="nav.home"]'):
                    logged_in = True
                    print("      Login detected!")
                    break
            except Exception:
                # Page is navigating/reloading - this is normal during login
                pass
            time.sleep(1)
        
        if not logged_in:
            print("      Timeout! But continuing...")
        
        # Try to post
        print("[3/4] Attempting to post...")
        
        # Find Start a post button
        start_btn = page.query_selector('button[aria-label*="Start a post"]')
        if not start_btn:
            start_btn = page.query_selector('[data-control-name="post-v2"]')
        
        if start_btn:
            start_btn.click()
            print("      Opened post composer")
            time.sleep(3)
            
            # Find editor - try multiple approaches
            editor = page.query_selector('[role="textbox"]')
            if not editor:
                editor = page.query_selector('div[contenteditable="true"]')
            if not editor:
                editor = page.query_selector('textarea')
            
            if editor:
                try:
                    editor.fill(post_content)
                    print("      Content entered")
                    time.sleep(2)
                    
                    # Find Post button
                    post_btn = page.query_selector('button[aria-label*="Post"]')
                    if not post_btn:
                        buttons = page.query_selector_all('button')
                        for btn in buttons:
                            try:
                                if 'Post' in btn.inner_text():
                                    post_btn = btn
                                    break
                            except:
                                pass
                    
                    if post_btn:
                        post_btn.click()
                        print("      POST SUBMITTED!")
                        time.sleep(3)
                        print("\n[4/4] SUCCESS! Check your LinkedIn profile")
                    else:
                        print("      Could not find Post button")
                        print("      You can post manually in the open browser")
                except Exception as e:
                    print(f"      Error entering content: {e}")
            else:
                print("      Could not find text editor")
                print("      You can paste manually in the open browser")
        else:
            print("      Could not find 'Start a post' button")
            print("      Make sure you're on LinkedIn homepage")
        
        print()
        print("Browser will close in 10 seconds...")
        time.sleep(10)
        browser.close()
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
    input("Press Enter to exit...")
