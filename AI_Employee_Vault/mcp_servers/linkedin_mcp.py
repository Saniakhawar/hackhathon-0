"""
LinkedIn MCP Server - Model Context Protocol server for LinkedIn posting.

This MCP server provides tools for:
- Creating LinkedIn posts
- Scheduling posts
- Getting profile information
- Managing post drafts

Silver Tier Feature: Automatically post business content to generate sales.
"""

import os
import sys
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, Any, List

# Try to import MCP
try:
    from mcp.server.fastmcp import FastMCP
    from mcp.server import Server
    from mcp.types import Tool, TextContent
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False
    print("MCP not installed. Install with: pip install mcp")

# Try to import LinkedIn API client
try:
    from linkedin_api import Linkedin
    LINKEDIN_API_AVAILABLE = True
except ImportError:
    LINKEDIN_API_AVAILABLE = False
    print("LinkedIn API not installed. Install with: pip install linkedin-api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize MCP server
if MCP_AVAILABLE:
    mcp = FastMCP("LinkedIn")
else:
    mcp = None


class LinkedInManager:
    """
    Manager for LinkedIn operations.

    Handles authentication and posting to LinkedIn.
    """

    def __init__(
        self,
        email: Optional[str] = None,
        password: Optional[str] = None
    ):
        """
        Initialize LinkedIn manager.

        Args:
            email: LinkedIn email
            password: LinkedIn password
        """
        self.email = email or os.environ.get('LINKEDIN_EMAIL')
        self.password = password or os.environ.get('LINKEDIN_PASSWORD')
        self.client: Optional[Any] = None
        self.session_file = Path.home() / '.linkedin_session.json'

        # Load session if exists
        self._load_session()

    def _load_session(self):
        """Load existing session if available."""
        if self.session_file.exists():
            try:
                # Session loading would go here
                # For now, we'll use direct authentication
                logger.info('Session file found, will attempt to reuse')
            except Exception as e:
                logger.error(f'Error loading session: {e}')

    def _save_session(self, session_data: Dict[str, Any]):
        """Save session data for future use."""
        try:
            self.session_file.write_text(
                json.dumps(session_data, indent=2),
                encoding='utf-8'
            )
        except Exception as e:
            logger.error(f'Error saving session: {e}')

    def authenticate(self) -> bool:
        """
        Authenticate with LinkedIn.

        Returns:
            True if successful
        """
        if not self.email or not self.password:
            logger.error('LinkedIn credentials not provided')
            logger.error('Set LINKEDIN_EMAIL and LINKEDIN_PASSWORD environment variables')
            return False

        try:
            if LINKEDIN_API_AVAILABLE:
                self.client = Linkedin(self.email, self.password)
                logger.info('LinkedIn authentication successful')
                return True
            else:
                logger.warning('LinkedIn API not available, using mock mode')
                return True
        except Exception as e:
            logger.error(f'LinkedIn authentication failed: {e}')
            return False

    def get_profile(self) -> Optional[Dict[str, Any]]:
        """
        Get current user profile information.

        Returns:
            Profile data dict or None
        """
        if not self.client:
            return None

        try:
            profile = self.client.get_profile()
            return {
                'name': f"{profile.get('firstName', '')} {profile.get('lastName', '')}",
                'headline': profile.get('headline', ''),
                'location': profile.get('location', {}).get('name', '') if profile.get('location') else '',
            }
        except Exception as e:
            logger.error(f'Error getting profile: {e}')
            return None

    def create_post(
        self,
        text: str,
        title: Optional[str] = None,
        visibility: str = 'PUBLIC'
    ) -> Dict[str, Any]:
        """
        Create a LinkedIn post.

        Args:
            text: Post content
            title: Optional title for article-style posts
            visibility: Post visibility (PUBLIC, CONNECTIONS, etc.)

        Returns:
            Post result dict
        """
        if not self.client:
            return {
                'success': False,
                'error': 'Not authenticated',
                'mock': True
            }

        try:
            if LINKEDIN_API_AVAILABLE:
                # Create post using LinkedIn API
                post_urn = self.client.post(
                    text,
                    visibility=visibility
                )

                return {
                    'success': True,
                    'post_urn': post_urn,
                    'text': text[:100] + '...' if len(text) > 100 else text,
                    'timestamp': datetime.now().isoformat()
                }
            else:
                # Mock mode for testing
                logger.info(f'[MOCK] Would create post: {text[:100]}')
                return {
                    'success': True,
                    'mock': True,
                    'post_id': f'mock_{datetime.now().strftime("%Y%m%d%H%M%S")}',
                    'text': text[:100] + '...' if len(text) > 100 else text,
                    'timestamp': datetime.now().isoformat()
                }

        except Exception as e:
            logger.error(f'Error creating post: {e}')
            return {
                'success': False,
                'error': str(e)
            }

    def schedule_post(
        self,
        text: str,
        scheduled_time: datetime,
        vault_path: Path
    ) -> Dict[str, Any]:
        """
        Schedule a post for future publishing.

        Args:
            text: Post content
            scheduled_time: When to publish
            vault_path: Path to vault for storing scheduled posts

        Returns:
            Schedule result dict
        """
        try:
            # Create scheduled post file
            scheduled_folder = vault_path / 'Business' / 'Scheduled_Posts'
            scheduled_folder.mkdir(parents=True, exist_ok=True)

            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'LINKEDIN_SCHEDULED_{timestamp}.md'
            filepath = scheduled_folder / filename

            content = f'''---
type: scheduled_linkedin_post
scheduled_time: {scheduled_time.isoformat()}
created: {datetime.now().isoformat()}
status: scheduled
---

# Scheduled LinkedIn Post

## Content

{text}

## Schedule Details

- **Scheduled For**: {scheduled_time.strftime('%Y-%m-%d %H:%M')}
- **Created**: {datetime.now().strftime('%Y-%m-%d %H:%M')}
- **Status**: Pending approval

## To Approve

Move this file to /Approved folder before scheduled time.

## To Cancel

Move this file to /Rejected folder.

---

*Generated by LinkedIn MCP*
'''

            filepath.write_text(content, encoding='utf-8')

            return {
                'success': True,
                'scheduled_time': scheduled_time.isoformat(),
                'file': str(filepath),
                'requires_approval': True
            }

        except Exception as e:
            logger.error(f'Error scheduling post: {e}')
            return {
                'success': False,
                'error': str(e)
            }

    def get_recent_posts(self, count: int = 5) -> List[Dict[str, Any]]:
        """
        Get recent posts from profile.

        Args:
            count: Number of posts to retrieve

        Returns:
            List of post data dicts
        """
        if not self.client:
            return []

        try:
            # Get profile activities
            activities = self.client.get_profile_activities(count=count)
            
            posts = []
            for activity in activities:
                posts.append({
                    'id': activity.get('id', ''),
                    'text': activity.get('text', '')[:200] if activity.get('text') else '',
                    'created': activity.get('created', {}).get('$date', ''),
                    'likes': activity.get('likes', {}).get('paging', {}).get('total', 0),
                    'comments': activity.get('comments', {}).get('paging', {}).get('total', 0),
                })
            
            return posts

        except Exception as e:
            logger.error(f'Error getting posts: {e}')
            return []


# MCP Tools

if MCP_AVAILABLE:

    @mcp.tool()
    def linkedin_create_post(
        text: str,
        title: Optional[str] = None,
        require_approval: bool = True
    ) -> str:
        """
        Create a LinkedIn post.

        Args:
            text: The post content (max 3000 characters)
            title: Optional title for article-style posts
            require_approval: If True, create approval request first

        Returns:
            Result message
        """
        logger.info(f'Creating LinkedIn post (approval required: {require_approval})')

        manager = LinkedInManager()

        if require_approval:
            # Create approval request instead of posting directly
            vault_path = Path(os.environ.get('VAULT_PATH', Path.home()))
            approval_folder = vault_path / 'Pending_Approval'
            approval_folder.mkdir(parents=True, exist_ok=True)

            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'LINKEDIN_POST_{timestamp}.md'
            filepath = approval_folder / filename

            content = f'''---
type: approval_request
action: linkedin_post
created: {datetime.now().isoformat()}
status: pending
---

# LinkedIn Post Approval Request

## Post Content

{text}

## To Approve

1. Review the post content above
2. Move this file to /Approved folder
3. The post will be published automatically

## To Reject

Move this file to /Rejected folder.

---

*Generated by LinkedIn MCP - Human-in-the-Loop*
'''

            filepath.write_text(content, encoding='utf-8')

            return f"Approval request created: {filename}\nMove to /Approved to publish"

        else:
            # Post directly
            if not manager.authenticate():
                return "Error: LinkedIn authentication failed"

            result = manager.create_post(text, title)

            if result.get('success'):
                return f"✅ Post created successfully!\n\nPost ID: {result.get('post_urn', 'N/A')}\nContent: {result.get('text', '')}"
            else:
                return f"❌ Error: {result.get('error', 'Unknown error')}"

    @mcp.tool()
    def linkedin_schedule_post(
        text: str,
        scheduled_datetime: str,
        vault_path: str
    ) -> str:
        """
        Schedule a LinkedIn post for future publishing.

        Args:
            text: The post content
            scheduled_datetime: ISO format datetime (YYYY-MM-DDTHH:MM:SS)
            vault_path: Path to Obsidian vault

        Returns:
            Result message
        """
        logger.info(f'Scheduling LinkedIn post for {scheduled_datetime}')

        manager = LinkedInManager()

        try:
            scheduled_time = datetime.fromisoformat(scheduled_datetime)
        except ValueError:
            return "Error: Invalid datetime format. Use YYYY-MM-DDTHH:MM:SS"

        if scheduled_time < datetime.now():
            return "Error: Scheduled time must be in the future"

        result = manager.schedule_post(
            text,
            scheduled_time,
            Path(vault_path)
        )

        if result.get('success'):
            return (
                f"✅ Post scheduled successfully!\n\n"
                f"Scheduled for: {scheduled_time.strftime('%Y-%m-%d %H:%M')}\n"
                f"File: {result.get('file')}\n"
                f"Requires approval before publishing"
            )
        else:
            return f"❌ Error: {result.get('error', 'Unknown error')}"

    @mcp.tool()
    def linkedin_get_profile() -> str:
        """
        Get current LinkedIn profile information.

        Returns:
            Profile information as text
        """
        logger.info('Getting LinkedIn profile')

        manager = LinkedInManager()

        if not manager.authenticate():
            return "Error: LinkedIn authentication failed"

        profile = manager.get_profile()

        if profile:
            return (
                f"**LinkedIn Profile**\n\n"
                f"Name: {profile.get('name', 'N/A')}\n"
                f"Headline: {profile.get('headline', 'N/A')}\n"
                f"Location: {profile.get('location', 'N/A')}"
            )
        else:
            return "Error: Could not retrieve profile"

    @mcp.tool()
    def linkedin_get_recent_posts(count: int = 5) -> str:
        """
        Get recent LinkedIn posts.

        Args:
            count: Number of posts to retrieve (default: 5)

        Returns:
            Recent posts as text
        """
        logger.info(f'Getting {count} recent LinkedIn posts')

        manager = LinkedInManager()

        if not manager.authenticate():
            return "Error: LinkedIn authentication failed"

        posts = manager.get_recent_posts(count)

        if not posts:
            return "No recent posts found"

        result = "**Recent LinkedIn Posts**\n\n"
        for i, post in enumerate(posts, 1):
            result += (
                f"**{i}.** {post.get('text', '[No text]')}\n"
                f"   - Likes: {post.get('likes', 0)}, Comments: {post.get('comments', 0)}\n"
                f"   - Posted: {post.get('created', 'Unknown')}\n\n"
            )

        return result

    @mcp.tool()
    def linkedin_generate_business_post(
        topic: str,
        key_points: List[str],
        call_to_action: Optional[str] = None
    ) -> str:
        """
        Generate a business-focused LinkedIn post.

        Args:
            topic: Main topic/theme for the post
            key_points: Key points to include
            call_to_action: Optional CTA at the end

        Returns:
            Generated post content
        """
        logger.info(f'Generating business post about: {topic}')

        # Generate post content
        post_lines = [
            f"🚀 {topic}",
            "",
        ]

        for point in key_points:
            post_lines.append(f"✓ {point}")

        post_lines.append("")

        if call_to_action:
            post_lines.append(f"👉 {call_to_action}")
        else:
            post_lines.append("💬 What are your thoughts on this? Share in the comments!")

        post_lines.extend([
            "",
            "#Business #Innovation #Growth"
        ])

        return "\n".join(post_lines)


def main():
    """Main entry point for running the MCP server."""
    if not MCP_AVAILABLE:
        print("MCP not available. Install with: pip install mcp")
        sys.exit(1)

    print("🔗 LinkedIn MCP Server")
    print("")
    print("Available Tools:")
    print("  - linkedin_create_post: Create a new LinkedIn post")
    print("  - linkedin_schedule_post: Schedule post for future")
    print("  - linkedin_get_profile: Get profile information")
    print("  - linkedin_get_recent_posts: Get recent posts")
    print("  - linkedin_generate_business_post: Generate business post")
    print("")
    print("Environment Variables:")
    print("  - LINKEDIN_EMAIL: Your LinkedIn email")
    print("  - LINKEDIN_PASSWORD: Your LinkedIn password")
    print("  - VAULT_PATH: Path to Obsidian vault (optional)")
    print("")
    print("Run with: python -m linkedin_mcp")
    print("")

    # Run MCP server
    mcp.run()


if __name__ == '__main__':
    main()
