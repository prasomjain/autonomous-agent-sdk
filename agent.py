import asyncio
import json
import time
from datetime import UTC, datetime
from pathlib import Path

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    ServerToolResultBlock,
    ServerToolUseBlock,
    SystemMessage,
    TextBlock,
    ThinkingBlock,
    ToolResultBlock,
    ToolUseBlock,
    query,
)
from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).parent.resolve()
LOGS_DIR = ROOT_DIR / "logs"
LOGS_DIR.mkdir(exist_ok=True)

SESSION_LOG_FILE = LOGS_DIR / f"session_{int(time.time())}.jsonl"


# ============================================================
# OBSERVABILITY HELPERS
# ============================================================


def section(title: str) -> None:
    print("\n" + "=" * 100)
    print(f"[{title}]")
    print("=" * 100)


async def write_log(event_type: str, payload: dict) -> None:
    """
    Simple structured observability logger.
    Stores runtime events for later debugging/evaluation.
    """

    log_entry = {
        "timestamp": datetime.now(UTC).isoformat(),
        "event_type": event_type,
        "payload": payload,
    }

    with open(SESSION_LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry) + "\n")


# ============================================================
# MAIN AGENT LOOP
# ============================================================


async def main() -> None:

    session_start = time.time()

    # --------------------------------------------------------
    # AGENT OPTIONS
    # --------------------------------------------------------

    options = ClaudeAgentOptions()

    # Stable LiteLLM-compatible model config
    options.model = "claude-sonnet"
    options.thinking = {"type": "disabled"}

    # --------------------------------------------------------
    # BUILT-IN TOOL ACCESS
    # --------------------------------------------------------

    options.allowed_tools = [
        "Read",
        "Edit",
        "Glob",
        "Bash",
        "LS",
    ]

    # --------------------------------------------------------
    # CUSTOM MCP SERVERS
    # --------------------------------------------------------

    options.mcp_servers = {

        # ----------------------------------------------------
        # FILESYSTEM MCP
        # ----------------------------------------------------

        "filesystem": {
            "type": "stdio",
            "command": "npx",
            "args": [
                "-y",
                "@modelcontextprotocol/server-filesystem",
                str(ROOT_DIR),
            ],
        },

        # ----------------------------------------------------
        # CUSTOM NOTES MCP
        # ----------------------------------------------------

        "notes": {
            "type": "stdio",
            "command": "python",
            "args": [
                "notes_mcp_server.py",
            ],
        },
    }

    # --------------------------------------------------------
    # PERMISSION POLICY
    # --------------------------------------------------------

    options.permission_mode = "acceptEdits"

    # ========================================================
    # SESSION START
    # ========================================================

    section("AGENT SESSION START")

    print(f"Model              : {options.model}")
    print(f"Thinking           : {options.thinking}")
    print(f"Allowed Tools      : {options.allowed_tools}")
    print(f"Observability File : {SESSION_LOG_FILE}")

    print("\nConfigured MCP Servers:")

    for name in options.mcp_servers:
        print(f" - {name}")

    print("\nStarting runtime...")

    await write_log(
        "session_start",
        {
            "model": options.model,
            "allowed_tools": options.allowed_tools,
            "mcp_servers": list(options.mcp_servers.keys()),
        },
    )

    # ========================================================
    # AGENT QUERY
    # ========================================================

    async for message in query(
        prompt="""
You are acting as an autonomous software engineering agent.

Your objectives:
1. Analyze this repository architecture
2. Identify implementation weaknesses
3. Create a structured execution plan
4. Track progress during execution
5. Research improvements if necessary
6. Save important findings into the Notes MCP memory system
7. Improve the repository architecture if needed
8. Validate your changes using available tools
9. Summarize final results clearly

Important:
- Use Todo/task-style planning before execution
- Use Notes MCP to persist useful architectural insights
- Prefer step-by-step autonomous execution
- Explain reasoning behind major changes
""",
        options=options,
    ):

        section(type(message).__name__)

        # ----------------------------------------------------
        # SYSTEM MESSAGE
        # ----------------------------------------------------

        if isinstance(message, SystemMessage):

            print("[SYSTEM INITIALIZATION]")
            print(message)

            await write_log(
                "system_message",
                {
                    "message": str(message),
                },
            )

        # ----------------------------------------------------
        # ASSISTANT MESSAGE
        # ----------------------------------------------------

        elif isinstance(message, AssistantMessage):

            for block in message.content:

                # ------------------------------------------------
                # TEXT BLOCK
                # ------------------------------------------------

                if isinstance(block, TextBlock):

                    print("\n[ASSISTANT RESPONSE]")
                    print(block.text)

                    await write_log(
                        "assistant_text",
                        {
                            "text": block.text,
                        },
                    )

                # ------------------------------------------------
                # THINKING BLOCK
                # ------------------------------------------------

                elif isinstance(block, ThinkingBlock):

                    print("\n[THINKING TRACE]")
                    print(block.thinking)

                    await write_log(
                        "thinking_trace",
                        {
                            "thinking": block.thinking,
                        },
                    )

                # ------------------------------------------------
                # LOCAL TOOL CALL
                # ------------------------------------------------

                elif isinstance(block, ToolUseBlock):

                    print("\n[LOCAL TOOL CALL]")
                    print(f"Tool Name : {block.name}")
                    print(f"Tool Input: {block.input}")

                    await write_log(
                        "local_tool_call",
                        {
                            "tool": block.name,
                            "input": block.input,
                        },
                    )

                # ------------------------------------------------
                # MCP TOOL CALL
                # ------------------------------------------------

                elif isinstance(block, ServerToolUseBlock):

                    print("\n[MCP TOOL CALL]")
                    print(f"Tool Name : {block.name}")
                    print(f"Tool Input: {block.input}")

                    await write_log(
                        "mcp_tool_call",
                        {
                            "tool": block.name,
                            "input": block.input,
                        },
                    )

                # ------------------------------------------------
                # LOCAL TOOL RESULT
                # ------------------------------------------------

                elif isinstance(block, ToolResultBlock):

                    print("\n[LOCAL TOOL RESULT]")
                    print(block.content)

                    await write_log(
                        "local_tool_result",
                        {
                            "content": str(block.content),
                        },
                    )

                # ------------------------------------------------
                # MCP TOOL RESULT
                # ------------------------------------------------

                elif isinstance(block, ServerToolResultBlock):

                    print("\n[MCP TOOL RESULT]")
                    print(block.content)

                    await write_log(
                        "mcp_tool_result",
                        {
                            "content": str(block.content),
                        },
                    )

                # ------------------------------------------------
                # UNKNOWN BLOCK
                # ------------------------------------------------

                else:

                    print("\n[UNKNOWN BLOCK TYPE]")
                    print(type(block))
                    print(block)

                    await write_log(
                        "unknown_block",
                        {
                            "block_type": str(type(block)),
                            "content": str(block),
                        },
                    )

        # ----------------------------------------------------
        # FINAL RESULT
        # ----------------------------------------------------

        elif isinstance(message, ResultMessage):

            print("\n[FINAL RESULT]")
            print(message.result)

            await write_log(
                "final_result",
                {
                    "result": message.result,
                    "duration_ms": getattr(message, "duration_ms", None),
                    "cost": getattr(message, "total_cost_usd", None),
                },
            )

        # ----------------------------------------------------
        # UNKNOWN MESSAGE
        # ----------------------------------------------------

        else:

            print("\n[UNKNOWN MESSAGE TYPE]")
            print(type(message))
            print(message)

            await write_log(
                "unknown_message",
                {
                    "message_type": str(type(message)),
                    "content": str(message),
                },
            )

    # ========================================================
    # SESSION COMPLETE
    # ========================================================

    elapsed = time.time() - session_start

    section("SESSION COMPLETE")

    print(f"Total Runtime: {elapsed:.2f} seconds")
    print(f"Session Logs : {SESSION_LOG_FILE}")

    await write_log(
        "session_complete",
        {
            "elapsed_seconds": elapsed,
        },
    )


if __name__ == "__main__":
    asyncio.run(main())
