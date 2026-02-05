from sqlmodel import SQLModel, Field
from typing import Optional
import datetime


class ConversationBase(SQLModel):
    user_id: int


class Conversation(ConversationBase, table=True):
    """
    Conversation model representing a chat session
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)