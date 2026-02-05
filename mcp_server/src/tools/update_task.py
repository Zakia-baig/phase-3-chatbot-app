from sqlmodel import Session, select
from typing import Dict, Any, Optional
from ..models.task import Task
from ..database.database import get_session


def update_task(
    user_id: int,
    task_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
    completed: Optional[bool] = None
) -> Dict[str, Any]:
    """
    MCP tool to update a task
    """
    try:
        with get_session() as session:
            # Find the task that belongs to the user
            statement = select(Task).where(Task.user_id == user_id).where(Task.id == task_id)
            task = session.exec(statement).first()

            if not task:
                return {
                    "success": False,
                    "error": f"Task with id {task_id} not found for user {user_id}",
                    "message": "Task not found"
                }

            # Update the task with provided fields
            if title is not None:
                task.title = title
            if description is not None:
                task.description = description
            if completed is not None:
                task.completed = completed

            session.add(task)
            session.commit()
            session.refresh(task)

            return {
                "success": True,
                "message": f"Task '{task.title}' updated successfully"
            }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to update task"
        }