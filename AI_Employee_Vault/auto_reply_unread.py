"""
Auto Reply to Unread Emails - Fetches unread emails and creates replies
"""

import sys
import re
import base64
from pathlib import Path
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

def fetch_and_reply_unread():
    """Fetch unread emails and create/send replies"""
    
    print("=" * 60)
    print("  Auto-Reply to Unread Emails")
    print("=" * 60)
    print()
    
    vault_path = Path(__file__).parent
    credentials_path = vault_path.parent / 'credentials.json'
    token_path = vault_path / '.gmail_token.json'
    needs_action = vault_path / 'Needs_Action'
    pending_approval = vault_path / 'Pending_Approval'
    done_folder = vault_path / 'Done'
    
    # Ensure folders exist
    needs_action.mkdir(parents=True, exist_ok=True)
    pending_approval.mkdir(parents=True, exist_ok=True)
    done_folder.mkdir(parents=True, exist_ok=True)
    
    # Connect to Gmail
    print("[1] Connecting to Gmail...")
    try:
        SCOPES = [
            'https://www.googleapis.com/auth/gmail.readonly',
            'https://www.googleapis.com/auth/gmail.send',
            'https://www.googleapis.com/auth/gmail.modify'
        ]
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
        
        if not creds.valid:
            if creds.expired and creds.refresh_token:
                print("    [INFO] Refreshing token...")
                from google.auth.transport.requests import Request
                creds.refresh(Request())
                token_path.write_text(creds.to_json(), encoding='utf-8')
        
        service = build('gmail', 'v1', credentials=creds)
        print("    [OK] Connected to Gmail")
        
        # Get user email
        profile = service.users().getProfile(userId='me').execute()
        user_email = profile.get('emailAddress', 'unknown')
        print(f"    [INFO] Logged in as: {user_email}")
        
    except Exception as e:
        print(f"    [ERROR] {e}")
        return False
    
    # Fetch unread emails
    print(f"\n[2] Fetching unread emails...")
    try:
        result = service.users().messages().list(
            userId='me',
            q='is:unread -category:promotions -category:social',
            maxResults=10
        ).execute()
        
        messages = result.get('messages', [])
        print(f"    [INFO] Found {len(messages)} unread emails")
        
        if not messages:
            print("    [OK] No unread emails to process")
            return True
        
    except Exception as e:
        print(f"    [ERROR] {e}")
        return False
    
    # Process each unread email
    replied_count = 0
    archived_count = 0
    
    for msg in messages:
        msg_id = msg['id']
        
        print(f"\n[3] Processing email: {msg_id}...")
        
        try:
            # Get full message
            message = service.users().messages().get(
                userId='me',
                id=msg_id,
                format='full'
            ).execute()
            
            # Extract headers
            headers = message.get('payload', {}).get('headers', [])
            header_dict = {h['name']: h['value'] for h in headers}
            
            from_email = header_dict.get('From', 'Unknown')
            subject = header_dict.get('Subject', 'No Subject')
            date = header_dict.get('Date', '')
            
            # Get body
            body = extract_body(message)
            
            print(f"    From: {from_email}")
            print(f"    Subject: {subject}")
            
            # Check if reply is needed
            no_reply_keywords = [
                'no-reply', 'noreply', 'do-not-reply',
                'security alert', 'password', 'verification code',
                'automated', 'notification', 'receipt',
                'instagram', 'google', 'zoom'
            ]
            
            needs_reply = True
            for keyword in no_reply_keywords:
                if keyword.lower() in from_email.lower() or keyword.lower() in subject.lower():
                    needs_reply = False
                    print(f"    [INFO] Automated notification - archiving")
                    break
            
            if not needs_reply:
                # Mark as read and archive
                service.users().messages().modify(
                    userId='me',
                    id=msg_id,
                    body={'removeLabelIds': ['UNREAD']}
                ).execute()
                archived_count += 1
                continue
            
            # Generate reply
            print(f"    [OK] Reply needed - generating...")
            
            reply_subject = f"Re: {subject}"
            reply_body = generate_reply(subject, body, from_email)
            
            # Send reply
            print(f"    [INFO] Sending reply...")
            
            message_obj = MIMEMultipart()
            message_obj['to'] = from_email.split('<')[-1].strip('>') if '<' in from_email else from_email
            message_obj['subject'] = reply_subject
            message_obj.attach(MIMEText(reply_body, 'plain'))
            
            raw_message = base64.urlsafe_b64encode(message_obj.as_bytes()).decode('utf-8')
            
            sent = service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()
            
            print(f"    [OK] Reply sent! Message ID: {sent['id']}")
            
            # Mark original as read
            service.users().messages().modify(
                userId='me',
                id=msg_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            
            # Create record in Done folder
            create_email_record(
                done_folder,
                from_email, subject, body,
                reply_subject, reply_body,
                sent['id']
            )
            
            replied_count += 1
            
        except Exception as e:
            print(f"    [ERROR] {e}")
            continue
    
    # Summary
    print()
    print("=" * 60)
    print("  Auto-Reply Complete!")
    print("=" * 60)
    print()
    print(f"  Replied: {replied_count}")
    print(f"  Archived (no reply needed): {archived_count}")
    print(f"  Total processed: {replied_count + archived_count}")
    print()
    print("Check your Sent folder in Gmail to see the replies!")
    print()
    
    return True

def extract_body(message):
    """Extract email body from Gmail message"""
    try:
        payload = message.get('payload', {})
        parts = payload.get('parts', [])
        
        for part in parts:
            if part.get('mimeType') == 'text/plain':
                data = part.get('body', {}).get('data', '')
                if data:
                    import base64
                    return base64.urlsafe_b64decode(data).decode('utf-8')
        
        body = payload.get('body', {}).get('data', '')
        if body:
            import base64
            return base64.urlsafe_b64decode(body).decode('utf-8')
        
        return '[No body content]'
    except Exception as e:
        return f'[Error extracting body: {e}]'

def generate_reply(subject, body, from_email):
    """Generate a reply based on email content"""
    
    body_lower = body.lower()
    
    # Meeting request
    if 'meeting' in body_lower or 'meet' in body_lower or 'call' in body_lower:
        return f"""Dear Sender,

Thank you for your email regarding "{subject}".

I would be happy to schedule a meeting/call to discuss this further. 
Please let me know what time works best for you.

Looking forward to hearing from you.

Best regards,
AI Employee

---
*This is an automated reply. Please contact the human for urgent matters.*
"""
    
    # Question
    elif '?' in body:
        return f"""Dear Sender,

Thank you for your email regarding "{subject}".

I have received your questions and will review them. My human will 
get back to you with detailed answers as soon as possible.

Best regards,
AI Employee

---
*This is an automated reply. Please contact the human for urgent matters.*
"""
    
    # Default reply
    else:
        return f"""Dear Sender,

Thank you for your email regarding "{subject}".

I have received your message and will review it. My human will 
respond to you as soon as possible.

Best regards,
AI Employee

---
*This is an automated reply. Please contact the human for urgent matters.*
"""

def create_email_record(folder, from_email, subject, body, reply_subject, reply_body, sent_id):
    """Create a record of the replied email"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_subject = ''.join(c for c in subject if c.isalnum() or c in '._- ')[:30]
    filename = f'REPLIED_{timestamp}_{safe_subject}.md'
    filepath = folder / filename
    
    content = f"""---
type: replied_email
message_id: {sent_id}
from: {from_email}
subject: {subject}
reply_subject: {reply_subject}
replied_at: {datetime.now().isoformat()}
status: replied
---

# Replied Email Record

## Original Email

**From**: {from_email}
**Subject**: {subject}

{body[:500]}...

## Reply Sent

**Subject**: {reply_subject}

{reply_body}

## Details

- **Message ID**: {sent_id}
- **Replied At**: {datetime.now().isoformat()}
- **Auto-reply**: Yes

---

*Generated by AI Employee Auto-Reply System*
"""
    
    filepath.write_text(content, encoding='utf-8')

if __name__ == '__main__':
    success = fetch_and_reply_unread()
    sys.exit(0 if success else 1)
