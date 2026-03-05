"""
File System Watcher - Monitors a drop folder for new files.

This watcher monitors the /Inbox folder for new files dropped by the user.
When a file is detected, it creates a corresponding action file in /Needs_Action
for Claude Code to process.

This is the Bronze Tier watcher - simple, local, and requires no external APIs.
"""

import time
import logging
import hashlib
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

from base_watcher import BaseWatcher

# Configure logging
logger = logging.getLogger(__name__)


class DropFolderHandler(FileSystemEventHandler):
    """
    Event handler for file system drop folder.
    
    Watches for new files and triggers the watcher to process them.
    """
    
    def __init__(self, watcher: 'FileSystemWatcher'):
        """
        Initialize the handler.
        
        Args:
            watcher: The FileSystemWatcher instance to notify
        """
        self.watcher = watcher
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def on_created(self, event):
        """
        Handle file creation events.
        
        Args:
            event: File system event
        """
        if event.is_directory:
            return
        
        self.logger.info(f'File created: {event.src_path}')
        self.watcher.process_new_file(Path(event.src_path))


class FileSystemWatcher(BaseWatcher):
    """
    Watcher for file system drop folder.
    
    Monitors the /Inbox folder for new files and creates action files
    in /Needs_Action for Claude Code to process.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 5):
        """
        Initialize the file system watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            check_interval: Seconds between checks (default: 5 for responsive UI)
        """
        super().__init__(vault_path, check_interval)
        self.drop_folder = self.vault_path / 'Inbox'
        self.file_hashes: Dict[str, str] = {}
        self.observer: Optional[Observer] = None
        
        # Ensure drop folder exists
        self.drop_folder.mkdir(parents=True, exist_ok=True)
        
        # Load existing file hashes to avoid reprocessing on restart
        self._load_existing_files()
    
    def _load_existing_files(self):
        """Load hashes of existing files to avoid reprocessing."""
        try:
            for file_path in self.drop_folder.iterdir():
                if file_path.is_file() and not file_path.name.startswith('.'):
                    file_hash = self._calculate_hash(file_path)
                    self.file_hashes[str(file_path)] = file_hash
                    self.processed_ids.add(file_hash)
            
            self.logger.info(f'Loaded {len(self.file_hashes)} existing file(s)')
        except Exception as e:
            self.logger.error(f'Error loading existing files: {e}')
    
    def _calculate_hash(self, file_path: Path) -> str:
        """
        Calculate SHA256 hash of a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            SHA256 hash string
        """
        try:
            sha256_hash = hashlib.sha256()
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b''):
                    sha256_hash.update(chunk)
            return sha256_hash.hexdigest()
        except Exception as e:
            self.logger.error(f'Error calculating hash for {file_path}: {e}')
            return ''
    
    def get_item_id(self, item: Dict[str, Any]) -> str:
        """
        Get unique identifier for item (file hash).
        
        Args:
            item: Item dict containing file path
            
        Returns:
            File hash as unique identifier
        """
        return item.get('hash', '')
    
    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check for new files in the drop folder.
        
        Returns:
            List of new file items to process
        """
        new_items = []
        
        try:
            for file_path in self.drop_folder.iterdir():
                if file_path.is_file() and not file_path.name.startswith('.'):
                    # Skip markdown files (already processed)
                    if file_path.suffix.lower() == '.md':
                        continue
                    
                    file_hash = self._calculate_hash(file_path)
                    str_path = str(file_path)
                    
                    # Check if this is a new file
                    if str_path not in self.file_hashes:
                        self.logger.info(f'New file detected: {file_path.name}')
                        new_items.append({
                            'type': 'file_drop',
                            'path': str(file_path),
                            'name': file_path.name,
                            'size': file_path.stat().st_size,
                            'hash': file_hash,
                            'created': datetime.fromtimestamp(
                                file_path.stat().st_ctime
                            ).isoformat(),
                        })
        except Exception as e:
            self.logger.error(f'Error checking for new files: {e}')
        
        return new_items
    
    def process_new_file(self, file_path: Path):
        """
        Process a newly detected file.
        
        Args:
            file_path: Path to the new file
        """
        try:
            file_hash = self._calculate_hash(file_path)
            
            if file_hash and file_hash not in self.processed_ids:
                item = {
                    'type': 'file_drop',
                    'path': str(file_path),
                    'name': file_path.name,
                    'size': file_path.stat().st_size,
                    'hash': file_hash,
                    'created': datetime.fromtimestamp(
                        file_path.stat().st_ctime
                    ).isoformat(),
                }
                
                action_file = self.create_action_file(item)
                
                if action_file:
                    self.file_hashes[str(file_path)] = file_hash
                    self.processed_ids.add(file_hash)
                    self.logger.info(f'Processed new file: {file_path.name}')
        
        except Exception as e:
            self.logger.error(f'Error processing new file: {e}')
    
    def create_action_file(self, item: Dict[str, Any]) -> Optional[Path]:
        """
        Create a .md action file in Needs_Action folder.
        
        Args:
            item: The file item to process
            
        Returns:
            Path to created file, or None if creation failed
        """
        try:
            # Generate filename
            safe_name = ''.join(
                c for c in item['name'] 
                if c.isalnum() or c in '._- '
            ).strip()
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'FILE_{timestamp}_{safe_name}.md'
            filepath = self.needs_action / filename
            
            # Format content
            metadata = self.format_metadata(item)
            
            content = f'''{metadata}

# File Drop: {item['name']}

## File Details

| Property | Value |
|----------|-------|
| **Original Name** | {item['name']} |
| **Size** | {self._format_size(item['size'])} |
| **Detected** | {item['created']} |
| **Hash** | `{item['hash'][:16]}...` |

## Content

*File content available at: `{item['path']}`*

## Suggested Actions

- [ ] Review file content
- [ ] Categorize and move to appropriate folder
- [ ] Extract action items if any
- [ ] Move original file to /Done when processed

---

*Generated by FileSystemWatcher*
'''
            
            # Write file
            filepath.write_text(content, encoding='utf-8')
            
            self.logger.info(f'Created action file: {filename}')
            return filepath
            
        except Exception as e:
            self.logger.error(f'Error creating action file: {e}')
            return None
    
    def _format_size(self, size_bytes: int) -> str:
        """
        Format file size in human-readable format.
        
        Args:
            size_bytes: Size in bytes
            
        Returns:
            Formatted size string
        """
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f'{size_bytes:.1f} {unit}'
            size_bytes /= 1024
        return f'{size_bytes:.1f} TB'
    
    def run_with_observer(self):
        """
        Run the watcher with real-time file system observer.
        
        This provides instant detection instead of polling.
        """
        self.running = True
        self.logger.info(f'Starting FileSystemWatcher with observer')
        self.logger.info(f'Watching folder: {self.drop_folder}')
        
        event_handler = DropFolderHandler(self)
        self.observer = Observer()
        self.observer.schedule(event_handler, str(self.drop_folder), recursive=False)
        self.observer.start()
        
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.logger.info('Watcher stopped by user')
        finally:
            self.observer.stop()
            self.observer.join()
            self.running = False
            self.logger.info('FileSystemWatcher stopped')
    
    def stop(self):
        """Stop the watcher."""
        self.running = False
        if self.observer:
            self.observer.stop()
            self.logger.info('Stopping observer...')


def main():
    """Main entry point for running the watcher."""
    import sys
    
    # Get vault path from argument or use default
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        # Default to AI_Employee_Vault in same directory as script
        vault_path = str(Path(__file__).parent)
    
    # Create and run watcher
    watcher = FileSystemWatcher(vault_path, check_interval=5)
    
    print(f'👁️  FileSystemWatcher starting...')
    print(f'📁 Watching: {watcher.drop_folder}')
    print(f'📝 Action files: {watcher.needs_action}')
    print(f'⏱️  Check interval: {watcher.check_interval}s')
    print(f'\nPress Ctrl+C to stop\n')
    
    # Run with observer for real-time detection
    watcher.run_with_observer()


if __name__ == '__main__':
    main()
