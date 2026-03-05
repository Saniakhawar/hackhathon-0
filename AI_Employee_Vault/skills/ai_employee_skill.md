# AI Employee - Qwen Code Agent Skill

**Silver Tier** - Complete Agent Skill for Qwen Code integration with the AI Employee system.

## Overview

This skill enables Qwen Code to function as the reasoning engine for your AI Employee, processing action items from the vault and executing tasks autonomously.

## Installation

### 1. Copy to Qwen Code Skills Directory

**Windows:**
```bash
# Create skills directory if it doesn't exist
mkdir "%USERPROFILE%\.qwen\skills"

# Copy the skill
copy "C:\Users\hp\Desktop\FTE_AI_Employee\AI_Employee_Vault\skills\ai_employee_skill.md" "%USERPROFILE%\.qwen\skills\"
```

**Linux/Mac:**
```bash
mkdir -p ~/.qwen/skills
cp /path/to/AI_Employee_Vault/skills/ai_employee_skill.md ~/.qwen/skills/
```

### 2. Configure MCP Servers

Update your Qwen Code configuration to include MCP servers:

**Windows:** `%USERPROFILE%\.qwen\qwen_mcp_config.json`
**Linux/Mac:** `~/.qwen/qwen_mcp_config.json`

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@anthropic/mcp-server-filesystem", "--allowed-dirs", "C:\\Users\\hp\\Desktop\\FTE_AI_Employee\\AI_Employee_Vault"]
    },
    "email": {
      "command": "python",
      "args": ["C:\\Users\\hp\\Desktop\\FTE_AI_Employee\\AI_Employee_Vault\\mcp_servers\\email_mcp.py"]
    },
    "linkedin": {
      "command": "python",
      "args": ["C:\\Users\\hp\\Desktop\\FTE_AI_Employee\\AI_Employee_Vault\\mcp_servers\\linkedin_mcp.py"]
    }
  }
}
```

## Usage in Qwen Code

### Basic Commands

```
# Process all pending items
Process all items in /Needs_Action folder according to the Company Handbook
```

```
# Check pending items
What items are waiting in /Needs_Action?
```

```
# Generate briefing
Generate a weekly CEO briefing based on the vault data
```

```
# Check approvals
What approval requests are pending?
```

## Available Tools

### Vault Operations

| Tool | Description | Example |
|------|-------------|---------|
| `read_vault_file` | Read any file from the vault | `read_vault_file("Dashboard.md")` |
| `write_vault_file` | Write content to vault | `write_vault_file("Plans/plan.md", content)` |
| `list_vault_folder` | List files in folder | `list_vault_folder("Needs_Action")` |
| `move_vault_file` | Move file between folders | `move_vault_file("Needs_Action/file.md", "Done")` |

### Email Operations

| Tool | Description | Example |
|------|-------------|---------|
| `email_send` | Send email (requires approval) | `email_send(to, subject, body)` |
| `email_create_draft` | Create draft email | `email_create_draft(to, subject, body)` |
| `email_search` | Search emails | `email_search("from:boss")` |
| `email_generate_reply` | Generate reply | `email_generate_reply(original, tone="professional")` |

### LinkedIn Operations

| Tool | Description | Example |
|------|-------------|---------|
| `linkedin_create_post` | Create LinkedIn post | `linkedin_create_post(text)` |
| `linkedin_schedule_post` | Schedule post | `linkedin_schedule_post(text, datetime)` |
| `linkedin_get_profile` | Get profile info | `linkedin_get_profile()` |
| `linkedin_generate_business_post` | Generate business post | `linkedin_generate_business_post(topic, points)` |

### Approval Workflow

| Tool | Description | Example |
|------|-------------|---------|
| `create_approval_request` | Create approval file | `create_approval_request("email_send", details)` |
| `check_pending_approvals` | List pending approvals | `check_pending_approvals()` |
| `process_approved` | Process approved items | `process_approved()` |

## Workflow Patterns

### Pattern 1: Process Action Item

```
1. Read file from /Needs_Action
2. Analyze content and determine required action
3. Check Company Handbook for rules
4. Execute non-sensitive actions directly
5. Create approval request for sensitive actions
6. Update Dashboard with progress
7. Move file to /Done when complete
```

### Pattern 2: Email Response

```
1. Read email from action file
2. Generate appropriate response
3. Create approval request in /Pending_Approval
4. Wait for human to move to /Approved
5. Send email via MCP server
6. Log action and archive
```

### Pattern 3: LinkedIn Post

```
1. Generate business content
2. Create approval request
3. Human reviews and approves
4. Post automatically via MCP
5. Log and archive
```

## Company Handbook Rules

Always follow these rules when processing items:

### Email Rules
- Respond to client emails within 24 hours
- Be professional and courteous
- Never send emails without approval (Silver Tier)
- Flag urgent matters for immediate attention

### LinkedIn Rules
- Post business content 2-3 times per week
- Engage with comments and messages
- Look for business opportunities
- All posts require approval before publishing

### Financial Rules
- Never execute payments without explicit approval
- Flag transactions over $500 for review
- Log all financial transactions
- Generate weekly revenue reports

### General Rules
- Update Dashboard after each action
- Move completed items to /Done
- Create clear approval requests
- Log all actions taken
- Escalate uncertain situations

## Example Prompts

### Process Inbox

```
You are the AI Employee. Process all items in /Needs_Action folder.

For each item:
1. Read and understand the content
2. Determine what action is needed
3. Check Company Handbook for guidance
4. Execute or create approval request
5. Update Dashboard
6. Move to appropriate folder

Start with the oldest item first.
```

### Generate Weekly Briefing

```
Generate a weekly CEO briefing including:
- Revenue summary from Accounting folder
- Completed tasks from /Done
- Pending items from /Needs_Action
- Business metrics from Business_Goals.md
- Proactive suggestions for improvement

Save the briefing to /Briefings/ with today's date.
```

### Check and Process Approvals

```
Check all approval requests in /Pending_Approval:
1. List what's waiting
2. Summarize each request
3. Flag any that are urgent or expired
4. Recommend which to approve first
```

### LinkedIn Content Creation

```
Create 3 LinkedIn posts about our business this week:
1. A client success story
2. An industry insight
3. A company update

Each post should:
- Be engaging and professional
- Include relevant hashtags
- Have a clear call-to-action
- Require approval before posting
```

## Error Handling

### If Qwen Code Can't Access Vault

```
Error: Cannot read vault files

Solution:
1. Ensure you're running from vault directory
2. Check MCP filesystem configuration
3. Verify allowed-dirs includes vault path
```

### If MCP Server Not Available

```
Error: MCP server not responding

Solution:
1. Check if MCP server process is running
2. Verify Python dependencies installed
3. Restart Qwen Code session
```

### If Approval Not Received

```
Situation: Approval request waiting too long

Action:
1. Flag as urgent in Dashboard
2. Send reminder notification
3. Escalate if expired
```

## Best Practices

1. **Always read Company Handbook first** before processing unfamiliar items
2. **Create detailed approval requests** with all necessary context
3. **Log every action** in the Dashboard or activity log
4. **Move files promptly** after processing
5. **Escalate uncertain situations** rather than guessing
6. **Respect approval workflow** - never bypass for sensitive actions
7. **Update metrics** in Business_Goals.md when relevant

## Troubleshooting

### Qwen Code Doesn't Execute Actions

Check that:
- MCP servers are configured correctly
- File system access is granted
- Python environment has required packages

### Approval Files Not Processing

Verify:
- File is in correct folder (/Pending_Approval)
- Frontmatter is properly formatted
- Orchestrator is running

### Dashboard Not Updating

Ensure:
- Dashboard.md exists in vault root
- Write permissions are granted
- Update pattern matches existing format

---

*Silver Tier Agent Skill for Qwen Code - AI Employee System*
*Version: 1.0 - 2026*
