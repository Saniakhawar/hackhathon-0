"""
WhatsApp Watcher - Monitors WhatsApp Web for new messages.

This watcher uses Playwright to automate WhatsApp Web and detect
new messages containing keywords that require attention.

Silver Tier Feature: Requires WhatsApp Web session setup.

WARNING: Be aware of WhatsApp's Terms of Service when using automation.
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


class WhatsAppWatcher(BaseWatcher):
    """
    Watcher for WhatsApp Web.

    Monitors WhatsApp Web for new messages containing keywords
    and creates action files in /Needs_Action for Claude Code to process.
    """

    def __init__(
        self,
        vault_path: str,
        session_path: Optional[str] = None,
        check_interval: int = 60,
        keywords: Optional[List[str]] = None
    ):
        """
        Initialize the WhatsApp watcher.

        Args:
            vault_path: Path to the Obsidian vault root
            session_path: Path to store browser session data
            check_interval: Seconds between checks (default: 60)
            keywords: List of keywords to trigger action (default: urgent keywords)
        """
        super().__init__(vault_path, check_interval)

        self.vault_path = Path(vault_path)
        self.session_path = Path(session_path) if session_path else self.vault_path / '.whatsapp_session'
        self.keywords = keywords or [
            'urgent', 'asap', 'invoice', 'payment', 'help',
            'meeting', 'deadline', 'important', 'call', 'emergency'
        ]

        # Load previously processed message IDs
        self.processed_ids: set = set()
        self._load_processed_ids()

        # Ensure session path exists
        self.session_path.mkdir(parents=True, exist_ok=True)

        if not PLAYWRIGHT_AVAILABLE:
            logger.error('Playwright not available. Install with: pip install playwright')

    def _load_processed_ids(self):
        """Load previously processed message IDs from file."""
        ids_file = self.vault_path / '.whatsapp_processed.json'
        if ids_file.exists():
            try:
                data = json.loads(ids_file.read_text(encoding='utf-8'))
                self.processed_ids = set(data.get('processed_ids', []))
                logger.info(f'Loaded {len(self.processed_ids)} processed message IDs')
            except Exception as e:
                logger.error(f'Error loading processed IDs: {e}')
                self.processed_ids = set()

    def _save_processed_ids(self):
        """Save processed message IDs to file."""
        ids_file = self.vault_path / '.whatsapp_processed.json'
        try:
            # Keep only last 1000 IDs to prevent file growing indefinitely
            ids_list = list(self.processed_ids)[-1000:]
            ids_file.write_text(
                json.dumps({'processed_ids': ids_list, 'updated': datetime.now().isoformat()}),
                encoding='utf-8'
            )
        except Exception as e:
            logger.error(f'Error saving processed IDs: {e}')

    def get_item_id(self, item: Dict[str, Any]) -> str:
        """Get unique identifier for item (WhatsApp message ID)."""
        return item.get('message_id', '')

    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check for new WhatsApp messages containing keywords.

        Returns:
            List of new message items to process
        """
        if not PLAYWRIGHT_AVAILABLE:
            return []

        new_items = []

        try:
            with sync_playwright() as p:
                # Launch browser with persistent context
                browser = p.chromium.launch_persistent_context(
                    str(self.session_path),
                    headless=True,
                    args=[
                        '--disable-gpu',
                        '--disable-dev-shm-usage',
                        '--disable-setuid-sandbox',
                        '--no-sandbox'
                    ]
                )

                page = browser.pages[0] if browser.pages else browser.new_page()

                try:
                    # Navigate to WhatsApp Web
                    page.goto('https://web.whatsapp.com', timeout=60000)

                    # Wait for chat list to load (with timeout)
                    try:
                        page.wait_for_selector('[data-testid="chat-list"]', timeout=30000)
                    except PlaywrightTimeout:
                        logger.warning('WhatsApp Web not loaded properly, may need QR scan')
                        browser.close()
                        return []

                    # Small delay for content to load
                    time.sleep(3)

                    # Find all chat elements with unread indicators
                    unread_chats = page.query_selector_all('[aria-label*="unread"]')

                    logger.info(f'Found {len(unread_chats)} unread chat(s)')

                    for chat in unread_chats:
                        try:
                            # Get chat name
                            chat_name_elem = chat.query_selector('[dir="auto"]')
                            chat_name = chat_name_elem.inner_text() if chat_name_elem else 'Unknown'

                            # Get message preview
                            message_elem = chat.query_selector('span[title*=" "]')
                            if not message_elem:
                                message_elem = chat.query_selector('[dir="auto"]:last-child')
                            
                            message_text = message_elem.inner_text() if message_elem else ''
                            message_text_lower = message_text.lower()

                            # Check if message contains keywords
                            matched_keywords = [
                                kw for kw in self.keywords
                                if kw.lower() in message_text_lower
                            ]

                            if matched_keywords:
                                # Get timestamp if available
                                timestamp_elem = chat.query_selector('span[title]')
                                timestamp = timestamp_elem.get_attribute('title') if timestamp_elem else ''

                                # Generate unique ID
                                msg_id = f"{chat_name}_{timestamp}_{datetime.now().strftime('%Y%m%d')}"

                                if msg_id not in self.processed_ids:
                                    item = {
                                        'type': 'whatsapp',
                                        'message_id': msg_id,
                                        'chat_name': chat_name,
                                        'message_text': message_text,
                                        'matched_keywords': matched_keywords,
                                        'timestamp': timestamp,
                                        'received': datetime.now().isoformat(),
                                        'priority': 'high' if 'urgent' in matched_keywords or 'asap' in matched_keywords else 'normal',
                                    }
                                    new_items.append(item)
                                    self.processed_ids.add(msg_id)
                                    logger.info(f'Found matching message from {chat_name}')

                        except Exception as e:
                            logger.error(f'Error processing chat: {e}')
                            continue

                    # Save processed IDs
                    if new_items:
                        self._save_processed_ids()

                except Exception as e:
                    logger.error(f'Error in WhatsApp Web automation: {e}')
                finally:
                    browser.close()

        except Exception as e:
            logger.error(f'Error running WhatsApp watcher: {e}')

        return new_items

    def create_action_file(self, item: Dict[str, Any]) -> Optional[Path]:
        """
        Create a .md action file in Needs_Action folder.

        Args:
            item: The WhatsApp message item to process

        Returns:
            Path to created file, or None if creation failed
        """
        try:
            # Generate filename
            safe_name = ''.join(
                c for c in item['chat_name']
                if c.isalnum() or c in '._- '
            ).strip()[:30]
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'WHATSAPP_{timestamp}_{safe_name}.md'
            filepath = self.needs_action / filename

            # Format matched keywords
            keywords_str = ', '.join(f'`{kw}`' for kw in item['matched_keywords'])

            # Format content
            content = f'''---
type: whatsapp
message_id: {item['message_id']}
chat_name: {item['chat_name']}
received: {item['received']}
priority: {item['priority']}
status: pending
---

# WhatsApp Message: {item['chat_name']}

## Message Details

| Property | Value |
|----------|-------|
| **From** | {item['chat_name']} |
| **Received** | {item['received']} |
| **Priority** | {item['priority']} |
| **Matched Keywords** | {keywords_str} |

## Message Content

> {item['message_text']}

## Suggested Actions

- [ ] Read and understand message
- [ ] Check contact history in vault
- [ ] Draft reply (requires approval before sending)
- [ ] Take action if urgent (invoice, payment, etc.)
- [ ] Archive after processing

## Response Guidelines

*Follow Company Handbook rules for WhatsApp responses:*
- Be polite and professional
- Respond to urgent matters within 24 hours
- Escalate payment/invoice issues to human approval

---

*Generated by WhatsAppWatcher*
'''

            # Write file
            filepath.write_text(content, encoding='utf-8')

            self.logger.info(f'Created action file for WhatsApp from {item["chat_name"]}')
            return filepath

        except Exception as e:
            logger.error(f'Error creating action file: {e}')
            return None

    def run(self):
        """Run the watcher with periodic checks."""
        self.running = True
        self.logger.info(f'Starting WhatsAppWatcher')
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
            self.logger.info('WhatsAppWatcher stopped by user')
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
    watcher = WhatsAppWatcher(
        vault_path=vault_path,
        session_path=session_path,
        check_interval=60
    )

    print(f'👁️  WhatsAppWatcher starting...')
    print(f'💬 Monitoring WhatsApp Web')
    print(f'📝 Action files: {watcher.needs_action}')
    print(f'🔑 Keywords: {", ".join(watcher.keywords)}')
    print(f'⏱️  Check interval: {watcher.check_interval}s')
    print(f'\n📱 First time setup:')
    print(f'   1. Run watcher once')
    print(f'   2. Scan QR code with WhatsApp mobile app')
    print(f'   3. Session will be saved for future runs')
    print(f'\nPress Ctrl+C to stop\n')

    watcher.run()


if __name__ == '__main__':
    main()
