import asyncio
import base64
import json
import os
import sys
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    ResultMessage,
    ServerToolResultBlock,
    ServerToolUseBlock,
    SystemMessage,
    TextBlock,
    ThinkingBlock,
    ToolResultBlock,
    ToolUseBlock,
)
from dotenv import load_dotenv

# 1. Brought back propagate_attributes
from langfuse import get_client, propagate_attributes 

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from openinference.instrumentation.claude_agent_sdk import ClaudeAgentSDKInstrumentor

load_dotenv()

ROOT_DIR = Path(__file__).parent.resolve()
LOGS_DIR = ROOT_DIR / "logs"
LOGS_DIR.mkdir(exist_ok=True)

SESSION_LOG_FILE = LOGS_DIR / f"session_{int(time.time())}.jsonl"
SESSION_ID = str(uuid.uuid4())

# Set your custom trace name here
TRACE_NAME = f"investigation-run-{SESSION_ID[:8]}"

trace_provider: TracerProvider | None = None
langfuse_client = None


def configure_stdio() -> None:
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")  # type: ignore
    except Exception:
        pass


def safe_print(value: object) -> None:
    try:
        print(value)
    except UnicodeEncodeError:
        text = str(value)
        print(text.encode("utf-8", errors="replace").decode("utf-8", errors="replace"))


def section(title: str) -> None:
    print("\n" + "=" * 100)
    print(f"[{title}]")
    print("=" * 100)


async def write_log(event_type: str, payload: dict) -> None:
    log_entry = {
        "timestamp": datetime.now(UTC).isoformat(),
        "event_type": event_type,
        "payload": payload,
    }
    with open(SESSION_LOG_FILE, "a", encoding="utf-8") as file_handle:
        file_handle.write(json.dumps(log_entry) + "\n")


def initialize_langfuse_tracing() -> tuple[TracerProvider | None, object | None]:
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")
    langfuse_host = (
        os.getenv("LANGFUSE_HOST")
        or os.getenv("LANGFUSE_BASE_URL")
        or "https://cloud.langfuse.com"
    )

    if not public_key or not secret_key:
        print("Observability: Langfuse credentials missing; tracing disabled.")
        return None, None

    auth_string = base64.b64encode(f"{public_key}:{secret_key}".encode()).decode()
    endpoint = f"{langfuse_host.rstrip('/')}/api/public/otel/v1/traces"
    exporter = OTLPSpanExporter(
        endpoint=endpoint,
        headers={"Authorization": f"Basic {auth_string}"},
    )

    provider = TracerProvider()
    provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)
    
    ClaudeAgentSDKInstrumentor().instrument(tracer_provider=provider)

    client = get_client()
    try:
        pub_mask = f"{public_key[:4]}...{public_key[-4:]}"
    except Exception:
        pub_mask = "<masked>"

    print(f"Observability: exporter_endpoint={endpoint}")
    print(f"Observability: public_key_mask={pub_mask}")

    if client.auth_check():
        print(f"Observability: Langfuse tracing initialized at {langfuse_host}.")
    else:
        print("Observability: Langfuse credentials loaded, but auth_check() failed.")

    return provider, client


async def main() -> None:
    global trace_provider, langfuse_client

    configure_stdio()
    session_start = time.time()
    trace_provider, langfuse_client = initialize_langfuse_tracing()

    options = ClaudeAgentOptions()
    options.model = "claude-sonnet"
    options.thinking = {"type": "disabled"}
    options.allowed_tools = ["Read", "Edit", "Glob", "Bash", "LS"]
    options.permission_mode = "acceptEdits"
    options.mcp_servers = {
        "filesystem": {
            "type": "stdio",
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-filesystem", str(ROOT_DIR)],
        },
    }

    section("AGENT SESSION START")
    print(f"Model              : {options.model}")
    print(f"Observability File : {SESSION_LOG_FILE}")
    print("\nStarting runtime...")

    prompt = (
        "Analyze this repository structure, "
        "inspect the important files, and "
        "summarize your findings clearly in text output."
    )

    try:
        async with ClaudeSDKClient(options=options) as client:
            
            # 2. Add propagate_attributes block per mentor's suggestion
            print(f"[Observability] Injecting Trace Name: {TRACE_NAME}, User ID: prasom_jain")
            with propagate_attributes(
                trace_name=TRACE_NAME,
                user_id="prasom_jain",
                session_id=SESSION_ID,
                metadata={
                    "tenant_id": "beta-testers-001",
                    "agent_version": "0.1.0",
                    "model": options.model
                }
            ):
                # Everything in this block now automatically inherits the user_id and trace_name!
                await client.query(prompt=prompt)
                
                async for message in client.receive_response():
                    section(type(message).__name__)

                    if isinstance(message, SystemMessage):
                        print("[SYSTEM INITIALIZATION]")
                        safe_print(message)
                        await write_log("system_message", {"message": str(message)})

                    elif isinstance(message, AssistantMessage):
                        for block in message.content:
                            if isinstance(block, TextBlock):
                                print("\n[ASSISTANT RESPONSE]")
                                safe_print(block.text)
                                await write_log("assistant_text", {"text": block.text})

                            elif isinstance(block, ThinkingBlock):
                                print("\n[THINKING TRACE]")
                                safe_print(block.thinking)

                            elif isinstance(block, ToolUseBlock):
                                print(f"\n[LOCAL TOOL CALL] Name: {block.name}")
                                safe_print(f"Input: {block.input}")

                            elif isinstance(block, ServerToolUseBlock):
                                print(f"\n[MCP TOOL CALL] Name: {block.name}")
                                safe_print(f"Input: {block.input}")

                            elif isinstance(block, ToolResultBlock):
                                print("\n[LOCAL TOOL RESULT]")
                                safe_print(block.content)

                            elif isinstance(block, ServerToolResultBlock):
                                print("\n[MCP TOOL RESULT]")
                                safe_print(block.content)

                    elif isinstance(message, ResultMessage):
                        print("\n[FINAL RESULT]")
                        safe_print(message.result)
                        await write_log("final_result", {"result": message.result})
                
    finally:
        elapsed = time.time() - session_start
        section("SESSION COMPLETE")
        print(f"Total Runtime: {elapsed:.2f} seconds")

        if trace_provider is not None:
            trace_provider.force_flush()
            trace_provider.shutdown()

if __name__ == "__main__":
    asyncio.run(main())