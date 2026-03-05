"""
Email MCP Server - Model Context Protocol server for sending emails.

This MCP server provides tools for:
- Sending emails via Gmail API
- Creating draft emails
- Searching emails
- Managing email templates

Silver Tier Feature: Human-in-the-loop approval for sending emails.
"""

import os
import sys
import json
import logging
import base64
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# Try to import MCP
try:
    from mcp.server.fastmcp import FastMCP
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False
    print("MCP not installed. Install with: pip install mcp")

# Try to import Google API
try:
    from google.oauth2.credentials import Credentials
    from google.oauth2 import client_secrets_flow
    from google.auth.transport.requests import Request
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    GMAIL_AVAILABLE = True
except ImportError:
    GMAIL_AVAILABLE = False
    print("Google API not installed. Install with: pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Gmail API scope
SCOPES = ['https://www.googleapis.com/auth/gmail.send', 'https://www.googleapis.com/auth/gmail.readonly']

# Initialize MCP server
if MCP_AVAILABLE:
    mcp = FastMCP("Email")
else:
    mcp = None


class EmailManager:
    """
    Manager for email operations.

    Handles authentication and sending emails via Gmail.
    """

    def __init__(
        self,
        credentials_path: Optional[str] = None,
        token_path: Optional[str] = None
    ):
        """
        Initialize Email manager.

        Args:
            credentials_path: Path to Google API credentials.json
            token_path: Path to store token.json
        """
        self.vault_path = Path(os.environ.get('VAULT_PATH', Path.home()))
        self.credentials_path = Path(credentials_path) if credentials_path else None
        self.token_path = Path(token_path) if token_path else self.vault_path / '.gmail_token.json'
        self.service: Optional[Any] = None

        # Auto-find credentials
        if not self.credentials_path:
            possible_paths = [
                Path.home() / '.credentials' / 'gmail_credentials.json',
                self.vault_path / 'credentials' / 'gmail_credentials.json',
                Path('gmail_credentials.json'),
            ]
            for path in possible_paths:
                if path.exists():
                    self.credentials_path = path
                    logger.info(f'Found credentials at: {path}')
                    break

        # Initialize service
        self._initialize_service()

    def _initialize_service(self):
        """Initialize Gmail API service."""
        if not GMAIL_AVAILABLE:
            logger.warning('Google API not available, using mock mode')
            return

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
                        logger.error('No credentials path provided')
                        logger.error('Set GMAIL_CREDENTIALS_PATH or place credentials in standard locations')
                        return

                    if not self.credentials_path.exists():
                        logger.error(f'Credentials file not found: {self.credentials_path}')
                        logger.error('Download credentials.json from Google Cloud Console')
                        return

                    logger.info('Starting OAuth2 flow for email...')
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

    def send_email(
        self,
        to: str,
        subject: str,
        body: str,
        cc: Optional[str] = None,
        bcc: Optional[str] = None,
        attachment_paths: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Send an email.

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body (plain text or HTML)
            cc: CC recipients (comma-separated)
            bcc: BCC recipients (comma-separated)
            attachment_paths: List of file paths to attach

        Returns:
            Send result dict
        """
        if not self.service:
            # Mock mode for testing
            logger.info(f'[MOCK] Would send email to {to}')
            return {
                'success': True,
                'mock': True,
                'to': to,
                'subject': subject,
                'message_id': f'mock_{datetime.now().strftime("%Y%m%d%H%M%S")}'
            }

        try:
            # Create message
            message = MIMEMultipart()
            message['to'] = to
            message['subject'] = subject

            if cc:
                message['cc'] = cc
            if bcc:
                message['bcc'] = bcc

            # Add body
            message.attach(MIMEText(body, 'html' if '<' in body else 'plain'))

            # Add attachments
            if attachment_paths:
                for path in attachment_paths:
                    self._attach_file(message, path)

            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')

            # Send
            sent_message = self.service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()

            logger.info(f'Email sent to {to}, message ID: {sent_message["id"]}')

            return {
                'success': True,
                'message_id': sent_message['id'],
                'thread_id': sent_message.get('threadId', ''),
                'to': to,
                'subject': subject
            }

        except Exception as e:
            logger.error(f'Error sending email: {e}')
            return {
                'success': False,
                'error': str(e)
            }

    def _attach_file(self, message: MIMEMultipart, file_path: str):
        """Attach a file to the message."""
        try:
            with open(file_path, 'rb') as f:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(f.read())

            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename="{Path(file_path).name}"'
            )
            message.attach(part)
            logger.info(f'Attached file: {file_path}')

        except Exception as e:
            logger.error(f'Error attaching file {file_path}: {e}')
            raise

    def create_draft(
        self,
        to: str,
        subject: str,
        body: str,
        cc: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a draft email.

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body
            cc: CC recipients

        Returns:
            Draft result dict
        """
        if not self.service:
            return {
                'success': True,
                'mock': True,
                'draft_id': f'mock_draft_{datetime.now().strftime("%Y%m%d%H%M%S")}'
            }

        try:
            # Create message
            message = MIMEMultipart()
            message['to'] = to
            message['subject'] = subject
            if cc:
                message['cc'] = cc

            message.attach(MIMEText(body, 'plain'))

            # Encode
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')

            # Create draft
            draft = self.service.users().drafts().create(
                userId='me',
                body={'message': {'raw': raw_message}}
            ).execute()

            logger.info(f'Draft created: {draft["id"]}')

            return {
                'success': True,
                'draft_id': draft['id'],
                'message_id': draft['message']['id']
            }

        except Exception as e:
            logger.error(f'Error creating draft: {e}')
            return {
                'success': False,
                'error': str(e)
            }

    def search_emails(
        self,
        query: str,
        max_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search emails.

        Args:
            query: Gmail search query
            max_results: Maximum results to return

        Returns:
            List of email summaries
        """
        if not self.service:
            return []

        try:
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=max_results
            ).execute()

            messages = results.get('messages', [])
            emails = []

            for msg in messages:
                detail = self.service.users().messages().get(
                    userId='me',
                    id=msg['id'],
                    format='metadata',
                    metadataHeaders=['From', 'To', 'Subject', 'Date']
                ).execute()

                headers = {h['name']: h['value'] for h in detail['payload']['headers']}
                emails.append({
                    'id': msg['id'],
                    'from': headers.get('From', ''),
                    'to': headers.get('To', ''),
                    'subject': headers.get('Subject', ''),
                    'date': headers.get('Date', ''),
                    'snippet': detail.get('snippet', '')
                })

            return emails

        except Exception as e:
            logger.error(f'Error searching emails: {e}')
            return []


# MCP Tools

if MCP_AVAILABLE:

    @mcp.tool()
    def email_send(
        to: str,
        subject: str,
        body: str,
        cc: Optional[str] = None,
        attachment_paths: Optional[List[str]] = None
    ) -> str:
        """
        Send an email (requires approval via file-based workflow).

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body (can include HTML)
            cc: CC recipients (comma-separated)
            attachment_paths: List of file paths to attach

        Returns:
            Result message
        """
        logger.info(f'Creating email approval request for: {to}')

        manager = EmailManager()

        # Always create approval request for Silver Tier
        vault_path = manager.vault_path
        approval_folder = vault_path / 'Pending_Approval'
        approval_folder.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_subject = ''.join(c for c in subject if c.isalnum() or c in '._- ')[:50]
        filename = f'EMAIL_SEND_{timestamp}_{safe_subject}.md'
        filepath = approval_folder / filename

        # Format attachments
        attachments_text = ''
        if attachment_paths:
            attachments_text = '\n\n## Attachments\n\n'
            for path in attachment_paths:
                attachments_text += f'- 📎 `{path}`\n'

        content = f'''---
type: approval_request
action: email_send
to: {to}
subject: {subject}
cc: {cc or 'N/A'}
created: {datetime.now().isoformat()}
status: pending
---

# Email Send Approval Request

## Recipients

- **To**: {to}
- **CC**: {cc or 'None'}

## Subject

{subject}

## Email Body

{body}
{attachments_text}
## To Approve

1. Review the email content above
2. Verify recipients are correct
3. Move this file to /Approved folder
4. Email will be sent automatically

## To Reject

Move this file to /Rejected folder.

---

*Generated by Email MCP - Human-in-the-Loop Required*
'''

        filepath.write_text(content, encoding='utf-8')

        return (
            f"📧 Email approval request created: {filename}\n\n"
            f"Recipients: {to}\n"
            f"Subject: {subject}\n\n"
            f"Move to /Approved to send this email."
        )

    @mcp.tool()
    def email_send_approved(
        approval_file: str,
        vault_path: Optional[str] = None
    ) -> str:
        """
        Send an email that has been approved (called by orchestrator).

        Args:
            approval_file: Path to the approval file
            vault_path: Path to vault (optional)

        Returns:
            Send result
        """
        logger.info(f'Sending approved email from: {approval_file}')

        manager = EmailManager()

        # Read approval file
        filepath = Path(approval_file)
        if not filepath.exists():
            return f"Error: Approval file not found: {approval_file}"

        content = filepath.read_text(encoding='utf-8')

        # Parse frontmatter
        import re
        frontmatter_match = re.search(r'---\n(.*?)\n---', content, re.DOTALL)
        if not frontmatter_match:
            return "Error: Invalid approval file format"

        frontmatter = frontmatter_match.group(1)
        
        # Extract fields
        def extract_field(name: str) -> Optional[str]:
            match = re.search(rf'{name}:\s*(.+)', frontmatter)
            return match.group(1).strip() if match else None

        to = extract_field('to')
        subject = extract_field('subject')
        cc = extract_field('cc')

        # Extract body (after frontmatter and headers)
        body_match = re.search(r'## Email Body\n\n(.*?)(?:\n\n##|\Z)', content, re.DOTALL)
        body = body_match.group(1).strip() if body_match else ''

        # Extract attachments
        attachments = []
        att_match = re.search(r'## Attachments\n\n(.*?)(?:\n\n|\Z)', content, re.DOTALL)
        if att_match:
            att_lines = att_match.group(1).strip().split('\n')
            for line in att_lines:
                path_match = re.search(r'`(.+?)`', line)
                if path_match:
                    attachments.append(path_match.group(1))

        if not to or not subject:
            return "Error: Missing required fields in approval file"

        # Send email
        result = manager.send_email(to, subject, body, cc, attachments)

        if result.get('success'):
            # Move approval file to Done
            done_folder = Path(vault_path) / 'Done' if vault_path else filepath.parent / 'Done'
            done_folder.mkdir(parents=True, exist_ok=True)
            
            try:
                filepath.rename(done_folder / filepath.name)
            except Exception:
                pass

            return f"✅ Email sent successfully to {to}!\n\nMessage ID: {result.get('message_id', 'N/A')}"
        else:
            return f"❌ Error sending email: {result.get('error', 'Unknown error')}"

    @mcp.tool()
    def email_create_draft(
        to: str,
        subject: str,
        body: str,
        cc: Optional[str] = None
    ) -> str:
        """
        Create a draft email.

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body
            cc: CC recipients

        Returns:
            Result message
        """
        logger.info(f'Creating draft email for: {to}')

        manager = EmailManager()
        result = manager.create_draft(to, subject, body, cc)

        if result.get('success'):
            return (
                f"📝 Draft email created!\n\n"
                f"To: {to}\n"
                f"Subject: {subject}\n"
                f"Draft ID: {result.get('draft_id', 'N/A')}\n\n"
                f"Review and send from Gmail when ready."
            )
        else:
            return f"❌ Error: {result.get('error', 'Unknown error')}"

    @mcp.tool()
    def email_search(
        query: str,
        max_results: int = 10
    ) -> str:
        """
        Search emails.

        Args:
            query: Gmail search query (e.g., 'from:boss subject:invoice')
            max_results: Maximum results to return

        Returns:
            Search results as text
        """
        logger.info(f'Searching emails with query: {query}')

        manager = EmailManager()
        emails = manager.search_emails(query, max_results)

        if not emails:
            return "No emails found matching your search."

        result = f"**Found {len(emails)} email(s)**\n\n"
        for i, email in enumerate(emails, 1):
            result += (
                f"**{i}.** {email['subject']}\n"
                f"   From: {email['from']}\n"
                f"   Date: {email['date']}\n"
                f"   Snippet: {email['snippet'][:100]}...\n\n"
            )

        return result

    @mcp.tool()
    def email_generate_reply(
        original_email: str,
        tone: str = 'professional'
    ) -> str:
        """
        Generate a reply to an email.

        Args:
            original_email: The original email content
            tone: Reply tone (professional, friendly, formal, casual)

        Returns:
            Generated reply
        """
        logger.info(f'Generating {tone} reply to email')

        # Generate reply based on tone
        tone_phrases = {
            'professional': 'Thank you for your email. I appreciate you reaching out.',
            'friendly': 'Thanks so much for your message! Great to hear from you.',
            'formal': 'I am in receipt of your correspondence. Thank you for contacting me.',
            'casual': 'Hey, thanks for the email!'
        }

        opening = tone_phrases.get(tone, tone_phrases['professional'])

        return f"""{opening}

I've received your email and wanted to respond promptly.

[Your response here - customize based on the original email content]

Please let me know if you have any questions or need further clarification.

Best regards,
[Your Name]

---

*Generated by Email MCP - Please review before sending*"""


def main():
    """Main entry point for running the MCP server."""
    if not MCP_AVAILABLE:
        print("MCP not available. Install with: pip install mcp")
        sys.exit(1)

    print("📧 Email MCP Server")
    print("")
    print("Available Tools:")
    print("  - email_send: Send email (with approval)")
    print("  - email_send_approved: Send approved email")
    print("  - email_create_draft: Create draft email")
    print("  - email_search: Search emails")
    print("  - email_generate_reply: Generate email reply")
    print("")
    print("Environment Variables:")
    print("  - GMAIL_CREDENTIALS_PATH: Path to Gmail credentials.json")
    print("  - VAULT_PATH: Path to Obsidian vault")
    print("")
    print("Setup:")
    print("  1. Download credentials.json from Google Cloud Console")
    print("  2. Enable Gmail API")
    print("  3. Set GMAIL_CREDENTIALS_PATH environment variable")
    print("")
    print("Run with: python -m email_mcp")
    print("")

    # Run MCP server
    mcp.run()


if __name__ == '__main__':
    main()
