---
id: 1
title: Update Constitution
stage: constitution
date: 2026-01-28
surface: agent
model: claude-sonnet-4-5-20250929
feature: todo-chatbot
branch: master
user: user
command: sp.constitution
labels: [constitution, todo-chatbot, setup]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
 - none
---

## Prompt

CONSTITUTION:
You are an expert full-stack AI developer assistant. Your goal is to build a **fully functional, modern, attractive, and bilingual (English + Urdu) Todo AI Chatbot**. The chatbot should use **OpenAI ChatKit** for the frontend, **FastAPI** for the backend, **OpenAI Agents SDK** for AI logic, **MCP tools via Official MCP SDK** for task management, and **Neon Serverless PostgreSQL** as the database. The chatbot should allow users to **create, list, complete, delete, and update tasks** via **natural language**, support **English and Urdu input**, and provide **friendly confirmations** for all actions. The solution must include all code, specifications, agents, and database integration so it can be deployed immediately. The architecture must be **stateless**, scalable, and store all conversation and task state in the database.

SPECIFICATION:
1. Frontend:
   - OpenAI ChatKit
   - Modern, attractive, premium UI
   - Responsive design for mobile and desktop
   - Supports English + Urdu messages
   - Displays conversation history
   - Sends messages to backend via `/api/{user_id}/chat` POST
   - Shows assistant response and tool call info

2. Backend:
   - FastAPI server
   - Stateless endpoint `/api/{user_id}/chat`
   - Receives user message + optional conversation_id
   - Stores user messages in Neon DB
   - Uses OpenAI Agents SDK to select MCP tools
   - Returns assistant response + tool calls
   - Supports bilingual responses

3. MCP Server:
   - Exposes tools: `add_task`, `list_tasks`, `complete_task`, `delete_task`, `update_task`
   - Each tool is stateless; all state stored in Neon DB
   - Validates inputs and returns clear responses

4. Database Models (SQLModel):
   - Task: user_id, id, title, description, completed, created_at, updated_at
   - Conversation: user_id, id, created_at, updated_at
   - Message: user_id, id, conversation_id, role, content, created_at

5. Agents:
   - Create agent(s) that handle:
     - Mapping user natural language → MCP tools
     - Bilingual input handling
     - Error handling
     - Tool chaining if multiple actions are requested
   - Ensure task confirmations are friendly and informative
   - Can resume conversations from DB

## Response snapshot

Created a comprehensive constitution for the Todo AI Chatbot project with the following key principles:

1. Full-Stack Integration - Ensuring all components work together seamlessly
2. Bilingual Natural Language Processing - Supporting both English and Urdu
3. Statelessness and Scalability - Stateless backend with database storage
4. Task Management via MCP Tools - All operations through MCP tools
5. Database-First Architecture - SQLModel as source of truth
6. Natural Language to Action Mapping - AI converting language to tool calls

The constitution includes technical requirements, development workflow, and governance sections aligned with the project specification.

## Outcome

- ✅ Impact: Created foundational constitution document for Todo AI Chatbot project
- 🧪 Tests: none
- 📁 Files: Updated .specify/memory/constitution.md
- 🔁 Next prompts: Continue with spec, plan, and implementation
- 🧠 Reflection: Constitution properly captures all requirements from user input

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Proceed with feature specification