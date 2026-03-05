"""
LinkedIn Auto Poster - Automatically posts to LinkedIn with approval workflow.

This tool:
1. Generates LinkedIn post content
2. Creates approval request file
3. When approved, uses browser automation to post automatically
4. Logs the action

Silver Tier Feature: Automated posting with human approval.
"""

import os
import sys
import time
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any

# Try to import playwright
try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Playwright not installed. Run: pip install playwright && playwright install")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class LinkedInAutoPoster:
    """
    Automated LinkedIn poster with approval workflow.
    
    Workflow:
    1. Generate post content
    2. Create approval request in Pending_Approval/
    3. Human moves file to Approved/
    4. This script detects and posts automatically
    5. Logs success/failure
    """

    def __init__(self, vault_path: str):
        """
        Initialize auto poster.

        Args:
            vault_path: Path to the Obsidian vault root
        """
        self.vault_path = Path(vault_path)
        self.pending_folder = self.vault_path / 'Pending_Approval'
        self.approved_folder = self.vault_path / 'Approved'
        self.done_folder = self.vault_path / 'Done'
        self.business_folder = self.vault_path / 'Business' / 'LinkedIn_Posts'
        
        # Session path for browser automation
        self.session_path = self.vault_path / '.linkedin_session'
        
        # Ensure folders exist
        for folder in [self.pending_folder, self.approved_folder, 
                       self.done_folder, self.business_folder]:
            folder.mkdir(parents=True, exist_ok=True)
        
        if not PLAYWRIGHT_AVAILABLE:
            logger.error('Playwright not available, auto-posting will not work')

    def generate_post(
        self,
        topic: str,
        key_points: list,
        tone: str = 'professional',
        include_hashtags: bool = True,
        call_to_action: Optional[str] = None
    ) -> str:
        """Generate a LinkedIn post."""
        
        emojis = {
            'professional': '🚀',
            'friendly': '👋',
            'enthusiastic': '🎉',
            'thought_leader': '💡',
            'casual': '✨'
        }
        
        emoji = emojis.get(tone, '🚀')
        
        lines = [f"{emoji} {topic}", ""]
        
        for point in key_points:
            lines.append(f"✓ {point}")
        
        lines.append("")
        
        if call_to_action:
            lines.append(f"👉 {call_to_action}")
        else:
            lines.append("💬 What are your thoughts? Share in the comments!")
        
        lines.append("")
        
        if include_hashtags:
            hashtags = self._generate_hashtags(topic)
            lines.append(hashtags)
        
        return "\n".join(lines)

    def _generate_hashtags(self, topic: str) -> str:
        """Generate relevant hashtags."""
        topic_lower = topic.lower()
        
        hashtag_map = {
            'business': '#Business #Entrepreneurship #Growth',
            'technology': '#Technology #Innovation #DigitalTransformation',
            'ai': '#AI #ArtificialIntelligence #MachineLearning #FutureOfWork',
            'software': '#Software #Development #Coding #Tech',
            'leadership': '#Leadership #Management #BusinessStrategy',
            'marketing': '#Marketing #DigitalMarketing #SocialMedia',
        }
        
        for keyword, tags in hashtag_map.items():
            if keyword in topic_lower:
                return tags
        
        return "#Business #Professional #Growth"

    def create_approval_request(
        self,
        post_content: str,
        title: str,
        scheduled_time: Optional[str] = None
    ) -> Path:
        """
        Create approval request for LinkedIn post.

        Args:
            post_content: The post content
            title: Post title
            scheduled_time: Optional scheduled time (ISO format)

        Returns:
            Path to approval file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_title = ''.join(c for c in title if c.isalnum() or c in '._- ')[:50]
        filename = f'LINKEDIN_POST_{timestamp}_{safe_title}.md'
        filepath = self.pending_folder / filename

        scheduled_text = f'\nscheduled_time: {scheduled_time}' if scheduled_time else ''
        
        content = f'''---
type: approval_request
action: linkedin_post
created: {datetime.now().isoformat()}{scheduled_text}
status: pending
title: {title}
---

# LinkedIn Post Approval Request

## Post Content

```
{post_content}
```

## To Approve and Auto-Post

1. **Review** the post content above
2. **Move** this file to /Approved folder
3. **Auto-poster will detect** and post automatically within 60 seconds
4. **Check** Dashboard.md for confirmation

## To Reject

Move this file to /Rejected folder with reason.

## To Schedule

Add "scheduled_time: YYYY-MM-DDTHH:MM" to frontmatter and move to Approved.

---

*Generated by LinkedIn Auto Poster - Requires Approval*
'''

        filepath.write_text(content, encoding='utf-8')
        logger.info(f'Created approval request: {filename}')
        
        return filepath

    def post_to_linkedin(self, post_content: str) -> bool:
        """
        Actually post to LinkedIn using browser automation.

        Args:
            post_content: The content to post

        Returns:
            True if successful
        """
        if not PLAYWRIGHT_AVAILABLE:
            logger.error('Playwright not available')
            return False

        try:
            with sync_playwright() as p:
                # Launch browser with saved session (non-headless for reliability)
                browser = p.chromium.launch_persistent_context(
                    str(self.session_path),
                    headless=False,  # Show browser for debugging
                    args=[
                        '--disable-gpu',
                        '--disable-dev-shm-usage',
                        '--no-sandbox',
                        '--disable-blink-features=AutomationControlled'
                    ]
                )

                page = browser.pages[0] if browser.pages else browser.new_page()

                try:
                    # Go to LinkedIn
                    page.goto('https://www.linkedin.com/feed', timeout=60000)
                    time.sleep(5)

                    # Wait for page to load - try multiple selectors
                    logger.info('Waiting for LinkedIn to load...')
                    
                    # Try waiting for various indicators
                    selectors = [
                        '[data-control-name="nav.home"]',
                        '.feed-shared-update-v2',
                        '[aria-label*="Me"]',
                        'button:has-text("Start a post")'
                    ]
                    
                    loaded = False
                    for selector in selectors:
                        try:
                            if page.query_selector(selector):
                                logger.info(f'Page loaded (found: {selector})')
                                loaded = True
                                break
                        except:
                            continue
                    
                    if not loaded:
                        logger.warning('Could not detect LinkedIn homepage, but continuing...')
                    
                    time.sleep(3)

                    # Click "Start a post" button
                    logger.info('Looking for Start a post button...')
                    
                    start_post_selectors = [
                        'button[aria-label*="Start a post"]',
                        'button[aria-label*="Create a post"]',
                        '[data-control-name="post-v2"]',
                        '.share-box-feed-entry__trigger',
                        'button:has-text("Start a post")',
                        'button:has-text("Create a post")'
                    ]
                    
                    start_post_button = None
                    for selector in start_post_selectors:
                        try:
                            start_post_button = page.query_selector(selector)
                            if start_post_button:
                                logger.info(f'Found Start a post with: {selector}')
                                break
                        except:
                            continue

                    if start_post_button:
                        start_post_button.click()
                        time.sleep(3)
                    else:
                        logger.error('Could not find Start a post button')
                        # Take screenshot for debugging
                        try:
                            page.screenshot(path='linkedin_error_start.png')
                            logger.info('Screenshot saved: linkedin_error_start.png')
                        except:
                            pass
                        browser.close()
                        return False

                    # Find the text editor and type the post
                    logger.info('Looking for text editor...')
                    
                    editor_selectors = [
                        '[role="textbox"][aria-label*="post"]',
                        '[role="textbox"][aria-label*="Post"]',
                        '[role="textbox"]',
                        '.editor-container textarea',
                        '[data-placeholder*="What do you want to share?"]',
                        'div[contenteditable="true"]'
                    ]
                    
                    editor = None
                    for selector in editor_selectors:
                        try:
                            editor = page.query_selector(selector)
                            if editor:
                                logger.info(f'Found editor with: {selector}')
                                break
                        except:
                            continue
                    
                    if editor:
                        logger.info('Typing post content...')
                        editor.fill(post_content)
                        time.sleep(2)
                    else:
                        logger.error('Could not find post editor')
                        try:
                            page.screenshot(path='linkedin_error_editor.png')
                        except:
                            pass
                        browser.close()
                        return False

                    # Click Post button
                    logger.info('Looking for Post button...')
                    
                    post_selectors = [
                        'button[aria-label*="Post"]',
                        'button[aria-label*="Submit"]',
                        'button:has-text("Post")',
                        'button:has-text("Submit")',
                        '.ml2 button'
                    ]
                    
                    post_button = None
                    for selector in post_selectors:
                        try:
                            post_button = page.query_selector(selector)
                            if post_button:
                                logger.info(f'Found Post button with: {selector}')
                                break
                        except:
                            continue
                    
                    if post_button:
                        logger.info('Clicking Post button...')
                        post_button.click()
                        time.sleep(5)
                        logger.info('Post submitted successfully!')
                        
                        # Take success screenshot
                        try:
                            page.screenshot(path='linkedin_success.png')
                        except:
                            pass
                    else:
                        logger.error('Could not find Post button')
                        try:
                            page.screenshot(path='linkedin_error_post.png')
                        except:
                            pass
                        browser.close()
                        return False

                    browser.close()
                    return True

                except Exception as e:
                    logger.error(f'Error during posting: {e}')
                    try:
                        page.screenshot(path='linkedin_error_exception.png')
                    except:
                        pass
                    browser.close()
                    return False

        except Exception as e:
            logger.error(f'Error posting to LinkedIn: {e}')
            return False

    def check_approved_posts(self) -> list:
        """Check for approved posts ready to publish."""
        approved = []
        
        for filepath in self.approved_folder.iterdir():
            if filepath.is_file() and filepath.suffix == '.md' and 'LINKEDIN_POST' in filepath.name:
                content = filepath.read_text(encoding='utf-8')
                
                # Check if already posted
                if '*Posted*' in content or '*Failed*' in content:
                    continue
                
                approved.append(filepath)
                logger.info(f'Found approved post ready: {filepath.name}')
        
        return approved

    def process_approved_post(self, filepath: Path) -> bool:
        """
        Process an approved post - extract content and post.

        Args:
            filepath: Path to approval file

        Returns:
            True if successful
        """
        content = filepath.read_text(encoding='utf-8')
        
        # Extract post content from code block
        import re
        code_match = re.search(r'```\n(.*?)\n```', content, re.DOTALL)
        
        if not code_match:
            logger.error(f'No post content found in {filepath.name}')
            return False
        
        post_content = code_match.group(1).strip()
        
        # Post to LinkedIn
        logger.info(f'Posting to LinkedIn: {post_content[:100]}...')
        success = self.post_to_linkedin(post_content)
        
        # Update the file with result
        if success:
            result_content = content + f'\n\n## Posted\n\n**Status**: ✅ Success\n**Posted at**: {datetime.now().isoformat()}\n'
            # Move to Done
            dest = self.done_folder / filepath.name
            dest.write_text(result_content, encoding='utf-8')
            filepath.unlink()
            logger.info(f'Post successful! File moved to Done.')
        else:
            result_content = content + f'\n\n## Failed\n\n**Status**: ❌ Failed\n**Time**: {datetime.now().isoformat()}\n**Error**: See logs\n'
            filepath.write_text(result_content, encoding='utf-8')
            logger.error(f'Post failed. File remains in Approved for retry.')
        
        return success

    def run_daemon(self, check_interval: int = 60):
        """
        Run as daemon, checking for approved posts.

        Args:
            check_interval: Seconds between checks (default: 60)
        """
        logger.info(f'Starting LinkedIn Auto Poster daemon')
        logger.info(f'Checking every {check_interval} seconds')
        
        try:
            while True:
                approved = self.check_approved_posts()
                
                for filepath in approved:
                    self.process_approved_post(filepath)
                
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            logger.info('LinkedIn Auto Poster stopped by user')


def main():
    """Main entry point."""
    import argparse
    import codecs
    
    # Fix Windows console encoding
    if sys.platform == 'win32':
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

    parser = argparse.ArgumentParser(description='LinkedIn Auto Poster')
    parser.add_argument('vault_path', nargs='?', default=None, help='Path to vault')
    parser.add_argument('--daemon', action='store_true', help='Run as daemon')
    parser.add_argument('--interval', type=int, default=60, help='Check interval')
    parser.add_argument('--generate', action='store_true', help='Generate sample post')

    args = parser.parse_args()

    vault_path = args.vault_path or os.environ.get('VAULT_PATH', str(Path(__file__).parent.parent))
    poster = LinkedInAutoPoster(vault_path)

    if args.generate:
        # Generate sample post
        post = poster.generate_post(
            topic="Exciting Business Update!",
            key_points=[
                "Just launched our new AI Employee system",
                "Automating 80% of routine business tasks",
                "Focus on what matters: strategy and growth"
            ],
            tone='enthusiastic',
            call_to_action='Want to learn how AI can transform your business? DM me!'
        )
        
        print("\nGenerated Post:")
        print("=" * 70)
        print(post)
        print("=" * 70)
        
        # Create approval request
        filepath = poster.create_approval_request(post, "AI Employee Launch")
        print(f"\n✅ Approval request created: {filepath}")
        print(f"   Move to /Approved to auto-post")
        
        return 0

    if args.daemon:
        print("Starting LinkedIn Auto Poster daemon...")
        print("Move approved posts to /Approved folder to auto-post")
        poster.run_daemon(args.interval)
    else:
        # Check once
        print("Checking for approved posts...")
        approved = poster.check_approved_posts()
        
        if approved:
            print(f"Found {len(approved)} post(s) ready to publish")
            for filepath in approved:
                success = poster.process_approved_post(filepath)
                print(f"  {'✅' if success else '❌'} {filepath.name}")
        else:
            print("No approved posts ready")
            print("\nTo create a post:")
            print("  python linkedin_auto_poster.py --generate")

    return 0


if __name__ == '__main__':
    sys.exit(main())
