"""
MCP Server and tools registration.
"""

from claude_agent_sdk import create_sdk_mcp_server

from .documents import get_document
from .search import search_documents, search_similar

# Create MCP server
tools_server = create_sdk_mcp_server(
    name="my-tools",
    version="1.0.0",
    tools=[
        search_documents,
        search_similar,
        get_document,
    ],
)

# Allowed tools list
ALLOWED_TOOLS = [
    "mcp__my-tools__search_documents",
    "mcp__my-tools__search_similar",
    "mcp__my-tools__get_document",
]
