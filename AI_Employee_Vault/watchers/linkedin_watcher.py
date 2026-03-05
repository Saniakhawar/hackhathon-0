"""
LinkedIn Watcher - Monitors LinkedIn for notifications, messages, and opportunities.

This watcher uses Playwright to automate LinkedIn Web and detect
notifications, messages, and job opportunities that require attention.

Silver Tier Feature: Monitor LinkedIn for business opportunities and engagement.

WARNING: Be aware of LinkedIn's Terms of Service when using automation.
"""

import time
import logging
import json
import re
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

from base_watcher import BaseWatcher

# Configure logging
logger = logging.getLogger(__name__)

# Try to import playwright
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    logger.warning('Playwright not installed. Run: pip install playwright && playwright install')


class LinkedInWatcher(BaseWatcher):
    """
    Watcher for LinkedIn.

    Monitors LinkedIn for notifications, messages, and opportunities
    and creates action files in /Needs_Action for Claude Code to process.
    """

    def __init__(
        self,
        vault_path: str,
        session_path: Optional[str] = None,
        check_interval: int = 300,  # 5 minutes for LinkedIn
        keywords: Optional[List[str]] = None
    ):
        """
        Initialize the LinkedIn watcher.

        Args:
            vault_path: Path to the Obsidian vault root
            session_path: Path to store browser session data
            check_interval: Seconds between checks (default: 300)
            keywords: List of keywords to trigger action
        """
        super().__init__(vault_path, check_interval)

        self.vault_path = Path(vault_path)
        self.session_path = Path(session_path) if session_path else self.vault_path / '.linkedin_session'
        self.keywords = keywords or [
            'message', 'connection', 'job', 'opportunity', 'hiring',
            'interview', 'position', 'role', 'congratulations', 'recommendation',
            'endorsement', 'comment', 'like', 'post', 'sales', 'lead', 'client'
        ]
        
        # Business opportunity keywords (high priority)
        self.business_keywords = [
            'interested in your services', 'project', 'contract', 'freelance',
            'consulting', 'partnership', 'collaboration', 'budget', 'rate',
            'proposal', 'quote', 'business opportunity', 'potential client'
        ]

        # Load previously processed item IDs
        self.processed_ids: set = set()
        self._load_processed_ids()

        # Ensure session path exists
        self.session_path.mkdir(parents=True, exist_ok=True)

        if not PLAYWRIGHT_AVAILABLE:
            logger.error('Playwright not available. Install with: pip install playwright')

    def _is_session_valid(self) -> bool:
        """Check if saved session exists and is likely valid."""
        if not self.session_path.exists():
            return False
        # Check if session has cookies (indicating previous login)
        cookies_file = self.session_path / 'Default' / 'Cookies'
        return cookies_file.exists()

    def _load_processed_ids(self):
        """Load previously processed item IDs from file."""
        ids_file = self.vault_path / '.linkedin_processed.json'
        if ids_file.exists():
            try:
                data = json.loads(ids_file.read_text(encoding='utf-8'))
                self.processed_ids = set(data.get('processed_ids', []))
                logger.info(f'Loaded {len(self.processed_ids)} processed item IDs')
            except Exception as e:
                logger.error(f'Error loading processed IDs: {e}')
                self.processed_ids = set()

    def _save_processed_ids(self):
        """Save processed item IDs to file."""
        ids_file = self.vault_path / '.linkedin_processed.json'
        try:
            # Keep only last 500 IDs to prevent file growing indefinitely
            ids_list = list(self.processed_ids)[-500:]
            ids_file.write_text(
                json.dumps({'processed_ids': ids_list, 'updated': datetime.now().isoformat()}),
                encoding='utf-8'
            )
        except Exception as e:
            logger.error(f'Error saving processed IDs: {e}')

    def get_item_id(self, item: Dict[str, Any]) -> str:
        """Get unique identifier for item (LinkedIn notification ID)."""
        return item.get('item_id', '')

    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check for new LinkedIn notifications and messages.

        Returns:
            List of new items to process
        """
        if not PLAYWRIGHT_AVAILABLE:
            return []

        new_items = []

        try:
            with sync_playwright() as p:
                # Launch browser with persistent context
                # Headless=False for first run to allow login
                headless_mode = self._is_session_valid()
                
                browser = p.chromium.launch_persistent_context(
                    str(self.session_path),
                    headless=headless_mode,  # Non-headless for first login
                    args=[
                        '--disable-gpu',
                        '--disable-dev-shm-usage',
                        '--disable-setuid-sandbox',
                        '--no-sandbox',
                        '--disable-blink-features=AutomationControlled'
                    ]
                )

                page = browser.pages[0] if browser.pages else browser.new_page()

                try:
                    # Navigate to LinkedIn
                    page.goto('https://www.linkedin.com', timeout=60000)

                    # Wait for page to load
                    try:
                        page.wait_for_selector('[data-control-name="nav.home"]', timeout=30000)
                    except PlaywrightTimeout:
                        logger.warning('LinkedIn not loaded properly, may need login')
                        browser.close()
                        return []

                    # Small delay for content to load
                    time.sleep(5)

                    # Check for notifications
                    notifications = self._check_notifications(page)
                    messages = self._check_messages(page)
                    job_opportunities = self._check_job_opportunities(page)

                    # Process notifications
                    for notif in notifications:
                        if notif['item_id'] not in self.processed_ids:
                            new_items.append(notif)
                            self.processed_ids.add(notif['item_id'])
                            logger.info(f'Found LinkedIn notification: {notif["type"]}')

                    # Process messages
                    for msg in messages:
                        if msg['item_id'] not in self.processed_ids:
                            new_items.append(msg)
                            self.processed_ids.add(msg['item_id'])
                            logger.info(f'Found LinkedIn message from: {msg["sender"]}')

                    # Process job opportunities
                    for job in job_opportunities:
                        if job['item_id'] not in self.processed_ids:
                            new_items.append(job)
                            self.processed_ids.add(job['item_id'])
                            logger.info(f'Found job opportunity: {job["title"]}')

                    # Save processed IDs
                    if new_items:
                        self._save_processed_ids()

                except Exception as e:
                    logger.error(f'Error in LinkedIn automation: {e}')
                finally:
                    browser.close()

        except Exception as e:
            logger.error(f'Error running LinkedIn watcher: {e}')

        return new_items

    def _check_notifications(self, page) -> List[Dict[str, Any]]:
        """Check for new notifications."""
        notifications = []

        try:
            # Try to find notifications bell
            notif_button = page.query_selector('[data-control-name="notifications"]')
            if notif_button:
                # Check for unread indicator
                unread_badge = notif_button.query_selector('[aria-label*="unread"]')
                if unread_badge:
                    # Extract count if available
                    count_text = unread_badge.inner_text()
                    count = int(re.search(r'\d+', count_text).group()) if re.search(r'\d+', count_text) else 1

                    notifications.append({
                        'type': 'notifications',
                        'item_id': f'notif_{datetime.now().strftime("%Y%m%d_%H%M")}',
                        'count': count,
                        'received': datetime.now().isoformat(),
                        'priority': 'normal' if count < 5 else 'high',
                    })
        except Exception as e:
            logger.error(f'Error checking notifications: {e}')

        return notifications

    def _check_messages(self, page) -> List[Dict[str, Any]]:
        """Check for new messages."""
        messages = []

        try:
            # Try to find messaging icon
            messaging_button = page.query_selector('[data-control-name="nav.messaging"]')
            if messaging_button:
                # Check for unread indicator
                unread_badge = messaging_button.query_selector('[aria-label*="unread"]')
                if unread_badge:
                    count_text = unread_badge.inner_text()
                    count = int(re.search(r'\d+', count_text).group()) if re.search(r'\d+', count_text) else 1

                    messages.append({
                        'type': 'messages',
                        'item_id': f'msg_{datetime.now().strftime("%Y%m%d_%H%M")}',
                        'count': count,
                        'received': datetime.now().isoformat(),
                        'priority': 'high',  # Messages are usually important
                        'sender': 'Multiple' if count > 1 else 'Unknown',
                    })
        except Exception as e:
            logger.error(f'Error checking messages: {e}')

        return messages

    def _check_job_opportunities(self, page) -> List[Dict[str, Any]]:
        """Check for job opportunities in feed."""
        opportunities = []

        try:
            # Look for job posts in feed
            job_posts = page.query_selector_all('[data-control-name="job_feed_card"]')
            
            for post in job_posts[:3]:  # Check top 3 job posts
                try:
                    title_elem = post.query_selector('[data-control-name="job_feed_card_title"]')
                    company_elem = post.query_selector('[data-control-name="job_feed_card_company"]')
                    
                    if title_elem and company_elem:
                        title = title_elem.inner_text()
                        company = company_elem.inner_text()
                        
                        # Generate unique ID
                        job_id = f'job_{company.replace(" ", "_")}_{datetime.now().strftime("%Y%m%d")}'
                        
                        if job_id not in self.processed_ids:
                            opportunities.append({
                                'type': 'job_opportunity',
                                'item_id': job_id,
                                'title': title,
                                'company': company,
                                'received': datetime.now().isoformat(),
                                'priority': 'normal',
                            })
                except Exception:
                    continue
        except Exception as e:
            logger.error(f'Error checking job opportunities: {e}')

        return opportunities

    def create_action_file(self, item: Dict[str, Any]) -> Optional[Path]:
        """
        Create a .md action file in Needs_Action folder.

        Args:
            item: The LinkedIn item to process

        Returns:
            Path to created file, or None if creation failed
        """
        try:
            # Generate filename based on type
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            item_type = item.get('type', 'unknown')
            
            if item_type == 'notifications':
                filename = f'LINKEDIN_NOTIF_{timestamp}.md'
            elif item_type == 'messages':
                filename = f'LINKEDIN_MSG_{timestamp}.md'
            elif item_type == 'job_opportunity':
                filename = f'LINKEDIN_JOB_{timestamp}.md'
            else:
                filename = f'LINKEDIN_{timestamp}.md'
                
            filepath = self.needs_action / filename

            # Format content based on type
            if item_type == 'notifications':
                content = self._format_notification_content(item)
            elif item_type == 'messages':
                content = self._format_message_content(item)
            elif item_type == 'job_opportunity':
                content = self._format_job_content(item)
            else:
                content = self._format_generic_content(item)

            # Write file
            filepath.write_text(content, encoding='utf-8')

            self.logger.info(f'Created action file for LinkedIn {item_type}')
            return filepath

        except Exception as e:
            logger.error(f'Error creating action file: {e}')
            return None

    def _format_notification_content(self, item: Dict[str, Any]) -> str:
        """Format notification item as markdown."""
        return f'''---
type: linkedin_notifications
item_id: {item['item_id']}
received: {item['received']}
priority: {item['priority']}
status: pending
count: {item['count']}
---

# LinkedIn Notifications

## Summary

You have **{item['count']}** new notification(s) on LinkedIn.

## Priority Level

{'🔴 High Priority' if item['priority'] == 'high' else '🟡 Normal Priority'}

## Suggested Actions

- [ ] Review LinkedIn notifications
- [ ] Respond to connection requests
- [ ] Engage with relevant posts (likes, comments)
- [ ] Check for business opportunities
- [ ] Archive after processing

## Response Guidelines

*Follow Company Handbook rules for LinkedIn engagement:*
- Respond to connection requests within 48 hours
- Engage with industry-relevant content
- Look for business opportunities and leads
- Maintain professional presence

---

*Generated by LinkedInWatcher*
'''

    def _format_message_content(self, item: Dict[str, Any]) -> str:
        """Format message item as markdown."""
        return f'''---
type: linkedin_messages
item_id: {item['item_id']}
received: {item['received']}
priority: {item['priority']}
status: pending
count: {item['count']}
sender: {item.get('sender', 'Unknown')}
---

# LinkedIn Messages

## Summary

You have **{item['count']}** new message(s) on LinkedIn.

**From:** {item.get('sender', 'Unknown')}

## Priority Level

🔴 High Priority - Messages require timely response

## Suggested Actions

- [ ] Read LinkedIn messages
- [ ] Identify business opportunities
- [ ] Draft professional responses
- [ ] Follow up on leads or inquiries
- [ ] Archive after processing

## Response Guidelines

*Follow Company Handbook rules for LinkedIn messages:*
- Respond within 24 hours for business inquiries
- Be professional and courteous
- Look for potential clients or partnerships
- Escalate urgent business opportunities

---

*Generated by LinkedInWatcher*
'''

    def _format_job_content(self, item: Dict[str, Any]) -> str:
        """Format job opportunity as markdown."""
        return f'''---
type: linkedin_job_opportunity
item_id: {item['item_id']}
received: {item['received']}
priority: {item['priority']}
status: pending
title: {item['title']}
company: {item['company']}
---

# LinkedIn Job Opportunity

## Position Details

| Property | Value |
|----------|-------|
| **Title** | {item['title']} |
| **Company** | {item['company']} |
| **Received** | {item['received']} |

## Suggested Actions

- [ ] Review job description
- [ ] Assess fit with skills and goals
- [ ] Check company background
- [ ] Consider application or networking
- [ ] Archive after processing

## Notes

*This job opportunity was detected automatically. Review and decide if worth pursuing.*

---

*Generated by LinkedInWatcher*
'''

    def _format_generic_content(self, item: Dict[str, Any]) -> str:
        """Format generic LinkedIn item as markdown."""
        return f'''---
type: linkedin_{item.get('type', 'unknown')}
item_id: {item['item_id']}
received: {item['received']}
priority: {item.get('priority', 'normal')}
status: pending
---

# LinkedIn Activity

## Details

| Property | Value |
|----------|-------|
| **Type** | {item.get('type', 'Unknown')} |
| **Received** | {item['received']} |
| **Priority** | {item.get('priority', 'normal')} |

## Suggested Actions

- [ ] Review LinkedIn activity
- [ ] Take appropriate action
- [ ] Archive after processing

---

*Generated by LinkedInWatcher*
'''

    def run(self):
        """Run the watcher with periodic checks."""
        self.running = True
        self.logger.info(f'Starting LinkedInWatcher')
        self.logger.info(f'Session path: {self.session_path}')
        self.logger.info(f'Keywords: {self.keywords}')
        self.logger.info(f'Check interval: {self.check_interval}s')

        if not PLAYWRIGHT_AVAILABLE:
            self.logger.error('Playwright not available, cannot start watcher')
            return

        try:
            while self.running:
                try:
                    items = self.check_for_updates()
                    for item in items:
                        self.create_action_file(item)
                except Exception as e:
                    self.logger.error(f'Error in check cycle: {e}')

                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            self.logger.info('LinkedInWatcher stopped by user')
        finally:
            self.running = False


def main():
    """Main entry point for running the watcher."""
    import sys

    # Get vault path from argument or use default
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        vault_path = str(Path(__file__).parent.parent)

    # Get session path from argument or use default
    session_path = None
    if len(sys.argv) > 2:
        session_path = sys.argv[2]

    # Create and run watcher
    watcher = LinkedInWatcher(
        vault_path=vault_path,
        session_path=session_path,
        check_interval=300
    )

    print(f'👁️  LinkedInWatcher starting...')
    print(f'💼 Monitoring LinkedIn')
    print(f'📝 Action files: {watcher.needs_action}')
    print(f'🔑 Keywords: {", ".join(watcher.keywords)}')
    print(f'⏱️  Check interval: {watcher.check_interval}s (5 minutes)')
    print(f'\n📱 First time setup:')
    print(f'   1. Run watcher once')
    print(f'   2. Log in to LinkedIn when browser opens')
    print(f'   3. Session will be saved for future runs')
    print(f'\nPress Ctrl+C to stop\n')

    watcher.run()


if __name__ == '__main__':
    main()
