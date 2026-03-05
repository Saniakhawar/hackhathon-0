"""
Gmail Watcher - Monitors Gmail for new important/unread emails.

This watcher polls the Gmail API for new emails and creates action files
in /Needs_Action for Claude Code to process.

Silver Tier Feature: Requires Google API credentials setup.
"""

import time
import logging
import os
import base64
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from email import message_from_bytes

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from base_watcher import BaseWatcher

# Configure logging
logger = logging.getLogger(__name__)

# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']


class GmailWatcher(BaseWatcher):
    """
    Watcher for Gmail inbox.

    Monitors for new unread/important emails and creates action files
    in /Needs_Action for Claude Code to process.
    """

    def __init__(
        self,
        vault_path: str,
        credentials_path: Optional[str] = None,
        token_path: Optional[str] = None,
        check_interval: int = 120
    ):
        """
        Initialize the Gmail watcher.

        Args:
            vault_path: Path to the Obsidian vault root
            credentials_path: Path to Google API credentials.json
            token_path: Path to store token.json (default: vault/.gmail_token.json)
            check_interval: Seconds between checks (default: 120)
        """
        super().__init__(vault_path, check_interval)

        self.vault_path = Path(vault_path)
        self.credentials_path = Path(credentials_path) if credentials_path else None
        self.token_path = Path(token_path) if token_path else self.vault_path / '.gmail_token.json'
        self.service: Optional[Any] = None
        self.processed_ids: set = set()

        # Load previously processed message IDs
        self._load_processed_ids()

        # Initialize Gmail service
        self._initialize_service()

    def _load_processed_ids(self):
        """Load previously processed message IDs from file."""
        ids_file = self.vault_path / '.gmail_processed.json'
        if ids_file.exists():
            try:
                import json
                data = json.loads(ids_file.read_text(encoding='utf-8'))
                self.processed_ids = set(data.get('processed_ids', []))
                logger.info(f'Loaded {len(self.processed_ids)} processed message IDs')
            except Exception as e:
                logger.error(f'Error loading processed IDs: {e}')
                self.processed_ids = set()

    def _save_processed_ids(self):
        """Save processed message IDs to file."""
        ids_file = self.vault_path / '.gmail_processed.json'
        try:
            import json
            # Keep only last 1000 IDs to prevent file growing indefinitely
            ids_list = list(self.processed_ids)[-1000:]
            ids_file.write_text(
                json.dumps({'processed_ids': ids_list, 'updated': datetime.now().isoformat()}),
                encoding='utf-8'
            )
        except Exception as e:
            logger.error(f'Error saving processed IDs: {e}')

    def _initialize_service(self):
        """Initialize Gmail API service with OAuth2 credentials."""
        try:
            creds = None

            # Load token if exists
            if self.token_path.exists():
                creds = Credentials.from_authorized_user_file(
                    self.token_path, SCOPES
                )

            # Refresh or obtain new credentials
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    # Need to authenticate
                    if not self.credentials_path:
                        # Try to find credentials in standard locations
                        possible_paths = [
                            Path(__file__).parent.parent.parent / 'credentials.json',  # Root directory
                            Path.home() / '.credentials' / 'credentials.json',
                            Path.cwd() / 'credentials.json',
                        ]
                        for path in possible_paths:
                            if path.exists():
                                self.credentials_path = path
                                logger.info(f'Found credentials at: {path}')
                                break

                    if not self.credentials_path:
                        logger.error('No credentials path provided')
                        logger.error('Set GMAIL_CREDENTIALS_PATH environment variable or place credentials.json in root directory')
                        return

                    if not self.credentials_path.exists():
                        logger.error(f'Credentials file not found: {self.credentials_path}')
                        logger.error('Download credentials.json from Google Cloud Console')
                        return

                    logger.info('Starting OAuth2 flow...')
                    logger.info(f'Please visit the URL below to authenticate:')
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_path, SCOPES
                    )
                    creds = flow.run_local_server(port=0, open_browser=False)

                    # Save token for future use
                    self.token_path.write_text(creds.to_json(), encoding='utf-8')
                    logger.info(f'Token saved to: {self.token_path}')

            # Build Gmail service
            self.service = build('gmail', 'v1', credentials=creds)
            logger.info('Gmail service initialized successfully')

        except Exception as e:
            logger.error(f'Error initializing Gmail service: {e}')
            self.service = None

    def get_item_id(self, item: Dict[str, Any]) -> str:
        """Get unique identifier for item (Gmail message ID)."""
        return item.get('message_id', '')

    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check for new unread/important emails.

        Returns:
            List of new email items to process
        """
        if not self.service:
            logger.warning('Gmail service not initialized')
            return []

        new_items = []

        try:
            # Query for unread, important messages
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread is:important',
                maxResults=10
            ).execute()

            messages = results.get('messages', [])

            for msg in messages:
                msg_id = msg['id']

                # Skip if already processed
                if msg_id in self.processed_ids:
                    continue

                # Get full message details
                message = self.service.users().messages().get(
                    userId='me',
                    id=msg_id,
                    format='full'
                ).execute()

                # Extract headers
                headers = message.get('payload', {}).get('headers', [])
                header_dict = {h['name']: h['value'] for h in headers}

                # Get email body
                body = self._extract_body(message)

                # Get attachments info
                attachments = self._get_attachments_info(message)

                item = {
                    'type': 'email',
                    'message_id': msg_id,
                    'thread_id': message.get('threadId', ''),
                    'from': header_dict.get('From', 'Unknown'),
                    'to': header_dict.get('To', ''),
                    'subject': header_dict.get('Subject', 'No Subject'),
                    'date': header_dict.get('Date', ''),
                    'received': datetime.now().isoformat(),
                    'body': body,
                    'attachments': attachments,
                    'priority': 'high' if 'importance' in header_dict else 'normal',
                    'labels': message.get('labelIds', []),
                }

                new_items.append(item)
                self.processed_ids.add(msg_id)

            # Save processed IDs
            if new_items:
                self._save_processed_ids()

        except HttpError as error:
            logger.error(f'Gmail API error: {error}')
            if error.resp.status == 401:
                logger.warning('Credentials expired, will re-authenticate on next run')
                self.service = None
        except Exception as e:
            logger.error(f'Error checking Gmail: {e}')

        return new_items

    def _extract_body(self, message: Dict[str, Any]) -> str:
        """Extract plain text body from Gmail message."""
        try:
            payload = message.get('payload', {})
            parts = payload.get('parts', [])

            # Try to find plain text part
            for part in parts:
                if part.get('mimeType') == 'text/plain':
                    data = part.get('body', {}).get('data', '')
                    if data:
                        return base64.urlsafe_b64decode(data).decode('utf-8')

            # Fallback to body if no parts
            body = payload.get('body', {}).get('data', '')
            if body:
                return base64.urlsafe_b64decode(body).decode('utf-8')

            # Try HTML if no plain text
            for part in parts:
                if part.get('mimeType') == 'text/html':
                    data = part.get('body', {}).get('data', '')
                    if data:
                        html = base64.urlsafe_b64decode(data).decode('utf-8')
                        # Simple HTML to text conversion
                        import re
                        return re.sub('<[^<]+?>', '', html)

            return '[No body content]'

        except Exception as e:
            logger.error(f'Error extracting body: {e}')
            return '[Error extracting body]'

    def _get_attachments_info(self, message: Dict[str, Any]) -> List[Dict[str, str]]:
        """Get information about email attachments."""
        attachments = []

        try:
            payload = message.get('payload', {})
            parts = payload.get('parts', [])

            for part in parts:
                if part.get('body', {}).get('attachmentId'):
                    attachments.append({
                        'filename': part.get('filename', 'unnamed'),
                        'mimeType': part.get('mimeType', 'application/octet-stream'),
                        'size': part.get('body', {}).get('attachmentSize', 0),
                        'attachment_id': part.get('body', {}).get('attachmentId', ''),
                    })
        except Exception as e:
            logger.error(f'Error getting attachments: {e}')

        return attachments

    def create_action_file(self, item: Dict[str, Any]) -> Optional[Path]:
        """
        Create a .md action file in Needs_Action folder.

        Args:
            item: The email item to process

        Returns:
            Path to created file, or None if creation failed
        """
        try:
            # Generate filename
            safe_subject = ''.join(
                c for c in item['subject']
                if c.isalnum() or c in '._- '
            ).strip()[:50]
            safe_from = item['from'].split('<')[-1].strip('>').replace('@', '_at_')
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'EMAIL_{timestamp}_{safe_from}_{safe_subject}.md'
            filepath = self.needs_action / filename

            # Format attachments
            attachments_text = ''
            if item['attachments']:
                attachments_text = '\n\n## Attachments\n\n'
                for att in item['attachments']:
                    attachments_text += f"- 📎 **{att['filename']}** ({self._format_size(att['size'])})\n"
                attachments_text += '\n*Note: Use MCP filesystem to download attachments*\n'

            # Format content
            content = f'''---
type: email
message_id: {item['message_id']}
thread_id: {item['thread_id']}
from: {item['from']}
to: {item['to']}
subject: {item['subject']}
received: {item['received']}
priority: {item['priority']}
status: pending
---

# Email: {item['subject']}

## Email Details

| Property | Value |
|----------|-------|
| **From** | {item['from']} |
| **To** | {item['to']} |
| **Date** | {item['date']} |
| **Priority** | {item['priority']} |
| **Labels** | {', '.join(item['labels'])} |
{attachments_text}
## Email Content

{item['body']}

## Suggested Actions

- [ ] Read and understand email content
- [ ] Check sender history in vault
- [ ] Draft reply (requires approval before sending)
- [ ] Forward to relevant party if needed
- [ ] Archive after processing

## Notes

*This email requires attention. Follow Company Handbook rules for email responses.*

---

*Generated by GmailWatcher*
'''

            # Write file
            filepath.write_text(content, encoding='utf-8')

            self.logger.info(f'Created action file for email: {item["subject"][:50]}')
            return filepath

        except Exception as e:
            logger.error(f'Error creating action file: {e}')
            return None

    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f'{size_bytes:.1f} {unit}'
            size_bytes /= 1024
        return f'{size_bytes:.1f} TB'

    def mark_as_read(self, message_id: str) -> bool:
        """
        Mark a Gmail message as read.

        Args:
            message_id: Gmail message ID

        Returns:
            True if successful
        """
        if not self.service:
            return False

        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            logger.info(f'Marked message {message_id} as read')
            return True
        except Exception as e:
            logger.error(f'Error marking message as read: {e}')
            return False

    def run(self):
        """Run the watcher with periodic checks."""
        self.running = True
        self.logger.info(f'Starting GmailWatcher')
        self.logger.info(f'Check interval: {self.check_interval}s')

        if not self.service:
            self.logger.error('Gmail service not initialized, cannot start watcher')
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
            self.logger.info('GmailWatcher stopped by user')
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

    # Get credentials path from environment or argument
    credentials_path = os.environ.get('GMAIL_CREDENTIALS_PATH')
    if len(sys.argv) > 2:
        credentials_path = sys.argv[2]

    if not credentials_path:
        print('❌ Error: GMAIL_CREDENTIALS_PATH not set')
        print('')
        print('Setup Instructions:')
        print('1. Go to https://console.cloud.google.com/')
        print('2. Create a new project or select existing')
        print('3. Enable Gmail API')
        print('4. Create OAuth 2.0 credentials (Desktop app)')
        print('5. Download credentials.json')
        print('6. Set environment variable:')
        print('   set GMAIL_CREDENTIALS_PATH=C:\\path\\to\\credentials.json')
        print('')
        sys.exit(1)

    # Create and run watcher
    watcher = GmailWatcher(
        vault_path=vault_path,
        credentials_path=credentials_path,
        check_interval=120
    )

    if not watcher.service:
        print('[ERROR] Failed to initialize Gmail service')
        print('Check credentials and try again')
        sys.exit(1)

    print('[OK] GmailWatcher starting...')
    print('[INFO] Monitoring Gmail inbox')
    print(f'[INFO] Action files: {watcher.needs_action}')
    print(f'[INFO] Check interval: {watcher.check_interval}s')
    print('\nPress Ctrl+C to stop\n')

    watcher.run()


if __name__ == '__main__':
    main()
