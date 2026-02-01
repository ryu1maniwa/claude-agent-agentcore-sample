"""
Document tools implementation.
"""

import json
from typing import Any

from claude_agent_sdk import tool

from ..core.http import http_client


@tool(
    name="get_document",
    description="Get document details by ID.",
    input_schema={
        "type": "object",
        "properties": {
            "document_id": {
                "type": "string",
                "description": "Document ID",
            },
        },
        "required": ["document_id"],
    },
)
async def get_document(args: dict[str, Any]) -> dict[str, Any]:
    """Get document by ID."""
    document_id = args.get("document_id", "")

    result = await http_client.get(f"/documents/{document_id}")

    return {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]}
