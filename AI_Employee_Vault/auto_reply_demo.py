"""
Auto-Reply Demo - Process email and create reply for approval
"""

import sys
import re
from pathlib import Path
from datetime import datetime

from mcp_servers.email_mcp import EmailManager

def process_email_and_create_reply():
    """Process an email and create a reply approval request"""
    
    print("=" * 60)
    print("  Auto-Reply Demo - Processing Email")
    print("=" * 60)
    print()
    
    vault_path = Path(__file__).parent
    needs_action = vault_path / 'Needs_Action'
    pending_approval = vault_path / 'Pending_Approval'
    
    # Ensure folders exist
    pending_approval.mkdir(parents=True, exist_ok=True)
    
    # Find an email to process
    print("[1] Finding email to process...")
    email_files = [f for f in needs_action.iterdir() 
                   if f.is_file() and f.name.startswith('EMAIL_') 
                   and 'no-reply' not in f.name.lower()]
    
    if not email_files:
        # Use any email file
        email_files = [f for f in needs_action.iterdir() 
                       if f.is_file() and f.suffix == '.md']
    
    if not email_files:
        print("    [INFO] No emails to process")
        return False
    
    # Pick the most recent email
    email_file = sorted(email_files, key=lambda f: f.stat().st_mtime)[-1]
    print(f"    [OK] Processing: {email_file.name}")
    
    # Read email content
    print("\n[2] Reading email content...")
    content = email_file.read_text(encoding='utf-8')
    
    # Parse frontmatter
    frontmatter_match = re.search(r'---\n(.*?)\n---', content, re.DOTALL)
    if not frontmatter_match:
        print("    [ERROR] Invalid email format")
        return False
    
    frontmatter = frontmatter_match.group(1)
    
    def extract_field(name):
        match = re.search(rf'{name}:\s*(.+)', frontmatter)
        return match.group(1).strip() if match else None
    
    email_from = extract_field('from')
    subject = extract_field('subject')
    email_body = re.search(r'## Email Content\n\n(.*?)(?:\n\n##|\Z)', content, re.DOTALL)
    email_body = email_body.group(1).strip() if email_body else '[No content]'
    
    print(f"    From: {email_from}")
    print(f"    Subject: {subject}")
    print(f"    Body: {email_body[:100]}...")
    
    # Determine if reply is needed
    print("\n[3] Analyzing if reply is needed...")
    
    no_reply_keywords = [
        'no-reply', 'noreply', 'do-not-reply',
        'security alert', 'password', 'verification code',
        'automated', 'notification', 'receipt'
    ]
    
    needs_reply = True
    skip_reason = None
    
    for keyword in no_reply_keywords:
        if keyword.lower() in subject.lower() or keyword.lower() in email_from.lower():
            needs_reply = False
            skip_reason = f"Automated notification ({keyword})"
            break
    
    if needs_reply:
        print("    [OK] Reply needed")
    else:
        print(f"    [INFO] No reply needed: {skip_reason}")
        print("    [ACTION] Moving to Done folder (archiving)")
        
        # Move to Done
        done_folder = vault_path / 'Done'
        done_folder.mkdir(parents=True, exist_ok=True)
        email_file.rename(done_folder / email_file.name)
        print(f"    [OK] Archived to Done/")
        return True
    
    # Generate reply
    print("\n[4] Generating reply...")
    
    reply_subject = f"Re: {subject}"
    
    # Simple reply generation based on content
    if 'meeting' in email_body.lower() or 'meet' in email_body.lower():
        reply_body = f"""Dear Sender,

Thank you for your email regarding "{subject}".

I would be happy to discuss this further. Please let me know what time works best for you.

Looking forward to hearing from you.

Best regards,
AI Employee

---
*This is an automated reply. Please contact the human for urgent matters.*
"""
    elif 'invoice' in email_body.lower() or 'payment' in email_body.lower():
        reply_body = f"""Dear Sender,

Thank you for your email regarding "{subject}".

I have received your message and will review it shortly. My human will get back to you regarding the payment details.

Best regards,
AI Employee

---
*This is an automated reply. Please contact the human for urgent matters.*
"""
    else:
        reply_body = f"""Dear Sender,

Thank you for your email regarding "{subject}".

I have received your message and will review it. My human will respond to you as soon as possible.

Best regards,
AI Employee

---
*This is an automated reply. Please contact the human for urgent matters.*
"""
    
    print("    [OK] Reply generated")
    
    # Create approval request
    print("\n[5] Creating approval request...")
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_subject = ''.join(c for c in subject if c.isalnum() or c in '._- ')[:50]
    filename = f'EMAIL_SEND_{timestamp}_{safe_subject}.md'
    filepath = pending_approval / filename
    
    approval_content = f"""---
type: approval_request
action: email_send
to: {email_from.split('<')[-1].strip('>') if '<' in email_from else email_from}
subject: {reply_subject}
cc: N/A
created: {datetime.now().isoformat()}
status: pending
---

# Email Send Approval Request

## Recipients

- **To**: {email_from}

## Subject

{reply_subject}

## Email Body

{reply_body}

## Original Email

**From**: {email_from}
**Subject**: {subject}

{email_body[:500]}...

## To Approve

1. Review the email content above
2. Verify recipients are correct
3. Move this file to /Approved folder
4. Email will be sent automatically

## To Reject

Move this file to /Rejected folder.

---

*Generated by AI Employee Auto-Reply System*
"""
    
    filepath.write_text(approval_content, encoding='utf-8')
    print(f"    [OK] Approval request created: {filename}")
    
    # Move original to Pending_Approval too
    original_backup = pending_approval / f'ORIGINAL_{email_file.name}'
    email_file.rename(original_backup)
    print(f"    [OK] Original email archived")
    
    print()
    print("=" * 60)
    print("  SUCCESS! Auto-Reply Flow Complete!")
    print("=" * 60)
    print()
    print("Next Steps:")
    print(f"1. Review: {filename}")
    print(f"2. Location: Pending_Approval/")
    print("3. To send: Move file to Approved/")
    print("4. To reject: Move file to Rejected/")
    print()
    print("The email will be sent automatically after approval!")
    print()
    
    return True

if __name__ == '__main__':
    success = process_email_and_create_reply()
    sys.exit(0 if success else 1)
