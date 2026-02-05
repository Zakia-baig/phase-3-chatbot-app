# API Contract for Todo AI Chatbot – Phase III

## Chat API Endpoint

### POST /api/{user_id}/chat

#### Description
Processes a user message in the context of a conversation and returns an appropriate response from the AI assistant.

#### Path Parameters
- `user_id` (integer, required): Unique identifier for the user

#### Request Body
```json
{
  "message": "string (required)",
  "conversation_id": "integer (optional)"
}
```

#### Response Body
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

#### Error Responses
- `400 Bad Request`: Invalid input parameters
- `404 Not Found`: Conversation not found
- `500 Internal Server Error`: Server processing error

#### Example Request
```json
{
  "message": "Add a task to buy groceries",
  "conversation_id": 123
}
```

#### Example Response
```json
{
  "conversation_id": 123,
  "response": "I've added the task 'buy groceries' to your list.",
  "tool_calls": [
    {
      "name": "add_task",
      "arguments": {
        "user_id": 1,
        "title": "buy groceries",
        "description": null
      },
      "result": {
        "success": true,
        "task_id": 456
      }
    }
  ]
}
```

## MCP Tool Contracts

### add_task
- **Input**: `{user_id: integer, title: string, description: string (optional)}`
- **Output**: `{success: boolean, task_id: integer (on success), error: string (on failure)}`

### list_tasks
- **Input**: `{user_id: integer, completed_only: boolean (optional), active_only: boolean (optional)}`
- **Output**: `{tasks: array, count: integer}`

### complete_task
- **Input**: `{user_id: integer, task_id: integer}`
- **Output**: `{success: boolean, message: string, error: string (on failure)}`

### delete_task
- **Input**: `{user_id: integer, task_id: integer}`
- **Output**: `{success: boolean, message: string, error: string (on failure)}`

### update_task
- **Input**: `{user_id: integer, task_id: integer, title: string (optional), description: string (optional), completed: boolean (optional)}`
- **Output**: `{success: boolean, message: string, error: string (on failure)}`