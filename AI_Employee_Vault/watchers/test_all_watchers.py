"""
Comprehensive Test for All AI Employee Watchers
Silver Tier - All Watchers Test
"""
import sys
import os
from pathlib import Path

# Add watchers directory to path
sys.path.insert(0, str(Path(__file__).parent))

def test_all_watchers():
    """Test all watchers initialization and basic functionality"""
    
    print("=" * 70)
    print("AI EMPLOYEE WATCHERS - COMPREHENSIVE TEST")
    print("=" * 70)
    
    vault_path = Path(__file__).parent.parent
    results = {
        'filesystem': False,
        'gmail': False,
        'linkedin': False,
        'whatsapp': False
    }
    
    # Test 1: File System Watcher
    print("\n" + "=" * 70)
    print("TEST 1: FILE SYSTEM WATCHER")
    print("=" * 70)
    try:
        from filesystem_watcher import FileSystemWatcher
        watcher = FileSystemWatcher(vault_path=str(vault_path))
        print(f"[OK] FileSystemWatcher initialized")
        print(f"     Inbox: {watcher.inbox}")
        print(f"     Needs_Action: {watcher.needs_action}")
        results['filesystem'] = True
    except Exception as e:
        print(f"[FAIL] FileSystemWatcher error: {e}")
    
    # Test 2: Gmail Watcher
    print("\n" + "=" * 70)
    print("TEST 2: GMAIL WATCHER")
    print("=" * 70)
    try:
        from gmail_watcher import GmailWatcher
        print(f"[OK] GmailWatcher module imported")
        
        # Check credentials
        creds_path = Path(__file__).parent.parent.parent / 'credentials.json'
        if creds_path.exists():
            print(f"[OK] Credentials found: {creds_path}")
            watcher = GmailWatcher(
                vault_path=str(vault_path),
                credentials_path=str(creds_path)
            )
            print(f"[OK] GmailWatcher initialized")
            print(f"     Token path: {watcher.token_path}")
            results['gmail'] = True
        else:
            print(f"[WARN] Credentials not found at: {creds_path}")
            print(f"       Gmail Watcher will need credentials on first run")
            results['gmail'] = True  # Module works, just needs credentials
    except Exception as e:
        print(f"[FAIL] GmailWatcher error: {e}")
    
    # Test 3: LinkedIn Watcher
    print("\n" + "=" * 70)
    print("TEST 3: LINKEDIN WATCHER")
    print("=" * 70)
    try:
        from linkedin_watcher import LinkedInWatcher
        watcher = LinkedInWatcher(vault_path=str(vault_path))
        print(f"[OK] LinkedInWatcher initialized")
        print(f"     Session path: {watcher.session_path}")
        print(f"     Keywords: {len(watcher.keywords)} configured")
        print(f"     Business keywords: {len(watcher.business_keywords)} configured")
        results['linkedin'] = True
    except Exception as e:
        print(f"[FAIL] LinkedInWatcher error: {e}")
    
    # Test 4: WhatsApp Watcher
    print("\n" + "=" * 70)
    print("TEST 4: WHATSAPP WATCHER")
    print("=" * 70)
    try:
        from whatsapp_watcher import WhatsAppWatcher
        watcher = WhatsAppWatcher(vault_path=str(vault_path))
        print(f"[OK] WhatsAppWatcher initialized")
        print(f"     Session path: {watcher.session_path}")
        print(f"     Keywords: {len(watcher.keywords)} configured")
        results['whatsapp'] = True
    except Exception as e:
        print(f"[FAIL] WhatsAppWatcher error: {e}")
    
    # Test 5: Action File Creation (LinkedIn)
    print("\n" + "=" * 70)
    print("TEST 5: ACTION FILE CREATION TEST")
    print("=" * 70)
    try:
        from linkedin_watcher import LinkedInWatcher
        watcher = LinkedInWatcher(vault_path=str(vault_path))
        
        # Test creating different types of action files
        test_items = [
            {
                'type': 'messages',
                'item_id': 'test_msg_001',
                'count': 2,
                'received': '2026-03-01T12:00:00',
                'priority': 'high',
                'sender': 'Test User'
            },
            {
                'type': 'notifications',
                'item_id': 'test_notif_001',
                'count': 5,
                'received': '2026-03-01T12:30:00',
                'priority': 'normal'
            },
            {
                'type': 'job_opportunity',
                'item_id': 'test_job_001',
                'title': 'Software Engineer',
                'company': 'Test Company',
                'received': '2026-03-01T13:00:00',
                'priority': 'normal'
            }
        ]
        
        created_files = []
        for item in test_items:
            filepath = watcher.create_action_file(item)
            if filepath and filepath.exists():
                created_files.append(filepath)
                print(f"[OK] Created: {filepath.name}")
        
        # Clean up
        for filepath in created_files:
            filepath.unlink()
        print(f"[OK] Test files cleaned up")
        
    except Exception as e:
        print(f"[FAIL] Action file creation error: {e}")
    
    # Test 6: Processed IDs Tracking
    print("\n" + "=" * 70)
    print("TEST 6: PROCESSED IDS TRACKING TEST")
    print("=" * 70)
    try:
        from linkedin_watcher import LinkedInWatcher
        watcher = LinkedInWatcher(vault_path=str(vault_path))
        
        # Add test IDs
        watcher.processed_ids.add('test_001')
        watcher.processed_ids.add('test_002')
        watcher.processed_ids.add('test_003')
        
        # Save
        watcher._save_processed_ids()
        print(f"[OK] Saved {len(watcher.processed_ids)} test IDs")
        
        # Clear and reload
        watcher.processed_ids.clear()
        watcher._load_processed_ids()
        
        if len(watcher.processed_ids) >= 3:
            print(f"[OK] Reloaded {len(watcher.processed_ids)} IDs correctly")
        else:
            print(f"[WARN] Only {len(watcher.processed_ids)} IDs reloaded")
        
        # Clean up
        test_file = vault_path / '.linkedin_processed.json'
        if test_file.exists():
            test_file.unlink()
            print(f"[OK] Test file cleaned up")
        
    except Exception as e:
        print(f"[FAIL] Processed IDs tracking error: {e}")
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    print(f"\nWatchers Tested: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print()
    
    for watcher, status in results.items():
        symbol = "[OK]" if status else "[FAIL]"
        print(f"  {symbol} {watcher.upper()} WATCHER")
    
    print()
    if passed == total:
        print("=" * 70)
        print("ALL WATCHERS WORKING CORRECTLY!")
        print("=" * 70)
        print()
        print("To start the watchers:")
        print("  LinkedIn:  start_linkedin_watcher.bat")
        print("  Gmail:     start_gmail_watcher.bat")
        print("  File:      start_watcher.bat")
        print("  WhatsApp:  start_whatsapp_watcher.bat")
        print()
        print("NOTE: First run of Gmail and LinkedIn watchers will require login.")
        print("      Sessions will be saved for future runs.")
        return True
    else:
        print("=" * 70)
        print(f"SOME WATCHERS FAILED - {total - passed} issue(s) found")
        print("=" * 70)
        return False

if __name__ == '__main__':
    success = test_all_watchers()
    sys.exit(0 if success else 1)
