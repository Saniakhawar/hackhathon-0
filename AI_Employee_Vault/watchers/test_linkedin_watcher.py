"""Test LinkedIn Watcher initialization and basic functionality"""
import sys
import os

# Add watchers directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from linkedin_watcher import LinkedInWatcher
from pathlib import Path

def test_linkedin_watcher():
    """Test LinkedIn Watcher basic functionality"""
    print("=" * 60)
    print("LINKEDIN WATCHER TEST")
    print("=" * 60)
    
    # Test vault path
    vault_path = Path(__file__).parent
    print(f"\n1. Vault Path: {vault_path}")
    
    # Test initialization
    print("\n2. Initializing LinkedInWatcher...")
    try:
        watcher = LinkedInWatcher(
            vault_path=str(vault_path),
            check_interval=60  # 1 minute for testing
        )
        print("   [OK] LinkedInWatcher initialized successfully")
    except Exception as e:
        print(f"   [FAIL] Error initializing: {e}")
        return False
    
    # Test session path
    print(f"\n3. Session Path: {watcher.session_path}")
    if watcher.session_path.exists():
        print("   [OK] Session folder exists")
    else:
        print("   [INFO] Session folder will be created on first run")
    
    # Test keywords
    print(f"\n4. Keywords configured: {len(watcher.keywords)}")
    print(f"   Keywords: {', '.join(watcher.keywords[:5])}...")
    
    # Test business keywords
    print(f"\n5. Business keywords: {len(watcher.business_keywords)}")
    print(f"   Keywords: {', '.join(watcher.business_keywords[:3])}...")
    
    # Test Needs_Action folder
    print(f"\n6. Needs_Action folder: {watcher.needs_action}")
    if watcher.needs_action.exists():
        print("   [OK] Needs_Action folder exists")
    else:
        print("   [FAIL] Needs_Action folder not found")
        return False
    
    # Test action file creation
    print("\n7. Testing action file creation...")
    try:
        test_item = {
            'type': 'messages',
            'item_id': 'test_msg_001',
            'count': 1,
            'received': '2026-03-01T12:00:00',
            'priority': 'high',
            'sender': 'Test User'
        }
        
        filepath = watcher.create_action_file(test_item)
        if filepath and filepath.exists():
            print(f"   [OK] Action file created: {filepath.name}")
            
            # Read and display first few lines
            content = filepath.read_text(encoding='utf-8')
            lines = content.split('\n')[:15]
            print("\n   File content preview:")
            for line in lines:
                print(f"   {line}")
            print("   ...")
            
            # Clean up test file
            filepath.unlink()
            print(f"\n   [OK] Test file cleaned up")
        else:
            print("   [FAIL] Failed to create action file")
            return False
    except Exception as e:
        print(f"   [FAIL] Error creating action file: {e}")
        return False
    
    # Test processed IDs
    print("\n8. Testing processed IDs tracking...")
    watcher.processed_ids.add('test_001')
    watcher._save_processed_ids()
    print("   [OK] Processed IDs saved")
    
    # Load back
    watcher._load_processed_ids()
    if 'test_001' in watcher.processed_ids:
        print("   [OK] Processed IDs loaded correctly")
    else:
        print("   [FAIL] Processed IDs not loaded")
        return False
    
    # Clean up
    test_file = vault_path / '.linkedin_processed.json'
    if test_file.exists():
        test_file.unlink()
        print("   [OK] Test file cleaned up")
    
    print("\n" + "=" * 60)
    print("ALL TESTS PASSED!")
    print("=" * 60)
    print("\nLinkedIn Watcher is working correctly.")
    print("\nTo run the full watcher:")
    print("  start_linkedin_watcher.bat")
    print("\nFirst run will require LinkedIn login.")
    print("Session will be saved for future runs.")
    
    return True

if __name__ == '__main__':
    success = test_linkedin_watcher()
    sys.exit(0 if success else 1)
