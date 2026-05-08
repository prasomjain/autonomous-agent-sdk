import asyncio
from dotenv import load_dotenv

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    ServerToolResultBlock,
    ServerToolUseBlock,
    ThinkingBlock,
    TextBlock,
    ToolResultBlock,
    ToolUseBlock,
    query,
)

load_dotenv()


async def main():
    options = ClaudeAgentOptions()
    options.model = "claude-sonnet"
    options.thinking = {"type": "disabled"}
    options.allowed_tools = [
        "Read",
        "Glob",
        "Edit",
        "Bash",
    ]
    options.mcp_servers = {
        "filesystem": {
            "type": "stdio",
            "command": "npx",
            "args": [
                "-y",
                "@modelcontextprotocol/server-filesystem",
                "F:/my-agent",
            ],
        }
    }
    options.permission_mode = "acceptEdits"

    async for message in query(
        prompt="Analyze this repository structure and explain the project architecture.",
        options=options,
):
     print("\nMESSAGE TYPE:")
     print(type(message))

     print("\nRAW MESSAGE:")
     print(message)

     print("\n" + "=" * 100)


asyncio.run(main())