"""
AI Employee Orchestrator - Triggers Qwen Code to process action items.

This script is the "brain" of the AI Employee system. It:
1. Checks for items in /Needs_Action
2. Triggers Qwen Code to process them
3. Uses the Ralph Wiggum pattern for multi-step completion
4. Updates the dashboard with results

Silver Tier: Enhanced orchestration with Qwen Code as the reasoning engine.
"""

import subprocess
import sys
import os
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AIEmployeeOrchestrator:
    """
    Orchestrator for AI Employee operations.

    Triggers Qwen Code to process action items and manages
    the overall workflow. Uses Qwen Code as the reasoning engine.
    """

    def __init__(self, vault_path: str):
        """
        Initialize the orchestrator.

        Args:
            vault_path: Path to the Obsidian vault root
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done_folder = self.vault_path / 'Done'
        self.dashboard = self.vault_path / 'Dashboard.md'
        self.handbook = self.vault_path / 'Company_Handbook.md'
        self.logger = logging.getLogger(self.__class__.__name__)

        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.done_folder.mkdir(parents=True, exist_ok=True)
    
    def get_pending_items(self) -> List[Path]:
        """
        Get list of pending action items.
        
        Returns:
            List of paths to .md files in Needs_Action
        """
        try:
            items = [
                f for f in self.needs_action.iterdir()
                if f.is_file() and f.suffix == '.md'
            ]
            return sorted(items, key=lambda f: f.stat().st_mtime)
        except Exception as e:
            self.logger.error(f'Error getting pending items: {e}')
            return []
    
    def get_pending_count(self) -> int:
        """Get count of pending items."""
        return len(self.get_pending_items())

    def create_qwen_prompt(self, item_path: Path) -> str:
        """
        Create the Qwen Code prompt for processing an item.

        Args:
            item_path: Path to the action item file

        Returns:
            Prompt string for Qwen Code
        """
        item_content = item_path.read_text(encoding='utf-8')

        prompt = f'''
You are the AI Employee. Process the following action item according to the Company Handbook.

## Action Item to Process

File: {item_path.name}

### Content
{item_content}

## Your Tasks

1. **Read** the Company Handbook at {self.handbook} for rules of engagement
2. **Analyze** the action item - what needs to be done?
3. **Execute** any actions that don't require approval
4. **Create approval requests** for actions that need human review
5. **Update the Dashboard** at {self.dashboard} with progress
6. **Move this file** to /Done when complete (or /Pending_Approval if approval needed)

## Output Requirements

- Be concise and action-oriented
- Follow the Company Handbook rules
- Log all actions taken
- Create clear approval requests when needed
- Never execute financial transactions without approval
- Never send external communications without approval (Silver tier requires approval)

## Available MCP Servers

- **filesystem**: Read/write files in the vault
- **email**: Send emails (requires approval via /Pending_Approval)
- **linkedin**: Post to LinkedIn (requires approval via /Pending_Approval)

Process this item now. When complete, output: <promise>TASK_COMPLETE</promise>
'''
        return prompt

    def process_item(self, item_path: Path, qwen_command: str = 'claude') -> bool:
        """
        Process a single action item with Claude Code.

        Args:
            item_path: Path to the action item
            qwen_command: CLI command (default: 'claude')

        Returns:
            True if processing succeeded, False otherwise
        """
        self.logger.info(f'Processing item: {item_path.name}')

        try:
            # Create prompt
            prompt = self.create_qwen_prompt(item_path)

            # On Windows, use claude.cmd or qwen.cmd
            import platform
            import shutil

            if platform.system() == 'Windows':
                # Try claude first, then qwen
                cmd_to_use = shutil.which('claude.cmd') or shutil.which('claude') or shutil.which('qwen.cmd') or shutil.which('qwen') or 'claude'
            else:
                cmd_to_use = qwen_command

            # Run Claude Code with the prompt
            # Using --continue to allow multi-turn conversation
            result = subprocess.run(
                [cmd_to_use, '--continue'],
                input=prompt,
                capture_output=True,
                text=True,
                timeout=300,  # 5 minute timeout
                encoding='utf-8',
                shell=(platform.system() == 'Windows'),  # Use shell on Windows
                env={**os.environ, 'CLAUDE_CODE_INTERACTIVE': '0'}  # Non-interactive mode
            )

            # Check for completion
            if 'TASK_COMPLETE' in result.stdout or result.returncode == 0:
                self.logger.info(f'Successfully processed: {item_path.name}')
                return True
            else:
                self.logger.warning(f'Processing may be incomplete: {item_path.name}')
                self.logger.debug(f'Stdout: {result.stdout[:500]}')
                self.logger.debug(f'Stderr: {result.stderr[:500]}')
                return False

        except subprocess.TimeoutExpired:
            self.logger.error(f'Timeout processing {item_path.name}')
            return False
        except FileNotFoundError as e:
            self.logger.error(f'Qwen CLI not found: {e}')
            print(f'\nError: Qwen CLI not found')
            print('Qwen Code should be installed via npm.')
            print('Try running: qwen --version')
            return False
        except Exception as e:
            self.logger.error(f'Error processing item: {e}')
            return False
    
    def process_all_pending(self, qwen_command: str = 'qwen') -> dict:
        """
        Process all pending action items.
        
        Args:
            qwen_command: Qwen CLI command
            
        Returns:
            Dict with processing results
        """
        results = {
            'processed': 0,
            'succeeded': 0,
            'failed': 0,
            'items': []
        }
        
        items = self.get_pending_items()
        
        if not items:
            self.logger.info('No pending items to process')
            return results
        
        self.logger.info(f'Found {len(items)} pending item(s)')
        
        for item in items:
            results['processed'] += 1
            
            success = self.process_item(item, qwen_command)
            
            if success:
                results['succeeded'] += 1
                results['items'].append({
                    'name': item.name,
                    'status': 'success'
                })
            else:
                results['failed'] += 1
                results['items'].append({
                    'name': item.name,
                    'status': 'failed'
                })
        
        return results
    
    def update_dashboard(self, results: dict):
        """
        Update the dashboard with processing results.
        
        Args:
            results: Processing results dict
        """
        try:
            if not self.dashboard.exists():
                self.logger.warning('Dashboard not found, skipping update')
                return
            
            content = self.dashboard.read_text(encoding='utf-8')
            
            # Update timestamp
            timestamp = datetime.now().strftime('%Y-%m-%dT%H:%M:%SZ')
            content = content.replace(
                'last_updated: XXXX-XX-XXTXX:XX:XXZ',
                f'last_updated: {timestamp}'
            )
            
            # If pattern not found, try alternative
            if 'last_updated: XXXX' in content:
                content = content.replace(
                    'last_updated: XXXX',
                    f'last_updated: {timestamp}'
                )
            
            # Update activity log
            activity_section = '## Recent Activity\n'
            activity_entry = f'- **{timestamp}**: Processed {results["processed"]} items ({results["succeeded"]} succeeded, {results["failed"]} failed)\n'
            
            if activity_section in content:
                # Insert after the section header
                idx = content.index(activity_section) + len(activity_section)
                content = content[:idx] + activity_entry + content[idx:]
            else:
                # Add activity section before Quick Links
                if '## Quick Links' in content:
                    content = content.replace(
                        '## Quick Links',
                        f'## Recent Activity\n{activity_entry}\n\n## Quick Links'
                    )
            
            # Update counts
            pending_count = self.get_pending_count()
            content = self._update_table_value(
                content, '⚠️ Needs Action', str(pending_count)
            )
            
            self.dashboard.write_text(content, encoding='utf-8')
            self.logger.info('Dashboard updated')
            
        except Exception as e:
            self.logger.error(f'Error updating dashboard: {e}')
    
    def _update_table_value(self, content: str, label: str, value: str) -> str:
        """Update a value in a markdown table."""
        lines = content.split('\n')
        new_lines = []
        
        for i, line in enumerate(lines):
            if label in line and '|' in line:
                # This is the row we want to update
                parts = line.split('|')
                if len(parts) >= 3:
                    parts[2] = f' {value} '
                    line = '|'.join(parts)
            new_lines.append(line)
        
        return '\n'.join(new_lines)
    
    def run_daemon(self, qwen_command: str = 'qwen', check_interval: int = 60):
        """
        Run as a daemon, periodically checking for items.
        
        Args:
            qwen_command: Qwen CLI command
            check_interval: Seconds between checks
        """
        import time
        
        self.logger.info(f'Starting AI Employee Orchestrator daemon')
        self.logger.info(f'Check interval: {check_interval}s')
        self.logger.info(f'Vault: {self.vault_path}')
        
        try:
            while True:
                results = self.process_all_pending(qwen_command)
                
                if results['processed'] > 0:
                    self.update_dashboard(results)
                    self.logger.info(
                        f'Processed {results["processed"]} items: '
                        f'{results["succeeded"]} succeeded, {results["failed"]} failed'
                    )
                else:
                    self.logger.debug('No items to process')
                
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            self.logger.info('Orchestrator stopped by user')


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description='AI Employee Orchestrator - Process action items with Qwen Code'
    )
    parser.add_argument(
        'vault_path',
        nargs='?',
        default=None,
        help='Path to Obsidian vault (default: AI_Employee_Vault in script directory)'
    )
    parser.add_argument(
        '--qwen',
        default='qwen',
        help='Qwen CLI command (default: qwen)'
    )
    parser.add_argument(
        '--daemon',
        action='store_true',
        help='Run as daemon (continuous monitoring)'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=60,
        help='Check interval in seconds (default: 60)'
    )
    parser.add_argument(
        '--once',
        action='store_true',
        help='Process once and exit'
    )

    args = parser.parse_args()

    # Determine vault path
    if args.vault_path:
        vault_path = args.vault_path
    else:
        # Default to parent directory of script
        vault_path = str(Path(__file__).parent)

    # Create orchestrator
    orchestrator = AIEmployeeOrchestrator(vault_path)

    print('[OK] AI Employee Orchestrator (Claude Code)')
    print(f'[INFO] Vault: {vault_path}')
    print(f'[INFO] AI: {args.qwen}')
    print()

    if args.daemon:
        print(f'[INFO] Running as daemon (interval: {args.interval}s)')
        print('Press Ctrl+C to stop\n')
        orchestrator.run_daemon(args.qwen, args.interval)
    else:
        # Process once
        print('Processing pending items...\n')
        results = orchestrator.process_all_pending(args.qwen)

        if results['processed'] > 0:
            orchestrator.update_dashboard(results)
            print('\n[OK] Results:')
            print(f'   Processed: {results["processed"]}')
            print(f'   Succeeded: {results["succeeded"]}')
            print(f'   Failed: {results["failed"]}')
        else:
            print('No pending items to process.')

        print()


if __name__ == '__main__':
    main()
