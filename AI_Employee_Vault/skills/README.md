# AI Employee Agent Skills

This directory contains Claude Code Agent Skills for the AI Employee system.

**Silver Tier Complete** - All AI functionality implemented as reusable skills.

## Available Skills

### Core Skills (Silver Tier)

| Skill | Purpose | Usage |
|-------|---------|-------|
| `approval_workflow.py` | Human-in-the-loop approval management | Manage approval requests |
| `scheduler.py` | Cron/Task Scheduler integration | Schedule watchers and briefings |
| `generate_briefing.py` | CEO briefing generation | Create weekly business reports |

### Vault Operations (Bronze Tier)
- Read vault files
- Write vault files
- Process action items
- Update dashboard
- Move completed items

## Setup

### 1. Install Dependencies

```bash
cd AI_Employee_Vault
pip install -r watchers/requirements.txt
```

### 2. Configure Skills

Skills are automatically available when running from the vault directory.

Alternatively, copy to Claude Code skills directory:
- Windows: `%USERPROFILE%\.qwen\skills\`
- Mac/Linux: `~/.qwen/skills/`

### 3. Set Environment Variables

```bash
# Gmail API (optional)
set GMAIL_CREDENTIALS_PATH=C:\path\to\credentials.json

# LinkedIn (optional)
set LINKEDIN_EMAIL=your.email@example.com
set LINKEDIN_PASSWORD=your_password

# Vault path (optional)
set VAULT_PATH=C:\FTE_AI_Employee\AI_Employee_Vault
```

## Usage Examples

### Approval Workflow

```bash
# Check approval status
python skills/approval_workflow.py --status

# Process approved requests
python skills/approval_workflow.py --process
```

### Scheduler

```bash
# Create Gmail watcher schedule
python skills/scheduler.py --create gmail --interval 5

# Install schedule to system
python skills/scheduler.py --install gmail

# List all schedules
python skills/scheduler.py --list
```

### Briefing Generator

```bash
# Generate weekly briefing
python skills/generate_briefing.py --type weekly

# Generate daily briefing
python skills/generate_briefing.py --type daily --days 1

# Generate monthly briefing
python skills/generate_briefing.py --type monthly --days 30
```

### In Claude Code

Reference skills directly in prompts:

```
Using the approval_workflow skill, check for pending approvals and process them.
```

```
Using the generate_briefing skill, create a weekly CEO briefing for the business.
```

```
Using the scheduler skill, set up a daily briefing at 8:00 AM.
```

## Skill API Reference

### Approval Workflow

```python
from skills.approval_workflow import ApprovalWorkflow

manager = ApprovalWorkflow(vault_path)

# Create approval request
filepath, filename = manager.create_approval_request(
    action_type='email_send',
    title='Send Invoice',
    details={'to': 'client@example.com', 'amount': 1000},
    content='Invoice for January services'
)

# Get pending requests
pending = manager.get_pending_requests()

# Process approved
approved = manager.process_approved()
```

### Scheduler

```python
from skills.scheduler import AIScheduler

scheduler = AIScheduler(vault_path)

# Create watcher schedule
result = scheduler.create_watcher_schedule('gmail', interval_minutes=5)

# Install to system
scheduler.install_schedule('gmail')

# Create briefing schedule
scheduler.create_briefing_schedule(time_str='08:00', days=['monday'])
```

### Briefing Generator

```python
from skills.generate_briefing import BriefingGenerator

generator = BriefingGenerator(vault_path)

# Generate weekly briefing
filepath, data = generator.generate_briefing(
    period_days=7,
    briefing_type='weekly'
)

# Access briefing data
print(f"Revenue: ${data['revenue']['total']:.2f}")
print(f"Tasks completed: {data['tasks']['completed']}")
```

## Integration with MCP Servers

Skills work with MCP servers for external actions:

```python
# Email MCP + Approval Workflow
from skills.approval_workflow import ApprovalWorkflow
from mcp_servers.email_mcp import EmailManager

manager = ApprovalWorkflow(vault_path)
email_mgr = EmailManager()

# Create approval request
filepath, _ = manager.create_approval_request(
    action_type='email_send',
    title='Client Invoice',
    details={'to': 'client@example.com'},
    content='Please find attached invoice...'
)

# After approval, email_mgr.send_email() is called automatically
```

## Best Practices

1. **Always use approval workflow** for sensitive actions (email, payments, posts)
2. **Log all actions** using the built-in logging
3. **Test in dry-run mode** before production use
4. **Review briefings** before sharing with stakeholders
5. **Rotate credentials** regularly for security

## Troubleshooting

### Skill Not Found

Ensure you're running from the vault directory or skills are in Python path:
```bash
cd AI_Employee_Vault
python skills/your_skill.py
```

### Import Errors

Install required dependencies:
```bash
pip install -r watchers/requirements.txt
```

### Permission Errors

Run as administrator (Windows) or use sudo (Linux/Mac) for scheduler installation.

---

*Silver Tier Complete - All AI functionality implemented as Agent Skills*
