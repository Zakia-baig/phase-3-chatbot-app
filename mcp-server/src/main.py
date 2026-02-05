"""
MCP Server for Todo AI Chatbot
Exposes tools for task management operations
"""
import os
import json
from typing import Dict, Any
from .tools.add_task import add_task
from .tools.list_tasks import list_tasks
from .tools.complete_task import complete_task
from .tools.delete_task import delete_task
from .tools.update_task import update_task


class MCPServer:
    """
    MCP Server class that handles tool execution
    """
    def __init__(self):
        self.tools = {
            "add_task": add_task,
            "list_tasks": list_tasks,
            "complete_task": complete_task,
            "delete_task": delete_task,
            "update_task": update_task
        }

    def execute_tool(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """
        Execute an MCP tool with the provided arguments
        """
        if tool_name not in self.tools:
            return {
                "success": False,
                "error": f"Tool '{tool_name}' not found"
            }

        try:
            tool_func = self.tools[tool_name]
            result = tool_func(**kwargs)
            return result
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


# Global MCP server instance
mcp_server = MCPServer()


def run_server():
    """
    Run the MCP server (placeholder for actual server implementation)
    In a real implementation, this would start an HTTP server
    """
    port = int(os.getenv("MCP_PORT", 8000))
    print(f"MCP Server starting on port {port}")
    print("Available tools:", list(mcp_server.tools.keys()))

    # In a real implementation, this would start an actual HTTP server
    # For now, we'll just print a message
    print("MCP Server running...")


if __name__ == "__main__":
    run_server()