from sqlmodel import Session, select, delete
from typing import Dict, Any
from ..models.task import Task
from ..database.database import get_session


def delete_task(user_id: int, task_id: int) -> Dict[str, Any]:
    """
    MCP tool to delete a task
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

            # Delete the task
            session.delete(task)
            session.commit()

            return {
                "success": True,
                "message": f"Task '{task.title}' deleted successfully"
            }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to delete task"
        }