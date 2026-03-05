"""
Briefing Generator - Creates CEO/Morning briefings for AI Employee.

This skill generates comprehensive business briefings including:
- Revenue tracking
- Task completion summary
- Bottleneck analysis
- Subscription audit
- Proactive suggestions

Silver Tier Feature: Automated weekly business audit with CEO briefing.
"""

import os
import sys
import logging
import json
import re
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List, Tuple

# Configure logging
logger = logging.getLogger(__name__)


class BriefingGenerator:
    """
    Generator for CEO/Morning briefings.

    Analyzes vault data to create comprehensive business reports.
    """

    def __init__(self, vault_path: str):
        """
        Initialize briefing generator.

        Args:
            vault_path: Path to the Obsidian vault root
        """
        self.vault_path = Path(vault_path)
        self.briefings_folder = self.vault_path / 'Briefings'
        self.done_folder = self.vault_path / 'Done'
        self.accounting_folder = self.vault_path / 'Accounting'
        self.business_folder = self.vault_path / 'Business'

        # Ensure briefings folder exists
        self.briefings_folder.mkdir(parents=True, exist_ok=True)

        # Load business goals
        self.business_goals = self._load_business_goals()

    def _load_business_goals(self) -> Dict[str, Any]:
        """Load business goals from file."""
        goals_file = self.vault_path / 'Business_Goals.md'
        if not goals_file.exists():
            return {}

        try:
            content = goals_file.read_text(encoding='utf-8')
            
            # Simple parsing - in production, use proper frontmatter parser
            goals = {
                'revenue_target': 10000,  # Default
                'active_projects': [],
                'metrics': {}
            }

            # Extract revenue target
            revenue_match = re.search(r'Monthly goal:?\s*\$?([\d,]+)', content)
            if revenue_match:
                goals['revenue_target'] = float(revenue_match.group(1).replace(',', ''))

            # Extract active projects
            projects_section = re.search(
                r'## Active Projects\n(.*?)(?:\n##|\Z)',
                content,
                re.DOTALL
            )
            if projects_section:
                projects = projects_section.group(1).strip().split('\n')
                goals['active_projects'] = [p.strip() for p in projects if p.strip()]

            return goals

        except Exception as e:
            logger.error(f'Error loading business goals: {e}')
            return {}

    def generate_briefing(
        self,
        period_days: int = 7,
        briefing_type: str = 'weekly'
    ) -> Tuple[Path, Dict[str, Any]]:
        """
        Generate a comprehensive briefing.

        Args:
            period_days: Number of days to cover
            briefing_type: Type of briefing (daily, weekly, monthly)

        Returns:
            Tuple of (briefing_path, briefing_data)
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=period_days)

        # Gather data
        revenue_data = self._analyze_revenue(start_date, end_date)
        tasks_data = self._analyze_tasks(start_date, end_date)
        subscriptions = self._audit_subscriptions()
        bottlenecks = self._identify_bottlenecks(tasks_data)
        suggestions = self._generate_suggestions(revenue_data, tasks_data, subscriptions)

        # Generate briefing content
        briefing_data = {
            'type': briefing_type,
            'period_start': start_date.isoformat(),
            'period_end': end_date.isoformat(),
            'generated': datetime.now().isoformat(),
            'revenue': revenue_data,
            'tasks': tasks_data,
            'subscriptions': subscriptions,
            'bottlenecks': bottlenecks,
            'suggestions': suggestions,
        }

        content = self._format_briefing(briefing_data)

        # Save briefing
        timestamp = datetime.now().strftime('%Y%m%d')
        weekday = end_date.strftime('%A')
        filename = f'{timestamp}_{weekday}_Briefing.md'
        filepath = self.briefings_folder / filename

        filepath.write_text(content, encoding='utf-8')

        logger.info(f'Generated {briefing_type} briefing: {filename}')

        return filepath, briefing_data

    def _analyze_revenue(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, Any]:
        """Analyze revenue for the period."""
        revenue_data = {
            'total': 0,
            'transactions': [],
            'by_category': {},
            'trend': 'stable',
            'vs_target': 0,
        }

        # Look for accounting files
        for md_file in self.accounting_folder.glob('*.md'):
            try:
                content = md_file.read_text(encoding='utf-8')
                
                # Find transactions in date range
                transactions = self._parse_transactions(content, start_date, end_date)
                
                for tx in transactions:
                    if tx.get('amount', 0) > 0:  # Income
                        revenue_data['total'] += tx['amount']
                        revenue_data['transactions'].append(tx)
                        
                        category = tx.get('category', 'uncategorized')
                        revenue_data['by_category'][category] = \
                            revenue_data['by_category'].get(category, 0) + tx['amount']

            except Exception as e:
                logger.error(f'Error analyzing {md_file}: {e}')

        # Calculate vs target
        if self.business_goals.get('revenue_target'):
            target = self.business_goals['revenue_target']
            revenue_data['vs_target'] = ((revenue_data['total'] / target) * 100) if target > 0 else 0
            revenue_data['target'] = target

        # Determine trend
        if revenue_data['vs_target'] >= 100:
            revenue_data['trend'] = 'ahead'
        elif revenue_data['vs_target'] >= 80:
            revenue_data['trend'] = 'on_track'
        elif revenue_data['vs_target'] >= 50:
            revenue_data['trend'] = 'behind'
        else:
            revenue_data['trend'] = 'critical'

        return revenue_data

    def _parse_transactions(
        self,
        content: str,
        start_date: datetime,
        end_date: datetime
    ) -> List[Dict[str, Any]]:
        """Parse transactions from content."""
        transactions = []

        # Look for markdown table rows
        table_rows = re.findall(
            r'\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|',
            content
        )

        for row in table_rows:
            try:
                if len(row) >= 4:
                    # Skip header rows
                    if 'date' in row[0].lower() or 'amount' in row[0].lower():
                        continue

                    # Parse date
                    date_str = row[0].strip()
                    try:
                        tx_date = datetime.strptime(date_str, '%Y-%m-%d')
                        if start_date <= tx_date <= end_date:
                            # Parse amount
                            amount_str = row[2].strip().replace('$', '').replace(',', '')
                            amount = float(amount_str)

                            transactions.append({
                                'date': date_str,
                                'description': row[1].strip(),
                                'amount': amount,
                                'category': row[3].strip() if len(row) > 3 else 'uncategorized',
                            })
                    except ValueError:
                        continue

            except Exception as e:
                logger.error(f'Error parsing transaction row: {e}')

        return transactions

    def _analyze_tasks(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, Any]:
        """Analyze task completion for the period."""
        tasks_data = {
            'completed': 0,
            'pending': 0,
            'overdue': 0,
            'completed_items': [],
            'completion_rate': 0,
        }

        # Check Done folder
        if self.done_folder.exists():
            for md_file in self.done_folder.glob('*.md'):
                try:
                    content = md_file.read_text(encoding='utf-8')
                    
                    # Check if completed in date range
                    completed_match = re.search(
                        r'completed:\s*(.+)',
                        content
                    )
                    
                    if completed_match:
                        completed_date = datetime.fromisoformat(
                            completed_match.group(1).strip()
                        )
                        if start_date <= completed_date <= end_date:
                            tasks_data['completed'] += 1
                            tasks_data['completed_items'].append({
                                'file': md_file.name,
                                'date': completed_date.isoformat()
                            })

                except Exception as e:
                    logger.error(f'Error analyzing task {md_file}: {e}')

        # Check Needs_Action folder for pending
        needs_action = self.vault_path / 'Needs_Action'
        if needs_action.exists():
            tasks_data['pending'] = len([
                f for f in needs_action.iterdir()
                if f.is_file() and f.suffix == '.md'
            ])

        # Calculate completion rate
        total = tasks_data['completed'] + tasks_data['pending']
        if total > 0:
            tasks_data['completion_rate'] = (tasks_data['completed'] / total) * 100

        return tasks_data

    def _audit_subscriptions(self) -> List[Dict[str, Any]]:
        """Audit subscriptions for cost optimization."""
        subscriptions = []

        # Common subscription patterns
        subscription_patterns = {
            'netflix.com': 'Netflix',
            'spotify.com': 'Spotify',
            'adobe.com': 'Adobe Creative Cloud',
            'notion.so': 'Notion',
            'slack.com': 'Slack',
            'github.com': 'GitHub',
            'microsoft.com': 'Microsoft 365',
            'amazon.com': 'Amazon Prime',
        }

        # Scan accounting files for recurring payments
        for md_file in self.accounting_folder.glob('*.md'):
            try:
                content = md_file.read_text(encoding='utf-8')
                
                for pattern, name in subscription_patterns.items():
                    if pattern.lower() in content.lower():
                        # Extract amount
                        amount_match = re.search(r'\$?([\d.]+)', content)
                        amount = float(amount_match.group(1)) if amount_match else 0

                        subscriptions.append({
                            'name': name,
                            'pattern': pattern,
                            'estimated_cost': amount,
                            'source_file': md_file.name,
                            'status': 'active',
                            'review_recommended': False,
                        })

            except Exception as e:
                logger.error(f'Error auditing {md_file}: {e}')

        return subscriptions

    def _identify_bottlenecks(
        self,
        tasks_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Identify bottlenecks in task completion."""
        bottlenecks = []

        # Check for high pending count
        if tasks_data['pending'] > 10:
            bottlenecks.append({
                'type': 'high_pending',
                'severity': 'medium',
                'description': f'{tasks_data["pending"]} tasks pending action',
                'recommendation': 'Review and prioritize pending tasks',
            })

        # Check for low completion rate
        if tasks_data['completion_rate'] < 50:
            bottlenecks.append({
                'type': 'low_completion',
                'severity': 'high',
                'description': f'Completion rate is {tasks_data["completion_rate"]:.1f}%',
                'recommendation': 'Focus on completing existing tasks before adding new ones',
            })

        return bottlenecks

    def _generate_suggestions(
        self,
        revenue_data: Dict[str, Any],
        tasks_data: Dict[str, Any],
        subscriptions: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate proactive suggestions."""
        suggestions = []

        # Revenue suggestions
        if revenue_data['trend'] == 'behind' or revenue_data['trend'] == 'critical':
            suggestions.append({
                'category': 'revenue',
                'priority': 'high',
                'suggestion': 'Revenue is behind target. Consider accelerating invoicing or launching a promotion.',
                'action': 'Review outstanding invoices and follow up on payments',
            })

        # Task suggestions
        if tasks_data['pending'] > 5:
            suggestions.append({
                'category': 'productivity',
                'priority': 'medium',
                'suggestion': f'You have {tasks_data["pending"]} pending tasks. Consider batching similar tasks.',
                'action': 'Schedule a focused work session to clear pending items',
            })

        # Subscription suggestions
        for sub in subscriptions:
            if sub['estimated_cost'] > 100:
                suggestions.append({
                    'category': 'cost_optimization',
                    'priority': 'low',
                    'suggestion': f'Review {sub["name"]} subscription (${sub["estimated_cost"]:.2f}/month)',
                    'action': 'Verify this subscription is still being used effectively',
                })

        return suggestions

    def _format_briefing(self, data: Dict[str, Any]) -> str:
        """Format briefing as markdown."""
        period_start = datetime.fromisoformat(data['period_start']).strftime('%Y-%m-%d')
        period_end = datetime.fromisoformat(data['period_end']).strftime('%Y-%m-%d')

        revenue = data['revenue']
        tasks = data['tasks']

        # Trend emoji
        trend_emoji = {
            'ahead': '🚀',
            'on_track': '✅',
            'behind': '⚠️',
            'critical': '🔴',
            'stable': '➡️'
        }

        content = f'''---
generated: {data['generated']}
period: {period_start} to {period_end}
type: {data['type']}
---

# {data['type'].title()} CEO Briefing

**Generated**: {datetime.fromisoformat(data['generated']).strftime('%Y-%m-%d %H:%M')}  
**Period**: {period_start} to {period_end}

---

## Executive Summary

{trend_emoji.get(revenue['trend'], '📊')} Revenue is {revenue['trend'].replace('_', ' ')}. 
${revenue['total']:.2f} earned this period ({revenue.get('vs_target', 0):.1f}% of target).

---

## Revenue

| Metric | Value |
|--------|-------|
| **This Period** | ${revenue['total']:.2f} |
| **Target** | ${revenue.get('target', 'N/A'):,.2f} |
| **Progress** | {revenue.get('vs_target', 0):.1f}% |
| **Trend** | {revenue['trend']} |

### Revenue by Category

'''

        for category, amount in revenue.get('by_category', {}).items():
            content += f'- **{category.title()}**: ${amount:.2f}\n'

        if not revenue.get('by_category'):
            content += '*No categorized revenue found*\n'

        content += f'''
---

## Task Completion

| Metric | Value |
|--------|-------|
| **Completed** | {tasks['completed']} |
| **Pending** | {tasks['pending']} |
| **Completion Rate** | {tasks['completion_rate']:.1f}% |

### Recently Completed

'''

        for item in tasks.get('completed_items', [])[:5]:
            content += f'- [x] {item["file"]}\n'

        if not tasks.get('completed_items'):
            content += '*No completed tasks in this period*\n'

        content += '\n---\n\n'

        # Bottlenecks
        content += '## Bottlenecks\n\n'
        if data['bottlenecks']:
            for bottleneck in data['bottlenecks']:
                severity_emoji = {'high': '🔴', 'medium': '🟡', 'low': '🟢'}.get(
                    bottleneck['severity'], '⚪'
                )
                content += f'{severity_emoji} **{bottleneck["type"].replace("_", " ").title()}**\n\n'
                content += f'   {bottleneck["description"]}\n\n'
                content += f'   *Recommendation*: {bottleneck["recommendation"]}\n\n'
        else:
            content += '*No bottlenecks identified*\n'

        content += '\n---\n\n'

        # Subscriptions
        content += '## Subscription Audit\n\n'
        if data['subscriptions']:
            content += '| Service | Estimated Cost | Status |\n'
            content += '|---------|---------------|--------|\n'
            for sub in data['subscriptions']:
                status = '⚠️ Review' if sub['review_recommended'] else '✅ Active'
                content += f'| {sub["name"]} | ${sub["estimated_cost"]:.2f} | {status} |\n'
        else:
            content += '*No subscriptions detected*\n'

        content += '\n---\n\n'

        # Suggestions
        content += '## Proactive Suggestions\n\n'
        if data['suggestions']:
            for i, suggestion in enumerate(data['suggestions'], 1):
                priority_emoji = {'high': '🔴', 'medium': '🟡', 'low': '🟢'}.get(
                    suggestion['priority'], '⚪'
                )
                content += f'### {i}. {suggestion["category"].replace("_", " ").title()}\n\n'
                content += f'{priority_emoji} {suggestion["suggestion"]}\n\n'
                content += f'**Action**: {suggestion["action"]}\n\n'
        else:
            content += '*No suggestions at this time*\n'

        content += '\n---\n\n'

        # Upcoming deadlines
        content += '## Upcoming Deadlines\n\n'
        if self.business_goals.get('active_projects'):
            for project in self.business_goals['active_projects']:
                content += f'- 📌 {project}\n'
        else:
            content += '*No active projects tracked*\n'

        content += '\n---\n\n'
        content += f'*Generated by AI Employee Briefing System v0.1*\n'

        return content


def main():
    """Main entry point for CLI usage."""
    import argparse

    parser = argparse.ArgumentParser(
        description='AI Employee Briefing Generator - Create CEO/Morning briefings'
    )
    parser.add_argument(
        'vault_path',
        nargs='?',
        default=None,
        help='Path to Obsidian vault'
    )
    parser.add_argument(
        '--type',
        choices=['daily', 'weekly', 'monthly'],
        default='weekly',
        help='Type of briefing'
    )
    parser.add_argument(
        '--days',
        type=int,
        default=7,
        help='Number of days to cover'
    )
    parser.add_argument(
        '--output',
        help='Output file path (optional)'
    )

    args = parser.parse_args()

    # Determine vault path
    if args.vault_path:
        vault_path = args.vault_path
    else:
        vault_path = os.environ.get('VAULT_PATH', str(Path(__file__).parent.parent))

    generator = BriefingGenerator(vault_path)

    # Set period based on type
    if args.type == 'daily':
        days = 1
    elif args.type == 'weekly':
        days = 7
    else:
        days = 30

    print(f'\n📊 Generating {args.type} briefing...\n')

    filepath, data = generator.generate_briefing(days, args.type)

    print(f'✅ Briefing generated: {filepath.name}')
    print(f'\n📈 Summary:')
    print(f'   Revenue: ${data["revenue"]["total"]:.2f} ({data["revenue"]["trend"]})')
    print(f'   Tasks Completed: {data["tasks"]["completed"]}')
    print(f'   Tasks Pending: {data["tasks"]["pending"]}')
    print(f'   Bottlenecks: {len(data["bottlenecks"])}')
    print(f'   Suggestions: {len(data["suggestions"])}')
    print(f'\n📄 Full briefing saved to: {filepath}')


if __name__ == '__main__':
    main()
