"""
AgentCore entrypoint for Claude Agent SDK.
"""

import asyncio
from pathlib import Path

from bedrock_agentcore.runtime import BedrockAgentCoreApp
from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient

from .tools import ALLOWED_TOOLS, tools_server

app = BedrockAgentCoreApp()

# Load system prompt
SYSTEM_PROMPT = (Path(__file__).parent / "prompts" / "system_prompt.txt").read_text()


@app.entrypoint
def invoke(payload: dict, context=None) -> dict:
    """AgentCore entrypoint."""
    user_query = payload.get("query", "")

    return asyncio.run(_invoke_agent(user_query))


async def _invoke_agent(user_query: str) -> dict:
    """Execute agent with Claude Agent SDK."""
    options = ClaudeAgentOptions(
        model="sonnet",
        system_prompt=SYSTEM_PROMPT,
        mcp_servers={"my-tools": tools_server},
        allowed_tools=ALLOWED_TOOLS,
        max_turns=10,
        permission_mode="bypassPermissions",
    )

    async with ClaudeSDKClient(options=options) as client:
        await client.query(user_query)

        async for message in client.receive_response():
            if hasattr(message, "result"):
                return {"status": "success", "result": message.result}

    return {"status": "error", "message": "No response received"}


if __name__ == "__main__":
    app.run(port=8080, host="0.0.0.0")
