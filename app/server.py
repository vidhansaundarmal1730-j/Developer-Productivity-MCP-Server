
import sys
from pathlib import Path


# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from mcp.server.fastmcp import FastMCP

from app.tools.project_tools import register_project_tools
from app.tools.file_search import register_file_search_tool
from app.tools.file_reader import register_file_reader_tool
from app.tools.code_search import register_code_search_tool
from app.tools.git_tools import register_git_tools
from app.tools.test_runner import register_test_runner_tool
from app.resources.project_info import register_project_info_resource
from app.prompts.developer_prompts import register_developer_prompts

# Initialize MCP server
mcp = FastMCP(
    "Developer Productivity MCP Server"
)


# Register developer productivity tools
register_project_tools(mcp)
register_file_search_tool(mcp)
register_file_reader_tool(mcp)
register_code_search_tool(mcp)
register_git_tools(mcp)
register_test_runner_tool(mcp)
register_project_info_resource(mcp)
register_developer_prompts(mcp)

# -------------------------------
# Existing MCP Tools
# -------------------------------

@mcp.tool()
def greet_developer(name: str) -> str:
    """Greet a developer using the MCP server."""
    return f"Hello, {name}! Your Developer MCP Server is ready."


@mcp.tool()
def calculate_sum(a: float, b: float) -> float:
    """Calculate the sum of two numbers."""
    return a + b


# -------------------------------
# MCP Resources
# -------------------------------
@mcp.resource("developer://server-info")
def get_server_info() -> str:
    """Return basic information about this MCP server."""
    return (
        "Developer Productivity MCP Server\n"
        "Version: 1.0.0\n"
        "Purpose: Provide useful developer tools through MCP."
    )



# -------------------------------
# MCP Prompts
# -------------------------------

@mcp.prompt()
def explain_code(code: str) -> str:
    """Create a prompt asking an AI client to explain code."""
    return (
        "Explain the following code in simple terms. "
        "Describe its purpose, important functions, "
        "and how it works:\n\n"
        f"{code}"
    )


# -------------------------------
# Start MCP Server
# -------------------------------

if __name__ == "__main__":
    mcp.run()
