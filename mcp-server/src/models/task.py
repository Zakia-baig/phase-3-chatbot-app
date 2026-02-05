from sqlmodel import SQLModel, Field
from typing import Optional
import datetime


class TaskBase(SQLModel):
    user_id: int
    title: str
    description: Optional[str] = None
    completed: bool = False


class Task(TaskBase, table=True):
    """
    Task model for MCP server
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)