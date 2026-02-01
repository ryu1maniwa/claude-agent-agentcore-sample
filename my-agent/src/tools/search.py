"""
Search tools implementation.
"""

import json
from typing import Any

from claude_agent_sdk import tool

from ..core.http import http_client


@tool(
    name="search_documents",
    description="Search documents by keyword (full-text search).",
    input_schema={
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "Search keyword",
            },
            "limit": {
                "type": "integer",
                "description": "Number of results to return (default: 20)",
                "default": 20,
            },
        },
        "required": ["query"],
    },
)
async def search_documents(args: dict[str, Any]) -> dict[str, Any]:
    """Execute full-text search."""
    query = args.get("query", "")
    limit = args.get("limit", 20)

    # Call external API or database
    results = await http_client.post(
        "/rpc/search_documents",
        json={"query": query, "limit": limit},
    )

    return {"content": [{"type": "text", "text": json.dumps(results, ensure_ascii=False)}]}


@tool(
    name="search_similar",
    description="Search semantically similar documents (vector search).",
    input_schema={
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "Search query",
            },
            "limit": {
                "type": "integer",
                "description": "Number of results to return (default: 10)",
                "default": 10,
            },
        },
        "required": ["query"],
    },
)
async def search_similar(args: dict[str, Any]) -> dict[str, Any]:
    """Execute vector search."""
    query = args.get("query", "")
    limit = args.get("limit", 10)

    # In production, you would call an embedding API here
    # embedding = await get_embedding(query)

    results = await http_client.post(
        "/rpc/search_similar",
        json={"query": query, "limit": limit},
    )

    return {"content": [{"type": "text", "text": json.dumps(results, ensure_ascii=False)}]}
