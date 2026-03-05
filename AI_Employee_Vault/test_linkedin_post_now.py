"""
Post LinkedIn Now - Posts an approved LinkedIn post immediately
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'mcp_servers'))

from linkedin_auto_poster import LinkedInAutoPoster

def post_approved_linkedin():
    """Post an approved LinkedIn post"""
    
    print("=" * 60)
    print("  LinkedIn Auto-Poster - Posting Now")
    print("=" * 60)
    print()
    
    vault_path = Path(__file__).parent
    poster = LinkedInAutoPoster(vault_path=str(vault_path))
    
    # Find approved posts
    print("[1] Checking for approved posts...")
    
    approved_files = list(poster.approved_folder.glob('LINKEDIN_POST_*.md'))
    
    if not approved_files:
        print("    [INFO] No approved posts found in Approved/ folder")
        print()
        print("    To approve a post:")
        print(f"    move Pending_Approval\\LINKEDIN_POST_*.md Approved\\")
        return False
    
    # Get the most recent
    approved_file = sorted(approved_files, key=lambda f: f.stat().st_mtime)[-1]
    print(f"    [OK] Found: {approved_file.name}")
    
    # Read the post content
    content = approved_file.read_text(encoding='utf-8')
    
    # Extract post content from markdown
    import re
    content_match = re.search(r'## Post Content\n\n```\n(.*?)\n```', content, re.DOTALL)
    if not content_match:
        print("    [ERROR] Could not extract post content")
        return False
    
    post_text = content_match.group(1)
    
    print(f"\n[2] Post content:")
    print(f"    ---")
    for line in post_text.split('\n')[:6]:
        safe_line = line.encode('ascii', errors='ignore').decode('ascii')
        print(f"    {safe_line}")
    print(f"    ---")
    
    # Post to LinkedIn
    print(f"\n[3] Posting to LinkedIn...")
    print(f"    [INFO] Opening browser...")
    
    try:
        result = poster.post_to_linkedin(approved_file)
        
        # post_to_linkedin returns True/False now, not a dict
        if result:
            print(f"    [OK] Posted successfully!")
            print(f"    [INFO] File moved to Done/")
            
            print()
            print("=" * 60)
            print("  SUCCESS! LinkedIn Post Published!")
            print("=" * 60)
            print()
            print("Check your LinkedIn profile to verify the post.")
            print()
            
            return True
        else:
            print(f"    [ERROR] Posting failed")
            return False
            
    except Exception as e:
        print(f"    [ERROR] {e}")
        print()
        print("    Troubleshooting:")
        print("    - Make sure Playwright is installed: playwright install chromium")
        print("    - LinkedIn session may need refresh")
        return False

if __name__ == '__main__':
    success = post_approved_linkedin()
    sys.exit(0 if success else 1)
