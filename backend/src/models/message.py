from sqlmodel import SQLModel, Field
from typing import Optional
import datetime


class MessageBase(SQLModel):
    user_id: int
    conversation_id: int
    role: str  # 'user' or 'assistant'
    content: str


class Message(MessageBase, table=True):
    """
    Message model representing a chat message
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)