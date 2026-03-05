"""
LinkedIn Auto Post - KEEP BROWSER OPEN
You're already logged in - this will keep browser open for 10 minutes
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

# Post content
post_content = """💡 The Future of AI in Business

✓ AI adoption increased 270% in the past 5 years
✓ Companies using AI see 40% productivity gains
✓ Human + AI collaboration is the key to success
✓ Start small: automate one process this month

👉 What's your experience with AI? Share below!

#Business #Entrepreneurship #Growth #AI #ArtificialIntelligence #MachineLearning #FutureOfWork"""

print("=" * 70)
print("  LINKEDIN AUTO POST - BROWSER STAYS OPEN")
print("=" * 70)
print()
print("GOOD: You are already logged in to LinkedIn!")
print()
print("INSTRUCTIONS:")
print("  1. Browser will open to your LinkedIn homepage")
print("  2. LOOK for the 'Start a post' button at the top of your feed")
print("  3. The script will try to auto-post")
print("  4. Browser stays open for 10 minutes")
print()
print("Starting in 3 seconds...")
time.sleep(3)

try:
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            str(session_path),
            headless=False,
            args=['--disable-gpu', '--no-sandbox', '--start-maximized']
        )
        
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        print("\n[1/3] Going to LinkedIn...")
        page.goto('https://www.linkedin.com', timeout=60000)
        time.sleep(5)
        
        print("[2/3] Looking for 'Start a post' button...")
        print()
        print("  WHERE TO FIND IT:")
        print("  - At the TOP of your LinkedIn homepage")
        print("  - Says 'Start a post' or has a '+' icon")
        print("  - Usually near 'Photo', 'Video', 'Event', 'Article'")
        print()
        
        # Wait for page to fully load
        time.sleep(3)
        
        # Try to find and click the post button
        start_btn = page.query_selector('button[aria-label*="Start a post"]')
        
        if not start_btn:
            # Try other selectors
            buttons = page.query_selector_all('button')
            for btn in buttons:
                try:
                    label = btn.get_attribute('aria-label')
                    if label and 'post' in label.lower():
                        start_btn = btn
                        break
                except:
                    pass
        
        if start_btn:
            print("  FOUND 'Start a post' button!")
            print("  Clicking...")
            start_btn.click()
            time.sleep(3)
            
            print("[3/3] Entering post content...")
            
            # Find editor
            editor = page.query_selector('[role="textbox"]')
            if not editor:
                editor = page.query_selector('div[contenteditable="true"]')
            
            if editor:
                editor.fill(post_content)
                print("  Content entered!")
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
                    print("  Clicking POST button...")
                    post_btn.click()
                    time.sleep(3)
                    print()
                    print("=" * 70)
                    print("  SUCCESS! Your post should be published!")
                    print("  Check your LinkedIn profile to confirm")
                    print("=" * 70)
                else:
                    print("  Could not find Post button")
                    print("  You can click it manually in the browser")
            else:
                print("  Could not find text editor")
                print("  You can paste manually in the browser")
        else:
            print("  Could not find 'Start a post' button")
            print()
            print("  MANUAL INSTRUCTIONS:")
            print("  1. Look at the TOP of your LinkedIn feed")
            print("  2. Click where it says 'Start a post'")
            print("  3. Paste this text:")
            print()
            print("  " + "-" * 60)
            for line in post_content.split('\n'):
                print("  " + line)
            print("  " + "-" * 60)
            print()
            print("  4. Click 'Post' button")
        
        print()
        print("=" * 70)
        print("  BROWSER WILL STAY OPEN FOR 10 MINUTES")
        print("  You can:")
        print("  - Check if post was published")
        print("  - Post manually if auto-post failed")
        print("  - Close browser when done")
        print("=" * 70)
        
        # Keep browser open for 10 minutes
        for i in range(600):
            time.sleep(1)
            if i % 60 == 0:
                mins = (600 - i) // 60
                print(f"  Browser closes in {mins} minutes...")
        
        browser.close()
        print("Browser closed.")
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
    print()
    print("Browser will stay open for manual posting...")
    time.sleep(600)
