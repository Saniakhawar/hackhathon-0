"""
Bronze Tier Verification Script

This script verifies all Bronze Tier requirements are met:
1. Obsidian vault with Dashboard.md and Company_Handbook.md
2. One working Watcher script (File System)
3. Claude Code integration (orchestrator)
4. Basic folder structure: /Inbox, /Needs_Action, /Done
5. Agent Skills configuration

Run this to verify your Bronze Tier implementation is complete.
"""

import sys
import io
from pathlib import Path
from typing import List, Tuple

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


class BronzeTierVerifier:
    """Verify Bronze Tier requirements are met."""
    
    def __init__(self, vault_path: Path):
        self.vault_path = vault_path
        self.results: List[Tuple[str, bool, str]] = []
    
    def check_file(self, path: Path, description: str) -> bool:
        """Check if a file exists."""
        exists = path.exists()
        status = "✅" if exists else "❌"
        self.results.append((description, exists, f"{status} {path.name}"))
        return exists
    
    def check_directory(self, path: Path, description: str) -> bool:
        """Check if a directory exists."""
        exists = path.exists() and path.is_dir()
        status = "✅" if exists else "❌"
        self.results.append((description, exists, f"{status} {path.name}/"))
        return exists
    
    def check_file_content(self, path: Path, required_text: str, description: str) -> bool:
        """Check if a file contains required text."""
        if not path.exists():
            self.results.append((description, False, f"❌ {path.name} not found"))
            return False
        
        try:
            content = path.read_text(encoding='utf-8')
            contains = required_text.lower() in content.lower()
            status = "✅" if contains else "❌"
            self.results.append((description, contains, f"{status} {description}"))
            return contains
        except Exception as e:
            self.results.append((description, False, f"❌ Error reading {path.name}"))
            return False
    
    def verify_all(self) -> bool:
        """Run all verification checks."""
        print("\n" + "="*60)
        print("  BRONZE TIER VERIFICATION")
        print("  AI Employee Hackathon")
        print("="*60 + "\n")
        
        # Requirement 1: Dashboard.md and Company_Handbook.md
        print("📋 Requirement 1: Obsidian Vault Core Files")
        print("-" * 40)
        self.check_file(self.vault_path / 'Dashboard.md', 'Dashboard.md')
        self.check_file(self.vault_path / 'Company_Handbook.md', 'Company_Handbook.md')
        self.check_file(self.vault_path / 'Business_Goals.md', 'Business_Goals.md')
        
        # Check Dashboard content
        self.check_file_content(
            self.vault_path / 'Dashboard.md',
            'last_updated',
            'Dashboard has metadata'
        )
        
        # Check Handbook content
        self.check_file_content(
            self.vault_path / 'Company_Handbook.md',
            'Rules of Engagement',
            'Handbook has rules'
        )
        
        print()
        
        # Requirement 2: Basic folder structure
        print("📁 Requirement 2: Folder Structure")
        print("-" * 40)
        self.check_directory(self.vault_path / 'Inbox', 'Inbox folder')
        self.check_directory(self.vault_path / 'Needs_Action', 'Needs_Action folder')
        self.check_directory(self.vault_path / 'Done', 'Done folder')
        self.check_directory(self.vault_path / 'Accounting', 'Accounting folder')
        self.check_directory(self.vault_path / 'Plans', 'Plans folder')
        self.check_directory(self.vault_path / 'Pending_Approval', 'Pending_Approval folder')
        print()
        
        # Requirement 3: Working Watcher script
        print("👁️ Requirement 3: File System Watcher")
        print("-" * 40)
        self.check_file(self.vault_path / 'watchers' / 'base_watcher.py', 'base_watcher.py')
        self.check_file(self.vault_path / 'watchers' / 'filesystem_watcher.py', 'filesystem_watcher.py')
        self.check_file(self.vault_path / 'watchers' / 'requirements.txt', 'requirements.txt')
        
        # Check watcher has required classes
        self.check_file_content(
            self.vault_path / 'watchers' / 'filesystem_watcher.py',
            'class FileSystemWatcher',
            'FileSystemWatcher class exists'
        )
        self.check_file_content(
            self.vault_path / 'watchers' / 'base_watcher.py',
            'class BaseWatcher',
            'BaseWatcher class exists'
        )
        print()
        
        # Requirement 4: Claude Code integration
        print("🤖 Requirement 4: Claude Code Integration")
        print("-" * 40)
        self.check_file(self.vault_path / 'orchestrator.py', 'orchestrator.py')
        self.check_file(self.vault_path / 'ralph_wiggum_plugin.py', 'ralph_wiggum_plugin.py')
        self.check_file(self.vault_path / 'claude_mcp_config.json', 'claude_mcp_config.json')
        
        # Check orchestrator has required functionality
        self.check_file_content(
            self.vault_path / 'orchestrator.py',
            'class AIEmployeeOrchestrator',
            'Orchestrator class exists'
        )
        self.check_file_content(
            self.vault_path / 'orchestrator.py',
            'process_item',
            'Process item method exists'
        )
        print()
        
        # Requirement 5: Agent Skills
        print("🎯 Requirement 5: Agent Skills Configuration")
        print("-" * 40)
        self.check_file(self.vault_path / 'skills' / 'README.md', 'skills README.md')
        self.check_file_content(
            self.vault_path / 'skills' / 'README.md',
            'Agent Skills',
            'Skills documentation exists'
        )
        print()
        
        # Requirement 6: Startup scripts
        print("🚀 Requirement 6: Startup Scripts")
        print("-" * 40)
        self.check_file(self.vault_path / 'start_watcher.bat', 'start_watcher.bat')
        self.check_file(self.vault_path / 'start_orchestrator.bat', 'start_orchestrator.bat')
        self.check_file(self.vault_path / 'start_watcher.sh', 'start_watcher.sh')
        self.check_file(self.vault_path / 'start_orchestrator.sh', 'start_orchestrator.sh')
        print()
        
        # Requirement 7: Documentation
        print("📚 Requirement 7: Documentation")
        print("-" * 40)
        self.check_file(self.vault_path / 'README.md', 'README.md')
        self.check_file_content(
            self.vault_path / 'README.md',
            'Bronze Tier',
            'README documents Bronze Tier'
        )
        print()
        
        # Summary
        print("="*60)
        print("  VERIFICATION SUMMARY")
        print("="*60 + "\n")
        
        passed = sum(1 for _, result, _ in self.results if result)
        total = len(self.results)
        percentage = (passed / total * 100) if total > 0 else 0
        
        print(f"  Checks Passed: {passed}/{total} ({percentage:.1f}%)")
        print()
        
        # Show failed checks
        failed = [(desc, status) for desc, result, status in self.results if not result]
        if failed:
            print("  ❌ Failed Checks:")
            for desc, status in failed:
                print(f"     - {desc}")
            print()
        else:
            print("  ✅ ALL BRONZE TIER REQUIREMENTS MET!\n")
        
        # Final status
        if percentage >= 100:
            print("  🏆 BRONZE TIER COMPLETE!")
            print("  Your AI Employee foundation is ready to use.")
            print("\n  Next steps:")
            print("  1. Run: start_watcher.bat (or ./start_watcher.sh)")
            print("  2. Drop files in Inbox/")
            print("  3. Run: start_orchestrator.bat (or ./start_orchestrator.sh)")
            return True
        else:
            print("  ⚠️  SOME REQUIREMENTS MISSING")
            print("  Please review failed checks above.")
            return False


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Verify Bronze Tier implementation'
    )
    parser.add_argument(
        'vault_path',
        nargs='?',
        default=None,
        help='Path to AI Employee Vault'
    )
    
    args = parser.parse_args()
    
    # Determine vault path
    if args.vault_path:
        vault_path = Path(args.vault_path)
    else:
        # Default to script directory
        vault_path = Path(__file__).parent
    
    # Run verification
    verifier = BronzeTierVerifier(vault_path)
    success = verifier.verify_all()
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
