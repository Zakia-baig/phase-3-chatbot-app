# Implementation Plan: Todo AI Chatbot – Phase III

**Branch**: `todo-chatbot-phase-3` | **Date**: 2026-01-28 | **Spec**: specs/todo-chatbot/spec.md
**Input**: Feature specification from `/specs/todo-chatbot/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implementation of a bilingual (English + Urdu) Todo AI Chatbot with stateless architecture using OpenAI ChatKit frontend, FastAPI backend, OpenAI Agents SDK, MCP tools for task operations, and Neon PostgreSQL for data persistence. The system follows a four-agent architecture with Conversation Orchestrator, Intent Understanding, MCP Tool Execution, and Response Generation agents.

## Technical Context

**Language/Version**: Python 3.9+ for backend and MCP server, JavaScript/TypeScript for frontend
**Primary Dependencies**: FastAPI, OpenAI Agents SDK, SQLModel, Neon PostgreSQL, OpenAI ChatKit, Official MCP SDK
**Storage**: Neon Serverless PostgreSQL with SQLModel ORM
**Testing**: pytest for backend/MCP tools, Jest for frontend
**Target Platform**: Web application with mobile-responsive UI
**Project Type**: Web (frontend + backend + MCP server)
**Performance Goals**: < 2 second API response time, support 1000+ concurrent users
**Constraints**: Stateless architecture (no in-memory session state), bilingual support (English + Urdu), MCP tools as sole task modification mechanism

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **Full-Stack Integration**: ✓ Confirmed - plan covers frontend (ChatKit), backend (FastAPI), agents (OpenAI SDK), MCP tools, and Neon DB
- **Bilingual Natural Language Processing**: ✓ Confirmed - plan includes English/Urdu language detection and processing in Intent Agent
- **Statelessness and Scalability**: ✓ Confirmed - all state stored in Neon DB, no session state in memory
- **Task Management via MCP Tools**: ✓ Confirmed - all task operations will go through MCP tools only
- **Database-First Architecture**: ✓ Confirmed - SQLModel schemas defined and all data stored in Neon PostgreSQL
- **Natural Language to Action Mapping**: ✓ Confirmed - Intent Agent will map language to appropriate MCP tools

## Project Structure

### Documentation (this feature)

```text
specs/todo-chatbot/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
├── agents-spec.md       # Agents specification
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/
│   │   ├── __init__.py
│   │   ├── task.py
│   │   ├── conversation.py
│   │   └── message.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── database.py
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   ├── orchestrator.py
│   │   │   ├── intent.py
│   │   │   ├── mcp_executor.py
│   │   │   └── response_generator.py
│   │   └── mcp_server/
│   │       ├── __init__.py
│   │       └── server.py
│   ├── api/
│   │   ├── __init__.py
│   │   └── chat.py
│   └── main.py
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
└── requirements.txt

frontend/
├── src/
│   ├── components/
│   ├── pages/
│   ├── services/
│   └── utils/
├── public/
└── package.json

mcp-server/
├── src/
│   ├── tools/
│   │   ├── add_task.py
│   │   ├── list_tasks.py
│   │   ├── complete_task.py
│   │   ├── delete_task.py
│   │   └── update_task.py
│   ├── models/
│   ├── database/
│   └── main.py
├── tests/
└── requirements.txt
```

**Structure Decision**: Multi-project structure selected to separate concerns: backend handles API and agents, MCP server handles tool operations, and frontend manages user interface. This enables independent scaling and maintenance of each component.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Multiple projects | Separation of concerns and scalability | Single project would mix API, agent logic, and MCP tools making maintenance difficult |

## PHASE 1: Frontend Planning

- **Agent Responsible**: None (UI/UX design phase)
- **Tasks**:
  - Design ChatKit UI layout with modern, responsive design
  - Implement RTL support for Urdu text display
  - Create message display components for both English and Urdu
  - Design conversation history interface
  - Implement loading states during API calls
  - Add error handling and user feedback mechanisms
  - Ensure mobile-first responsive layout

## PHASE 2: Backend API Planning

- **Agent Responsible**: Conversation Orchestrator Agent
- **Tasks**:
  - Define `/api/{user_id}/chat` endpoint with proper request/response validation
  - Plan stateless request handling with database session management
  - Design conversation history loading and persistence logic
  - Implement error handling and response formatting
  - Plan database connection pooling
  - Define API rate limiting and security measures
  - Plan logging and monitoring integration

## PHASE 3: Database Planning

- **Agent Responsible**: None (Infrastructure setup)
- **Tasks**:
  - Define SQLModel schemas for Task, Conversation, and Message models
  - Plan database migrations for Neon PostgreSQL
  - Design indexes for performance optimization
  - Plan data integrity constraints
  - Plan backup and recovery procedures
  - Design database connection management
  - Plan user data isolation by user_id

## PHASE 4: MCP Server Planning

- **Agent Responsible**: MCP Tool Execution Agent
- **Tasks**:
  - Design MCP server architecture using Official MCP SDK
  - Define `add_task` tool with validation and error handling
  - Define `list_tasks` tool with filtering capabilities
  - Define `complete_task` tool with status validation
  - Define `delete_task` tool with proper cleanup
  - Define `update_task` tool with field validation
  - Plan MCP tool error handling and response formatting
  - Design MCP tool chaining capabilities

## PHASE 5: Agent Execution Planning

- **Agent Responsible**: All four agents (orchestration and collaboration)
- **Tasks**:
  - Plan Intent & Language Understanding Agent flow for English/Urdu detection
  - Design intent classification algorithms for task operations
  - Plan entity extraction for task titles, IDs, and descriptions
  - Design MCP Tool Execution Agent workflow
  - Plan Response & Confirmation Agent for bilingual responses
  - Define inter-agent communication protocols
  - Plan tool chaining scenarios (e.g., list → delete)
  - Design error propagation between agents

## PHASE 6: Integration Planning

- **Agent Responsible**: Conversation Orchestrator Agent (primary coordinator)
- **Tasks**:
  - Connect frontend ChatKit to backend `/api/{user_id}/chat` endpoint
  - Integrate backend with agent runner for natural language processing
  - Connect agent layer to MCP server for task operations
  - Link MCP tools to Neon PostgreSQL database
  - Implement end-to-end request flow validation
  - Plan cross-component error handling
  - Design monitoring and logging across all components

## PHASE 7: Testing & Validation

- **Agent Responsible**: None (Quality assurance phase)
- **Tasks**:
  - Create unit tests for all MCP tools
  - Develop integration tests for agent workflows
  - Build end-to-end tests for complete user journeys
  - Test bilingual commands in both English and Urdu
  - Validate stateless behavior across multiple requests
  - Performance testing for concurrent users
  - Security validation for user data isolation
  - Accessibility testing for UI components