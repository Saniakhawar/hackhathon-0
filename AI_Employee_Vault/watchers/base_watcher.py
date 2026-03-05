"""
Base Watcher - Abstract base class for all AI Employee watchers.

Watchers are lightweight Python scripts that run continuously in the background,
monitoring various inputs and creating actionable files for Claude Code to process.

This follows the "Perception" layer of the AI Employee architecture.
"""

import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict, Any, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


class BaseWatcher(ABC):
    """
    Abstract base class for all watchers.
    
    All watchers follow this pattern:
    1. Continuously monitor a data source
    2. Detect new/updated items
    3. Create .md action files in Needs_Action folder
    4. Track processed items to avoid duplicates
    """
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize the watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            check_interval: Seconds between checks (default: 60)
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.inbox = self.vault_path / 'Inbox'
        self.check_interval = check_interval
        self.logger = logging.getLogger(self.__class__.__name__)
        self.processed_ids: set = set()
        self.running = False
        
        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.inbox.mkdir(parents=True, exist_ok=True)
        
    @abstractmethod
    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check the data source for new or updated items.
        
        Returns:
            List of new items to process (each as a dict)
        """
        pass
    
    @abstractmethod
    def create_action_file(self, item: Dict[str, Any]) -> Optional[Path]:
        """
        Create a .md action file in Needs_Action folder.
        
        Args:
            item: The item to process
            
        Returns:
            Path to created file, or None if creation failed
        """
        pass
    
    @abstractmethod
    def get_item_id(self, item: Dict[str, Any]) -> str:
        """
        Extract unique identifier from item.
        
        Args:
            item: The item to extract ID from
            
        Returns:
            Unique string identifier for the item
        """
        pass
    
    def format_metadata(self, item: Dict[str, Any]) -> str:
        """
        Format item metadata as YAML front matter.
        
        Args:
            item: The item to format
            
        Returns:
            YAML front matter string
        """
        metadata = {
            'type': item.get('type', 'unknown'),
            'source': self.__class__.__name__,
            'created': datetime.now().isoformat(),
            'status': 'pending',
        }
        
        # Add optional fields if present
        optional_fields = ['priority', 'from', 'to', 'subject', 'tags']
        for field in optional_fields:
            if field in item:
                metadata[field] = item[field]
        
        # Format as YAML
        yaml_lines = ['---']
        for key, value in metadata.items():
            yaml_lines.append(f'{key}: {value}')
        yaml_lines.append('---')
        
        return '\n'.join(yaml_lines)
    
    def format_content(self, item: Dict[str, Any]) -> str:
        """
        Format item content as Markdown.
        
        Args:
            item: The item to format
            
        Returns:
            Markdown content string
        """
        content = item.get('content', '')
        
        # Add suggested actions section
        actions = item.get('suggested_actions', [])
        if actions:
            content += '\n\n## Suggested Actions\n'
            for action in actions:
                content += f'- [ ] {action}\n'
        
        return content
    
    def run(self):
        """
        Main run loop for the watcher.
        
        Continuously checks for updates and creates action files.
        """
        self.running = True
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Check interval: {self.check_interval}s')
        
        try:
            while self.running:
                try:
                    items = self.check_for_updates()
                    
                    if items:
                        self.logger.info(f'Found {len(items)} new item(s)')
                        
                    for item in items:
                        try:
                            item_id = self.get_item_id(item)
                            
                            # Skip if already processed
                            if item_id in self.processed_ids:
                                continue
                            
                            # Create action file
                            filepath = self.create_action_file(item)
                            
                            if filepath:
                                self.processed_ids.add(item_id)
                                self.logger.info(f'Created action file: {filepath.name}')
                            
                        except Exception as e:
                            self.logger.error(f'Error processing item: {e}')
                    
                except Exception as e:
                    self.logger.error(f'Error in check loop: {e}')
                
                # Wait before next check
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info('Watcher stopped by user')
        finally:
            self.running = False
            self.logger.info(f'{self.__class__.__name__} stopped')
    
    def stop(self):
        """Stop the watcher."""
        self.running = False
        self.logger.info(f'Stopping {self.__class__.__name__}...')
