import os
from sqlmodel import Session, select
from typing import Dict, Any, Optional
from ..models.task import Task
from ..database.database import get_session


def add_task(user_id: int, title: str, description: Optional[str] = None) -> Dict[str, Any]:
    """
    MCP tool to add a new task
    """
    try:
        with get_session() as session:
            task = Task(
                user_id=user_id,
                title=title,
                description=description,
                completed=False
            )
            session.add(task)
            session.commit()
            session.refresh(task)

            return {
                "success": True,
                "task_id": task.id,
                "message": f"Task '{title}' added successfully"
            }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }