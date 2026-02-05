# Quickstart Guide for Todo AI Chatbot – Phase III

## Prerequisites

- Python 3.9+
- Node.js 18+
- Neon PostgreSQL account
- OpenAI API key
- MCP SDK installation

## Setup Instructions

### 1. Clone the Repository
```bash
git clone <repository-url>
cd todo-chatbot-phase-3
```

### 2. Backend Setup
```bash
cd backend
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="your_neon_postgres_url"
export OPENAI_API_KEY="your_openai_api_key"
export MCP_SERVER_URL="your_mcp_server_url"
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### 4. MCP Server Setup
```bash
cd mcp-server
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="your_neon_postgres_url"
export MCP_PORT=8000
```

### 5. Initialize Database
```bash
cd backend
python -m src.database.init
```

## Running the Application

### 1. Start MCP Server
```bash
cd mcp-server
python src/main.py
```

### 2. Start Backend
```bash
cd backend
uvicorn src.main:app --reload --port 8000
```

### 3. Start Frontend
```bash
cd frontend
npm run dev
```

## Environment Variables

### Backend
- `DATABASE_URL`: Neon PostgreSQL connection string
- `OPENAI_API_KEY`: OpenAI API key for agent functionality
- `MCP_SERVER_URL`: URL to MCP server
- `CHATKIT_DOMAIN`: Allowed ChatKit domain for CORS

### MCP Server
- `DATABASE_URL`: Neon PostgreSQL connection string
- `MCP_PORT`: Port for MCP server (default: 8000)
- `LOG_LEVEL`: Logging level (default: INFO)

## Testing the Application

### 1. API Endpoint Test
```bash
curl -X POST http://localhost:8000/api/1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Add a task to buy groceries"}'
```

### 2. Bilingual Support Test
```bash
# English
curl -X POST http://localhost:8000/api/1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Show my tasks"}'

# Urdu
curl -X POST http://localhost:8000/api/1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "میرے سارے کام دکھاؤ"}'
```

## Troubleshooting

### Common Issues
1. **Database Connection**: Verify DATABASE_URL is correctly set
2. **API Keys**: Ensure OpenAI API key has proper permissions
3. **MCP Server**: Confirm MCP server is running before starting backend
4. **CORS**: Check CHATKIT_DOMAIN is properly configured

### Logs
- Backend logs: Check console output
- Database logs: Monitor Neon dashboard
- MCP server logs: Check console output with LOG_LEVEL=DEBUG