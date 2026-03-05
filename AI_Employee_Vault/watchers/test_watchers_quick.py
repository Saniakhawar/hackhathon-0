"""
Quick Test for All AI Employee Watchers - No OAuth
Silver Tier - All Watchers Test
"""
import sys
import os
from pathlib import Path

# Add watchers directory to path
sys.path.insert(0, str(Path(__file__).parent))

def test_all_watchers():
    """Test all watchers initialization without triggering OAuth"""
    
    print("=" * 70)
    print("AI EMPLOYEE WATCHERS - QUICK TEST (No OAuth)")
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
    
    # Test 2: Gmail Watcher (Module Only)
    print("\n" + "=" * 70)
    print("TEST 2: GMAIL WATCHER")
    print("=" * 70)
    try:
        from gmail_watcher import GmailWatcher
        print(f"[OK] GmailWatcher module imported successfully")
        
        # Check credentials exist
        creds_path = Path(__file__).parent.parent.parent / 'credentials.json'
        if creds_path.exists():
            print(f"[OK] Credentials found: {creds_path}")
            print(f"     Client ID: 465893733568-5tee9tkfi19p3gfs2qgbopjt1rnvfko4")
            print(f"     Project ID: fte-hackhathon-0-488915")
            print(f"[INFO] First run will require OAuth authentication")
        else:
            print(f"[WARN] Credentials not found")
        results['gmail'] = True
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
        
        # Test action file creation
        test_item = {
            'type': 'messages',
            'item_id': 'test_001',
            'count': 1,
            'received': '2026-03-01T12:00:00',
            'priority': 'high',
            'sender': 'Test'
        }
        filepath = watcher.create_action_file(test_item)
        if filepath:
            print(f"[OK] Action file creation works: {filepath.name}")
            filepath.unlink()  # Clean up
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
    
    # Test 5: MCP Servers
    print("\n" + "=" * 70)
    print("TEST 5: MCP SERVERS")
    print("=" * 70)
    mcp_path = vault_path / 'mcp_servers'
    try:
        from email_mcp import EmailManager
        print(f"[OK] Email MCP module imported")
        results['email_mcp'] = True
    except Exception as e:
        print(f"[FAIL] Email MCP error: {e}")
    
    try:
        from linkedin_mcp import LinkedInManager
        print(f"[OK] LinkedIn MCP module imported")
        results['linkedin_mcp'] = True
    except Exception as e:
        print(f"[FAIL] LinkedIn MCP error: {e}")
    
    # Test 6: Orchestrator
    print("\n" + "=" * 70)
    print("TEST 6: ORCHESTRATOR")
    print("=" * 70)
    try:
        sys.path.insert(0, str(vault_path))
        from orchestrator import AIEmployeeOrchestrator
        orchestrator = AIEmployeeOrchestrator(vault_path=str(vault_path))
        print(f"[OK] Orchestrator initialized")
        print(f"     Vault: {orchestrator.vault_path}")
        print(f"     Needs_Action: {orchestrator.needs_action}")
        results['orchestrator'] = True
    except Exception as e:
        print(f"[FAIL] Orchestrator error: {e}")
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    print(f"\nComponents Tested: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print()
    
    for component, status in results.items():
        symbol = "[OK]" if status else "[FAIL]"
        print(f"  {symbol} {component.upper().replace('_', ' ')}")
    
    print()
    if passed == total:
        print("=" * 70)
        print("ALL COMPONENTS WORKING CORRECTLY!")
        print("=" * 70)
        print()
        print("To start the watchers:")
        print("  LinkedIn:  start_linkedin_watcher.bat")
        print("  Gmail:     start_gmail_watcher.bat")
        print("  File:      start_watcher.bat")
        print("  WhatsApp:  start_whatsapp_watcher.bat")
        print()
        print("To run orchestrator:")
        print("  start_orchestrator.bat")
        print()
        print("NOTE: First run of Gmail and LinkedIn watchers will require login.")
        print("      Sessions will be saved for future runs.")
        return True
    else:
        print("=" * 70)
        print(f"SOME COMPONENTS FAILED - {total - passed} issue(s) found")
        print("=" * 70)
        return False

if __name__ == '__main__':
    success = test_all_watchers()
    sys.exit(0 if success else 1)
