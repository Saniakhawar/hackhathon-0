"""
Ralph Wiggum Plugin for AI Employee - Keeps Claude working until tasks are complete.

This is a Claude Code plugin that implements the "Ralph Wiggum" pattern:
- Intercepts Claude's exit
- Checks if task is complete
- Re-injects prompt if incomplete
- Continues until max iterations or completion

Reference: https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum
"""

import os
import sys
from pathlib import Path
from typing import Optional


class RalphWiggumPlugin:
    """
    Ralph Wiggum plugin for autonomous multi-step task completion.
    """
    
    def __init__(self, vault_path: str, max_iterations: int = 10):
        """
        Initialize the plugin.
        
        Args:
            vault_path: Path to the Obsidian vault
            max_iterations: Maximum iterations before giving up
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done_folder = self.vault_path / 'Done'
        self.max_iterations = max_iterations
        self.current_iteration = 0
    
    def is_task_complete(self, item_filename: str) -> bool:
        """
        Check if the task is complete.
        
        A task is complete if:
        - The file has been moved to /Done
        - OR the file no longer exists in /Needs_Action
        
        Args:
            item_filename: Name of the original action file
            
        Returns:
            True if task is complete
        """
        # Check if file moved to Done
        done_file = self.done_folder / item_filename
        if done_file.exists():
            return True
        
        # Check if file still in Needs_Action
        needs_action_file = self.needs_action / item_filename
        if not needs_action_file.exists():
            # File was moved somewhere (hopefully Done or Pending_Approval)
            return True
        
        return False
    
    def should_continue(self, item_filename: str) -> bool:
        """
        Check if Claude should continue working.
        
        Args:
            item_filename: Name of the action file
            
        Returns:
            True if Claude should continue working
        """
        self.current_iteration += 1
        
        # Check iteration limit
        if self.current_iteration > self.max_iterations:
            print(f"\n⚠️  Max iterations ({self.max_iterations}) reached. Stopping.")
            return False
        
        # Check if task is complete
        if self.is_task_complete(item_filename):
            print(f"\n✅ Task complete! File processed.")
            return False
        
        # Continue working
        print(f"\n🔄 Task incomplete. Iteration {self.current_iteration}/{self.max_iterations}")
        print("   Re-injecting prompt to continue...\n")
        return True
    
    def get_status(self) -> dict:
        """
        Get current plugin status.
        
        Returns:
            Dict with status information
        """
        return {
            'vault_path': str(self.vault_path),
            'max_iterations': self.max_iterations,
            'current_iteration': self.current_iteration,
            'pending_items': len(list(self.needs_action.glob('*.md'))),
        }


def main():
    """CLI interface for the plugin."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Ralph Wiggum Plugin - Check task completion status'
    )
    parser.add_argument(
        'vault_path',
        help='Path to Obsidian vault'
    )
    parser.add_argument(
        '--max-iterations',
        type=int,
        default=10,
        help='Maximum iterations (default: 10)'
    )
    parser.add_argument(
        '--check',
        required=True,
        help='Check if specific file is complete'
    )
    
    args = parser.parse_args()
    
    plugin = RalphWiggumPlugin(args.vault_path, args.max_iterations)
    
    is_complete = plugin.is_task_complete(args.check)
    print(f'Task "{args.check}": {"COMPLETE" if is_complete else "INCOMPLETE"}')
    
    sys.exit(0 if is_complete else 1)


if __name__ == '__main__':
    main()
