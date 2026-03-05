"""
LinkedIn Manual Poster - Simple LinkedIn posting without browser automation.

This tool creates LinkedIn post drafts that you can manually copy-paste to LinkedIn.
No browser automation, no login issues - just simple copy-paste workflow.

Silver Tier Feature: Human creates and approves content, AI generates it.
"""

import os
import sys
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class LinkedInManualPoster:
    """
    Manual LinkedIn poster - generates content for you to post.
    
    No automation, no API - just generates ready-to-post content.
    """

    def __init__(self, vault_path: str):
        """
        Initialize manual poster.

        Args:
            vault_path: Path to the Obsidian vault root
        """
        self.vault_path = Path(vault_path)
        self.business_folder = self.vault_path / 'Business' / 'LinkedIn_Posts'
        self.approved_folder = self.vault_path / 'Approved'
        
        # Ensure folders exist
        self.business_folder.mkdir(parents=True, exist_ok=True)

    def generate_post(
        self,
        topic: str,
        key_points: list,
        tone: str = 'professional',
        include_hashtags: bool = True,
        call_to_action: Optional[str] = None
    ) -> str:
        """
        Generate a LinkedIn post.

        Args:
            topic: Main topic of the post
            key_points: List of key points to include
            tone: Post tone (professional, friendly, enthusiastic, thought_leader)
            include_hashtags: Whether to include hashtags
            call_to_action: Optional CTA at the end

        Returns:
            Generated post content
        """
        
        # Tone-based openings
        openings = {
            'professional': "🚀",
            'friendly': "👋",
            'enthusiastic': "🎉",
            'thought_leader': "💡",
            'casual': "✨"
        }
        
        # Generate opening
        emoji = openings.get(tone, "🚀")
        
        # Build post content
        lines = [
            f"{emoji} {topic}",
            ""
        ]
        
        # Add key points
        for point in key_points:
            lines.append(f"✓ {point}")
        
        lines.append("")
        
        # Add CTA
        if call_to_action:
            lines.append(f"👉 {call_to_action}")
        else:
            lines.append("💬 What are your thoughts? Share in the comments!")
        
        lines.append("")
        
        # Add hashtags
        if include_hashtags:
            hashtags = self._generate_hashtags(topic)
            lines.append(hashtags)
        
        return "\n".join(lines)

    def _generate_hashtags(self, topic: str) -> str:
        """Generate relevant hashtags based on topic."""
        topic_lower = topic.lower()
        
        # Common business hashtags
        hashtag_map = {
            'business': '#Business #Entrepreneurship #Growth',
            'technology': '#Technology #Innovation #DigitalTransformation',
            'ai': '#AI #ArtificialIntelligence #MachineLearning #FutureOfWork',
            'software': '#Software #Development #Coding #Tech',
            'leadership': '#Leadership #Management #BusinessStrategy',
            'marketing': '#Marketing #DigitalMarketing #SocialMedia',
            'sales': '#Sales #BusinessDevelopment #Growth',
            'startup': '#Startup #Entrepreneur #Innovation',
            'productivity': '#Productivity #TimeManagement #Efficiency',
            'career': '#Career #ProfessionalDevelopment #Jobs'
        }
        
        # Find matching hashtags
        hashtags = []
        for keyword, tags in hashtag_map.items():
            if keyword in topic_lower:
                hashtags.append(tags)
        
        # Default hashtags if no match
        if not hashtags:
            return "#Business #Professional #Growth"
        
        return " ".join(hashtags[:2])  # Max 2 hashtag groups

    def create_post_file(
        self,
        post_content: str,
        title: str,
        category: str = 'General'
    ) -> Path:
        """
        Create a LinkedIn post file in Business folder.

        Args:
            post_content: The generated post content
            title: Title for the post
            category: Post category

        Returns:
            Path to created file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_title = ''.join(c for c in title if c.isalnum() or c in '._- ')[:50]
        filename = f'LINKEDIN_POST_{timestamp}_{safe_title}.md'
        filepath = self.business_folder / filename

        content = f'''---
type: linkedin_post
category: {category}
created: {datetime.now().isoformat()}
status: draft
character_count: {len(post_content)}
---

# LinkedIn Post Draft

## Content (Copy this to LinkedIn)

```
{post_content}
```

## Post Details

| Property | Value |
|----------|-------|
| **Title** | {title} |
| **Category** | {category} |
| **Created** | {datetime.now().strftime('%Y-%m-%d %H:%M')} |
| **Character Count** | {len(post_content)} |
| **Status** | Draft - Ready to Post |

## How to Post

1. **Copy** the content from the code block above
2. **Open** LinkedIn: https://www.linkedin.com
3. **Click** "Start a post" at the top of your feed
4. **Paste** the content
5. **Add an image** (optional) - increases engagement by 98%
6. **Click** "Post"

## Tips for Better Engagement

- ✅ Post during business hours (9 AM - 5 PM)
- ✅ Add relevant images or videos
- ✅ Respond to comments within 2 hours
- ✅ Tag relevant people or companies
- ✅ Use 3-5 hashtags (already included)

## Approval

To approve this post for scheduling:
- Move this file to /Approved folder

---

*Generated by LinkedIn Manual Poster - No automation required*
'''

        filepath.write_text(content, encoding='utf-8')
        logger.info(f'Created LinkedIn post draft: {filename}')
        
        return filepath

    def create_quick_post(self, text: str) -> str:
        """
        Create a quick ready-to-post format.

        Args:
            text: Raw post text

        Returns:
            Formatted post ready to copy-paste
        """
        return f"""
════════════════════════════════════════
COPY THE CONTENT BELOW TO LINKEDIN
════════════════════════════════════════

{text}

════════════════════════════════════════
END OF POST CONTENT
════════════════════════════════════════
"""


def generate_business_post(
    topic: str,
    achievements: list,
    vault_path: str
) -> str:
    """
    Generate a business achievement post.

    Args:
        topic: Achievement topic
        achievements: List of achievements
        vault_path: Path to vault

    Returns:
        Success message with filepath
    """
    poster = LinkedInManualPoster(vault_path)
    
    # Generate post
    post = poster.generate_post(
        topic=topic,
        key_points=achievements,
        tone='professional',
        call_to_action='Let\'s connect and discuss how we can help your business grow!'
    )
    
    # Create file
    filepath = poster.create_post_file(post, topic, 'Business Achievement')
    
    return f"✅ LinkedIn post created!\n\nFile: {filepath}\n\nOpen the file to copy the content and post to LinkedIn."


def main():
    """Main entry point - Generate sample posts."""
    import codecs
    import sys
    
    # Fix Windows console encoding
    if sys.platform == 'win32':
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
    
    # Get vault path
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        vault_path = os.environ.get('VAULT_PATH', str(Path(__file__).parent.parent))
    
    print()
    print("=" * 70)
    print("  LINKEDIN MANUAL POSTER - Generate Posts Without Automation")
    print("=" * 70)
    print()
    
    poster = LinkedInManualPoster(vault_path)
    
    # Example 1: Business Update
    print("Example 1: Business Achievement Post")
    print("-" * 70)
    
    post1 = poster.generate_post(
        topic="Exciting Business Milestone!",
        key_points=[
            "Just completed our 100th successful project",
            "Achieved 98% client satisfaction rate",
            "Expanded team to 15 talented professionals",
            "Revenue grew 150% year-over-year"
        ],
        tone='professional',
        call_to_action='Ready to start your next project? Let\'s talk!'
    )
    
    print(post1)
    print()
    
    # Save to file
    filepath1 = poster.create_post_file(post1, "Business Milestone", "Achievement")
    print(f"📄 Saved to: {filepath1}")
    print()
    
    # Example 2: Thought Leadership
    print("Example 2: Thought Leadership Post")
    print("-" * 70)
    
    post2 = poster.generate_post(
        topic="The Future of AI in Business",
        key_points=[
            "AI adoption increased 270% in the past 5 years",
            "Companies using AI see 40% productivity gains",
            "Human + AI collaboration is the key to success",
            "Start small: automate one process this month"
        ],
        tone='thought_leader',
        call_to_action="What's your experience with AI? Share below!"
    )
    
    print(post2)
    print()
    
    # Save to file
    filepath2 = poster.create_post_file(post2, "AI in Business", "Thought Leadership")
    print(f"📄 Saved to: {filepath2}")
    print()
    
    # Instructions
    print("=" * 70)
    print("  HOW TO USE")
    print("=" * 70)
    print()
    print("1. Open the generated .md file in Business/LinkedIn_Posts/")
    print("2. Copy the content from the code block")
    print("3. Go to https://www.linkedin.com")
    print("4. Click 'Start a post'")
    print("5. Paste and post!")
    print()
    print("To generate custom posts, use the generate_post() method:")
    print()
    print("  poster.generate_post(")
    print("      topic='Your Topic',")
    print("      key_points=['Point 1', 'Point 2', 'Point 3'],")
    print("      tone='professional'  # or friendly, enthusiastic, thought_leader")
    print("  )")
    print()
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
