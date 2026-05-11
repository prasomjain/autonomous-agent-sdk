"""Main agent application with Claude Agent SDK integration."""

import asyncio
import logging
import sys
import time
from typing import AsyncGenerator

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    Message,
    ResultMessage,
    ServerToolResultBlock,
    ServerToolUseBlock,
    SystemMessage,
    ThinkingBlock,
    TextBlock,
    ToolResultBlock,
    ToolUseBlock,
    query,
)

from config import config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("agent.log"),
    ],
)
logger = logging.getLogger(__name__)


def section(title):
    print("\n" + "=" * 80)
    print(f"[{title}]")
    print("=" * 80)


async def main():

    start_time = time.time()

    options = ClaudeAgentOptions()

    # ------------------------------------------------------------------
    # MODEL CONFIG
    # ------------------------------------------------------------------

    options.model = "claude-sonnet"

    # LiteLLM route limitation
    options.thinking = {"type": "disabled"}

    # ------------------------------------------------------------------
    # TOOL PERMISSIONS
    # ------------------------------------------------------------------

    options.allowed_tools = [
        "Glob",
        "Edit",
        "Read",
        "LS",
    ]

    # ------------------------------------------------------------------
    # MCP SERVERS
    # ------------------------------------------------------------------

    options.mcp_servers = {

        "filesystem": {
            "type": "stdio",
            "command": "npx",
            "args": [
                "-y",
                "@modelcontextprotocol/server-filesystem",
                "F:/my-agent",
            ],
        },

        "fetch": {
            "type": "stdio",
            "command": "npx",
            "args": [
                "-y",
                "@modelcontextprotocol/server-fetch",
            ],
        },
    }

    # ------------------------------------------------------------------
    # PERMISSION MODE
    # ------------------------------------------------------------------

    options.permission_mode = "acceptEdits"

    section("AGENT SESSION START")

    print(f"Model: {options.model}")
    print(f"Thinking: {options.thinking}")
    print(f"Allowed Tools: {options.allowed_tools}")

    print("\nConfigured MCP Servers:")
    for name in options.mcp_servers:
        print(f" - {name}")

    print("\nStarting runtime...\n")

    # ------------------------------------------------------------------
    # QUERY LOOP
    # ------------------------------------------------------------------

    async for message in query(
        prompt="""
        Analyze this repository, identify architectural weaknesses, research best practices from official documentation, implement improvements, and verify the changes using tests or runtime validation.
        """,
        options=options,
    ):

        section(type(message).__name__)

        # ==============================================================
        # SYSTEM MESSAGE
        # ==============================================================

        if isinstance(message, SystemMessage):

            print("[SYSTEM INITIALIZATION]")
            print(message)

        # ==============================================================
        # ASSISTANT MESSAGE
        # ==============================================================

        elif isinstance(message, AssistantMessage):

            for block in message.content:

                # ------------------------------------------------------
                # TEXT
                # ------------------------------------------------------

                if isinstance(block, TextBlock):

                    print("\n[ASSISTANT RESPONSE]")
                    print(block.text)

                # ------------------------------------------------------
                # THINKING
                # ------------------------------------------------------

                elif isinstance(block, ThinkingBlock):

                    print("\n[THINKING TRACE]")
                    print(block.thinking)

                # ------------------------------------------------------
                # LOCAL TOOL CALL
                # ------------------------------------------------------

                elif isinstance(block, ToolUseBlock):

                    print("\n[LOCAL TOOL CALL]")
                    print(f"Tool Name : {block.name}")
                    print(f"Tool Input: {block.input}")

                # ------------------------------------------------------
                # MCP TOOL CALL
                # ------------------------------------------------------

                elif isinstance(block, ServerToolUseBlock):

                    print("\n[MCP TOOL CALL]")
                    print(f"Tool Name : {block.name}")
                    print(f"Tool Input: {block.input}")

                # ------------------------------------------------------
                # LOCAL TOOL RESULT
                # ------------------------------------------------------

                elif isinstance(block, ToolResultBlock):

                    print("\n[LOCAL TOOL RESULT]")
                    print(block.content)

                # ------------------------------------------------------
                # MCP TOOL RESULT
                # ------------------------------------------------------

                elif isinstance(block, ServerToolResultBlock):

                    print("\n[MCP TOOL RESULT]")
                    print(block.content)

                else:

                    print("\n[UNKNOWN BLOCK TYPE]")
                    print(type(block))
                    print(block)

        # ==============================================================
        # FINAL RESULT
        # ==============================================================

        elif isinstance(message, ResultMessage):

            print("\n[FINAL RESULT]")
            print(message.result)

        # ==============================================================
        # UNKNOWN MESSAGE
        # ==============================================================

        else:

            print("\n[UNKNOWN MESSAGE TYPE]")
            print(type(message))
            print(message)

    # ------------------------------------------------------------------
    # SESSION COMPLETE
    # ------------------------------------------------------------------

    elapsed = time.time() - start_time

    section("SESSION COMPLETE")

    print(f"Total Runtime: {elapsed:.2f} seconds")


if __name__ == "__main__":
    asyncio.run(main())