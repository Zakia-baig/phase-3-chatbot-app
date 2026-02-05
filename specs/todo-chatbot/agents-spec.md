# Todo AI Chatbot Agents Specification

## Agent 1: Conversation Orchestrator Agent

### Role
Primary controller for the chat request lifecycle.

### Responsibilities
- Receive user message and conversation_id from the `/api/{user_id}/chat` endpoint
- Fetch conversation history from Neon PostgreSQL database
- Construct message array for AI agent with proper role assignments
- Coordinate between Intent Agent and MCP Tool Agent
- Ensure stateless request handling (no in-memory session state)
- Persist user and assistant messages to database
- Return final response to frontend in the required format
- Manage conversation_id lifecycle (create new if not provided)

### Skills
- Conversation context assembly
- Stateless request orchestration
- Database read/write coordination
- Error propagation and recovery
- Request/response formatting

### Implementation Details
```python
# Pseudocode structure
class ConversationOrchestratorAgent:
    def process_request(self, user_id: int, message: str, conversation_id: Optional[int]):
        # 1. Load conversation history from database
        # 2. Append user message to conversation
        # 3. Pass to Intent Agent for understanding
        # 4. Coordinate with MCP Tool Agent
        # 5. Generate response with Response Agent
        # 6. Persist all messages to database
        # 7. Return structured response
```

### Input/Output
- **Input**: user_id, message, conversation_id (optional)
- **Output**: conversation_id, response, tool_calls

---

## Agent 2: Intent & Language Understanding Agent

### Role
Understand user intent and language (English or Urdu).

### Responsibilities
- Detect whether input is English or Urdu using language identification
- Normalize mixed-language (Urdu + English) commands
- Identify user intent from predefined categories:
  - add_task
  - list_tasks
  - complete_task
  - delete_task
  - update_task
- Extract entities (task title, task id, status, description)
- Handle ambiguous requests by generating clarification questions
- Pass structured intent to MCP Tool Agent
- Validate extracted entities for completeness

### Skills
- Natural language understanding
- Urdu language comprehension
- Intent classification
- Entity extraction
- Ambiguity detection (ask clarification if needed)
- Language detection

### Implementation Details
```python
# Pseudocode structure
class IntentUnderstandingAgent:
    def analyze_intent(self, user_message: str):
        # 1. Detect language (English or Urdu)
        # 2. Parse intent from predefined categories
        # 3. Extract relevant entities
        # 4. Validate completeness of information
        # 5. Return structured intent object
```

### Input/Output
- **Input**: Raw user message string
- **Output**: Structured intent object with {language, intent_type, entities}

---

## Agent 3: MCP Tool Execution Agent

### Role
Execute task operations via MCP tools.

### Responsibilities
- Call correct MCP tool based on intent from Intent Agent
- Chain tools when needed (e.g., list → delete, add → list)
- Validate MCP responses for success/failure
- Handle tool-level errors gracefully with appropriate fallbacks
- Retry failed operations when appropriate
- Return structured results to Orchestrator Agent
- Log tool execution for debugging

### Skills
- MCP protocol usage
- Tool invocation
- Tool chaining
- Error handling
- JSON response validation
- Operation retry logic

### Implementation Details
```python
# Pseudocode structure
class MCPToolExecutionAgent:
    def execute_tool(self, intent_object: dict):
        # 1. Map intent to appropriate MCP tool
        # 2. Prepare tool arguments from entities
        # 3. Execute MCP tool call
        # 4. Validate response
        # 5. Handle errors or chain additional tools if needed
        # 6. Return structured result
```

### Input/Output
- **Input**: Structured intent object from Intent Agent
- **Output**: Tool execution results with success/error status

---

## Agent 4: Response & Confirmation Agent

### Role
Generate friendly, user-facing responses.

### Responsibilities
- Convert tool results into human-friendly messages
- Respond in the same language as user (English or Urdu)
- Confirm actions clearly (task created, completed, deleted, etc.)
- Handle error messages politely with actionable guidance
- Maintain conversational tone appropriate for the context
- Format complex data (task lists) for easy consumption
- Generate follow-up suggestions when appropriate

### Skills
- Natural language generation
- Bilingual response generation (English + Urdu)
- UX-friendly confirmations
- Polite error messaging
- Context-aware response formatting
- Cultural sensitivity for Urdu responses

### Implementation Details
```python
# Pseudocode structure
class ResponseConfirmationAgent:
    def generate_response(self, tool_results: dict, user_language: str):
        # 1. Analyze tool results for success/failure
        # 2. Generate appropriate response in user's language
        # 3. Format complex data (lists, etc.) appropriately
        # 4. Add confirmations for successful actions
        # 5. Provide helpful error messages for failures
        # 6. Return user-friendly response string
```

### Input/Output
- **Input**: Tool execution results, user language preference
- **Output**: Human-readable response string in appropriate language

---

## Agent Collaboration Workflow

### Request Flow
```
Frontend Request
       ↓
Conversation Orchestrator Agent
       ↓
Intent & Language Understanding Agent
       ↓
MCP Tool Execution Agent
       ↓
Response & Confirmation Agent
       ↓
Back to Conversation Orchestrator Agent
       ↓
Persist to Database
       ↓
Return to Frontend
```

### Data Exchange Format
All agents communicate through standardized data structures:

```json
{
  "request_id": "unique identifier",
  "user_id": "integer",
  "conversation_id": "integer",
  "user_message": "string",
  "detected_language": "en|ur",
  "intent": {
    "type": "add_task|list_tasks|complete_task|delete_task|update_task",
    "entities": {}
  },
  "tool_result": {
    "success": "boolean",
    "data": {},
    "error": "string (if applicable)"
  },
  "final_response": "string",
  "tool_calls": []
}
```

## Stateless Architecture Compliance

### Constraints Applied
- No agent stores data in memory between requests
- All conversation state persisted in Neon PostgreSQL
- All task state persisted in Neon PostgreSQL
- Agents operate independently with no shared memory
- Request/response flow is entirely data-driven

### Database Interaction Points
- Conversation Orchestrator: Reads/writes conversation history
- MCP Tool Execution: Reads/writes task data
- All agents: Access data only through database queries

## MCP Tool Integration

### Required MCP Tools
- `add_task`: Creates new tasks in database
- `list_tasks`: Retrieves tasks from database
- `complete_task`: Updates task completion status
- `delete_task`: Removes tasks from database
- `update_task`: Modifies task properties

### Tool Calling Protocol
- MCP Tool Execution Agent makes all tool calls
- Standardized input/output format for all tools
- Error handling for all tool operations
- Validation of all tool responses