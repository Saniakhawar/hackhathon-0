"""
Test LinkedIn Auto-Poster - Complete Flow
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'mcp_servers'))

from linkedin_auto_poster import LinkedInAutoPoster

def test_linkedin_auto_poster():
    """Test the complete LinkedIn auto-poster flow"""
    
    print("=" * 60)
    print("  LinkedIn Auto-Poster Test")
    print("=" * 60)
    print()
    
    vault_path = Path(__file__).parent
    poster = LinkedInAutoPoster(vault_path=str(vault_path))
    
    # Step 1: Generate a post
    print("[1] Generating LinkedIn post...")
    
    post_content = poster.generate_post(
        topic="AI Employee System - Automating Business Tasks",
        key_points=[
            "Just completed our AI Employee system",
            "Automating emails, LinkedIn, and business tasks",
            "Saving 20+ hours per week on routine work",
            "Ready to help businesses scale with AI"
        ],
        tone='enthusiastic',
        call_to_action="Want to automate your business? DM me!",
        include_hashtags=True
    )
    
    print(f"    [OK] Post generated:")
    print(f"    ---")
    for line in post_content.split('\n')[:8]:
        # Remove emojis for console display
        safe_line = line.encode('ascii', errors='ignore').decode('ascii')
        print(f"    {safe_line}")
    print(f"    ---")
    
    # Step 2: Create approval request
    print(f"\n[2] Creating approval request...")
    
    filepath = poster.create_approval_request(
        post_content=post_content,
        title="AI Employee System Launch"
    )
    
    print(f"    [OK] Created: {filepath.name}")
    print(f"    Location: Pending_Approval/")
    
    # Step 3: Show approval instructions
    print()
    print("=" * 60)
    print("  Next Steps to Auto-Post")
    print("=" * 60)
    print()
    print("1. Review the post in:")
    print(f"   {filepath}")
    print()
    print("2. Approve by moving to Approved folder:")
    print(f"   move Pending_Approval\\{filepath.name} Approved\\")
    print()
    print("3. Run auto-poster:")
    print("   python test_linkedin_post_now.py")
    print()
    print("OR run daemon for continuous posting:")
    print("   python mcp_servers\\linkedin_auto_poster.py --daemon --interval 60")
    print()
    
    return True

if __name__ == '__main__':
    success = test_linkedin_auto_poster()
    sys.exit(0 if success else 1)
