# FTE_AI_Employee - Project Context

## Project Overview

This repository contains two main projects:

### 1. AI Employee (Bronze Tier Complete)
A **Personal AI Employee** system built for the **Panaversity Hackathon 0: Building Autonomous FTEs in 2026**. This is a local-first, agent-driven automation system that proactively manages personal and business affairs 24/7.

**Location**: `AI_Employee_Vault/`  
**Status**: ✅ Bronze Tier Complete (100% verified)

**Architecture**:
- **Brain**: Claude Code (reasoning engine)
- **Memory/GUI**: Obsidian (local Markdown vault)
- **Senses**: Python Watchers (file system monitoring)
- **Hands**: MCP servers (external actions)

### 2. Todo Evolution (Phase II-V)
A **Multi-User Todo Application with AI-Powered Chatbot** built for the **Panaversity Evolution of Todo Hackathon**. Full-stack web app with authentication, task management, and AI-driven natural language interaction.

**Location**: `todo_correct/`  
**Status**: Phase II-V features implemented

---

## AI Employee - Bronze Tier (NEW)

### Quick Start

```bash
cd AI_Employee_Vault

# Start file watcher (Terminal 1)
start_watcher.bat  # Windows
./start_watcher.sh # Linux/Mac

# Run orchestrator (Terminal 2)
start_orchestrator.bat  # Windows
./start_orchestrator.sh # Linux/Mac
```

### Bronze Tier Deliverables (All Complete)

| Requirement | Status | Files |
|-------------|--------|-------|
| Obsidian vault | ✅ | `Dashboard.md`, `Company_Handbook.md`, `Business_Goals.md` |
| Folder structure | ✅ | `/Inbox`, `/Needs_Action`, `/Done`, etc. |
| File System Watcher | ✅ | `watchers/filesystem_watcher.py` |
| Claude Code integration | ✅ | `orchestrator.py`, `ralph_wiggum_plugin.py` |
| Agent Skills | ✅ | `skills/`, `claude_mcp_config.json` |
| Documentation | ✅ | `README.md`, `BRONZE_TIER_COMPLETE.md` |

**Verification**: 29/29 checks passed (100%)

### Folder Structure

```
AI_Employee_Vault/
├── Dashboard.md              # Real-time status
├── Company_Handbook.md       # Rules of engagement
├── Business_Goals.md         # Objectives
├── orchestrator.py           # Claude Code trigger
├── ralph_wiggum_plugin.py    # Multi-step completion
├── start_*.bat/sh            # Startup scripts
├── verify_bronze_tier.py     # Verification script
│
├── Inbox/                    # Drop files here
├── Needs_Action/             # Pending items
├── Done/                     # Completed archive
├── Accounting/               # Financial records
├── Plans/                    # Action plans
├── Pending_Approval/         # Awaiting decision
│
└── watchers/
    ├── base_watcher.py       # Base class
    ├── filesystem_watcher.py # File monitoring
    └── requirements.txt      # Dependencies
```

### Usage Example

1. **Drop a file** in `Inbox/document.pdf`
2. **Watcher detects** → Creates action file in `Needs_Action/`
3. **Orchestrator triggers Claude** → Processes the item
4. **Claude updates Dashboard** → Moves file to `Done/`

---

## Todo Evolution - Original Project

### Architecture

**Monorepo Structure** (`todo_correct/`):
- **Frontend**: Next.js 16 with App Router, TypeScript, Tailwind CSS, Better Auth
- **Backend**: FastAPI with async operations, SQLModel ORM, JWT authentication
- **Database**: Neon Serverless PostgreSQL with Alembic migrations
- **MCP Server**: Python-based Model Context Protocol server for AI task management
- **AI Integration**: OpenAI Agents SDK and ChatKit for conversational interface

### Technology Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| **Frontend** | Next.js with App Router | 16+ |
| **UI Library** | React | 19 |
| **Language** | TypeScript | 5.7+ |
| **Authentication** | Better Auth | 1.2+ |
| **Styling** | Tailwind CSS | 3.4+ |
| **Backend** | FastAPI | 0.115+ |
| **ORM** | SQLModel | 0.0.22+ |
| **Database** | Neon Serverless PostgreSQL | - |
| **Migrations** | Alembic | 1.14+ |
| **Password Hashing** | Argon2id (pwdlib) | 0.2.1+ |
| **JWT** | PyJWT | 2.9+ |
| **AI Framework** | OpenAI Agents SDK | 0.6.0+ |
| **MCP** | Official MCP SDK | 1.22+ |
| **Testing (Backend)** | pytest + pytest-cov | Latest |
| **Testing (Frontend)** | Playwright | 1.49+ |

## Building and Running

### Prerequisites

- **Python**: 3.11+
- **Node.js**: 18+
- **PostgreSQL**: Neon Serverless account (or local PostgreSQL)
- **Git**: For version control

**Windows Users**: WSL 2 is required. Install via:
```bash
wsl --install
```

### Quick Start

#### 1. Clone and Navigate

```bash
cd todo_correct
```

#### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -e .
pip install -e ".[dev]"

# Configure environment
cp .env.example .env
# Edit .env with your DATABASE_URL and BETTER_AUTH_SECRET

# Run migrations
alembic upgrade head

# Start server
python main.py
```

Backend runs on: http://localhost:8000
API Docs: http://localhost:8000/docs

#### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.local.example .env.local
# Edit .env.local with your settings

# Start development server
npm run dev
```

Frontend runs on: http://localhost:3000

#### 4. MCP Server (Phase III)

```bash
cd mcp_server

# Install dependencies
pip install -e .

# Configure environment
cp .env.example .env

# Start MCP server
python -m src.todo_mcp.server
```

### Running Tests

```bash
# Backend tests
cd backend
pytest --cov=src --cov-report=term-missing

# Frontend tests
cd frontend
npx playwright test
npx playwright show-report  # View results
```

### Database Migrations

```bash
cd backend

# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# View history
alembic history
```

## Project Structure

```
todo_correct/
├── backend/                 # FastAPI backend
│   ├── src/
│   │   ├── api/            # API endpoints (tasks, auth, tags)
│   │   ├── chatkit/        # OpenAI ChatKit integration
│   │   ├── core/           # Config, database, security, middleware
│   │   ├── models/         # SQLModel entities
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   └── repositories/   # Data access layer
│   ├── tests/
│   │   ├── unit/           # Unit tests
│   │   └── integration/    # Integration tests
│   ├── alembic/            # Database migrations
│   ├── main.py             # Application entry point
│   └── pyproject.toml      # Python dependencies
├── frontend/               # Next.js 16 frontend
│   ├── src/
│   │   ├── app/            # App Router pages
│   │   ├── components/     # React components (UI, home, forms)
│   │   ├── lib/            # Utilities (auth, validation, API client)
│   │   └── types/          # TypeScript types
│   ├── tests/
│   │   └── e2e/            # Playwright E2E tests
│   ├── package.json        # Node dependencies
│   └── playwright.config.ts
├── mcp_server/             # MCP server for AI integration
│   ├── src/todo_mcp/
│   │   ├── server.py       # MCP server implementation
│   │   ├── tools.py        # Task management tools
│   │   └── models.py       # Data models
│   ├── tests/
│   └── pyproject.toml
├── specs/                  # Spec-driven development artifacts
│   ├── 001-setup-auth-foundation/
│   ├── 002-database-schema/
│   ├── 003-api-endpoints/
│   ├── 004-frontend-design/
│   ├── 005-frontend-backend-integration/
│   ├── 006-ui-enhancement/
│   ├── 007-mcp-server/
│   ├── 007-cloud-kafka-dapr/
│   ├── 008-chatkit-server-backend/
│   └── 009-chatkit-frontend/
├── history/                # Prompt History Records (PHRs)
│   └── prompts/
└── docs/                   # Documentation
```

## Features Implemented

### Phase II: Full-Stack Web Application ✅
- User registration with email/password
- User login with JWT authentication
- User logout with session cleanup
- Protected routes and middleware
- Multi-user task isolation

### Phase III: AI-Powered Chatbot ✅
- OpenAI ChatKit integration
- MCP server for task management
- Natural language task commands
- Conversation history persistence
- Stateless backend architecture

### Phase IV-V: Advanced Features ✅
- Task priorities and tags/categories
- Due dates and reminders
- Search and filter functionality
- Sort tasks by multiple criteria
- Recurring tasks
- Real-time notifications

## API Endpoints

### Backend (FastAPI)

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/health` | GET | No | Health check |
| `/api/auth/register` | POST | No | User registration |
| `/api/auth/login` | POST | No | User login |
| `/api/auth/logout` | POST | Yes | User logout |
| `/api/auth/me` | GET | Yes | Get current user |
| `/api/{user_id}/tasks` | GET | Yes | List user tasks |
| `/api/{user_id}/tasks` | POST | Yes | Create task |
| `/api/{user_id}/tasks/{id}` | PUT | Yes | Update task |
| `/api/{user_id}/tasks/{id}` | DELETE | Yes | Delete task |

### MCP Tools

| Tool | Parameters | Description |
|------|------------|-------------|
| `add_task` | user_id, title, description | Create new task |
| `list_tasks` | user_id, status | List tasks by status |
| `complete_task` | user_id, task_id | Mark task complete |
| `delete_task` | user_id, task_id | Delete task |
| `update_task` | user_id, task_id, title?, description? | Update task |

## Development Conventions

### Spec-Driven Development

This project follows **Spec-Driven Development (SDD)** methodology:

1. **Specification** (`specs/<feature>/spec.md`) - Requirements and user stories
2. **Planning** (`specs/<feature>/plan.md`) - Architecture and technical decisions
3. **Tasks** (`specs/<feature>/tasks.md`) - Implementation tasks with acceptance criteria
4. **Implementation** - Code generation via Claude Code
5. **Testing** - Automated tests for all features
6. **Documentation** - PHRs (Prompt History Records) and ADRs

### Code Quality Standards

**Type Safety**:
- Python type hints on all functions
- TypeScript strict mode enabled
- Pydantic validation for all data models
- Zod validation on frontend forms

**Testing**:
- 80%+ test coverage required
- Unit tests for all core functions
- Integration tests for all API endpoints
- E2E tests for all user flows

**Security**:
- Argon2id password hashing (PHC 2015 winner)
- JWT tokens with HS256 signature
- HTTP-only cookies for CSRF protection
- Rate limiting on authentication endpoints
- Security headers (HSTS, CSP, X-Frame-Options, etc.)
- SQL injection prevention via ORM parameterized queries
- Consistent error messages (prevent user enumeration)

**Accessibility**:
- WCAG 2.1 Level AA compliance
- ARIA labels on all form inputs
- Keyboard navigation support
- Screen reader compatibility
- Proper focus management

### File Naming Conventions

- **Python**: `snake_case.py` for modules, `PascalCase` for classes
- **TypeScript/React**: `PascalCase.tsx` for components, `camelCase.ts` for utilities
- **Tests**: `test_*.py` (pytest), `*.spec.ts` (Playwright)
- **Specs**: `spec.md`, `plan.md`, `tasks.md` in feature directories

## Key Files Reference

| File | Purpose |
|------|---------|
| `CLAUDE.md` | Claude Code instructions and project constraints |
| `README.md` | Setup instructions and feature documentation |
| `IMPLEMENTATION-SUMMARY.md` | Complete implementation history |
| `PHASE-6-7-COMPLETION.md` | Phase 6-7 detailed report |
| `specs/*/spec.md` | Feature specifications |
| `backend/main.py` | FastAPI application entry |
| `backend/src/core/config.py` | Environment configuration |
| `backend/src/core/security.py` | Password hashing and JWT utilities |
| `frontend/src/lib/auth.ts` | Better Auth configuration |
| `frontend/middleware.ts` | Route protection middleware |
| `mcp_server/src/todo_mcp/server.py` | MCP server implementation |

## Environment Variables

### Backend (.env)

```bash
# Database (required)
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/database

# Better Auth JWT Configuration (required)
BETTER_AUTH_SECRET=<32-char-secret>
BETTER_AUTH_JWKS_URL=http://localhost:3000/.well-known/jwks.json
BETTER_AUTH_ISSUER=http://localhost:3000

# CORS Configuration (required)
FRONTEND_URL=http://localhost:3000

# Server Configuration (optional)
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO
```

### Frontend (.env.local)

```bash
# Database (required)
DATABASE_URL=postgresql://user:password@host:5432/database

# Better Auth (required - same secret as backend)
BETTER_AUTH_SECRET=<same-as-backend-secret>

# Application URLs (required)
NEXT_PUBLIC_APP_URL=http://localhost:3000
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000/api/v1
```

## Troubleshooting

### Backend won't start
- Check DATABASE_URL is correct
- Verify PostgreSQL is accessible
- Run `alembic upgrade head` to apply migrations
- Check logs in console

### Frontend won't start
- Run `npm install` to ensure dependencies are installed
- Check .env.local has all required variables
- Verify NEXT_PUBLIC_BACKEND_URL points to running backend
- Clear .next cache: `rm -rf .next`

### Authentication not working
- Ensure BETTER_AUTH_SECRET matches between frontend and backend
- Check browser cookies are enabled
- Verify database connection (Better Auth stores sessions)
- Check browser console for errors

### Tests failing
- Backend: Ensure test database is clean (`pytest --clean`)
- Frontend: Ensure Playwright browsers are installed (`npx playwright install`)
- Check environment variables are set correctly

## Resources

- **Hackathon Details**: See `Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`
- **Next.js Docs**: https://nextjs.org/docs
- **FastAPI Docs**: https://fastapi.tiangolo.com
- **Better Auth Docs**: https://better-auth.com
- **SQLModel Docs**: https://sqlmodel.tiangolo.com
- **Neon Docs**: https://neon.tech/docs
- **OpenAI Agents SDK**: https://platform.openai.com/docs/agents
- **MCP Documentation**: https://modelcontextprotocol.io

## License

MIT License - Panaversity Evolution of Todo Hackathon
