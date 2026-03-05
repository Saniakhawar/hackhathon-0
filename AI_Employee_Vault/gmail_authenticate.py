"""
Re-authenticate Gmail - Get fresh OAuth token with send permissions
"""

import sys
from pathlib import Path

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Scopes for reading, sending AND modifying emails
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.compose',
    'https://www.googleapis.com/auth/gmail.modify'
]

def reauthenticate():
    """Re-authenticate with Gmail API"""
    
    print("=" * 60)
    print("  Gmail OAuth Authentication")
    print("=" * 60)
    print()
    
    vault_path = Path(__file__).parent
    credentials_path = vault_path.parent / 'credentials.json'
    token_path = vault_path / '.gmail_token.json'
    
    # Check credentials
    if not credentials_path.exists():
        print(f"[ERROR] credentials.json not found!")
        print(f"Expected at: {credentials_path}")
        return False
    
    print(f"[OK] credentials.json found")
    print(f"[INFO] Project: fte-hackhathon-0-488915")
    print()
    
    print("Starting OAuth flow...")
    print()
    print("INSTRUCTIONS:")
    print("1. A browser window will open (or copy the URL)")
    print("2. Sign in with your Google account")
    print("3. Grant permissions to read and send emails")
    print("4. You'll be redirected to localhost (this is normal)")
    print()
    print("Opening browser now...")
    print()
    
    try:
        # Start OAuth flow
        flow = InstalledAppFlow.from_client_secrets_file(
            credentials_path, SCOPES
        )
        
        # Run local server for OAuth callback
        creds = flow.run_local_server(
            port=0,
            open_browser=True,
            authorization_prompt_message='Opening browser... Please complete authentication.',
            success_message='Success! You can close this window.'
        )
        
        # Save token
        token_path.write_text(creds.to_json(), encoding='utf-8')
        print()
        print(f"[OK] Token saved to: {token_path}")
        print()
        
        # Verify connection
        print("Verifying connection...")
        service = build('gmail', 'v1', credentials=creds)
        profile = service.users().getProfile(userId='me').execute()
        
        print(f"[OK] Connected as: {profile.get('emailAddress', 'unknown')}")
        print()
        print("=" * 60)
        print("  SUCCESS! Gmail authentication complete!")
        print("=" * 60)
        print()
        print("Your AI Employee can now:")
        print("  - Read incoming emails")
        print("  - Draft and send replies")
        print("  - Manage your inbox")
        print()
        print("Next: Run start_gmail_watcher.bat and start_orchestrator.bat")
        print()
        
        return True
        
    except Exception as e:
        print()
        print(f"[ERROR] Authentication failed: {e}")
        print()
        print("Troubleshooting:")
        print("1. Make sure Gmail API is enabled in Google Cloud Console")
        print("2. Check that credentials.json is valid")
        print("3. Try again and ensure you grant all permissions")
        print()
        return False

if __name__ == '__main__':
    success = reauthenticate()
    sys.exit(0 if success else 1)
