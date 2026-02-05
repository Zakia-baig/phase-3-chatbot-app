from sqlmodel import Session, select
from typing import Dict, Any, List
from ..models.task import Task
from ..database.database import get_session


def list_tasks(user_id: int, completed_only: bool = False, active_only: bool = False) -> Dict[str, Any]:
    """
    MCP tool to list tasks for a user
    """
    try:
        with get_session() as session:
            query = select(Task).where(Task.user_id == user_id)

            if completed_only:
                query = query.where(Task.completed == True)
            elif active_only:
                query = query.where(Task.completed == False)

            tasks = session.exec(query).all()

            task_list = []
            for task in tasks:
                task_dict = {
                    "id": task.id,
                    "user_id": task.user_id,
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "created_at": task.created_at.isoformat() if task.created_at else None,
                    "updated_at": task.updated_at.isoformat() if task.updated_at else None
                }
                task_list.append(task_dict)

            return {
                "success": True,
                "tasks": task_list,
                "count": len(task_list)
            }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "tasks": [],
            "count": 0
        }