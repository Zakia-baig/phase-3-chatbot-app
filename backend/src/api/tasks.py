from fastapi import APIRouter, HTTPException, Query
from sqlmodel import Session, select
from typing import List
from ..models import Task
from ..services.database import get_session

router = APIRouter(tags=["tasks"])

@router.get("/{user_id}/tasks", response_model=List[dict])
async def get_user_tasks(user_id: int):
    """
    Get all tasks for a specific user
    """
    try:
        with get_session() as session:
            stmt = select(Task).where(Task.user_id == user_id)
            tasks = session.exec(stmt).all()

            return [{
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "created_at": task.created_at,
                "updated_at": task.updated_at
            } for task in tasks]
    except Exception as e:
        print(f"Error getting tasks: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving tasks: {str(e)}")


@router.post("/", response_model=dict)
async def create_task(
    title: str = Query(..., description="Task title"),
    description: str = Query(None, description="Task description"),
    user_id: int = Query(..., description="User ID")
):
    """
    Create a new task
    """
    if not title or not title.strip():
        raise HTTPException(status_code=400, detail="Task title is required")

    with get_session() as session:
        task = Task(
            title=title.strip(),
            description=description.strip() if description else None,
            user_id=user_id,
            completed=False
        )
        session.add(task)
        session.commit()
        session.refresh(task)

        return {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "completed": task.completed,
            "created_at": task.created_at,
            "updated_at": task.updated_at
        }


@router.put("/{task_id}", response_model=dict)
async def update_task(
    task_id: int,
    title: str = Query(None, description="New task title"),
    description: str = Query(None, description="New task description"),
    completed: bool = Query(None, description="Completion status"),
    user_id: int = Query(..., description="User ID")
):
    """
    Update a task
    """
    with get_session() as session:
        task = session.get(Task, task_id)
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")

        if task.user_id != user_id:
            raise HTTPException(status_code=403, detail="Not authorized to modify this task")

        # Update fields if provided
        if title is not None:
            task.title = title.strip()
        if description is not None:
            task.description = description.strip() if description else None
        if completed is not None:
            task.completed = completed

        session.add(task)
        session.commit()
        session.refresh(task)

        return {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "completed": task.completed,
            "created_at": task.created_at,
            "updated_at": task.updated_at
        }


@router.put("/{task_id}/toggle", response_model=dict)
async def toggle_task_completion(
    task_id: int,
    user_id: int = Query(..., description="User ID")
):
    """
    Toggle task completion status
    """
    with get_session() as session:
        task = session.get(Task, task_id)
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")

        if task.user_id != user_id:
            raise HTTPException(status_code=403, detail="Not authorized to modify this task")

        task.completed = not task.completed
        session.add(task)
        session.commit()
        session.refresh(task)

        return {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "completed": task.completed,
            "created_at": task.created_at,
            "updated_at": task.updated_at
        }


@router.delete("/{task_id}", response_model=dict)
async def delete_task(
    task_id: int,
    user_id: int = Query(..., description="User ID")
):
    """
    Delete a task
    """
    with get_session() as session:
        task = session.get(Task, task_id)
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")

        if task.user_id != user_id:
            raise HTTPException(status_code=403, detail="Not authorized to delete this task")

        session.delete(task)
        session.commit()

        return {"message": "Task deleted successfully", "task_id": task_id}