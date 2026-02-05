# Todo AI Chatbot – Phase III Specification

## 1. Overview

The Todo AI Chatbot is an intelligent task management system that allows users to manage their todos through natural language conversations. The system supports both English and Urdu languages and provides a modern chat interface with persistent state stored in a database.

## 2. Functional Requirements

### 2.1 Core Features
- **Task Creation**: Users can create new tasks using natural language
- **Task Listing**: Users can view all tasks or filtered tasks
- **Task Completion**: Users can mark tasks as completed
- **Task Deletion**: Users can remove tasks from their list
- **Task Updates**: Users can modify existing task details
- **Bilingual Support**: Full support for English and Urdu languages
- **Conversation History**: Persistent chat history across sessions

### 2.2 Natural Language Commands
- **Add Task**: "Add a task to buy groceries", "نئے کام کا اندراج کریں"
- **List Tasks**: "Show my tasks", "میرے سارے کام دکھاؤ"
- **Complete Task**: "Mark task 3 as complete", "کام 3 مکمل کریں"
- **Delete Task**: "Delete this task", "یہ کام delete کر دو"
- **Update Task**: "Change task title", "کام کا عنوان تبدیل کریں"

## 3. Technical Architecture

### 3.1 System Architecture
```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│   Client    │────│   Frontend   │────│   Backend   │
│   (ChatKit) │    │   (React)    │    │   (FastAPI) │
└─────────────┘    └──────────────┘    └─────────────┘
                                             │
                                    ┌─────────▼─────────┐
                                    │   OpenAI Agent    │
                                    │   (Agent SDK)     │
                                    └─────────┬─────────┘
                                              │
                                ┌─────────────▼─────────────┐
                                │       MCP Server        │
                                │   (MCP Tools SDK)       │
                                └─────────────┬─────────────┘
                                              │
                                ┌─────────────▼─────────────┐
                                │    Neon PostgreSQL      │
                                │      (SQLModel)         │
                                └─────────────────────────┘
```

### 3.2 Service Specifications

#### 3.2.1 Frontend (OpenAI ChatKit)
- **Technology**: OpenAI ChatKit React components
- **Responsibilities**:
  - Display conversation history
  - Send user messages to backend
  - Show assistant responses and tool calls
  - Handle bilingual text display (LTR/RTL)
- **UI Features**:
  - Modern, responsive design
  - Mobile-first layout
  - RTL support for Urdu text
  - Clear message differentiation
  - Loading indicators during processing

#### 3.2.2 Backend (FastAPI)
- **Technology**: FastAPI (Python 3.9+)
- **Endpoint**: `POST /api/{user_id}/chat`
- **Request Body**:
  ```json
  {
    "message": "string (required)",
    "conversation_id": "integer (optional)"
  }
  ```
- **Response Body**:
  ```json
  {
    "conversation_id": "integer",
    "response": "string",
    "tool_calls": [
      {
        "name": "string",
        "arguments": "object",
        "result": "object"
      }
    ]
  }
  ```
- **Responsibilities**:
  - Validate user input
  - Load conversation history from database
  - Pass messages to OpenAI Agent
  - Store user and assistant messages
  - Return structured responses

#### 3.2.3 OpenAI Agent
- **Technology**: OpenAI Agents SDK
- **Responsibilities**:
  - Interpret natural language input
  - Select appropriate MCP tools
  - Handle tool chaining when needed
  - Generate natural language responses
  - Manage conversation context
  - Support bilingual responses

#### 3.2.4 MCP Server
- **Technology**: Official MCP SDK
- **Exposed Tools**:
  - `add_task`: Create new tasks
  - `list_tasks`: Retrieve tasks
  - `complete_task`: Mark tasks as completed
  - `delete_task`: Remove tasks
  - `update_task`: Modify existing tasks
- **Responsibilities**:
  - Process tool requests
  - Interact with database
  - Return structured results
  - Handle errors gracefully

#### 3.2.5 Database (Neon PostgreSQL)
- **Technology**: Neon Serverless PostgreSQL with SQLModel
- **Connection**: Connection pooling with proper resource management
- **Responsibilities**:
  - Store all application data
  - Maintain data integrity
  - Support concurrent access
  - Enable fast retrieval operations

## 4. Database Schema

### 4.1 Task Model
```sql
CREATE TABLE tasks (
    user_id INTEGER NOT NULL,
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    completed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

### 4.2 Conversation Model
```sql
CREATE TABLE conversations (
    user_id INTEGER NOT NULL,
    id SERIAL PRIMARY KEY,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

### 4.3 Message Model
```sql
CREATE TABLE messages (
    user_id INTEGER NOT NULL,
    id SERIAL PRIMARY KEY,
    conversation_id INTEGER NOT NULL REFERENCES conversations(id),
    role VARCHAR(50) NOT NULL, -- 'user' or 'assistant'
    content TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

### 4.4 SQLModel Definitions
```python
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional
import datetime

class TaskBase(SQLModel):
    user_id: int
    title: str
    description: Optional[str] = None
    completed: bool = False

class Task(TaskBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)

class ConversationBase(SQLModel):
    user_id: int

class Conversation(ConversationBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)

class MessageBase(SQLModel):
    user_id: int
    conversation_id: int
    role: str  # 'user' or 'assistant'
    content: str

class Message(MessageBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)
```

## 5. MCP Tool Specifications

### 5.1 add_task
- **Input Parameters**:
  - `user_id`: integer (required)
  - `title`: string (required)
  - `description`: string (optional)
- **Output**:
  - `success`: boolean
  - `task_id`: integer (on success)
  - `error`: string (on failure)
- **Behavior**: Creates a new task in the database with the provided details

### 5.2 list_tasks
- **Input Parameters**:
  - `user_id`: integer (required)
  - `completed_only`: boolean (optional, default: false)
  - `active_only`: boolean (optional, default: false)
- **Output**:
  - `tasks`: array of task objects
  - `count`: total number of tasks returned
- **Behavior**: Retrieves tasks for the specified user based on filters

### 5.3 complete_task
- **Input Parameters**:
  - `user_id`: integer (required)
  - `task_id`: integer (required)
- **Output**:
  - `success`: boolean
  - `message`: string confirmation
  - `error`: string (on failure)
- **Behavior**: Marks the specified task as completed

### 5.4 delete_task
- **Input Parameters**:
  - `user_id`: integer (required)
  - `task_id`: integer (required)
- **Output**:
  - `success`: boolean
  - `message`: string confirmation
  - `error`: string (on failure)
- **Behavior**: Removes the specified task from the database

### 5.5 update_task
- **Input Parameters**:
  - `user_id`: integer (required)
  - `task_id`: integer (required)
  - `title`: string (optional)
  - `description`: string (optional)
  - `completed`: boolean (optional)
- **Output**:
  - `success`: boolean
  - `message`: string confirmation
  - `error`: string (on failure)
- **Behavior**: Updates the specified task with provided fields

## 6. Agent Behavior Specifications

### 6.1 Language Processing
- **English Support**: Full processing of English commands
- **Urdu Support**: Full processing of Urdu commands
- **Mixed Language**: Ability to handle mixed English-Urdu input
- **Intent Recognition**: Accurate mapping of natural language to MCP tools

### 6.2 Tool Chaining
- **Sequential Execution**: Execute multiple tools in sequence when needed
- **Conditional Execution**: Execute tools based on previous results
- **Error Handling**: Gracefully handle tool failures during chaining

### 6.3 Response Generation
- **Confirmation Messages**: Friendly confirmation of successful actions
- **Error Messages**: Clear, helpful error messages for failures
- **Context Awareness**: Responses that consider conversation history
- **Bilingual Responses**: Responses in the same language as user input

### 6.4 Conversation Management
- **Context Preservation**: Maintain conversation context across messages
- **Task Referencing**: Understand references to previously mentioned tasks
- **Ambiguity Resolution**: Ask clarifying questions when commands are ambiguous

## 7. Natural Language Intent Mapping

| User Input | Detected Intent | MCP Tool Called |
|------------|----------------|-----------------|
| "Add a task to buy groceries" | Add Task | add_task |
| "Create a new task called 'meeting'" | Add Task | add_task |
| "Show my tasks" | List Tasks | list_tasks |
| "میرے سارے کام دکھاؤ" | List Tasks | list_tasks |
| "Show completed tasks" | List Tasks (filtered) | list_tasks(completed_only=true) |
| "Mark task 3 as complete" | Complete Task | complete_task |
| "کام 3 مکمل کریں" | Complete Task | complete_task |
| "Delete this task" | Delete Task | delete_task |
| "Remove task 5" | Delete Task | delete_task |
| "یہ کام delete کر دو" | Delete Task | delete_task |
| "Change task 1 title" | Update Task | update_task |
| "Update task 2 description" | Update Task | update_task |
| "کام کا عنوان تبدیل کریں" | Update Task | update_task |

## 8. UI/UX Requirements

### 8.1 Visual Design
- **Modern Aesthetic**: Clean, contemporary interface design
- **Responsive Layout**: Works on mobile, tablet, and desktop
- **Color Scheme**: Pleasant, accessible color palette
- **Typography**: Clear, readable fonts for both English and Urdu

### 8.2 Interaction Design
- **Message Display**: Clear differentiation between user and assistant messages
- **Loading States**: Visual feedback during processing
- **Error Handling**: User-friendly error displays
- **Accessibility**: Support for screen readers and keyboard navigation

### 8.3 Bilingual Support
- **RTL Layout**: Right-to-left layout for Urdu text
- **Font Support**: Proper rendering of Arabic/Persian script
- **Language Detection**: Automatic detection of input language
- **Mixed Script**: Support for mixed English-Urdu text

## 9. Error Handling

### 9.1 Client-Side Errors
- Network connectivity issues
- Invalid input validation
- Authentication failures

### 9.2 Server-Side Errors
- Database connection failures
- MCP tool execution errors
- OpenAI API failures
- Invalid task IDs

### 9.3 Error Response Format
```json
{
  "error": {
    "type": "string",
    "message": "string",
    "details": "object (optional)"
  }
}
```

## 10. Security Requirements

### 10.1 Data Isolation
- User data must be isolated by user_id
- Cross-user data access prevention
- Proper authorization checks

### 10.2 Input Validation
- Sanitize all user inputs
- Prevent SQL injection
- Prevent XSS attacks

### 10.3 Authentication
- Secure API endpoint access
- User identity verification
- Session management

## 11. Performance Requirements

### 11.1 Response Times
- API response time: < 2 seconds
- Database query time: < 500ms
- Agent processing time: < 3 seconds

### 11.2 Scalability
- Support for 1000+ concurrent users
- Horizontal scaling capability
- Efficient database queries

## 12. Deployment Requirements

### 12.1 Environment Variables
- `DATABASE_URL`: Neon PostgreSQL connection string
- `OPENAI_API_KEY`: OpenAI API key
- `MCP_SERVER_URL`: MCP server endpoint
- `CHATKIT_DOMAIN`: Allowed ChatKit domain

### 12.2 Infrastructure
- Neon PostgreSQL database
- FastAPI application server
- MCP server infrastructure
- CDN for static assets (optional)

### 12.3 Deployment Targets
- Vercel (recommended)
- Cloud platforms (AWS, GCP, Azure)
- Containerized environments (Docker/Kubernetes)

## 13. Testing Requirements

### 13.1 Unit Tests
- MCP tool functionality
- Database operations
- Natural language processing
- Response generation

### 13.2 Integration Tests
- End-to-end API flows
- Database integration
- MCP tool integration
- Agent behavior

### 13.3 Acceptance Tests
- Full user journey testing
- Bilingual functionality
- Error handling scenarios
- Performance benchmarks

## 14. Monitoring and Logging

### 14.1 Application Logs
- Request/response logging
- Error logging
- Performance metrics
- User activity tracking

### 14.2 Health Checks
- Database connectivity
- API endpoint availability
- MCP server connectivity
- Resource utilization

This specification provides a complete blueprint for implementing the Todo AI Chatbot with all required functionality, architecture, and requirements clearly defined.