from fastapi import APIRouter, Depends, HTTPException
from typing import Optional, Dict, Any
from pydantic import BaseModel
from ..services.database import create_db_and_tables


router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[int] = None


class ChatResponse(BaseModel):
    conversation_id: int
    response: str
    tool_calls: list


@router.post("/{user_id}/chat", response_model=ChatResponse)
async def chat_endpoint(user_id: int, request: ChatRequest):
    """
    Main chat endpoint that processes user messages and returns AI responses
    """
    try:
        # Initialize the orchestrator agent here to ensure environment is loaded
        from ..services.agents.orchestrator import ConversationOrchestratorAgent
        orchestrator_agent = ConversationOrchestratorAgent()

        # Process the request through the orchestrator agent
        result = orchestrator_agent.process_request(
            user_id=user_id,
            message=request.message,
            conversation_id=request.conversation_id
        )

        return ChatResponse(
            conversation_id=result['conversation_id'],
            response=result['response'],
            tool_calls=result['tool_calls']
        )
    except Exception as e:
        # Log the actual error internally for debugging
        import traceback
        print(f"Error processing request: {str(e)}")
        print(traceback.format_exc())

        # Return a more informative error message
        error_msg = str(e) if str(e) != "" else "I couldn't complete that action right now. Please try again."

        error_response = {
            'conversation_id': request.conversation_id or 0,
            'response': error_msg,
            'tool_calls': []
        }

        return ChatResponse(**error_response)