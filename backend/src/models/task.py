from sqlmodel import SQLModel, Field, create_engine, Session
from typing import Optional
import datetime
from enum import Enum


class TaskStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"


class Task(SQLModel, table=True):
    """
    Task model representing a todo item in the system
    Matches the actual Neon database schema: id, text, completed, created_at
    """
    __tablename__ = "tasks"  # Explicitly set table name

    id: Optional[int] = Field(default=None, primary_key=True)
    text: str  # The main task content
    completed: bool = False
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)
    # Note: Removed user_id, description, and updated_at to match your actual schema