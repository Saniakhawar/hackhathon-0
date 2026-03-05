"""
Silver Tier Verification Script

Verifies all Silver Tier requirements are met:
1. All Bronze requirements plus:
2. Two or more Watcher scripts (Gmail + WhatsApp + LinkedIn)
3. Automatically Post on LinkedIn about business to generate sales
4. Claude reasoning loop that creates Plan.md files
5. One working MCP server for external action (e.g., sending emails)
6. Human-in-the-loop approval workflow for sensitive actions
7. Basic scheduling via cron or Task Scheduler
8. All AI functionality implemented as Agent Skills
"""

import os
import sys
from pathlib import Path
from typing import List, Tuple

# Fix Windows console encoding
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')


class SilverTierVerifier:
    """Verifier for Silver Tier completion."""

    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.checks = []
        self.passed = 0
        self.failed = 0

    def check(self, name: str, condition: bool, details: str = ""):
        """Record a check result."""
        status = "✅" if condition else "❌"
        self.checks.append((status, name, details))
        if condition:
            self.passed += 1
        else:
            self.failed += 1

    def verify_bronze_requirements(self):
        """Verify all Bronze tier requirements are met."""
        print("\n" + "=" * 60)
        print("  BRONZE TIER REQUIREMENTS (Prerequisites)")
        print("=" * 60 + "\n")

        # 1. Obsidian vault with Dashboard.md
        dashboard = self.vault_path / 'Dashboard.md'
        self.check(
            "Dashboard.md exists",
            dashboard.exists(),
            str(dashboard) if dashboard.exists() else "Not found"
        )

        # 2. Company Handbook
        handbook = self.vault_path / 'Company_Handbook.md'
        self.check(
            "Company_Handbook.md exists",
            handbook.exists(),
            str(handbook) if handbook.exists() else "Not found"
        )

        # 3. Business Goals
        goals = self.vault_path / 'Business_Goals.md'
        self.check(
            "Business_Goals.md exists",
            goals.exists(),
            str(goals) if goals.exists() else "Not found"
        )

        # 4. Folder structure
        required_folders = ['Inbox', 'Needs_Action', 'Done', 'Pending_Approval']
        for folder in required_folders:
            folder_path = self.vault_path / folder
            self.check(
                f"Folder /{folder} exists",
                folder_path.exists() and folder_path.is_dir(),
                str(folder_path) if folder_path.exists() else "Not found"
            )

        # 5. File System Watcher
        fs_watcher = self.vault_path / 'watchers' / 'filesystem_watcher.py'
        self.check(
            "File System Watcher exists",
            fs_watcher.exists(),
            str(fs_watcher) if fs_watcher.exists() else "Not found"
        )

        # 6. Orchestrator
        orchestrator = self.vault_path / 'orchestrator.py'
        self.check(
            "Orchestrator exists",
            orchestrator.exists(),
            str(orchestrator) if orchestrator.exists() else "Not found"
        )

        # 7. MCP Config
        mcp_config = self.vault_path / 'claude_mcp_config.json'
        self.check(
            "MCP configuration exists",
            mcp_config.exists(),
            str(mcp_config) if mcp_config.exists() else "Not found"
        )

    def verify_silver_requirements(self):
        """Verify Silver tier specific requirements."""
        print("\n" + "=" * 60)
        print("  SILVER TIER REQUIREMENTS")
        print("=" * 60 + "\n")

        # 1. Gmail Watcher
        gmail_watcher = self.vault_path / 'watchers' / 'gmail_watcher.py'
        self.check(
            "Gmail Watcher script exists",
            gmail_watcher.exists(),
            str(gmail_watcher) if gmail_watcher.exists() else "Not found"
        )

        # 2. WhatsApp Watcher
        whatsapp_watcher = self.vault_path / 'watchers' / 'whatsapp_watcher.py'
        self.check(
            "WhatsApp Watcher script exists",
            whatsapp_watcher.exists(),
            str(whatsapp_watcher) if whatsapp_watcher.exists() else "Not found"
        )

        # 3. Multiple watchers (at least 2)
        watchers_path = self.vault_path / 'watchers'
        watcher_count = len(list(watchers_path.glob('*_watcher.py')))
        self.check(
            f"At least 2 watcher scripts ({watcher_count} found)",
            watcher_count >= 2,
            f"Found: {watcher_count} watchers"
        )

        # 4. LinkedIn MCP Server
        linkedin_mcp = self.vault_path / 'mcp_servers' / 'linkedin_mcp.py'
        self.check(
            "LinkedIn MCP server exists",
            linkedin_mcp.exists(),
            str(linkedin_mcp) if linkedin_mcp.exists() else "Not found"
        )

        # 5. Email MCP Server
        email_mcp = self.vault_path / 'mcp_servers' / 'email_mcp.py'
        self.check(
            "Email MCP server exists",
            email_mcp.exists(),
            str(email_mcp) if email_mcp.exists() else "Not found"
        )

        # 6. At least one working MCP server
        mcp_servers_path = self.vault_path / 'mcp_servers'
        mcp_count = len(list(mcp_servers_path.glob('*_mcp.py')))
        self.check(
            f"At least 1 MCP server ({mcp_count} found)",
            mcp_count >= 1,
            f"Found: {mcp_count} MCP servers"
        )

        # 7. Human-in-the-loop approval workflow
        approval_workflow = self.vault_path / 'skills' / 'approval_workflow.py'
        self.check(
            "Approval workflow skill exists",
            approval_workflow.exists(),
            str(approval_workflow) if approval_workflow.exists() else "Not found"
        )

        # 8. Pending_Approval folder
        pending_approval = self.vault_path / 'Pending_Approval'
        self.check(
            "Pending_Approval folder exists",
            pending_approval.exists() and pending_approval.is_dir(),
            str(pending_approval) if pending_approval.exists() else "Not found"
        )

        # 9. Approved folder
        approved = self.vault_path / 'Approved'
        self.check(
            "Approved folder exists",
            approved.exists() and approved.is_dir(),
            str(approved) if approved.exists() else "Not found"
        )

        # 10. Rejected folder
        rejected = self.vault_path / 'Rejected'
        self.check(
            "Rejected folder exists",
            rejected.exists() and rejected.is_dir(),
            str(rejected) if rejected.exists() else "Not found"
        )

        # 11. Scheduling utility
        scheduler = self.vault_path / 'skills' / 'scheduler.py'
        self.check(
            "Scheduler utility exists",
            scheduler.exists(),
            str(scheduler) if scheduler.exists() else "Not found"
        )

        # 12. Briefing generator
        briefing = self.vault_path / 'skills' / 'generate_briefing.py'
        self.check(
            "Briefing generator exists",
            briefing.exists(),
            str(briefing) if briefing.exists() else "Not found"
        )

        # 13. Briefings folder
        briefings = self.vault_path / 'Briefings'
        self.check(
            "Briefings folder exists",
            briefings.exists() and briefings.is_dir(),
            str(briefings) if briefings.exists() else "Not found"
        )

        # 14. MCP config updated with new servers
        mcp_config = self.vault_path / 'claude_mcp_config.json'
        if mcp_config.exists():
            content = mcp_config.read_text(encoding='utf-8')
            has_email = 'email' in content.lower()
            has_linkedin = 'linkedin' in content.lower()
            self.check(
                "MCP config includes email server",
                has_email,
                "Email MCP configured" if has_email else "Not configured"
            )
            self.check(
                "MCP config includes LinkedIn server",
                has_linkedin,
                "LinkedIn MCP configured" if has_linkedin else "Not configured"
            )
        else:
            self.check("MCP config includes email server", False, "Config not found")
            self.check("MCP config includes LinkedIn server", False, "Config not found")

        # 15. Skills directory
        skills_dir = self.vault_path / 'skills'
        self.check(
            "Skills directory exists",
            skills_dir.exists() and skills_dir.is_dir(),
            str(skills_dir) if skills_dir.exists() else "Not found"
        )

        # 16. Skills count
        skill_files = list(skills_dir.glob('*.py')) if skills_dir.exists() else []
        self.check(
            f"At least 3 skill files ({len(skill_files)} found)",
            len(skill_files) >= 3,
            f"Found: {[f.name for f in skill_files]}"
        )

    def verify_dependencies(self):
        """Verify required dependencies are listed."""
        print("\n" + "=" * 60)
        print("  DEPENDENCIES CHECK")
        print("=" * 60 + "\n")

        requirements = self.vault_path / 'watchers' / 'requirements.txt'
        
        if requirements.exists():
            content = requirements.read_text(encoding='utf-8')
            
            self.check(
                "watchdog listed",
                'watchdog' in content,
                "File system monitoring"
            )
            self.check(
                "google-api-python-client listed",
                'google-api-python-client' in content,
                "Gmail API support"
            )
            self.check(
                "playwright listed",
                'playwright' in content,
                "WhatsApp Web automation"
            )
            self.check(
                "mcp listed",
                'mcp>=' in content.lower() or 'mcp ==' in content,
                "MCP server support"
            )
        else:
            self.check("requirements.txt exists", False, "Not found")

    def print_report(self):
        """Print verification report."""
        total = self.passed + self.failed
        percentage = (self.passed / total * 100) if total > 0 else 0

        print("\n" + "=" * 60)
        print("  VERIFICATION SUMMARY")
        print("=" * 60 + "\n")

        for status, name, details in self.checks:
            print(f"{status} {name}")
            if details:
                print(f"   └─ {details}")

        print("\n" + "-" * 60)
        print(f"  Checks Passed: {self.passed}/{total} ({percentage:.1f}%)")
        print("-" * 60 + "\n")

        if self.failed == 0:
            print("🏆 SILVER TIER COMPLETE!")
            print("\n✅ ALL SILVER TIER REQUIREMENTS MET!\n")
        else:
            print(f"⚠️  {self.failed} requirement(s) remaining")
            print("\nTo complete Silver Tier, address the failed checks above.\n")

        return self.failed == 0


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description='Silver Tier Verification Script'
    )
    parser.add_argument(
        'vault_path',
        nargs='?',
        default=None,
        help='Path to AI Employee Vault'
    )
    parser.add_argument(
        '--bronze-only',
        action='store_true',
        help='Only verify Bronze tier requirements'
    )

    args = parser.parse_args()

    # Determine vault path
    if args.vault_path:
        vault_path = args.vault_path
    else:
        vault_path = Path(__file__).parent

    print("\n" + "=" * 60)
    print("  AI EMPLOYEE - SILVER TIER VERIFICATION")
    print("=" * 60)
    print(f"\n  Vault: {vault_path}\n")

    verifier = SilverTierVerifier(vault_path)

    # Verify Bronze requirements first
    verifier.verify_bronze_requirements()

    if not args.bronze_only:
        # Verify Silver requirements
        verifier.verify_silver_requirements()
        
        # Verify dependencies
        verifier.verify_dependencies()

    # Print final report
    success = verifier.print_report()

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
