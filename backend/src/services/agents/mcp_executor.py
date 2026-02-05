import os
from typing import Dict, Any, Optional
import sys
import importlib.util


class MCPTaskExecutionAgent:
    """
    Execute task operations via MCP tools.
    Handles tool invocation, chaining, and error handling.
    """

    def __init__(self):
        # Get MCP server URL from environment variable
        self.mcp_server_url = os.getenv("MCP_SERVER_URL", "http://localhost:8000")

    def execute_tool(self, intent: str, entities: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the appropriate MCP tool based on intent and entities
        """
        try:
            # Prepare tool arguments based on intent
            tool_args = self._prepare_tool_arguments(intent, entities)

            # Execute the tool by importing and calling the function
            result = self._execute_local_tool(intent, tool_args)

            return result
        except Exception as e:
            print(f"Critical error executing tool {intent}: {str(e)}")
            return {
                "success": False,
                "error": "Failed to execute the requested action"
            }

    def _prepare_tool_arguments(self, intent: str, entities: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prepare arguments for the MCP tool based on intent
        """
        # Removed user_id since it's not in the database schema
        args = {}

        if intent == "add_task":
            args["title"] = entities.get("title", "")
            # Removed description since it's not in the database schema
        elif intent in ["complete_task", "delete_task", "update_task"]:
            args["task_id"] = entities.get("task_id", None)
        elif intent == "list_tasks":
            args["completed_only"] = entities.get("completed_only", False)
            args["active_only"] = entities.get("active_only", False)

        return args

    def _execute_local_tool(self, intent: str, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the tool using the main backend's database directly
        """
        # Import database session and models from the main backend
        from ...services.database import get_session
        from ...models import Task

        if intent == "add_task":
            try:
                with get_session() as session:
                    task = Task(
                        text=args["title"],  # Store the incoming title as text
                        completed=False
                    )
                    session.add(task)
                    session.commit()
                    session.refresh(task)

                    return {
                        "success": True,
                        "task": {
                            "id": task.id,
                            "title": task.text,  # Map text to title for frontend compatibility
                            "text": task.text,   # Provide 'text' field for your database column
                            "completed": task.completed,
                            "created_at": task.created_at
                            # Removed description and updated_at since they're not in the schema
                        },
                        "message": f"Task '{task.text}' added successfully"  # Use the actual stored text
                    }
            except Exception as e:
                return {
                    "success": False,
                    "error": str(e)
                }

        elif intent == "list_tasks":
            try:
                with get_session() as session:
                    from sqlmodel import select
                    # Removed user_id condition since it's not in the database schema
                    query = select(Task)

                    if args.get("completed_only"):
                        query = query.where(Task.completed == True)
                    elif args.get("active_only"):
                        query = query.where(Task.completed == False)

                    tasks = session.exec(query).all()

                    return {
                        "success": True,
                        "tasks": [{
                            "id": task.id,
                            "title": task.text,  # Map text to title for frontend compatibility
                            "text": task.text,   # Provide 'text' field for your database column
                            "completed": task.completed,
                            "created_at": task.created_at
                            # Removed description and updated_at since they're not in the schema
                        } for task in tasks]
                    }
            except Exception as e:
                return {
                    "success": False,
                    "error": str(e)
                }

        elif intent == "complete_task":
            try:
                with get_session() as session:
                    from sqlmodel import select
                    # Removed user_id condition since it's not in the database schema
                    task = session.exec(select(Task).where(
                        Task.id == args["task_id"]
                    )).first()

                    if not task:
                        return {
                            "success": False,
                            "error": "Task not found"
                        }

                    task.completed = True
                    session.add(task)
                    session.commit()
                    session.refresh(task)

                    return {
                        "success": True,
                        "task": {
                            "id": task.id,
                            "title": task.text,  # Map text to title for frontend compatibility
                            "text": task.text,   # Provide 'text' field for your database column
                            "completed": task.completed,
                            "created_at": task.created_at
                            # Removed description and updated_at since they're not in the schema
                        },
                        "message": f"Task '{task.text}' marked as completed"
                    }
            except Exception as e:
                return {
                    "success": False,
                    "error": str(e)
                }

        elif intent == "delete_task":
            try:
                with get_session() as session:
                    from sqlmodel import select
                    # Removed user_id condition since it's not in the database schema
                    task = session.exec(select(Task).where(
                        Task.id == args["task_id"]
                    )).first()

                    if not task:
                        return {
                            "success": False,
                            "error": "Task not found"
                        }

                    session.delete(task)
                    session.commit()

                    return {
                        "success": True,
                        "message": f"Task '{task.text}' deleted successfully"  # Use text instead of title
                    }
            except Exception as e:
                return {
                    "success": False,
                    "error": str(e)
                }

        elif intent == "update_task":
            try:
                with get_session() as session:
                    from sqlmodel import select
                    # Removed user_id condition since it's not in the database schema
                    task = session.exec(select(Task).where(
                        Task.id == args["task_id"]
                    )).first()

                    if not task:
                        return {
                            "success": False,
                            "error": "Task not found"
                        }

                    # Update fields if provided
                    if args.get("title") is not None:
                        task.text = args["title"]  # Update text field
                    # Removed description update since it's not in the database schema
                    if args.get("completed") is not None:
                        task.completed = args["completed"]

                    session.add(task)
                    session.commit()
                    session.refresh(task)

                    return {
                        "success": True,
                        "task": {
                            "id": task.id,
                            "title": task.text,  # Map text to title for frontend compatibility
                            "text": task.text,   # Provide 'text' field for your database column
                            "completed": task.completed,
                            "created_at": task.created_at
                            # Removed description and updated_at since they're not in the schema
                        },
                        "message": f"Task '{task.text}' updated successfully"
                    }
            except Exception as e:
                return {
                    "success": False,
                    "error": str(e)
                }

        else:
            return {
                "success": False,
                "error": f"Unknown tool: {intent}"
            }