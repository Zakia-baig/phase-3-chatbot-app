# Todo AI Chatbot

A bilingual (English/Urdu) AI-powered todo management chatbot that uses MCP tools for task operations and integrates with Google Gemini for natural language understanding.

## Features

- **Bilingual Support**: Full support for English and Urdu (including Roman Urdu)
- **Task Management**: Add, list, complete, delete, and update tasks
- **AI-Powered**: Natural language understanding and response generation
- **State Management**: Conversations persisted in database
- **MCP Integration**: Uses Microservice Control Protocol for task operations
- **Safe Fallback**: Gracefully handles missing LLM keys with rule-based responses
- **Modern UI**: Premium, colorful, responsive design with RTL support
- **Free Tier Compatible**: Works with Google Gemini API free tier

## Architecture

The system follows a multi-agent architecture:

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│   Client    │────│   Frontend   │────│   Backend   │
│ (Modern UI) │    │   (React)    │    │   (FastAPI) │
└─────────────┘    └──────────────┘    └─────────────┘
                                               │
                                      ┌─────────▼─────────┐
                                      │    Gemini LLM     │
                                      │   (Google API)    │
                                      └─────────┬─────────┘
                                                │
                                  ┌─────────────▼─────────────┐
                                  │       MCP Server        │
                                  │     (MCP Tools)         │
                                  └─────────────┬─────────────┘
                                                │
                                  └─────────────▼─────────────┘
                                  │    Neon PostgreSQL      │
                                  │      (SQLModel)         │
                                  └─────────────────────────┘
```

## Setup

### Prerequisites

- Python 3.8+
- Node.js 16+
- PostgreSQL database (or Neon.dev for cloud setup)

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. Start the backend:
   ```bash
   cd src
   uvicorn main:app --reload
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Set up environment variables:
   ```bash
   cp .env.example .env.local
   # Edit .env.local with your configuration
   ```

4. Start the frontend:
   ```bash
   npm run dev
   ```

## Environment Variables

- `DATABASE_URL`: PostgreSQL database connection string
- `GEMINI_API_KEY`: Google Gemini API key (optional - system works without it)
- `MCP_SERVER_URL`: MCP server endpoint
- `FRONTEND_ORIGIN`: Allowed origin for CORS
- `NEXT_PUBLIC_BACKEND_URL`: Backend API URL for frontend

## Supported Commands

### English Commands
- `add a task to buy milk` - Add a new task
- `show my tasks` - List all tasks
- `mark task 3 as complete` - Complete task with ID 3
- `delete task 5` - Delete task with ID 5
- `update task 2` - Update task with ID 2

### Urdu Commands
- `نئے کام کا اندراج کریں دودھ لانا` - Add a new task to buy milk
- `میرے کام دکھاؤ` - Show my tasks
- `کام 3 مکمل کریں` - Complete task 3
- `کام 5 حذف کریں` - Delete task 5

### Mixed Language Commands
- `ek task add karo doodh lana` - Add a task to buy milk
- `mere pending tasks dikhao` - Show my pending tasks

## MCP Server

The system uses an MCP server for task operations. The server provides the following tools:

- `add_task`: Create new tasks
- `list_tasks`: Retrieve all tasks for a user
- `complete_task`: Mark tasks as completed
- `delete_task`: Remove tasks
- `update_task`: Modify existing tasks

## Fallback Behavior

When the LLM service is unavailable (missing API key or service error):

1. Task operations still work through MCP tools
2. Rule-based responses are generated for common commands
3. Non-task questions receive polite "I can help manage tasks only" responses
4. Bilingual support continues to function normally

## Database Models

- **Task**: Represents individual todo items
- **Conversation**: Tracks chat sessions
- **Message**: Stores individual chat messages

## UI Features

- **Modern Design**: Gradient headers, soft shadows, rounded chat bubbles
- **Colorful Interface**: Vibrant colors and smooth animations
- **RTL Support**: Proper right-to-left text rendering for Urdu
- **Mobile-First**: Responsive design for all screen sizes
- **Premium Experience**: High-quality visual elements and interactions

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT