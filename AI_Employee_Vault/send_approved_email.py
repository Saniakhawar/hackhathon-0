"""
Send Approved Email - Sends an email from Pending_Approval folder
"""

import sys
import re
import base64
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Import Google API directly
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

def send_approved_email(approval_file_path):
    """Send an email from an approval file"""
    
    print("=" * 60)
    print("  Sending Approved Email")
    print("=" * 60)
    print()
    
    filepath = Path(approval_file_path)
    if not filepath.exists():
        print(f"[ERROR] File not found: {filepath}")
        return False
    
    vault_path = Path(__file__).parent
    credentials_path = vault_path.parent / 'credentials.json'
    token_path = vault_path / '.gmail_token.json'
    
    print(f"[1] Reading approval file...")
    print(f"    File: {filepath.name}")
    
    content = filepath.read_text(encoding='utf-8')
    
    # Parse frontmatter
    frontmatter_match = re.search(r'---\n(.*?)\n---', content, re.DOTALL)
    if not frontmatter_match:
        print("    [ERROR] Invalid format")
        return False
    
    frontmatter = frontmatter_match.group(1)
    
    def extract_field(name):
        match = re.search(rf'{name}:\s*(.+)', frontmatter)
        return match.group(1).strip() if match else None
    
    to_email = extract_field('to')
    subject = extract_field('subject')
    status = extract_field('status')
    
    print(f"    To: {to_email}")
    print(f"    Subject: {subject}")
    print(f"    Status: {status}")
    
    # Extract email body
    body_match = re.search(r'## Email Body\n\n(.*?)(?:\n\n##|\Z)', content, re.DOTALL)
    if not body_match:
        print("    [ERROR] No email body found")
        return False
    
    email_body = body_match.group(1).strip()
    
    # Connect to Gmail
    print(f"\n[2] Connecting to Gmail...")
    
    try:
        SCOPES = ['https://www.googleapis.com/auth/gmail.send']
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
        
        if not creds.valid:
            if creds.expired and creds.refresh_token:
                print("    [INFO] Refreshing token...")
                from google.auth.transport.requests import Request
                creds.refresh(Request())
                token_path.write_text(creds.to_json(), encoding='utf-8')
        
        if not creds.valid:
            print("    [ERROR] Token invalid")
            return False
        
        service = build('gmail', 'v1', credentials=creds)
        print("    [OK] Connected to Gmail")
        
    except Exception as e:
        print(f"    [ERROR] {e}")
        return False
    
    # Create and send email
    print(f"\n[3] Sending email...")
    
    try:
        message = MIMEMultipart()
        message['to'] = to_email
        message['subject'] = subject
        message.attach(MIMEText(email_body, 'plain'))
        
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        
        sent = service.users().messages().send(
            userId='me',
            body={'raw': raw_message}
        ).execute()
        
        print(f"    [OK] Email sent successfully!")
        print(f"    [INFO] Message ID: {sent['id']}")
        
        # Move to Done
        print(f"\n[4] Archiving approval file...")
        done_folder = vault_path / 'Done'
        done_folder.mkdir(parents=True, exist_ok=True)
        
        filepath.rename(done_folder / filepath.name)
        print(f"    [OK] Moved to Done/")
        
        print()
        print("=" * 60)
        print("  SUCCESS! Email sent and archived!")
        print("=" * 60)
        print()
        
        return True
        
    except Exception as e:
        print(f"    [ERROR] Failed to send: {e}")
        return False

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python send_approved_email.py <approval_file.md>")
        print()
        print("Example:")
        print("  python send_approved_email.py \"Pending_Approval\\EMAIL_SEND_*.md\"")
        sys.exit(1)
    
    success = send_approved_email(sys.argv[1])
    sys.exit(0 if success else 1)
