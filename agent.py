import asyncio
import base64
import json
import os
import sys
import time
import uuid
from contextlib import nullcontext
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
from langfuse import get_client, propagate_attributes
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.trace import Span as OtelSpan
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from openinference.instrumentation.claude_agent_sdk import ClaudeAgentSDKInstrumentor
from openinference.semconv.trace import SpanAttributes


load_dotenv()

ROOT_DIR = Path(__file__).parent.resolve()
LOGS_DIR = ROOT_DIR / "logs"
LOGS_DIR.mkdir(exist_ok=True)

SESSION_LOG_FILE = LOGS_DIR / f"session_{int(time.time())}.jsonl"
SESSION_ID = str(uuid.uuid4())
TRACE_NAME = SESSION_ID
TRACE_TAGS = ["claude-agent-sdk", "mcp", "my-agent"]

trace_provider: TracerProvider | None = None
langfuse_client = None


def configure_stdio() -> None:
    """Force UTF-8 console output to avoid Windows cp1252 print crashes."""

    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")  # type: ignore
    except Exception:
        # Some environments do not support reconfigure(); continue safely.
        pass


def safe_print(value: object) -> None:
    """Print robustly even if terminal encoding cannot represent some chars."""

    try:
        print(value)
    except UnicodeEncodeError:
        text = str(value)
        print(text.encode("utf-8", errors="replace").decode("utf-8", errors="replace"))


def apply_usage_attributes(span: OtelSpan, message: ResultMessage) -> None:
    """Attach Langfuse/OpenInference usage metadata to the active span."""

    usage = getattr(message, "usage", None) or {}
    model_usage = getattr(message, "model_usage", None) or {}

    span.set_attribute(SpanAttributes.OPENINFERENCE_SPAN_KIND, "LLM")
    span.set_attribute(SpanAttributes.LLM_MODEL_NAME, getattr(message, "model", None) or TRACE_NAME)
    span.set_attribute("session_id", SESSION_ID)
    span.set_attribute("trace_name", TRACE_NAME)
    span.set_attribute("tags", ",".join(TRACE_TAGS))
    span.set_attribute("agent_version", "0.1.0")

    # Support the common token-count shapes returned by the SDK/proxy.
    prompt_tokens = (
        usage.get("input_tokens")
        or usage.get("prompt_tokens")
        or model_usage.get("input_tokens")
        or model_usage.get("prompt_tokens")
    )
    completion_tokens = (
        usage.get("output_tokens")
        or usage.get("completion_tokens")
        or model_usage.get("output_tokens")
        or model_usage.get("completion_tokens")
    )
    total_tokens = (
        usage.get("total_tokens")
        or model_usage.get("total_tokens")
        or (prompt_tokens + completion_tokens if isinstance(prompt_tokens, int) and isinstance(completion_tokens, int) else None)
    )

    if prompt_tokens is not None:
        span.set_attribute(SpanAttributes.LLM_TOKEN_COUNT_PROMPT, int(prompt_tokens))
    if completion_tokens is not None:
        span.set_attribute(SpanAttributes.LLM_TOKEN_COUNT_COMPLETION, int(completion_tokens))
    if total_tokens is not None:
        span.set_attribute(SpanAttributes.LLM_TOKEN_COUNT_TOTAL, int(total_tokens))

    cost = getattr(message, "total_cost_usd", None)
    if cost is not None:
        span.set_attribute(SpanAttributes.LLM_COST_TOTAL, float(cost))
    if hasattr(message, "result"):
        span.set_attribute("output", str(message.result))  # Capture a snippet of the output for debugging
    # Preserve the raw payloads for debugging without depending on a single shape.
    if usage:
        span.set_attribute(SpanAttributes.LLM_INVOCATION_PARAMETERS, json.dumps(usage, default=str))
    if model_usage:
        span.set_attribute(SpanAttributes.LLM_OUTPUT_MESSAGES, json.dumps(model_usage, default=str))


def section(title: str) -> None:
    print("\n" + "=" * 100)
    print(f"[{title}]")
    print("=" * 100)


async def write_log(event_type: str, payload: dict) -> None:
    """Write a structured JSONL event for local debugging."""

    log_entry = {
        "timestamp": datetime.now(UTC).isoformat(),
        "event_type": event_type,
        "payload": payload,
    }

    with open(SESSION_LOG_FILE, "a", encoding="utf-8") as file_handle:
        file_handle.write(json.dumps(log_entry) + "\n")


def initialize_langfuse_tracing() -> tuple[TracerProvider | None, object | None]:
    """Initialize OpenTelemetry export to Langfuse when credentials exist."""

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
    # Print masked debug info (no secrets)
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
        "notes": {
            "type": "stdio",
            "command": "uv",
            "args": ["run", "notes_mcp_server.py"],
        },
    }

    section("AGENT SESSION START")
    print(f"Model              : {options.model}")
    print(f"Thinking           : {options.thinking}")
    print(f"Allowed Tools      : {options.allowed_tools}")
    print(f"Observability File : {SESSION_LOG_FILE}")
    print(f"Langfuse Session   : {SESSION_ID}")

    print("\nConfigured MCP Servers:")
    for server_name in options.mcp_servers:
        print(f" - {server_name}")

    print("\nStarting runtime...")

    await write_log(
        "session_start",
        {
            "model": options.model,
            "allowed_tools": options.allowed_tools,
            "mcp_servers": list(options.mcp_servers.keys()),
            "langfuse_session_id": SESSION_ID,
            "langfuse_enabled": trace_provider is not None,
        },
    )

    tracing_context = nullcontext()
    if langfuse_client is not None:
        tracing_context = propagate_attributes(
            session_id=SESSION_ID,
            user_id = "prasom_jain",
            trace_name=TRACE_NAME,
            tags=TRACE_TAGS,
            metadata={
                "agent_version": "0.1.0",
                "orchestrator": "claude-agent-sdk",
                "workspace": str(ROOT_DIR),
                "tenant_id": "beta-testers-001",
            },
        )

    prompt = (
        "Analyze this repository structure, "
        "inspect the important files, and "
        "summarize your findings clearly in text output."
    )

    try:
        tracer = trace.get_tracer("agent-debug")
        with tracing_context:
            with tracer.start_as_current_span("langfuse.root_observation") as span:

                span.set_attribute("input", prompt)

                # 2. FORMAT AVAILABLE TOOLS FOR LANGFUSE
                all_tool_names = options.allowed_tools + list(options.mcp_servers.keys())
                formatted_available_tools = []
                for name in all_tool_names:
                    formatted_available_tools.append({
                        "type": "function",
                        "function":{"name": name,
                                     "description": f"Capabilities for {name}"
                                    }
                    })
                
                # Use the SpanAttributes constant to be perfectly safe
                span.set_attribute(SpanAttributes.LLM_TOOLS, json.dumps(formatted_available_tools))
                
                # 3. Create an empty list
                executed_tools = []

                async for message in query(prompt=prompt, options=options):
                    section(type(message).__name__)

                    if isinstance(message, SystemMessage):
                        print("[SYSTEM INITIALIZATION]")
                        safe_print(message)
                        await write_log(
                            "system_message",
                            {
                                "message": str(message),
                            },
                        )

                    elif isinstance(message, AssistantMessage):
                        for block in message.content:
                            if isinstance(block, TextBlock):
                                print("\n[ASSISTANT RESPONSE]")
                                safe_print(block.text)
                                await write_log(
                                    "assistant_text",
                                    {"text": block.text},
                                )

                            elif isinstance(block, ThinkingBlock):
                                print("\n[THINKING TRACE]")
                                safe_print(block.thinking)
                                await write_log(
                                    "thinking_trace",
                                    {"thinking": block.thinking},
                                )

                            elif isinstance(block, ToolUseBlock):
                                print("\n[LOCAL TOOL CALL]")
                                print(f"Tool Name : {block.name}")
                                safe_print(f"Tool Input: {block.input}")
                                # ADD THIS: Save the tool call perfectly matching OpenAI Schema
                                executed_tools.append({
                                    "id": f"call_{uuid.uuid4().hex[:10]}",  # <-- ADDED THIS REQUIRED ID!
                                    "type": "function",
                                    "function": {
                                        "name": block.name,
                                        "arguments": json.dumps(block.input) if isinstance(block.input, dict) else str(block.input)
                                    }
                                })
                                await write_log(
                                    "local_tool_call",
                                    {"tool": block.name, "input": block.input},
                                )

                            elif isinstance(block, ServerToolUseBlock):
                                print("\n[MCP TOOL CALL]")
                                print(f"Tool Name : {block.name}")
                                safe_print(f"Tool Input: {block.input}")
                                # ADD THIS: Save the tool call perfectly matching OpenAI Schema
                                executed_tools.append({
                                    "id": f"call_{uuid.uuid4().hex[:10]}",  # <-- ADDED THIS REQUIRED ID!
                                    "type": "function",
                                    "function": {
                                        "name": block.name,
                                        "arguments": json.dumps(block.input) if isinstance(block.input, dict) else str(block.input)
                                    }
                                })
                                await write_log(
                                    "mcp_tool_call",
                                    {"tool": block.name, "input": block.input},
                                )

                            elif isinstance(block, ToolResultBlock):
                                print("\n[LOCAL TOOL RESULT]")
                                safe_print(block.content)
                                await write_log(
                                    "local_tool_result",
                                    {"content": str(block.content)},
                                )

                            elif isinstance(block, ServerToolResultBlock):
                                print("\n[MCP TOOL RESULT]")
                                safe_print(block.content)
                                
                                # Check for permission/error messages in MCP tool results
                                result_text = str(block.content).lower()
                                if "permission" in result_text or "error" in result_text:
                                    print("⚠️  MCP TOOL WARNING/ERROR DETECTED:")
                                    safe_print(f"    {block.content}")
                                
                                await write_log(
                                    "mcp_tool_result",
                                    {"content": str(block.content)},
                                )

                            else:
                                print("\n[UNKNOWN BLOCK TYPE]")
                                safe_print(type(block))
                                safe_print(block)
                                await write_log(
                                    "unknown_block",
                                    {
                                        "block_type": str(type(block)),
                                        "content": str(block),
                                    },
                                )

                    elif isinstance(message, ResultMessage):
                        print("\n[FINAL RESULT]")
                        safe_print(message.result)
                        apply_usage_attributes(span, message)
                        span.set_attribute("output", str(message.result))
                        if executed_tools:
                            span.set_attribute("llm.tool_calls", json.dumps(executed_tools))
                        await write_log(
                            "final_result",
                            {
                                "result": message.result,
                                "duration_ms": getattr(message, "duration_ms", None),
                                "cost": getattr(message, "total_cost_usd", None),
                                "usage": getattr(message, "usage", None),
                                "model_usage": getattr(message, "model_usage", None),
                            },
                        )

                    else:
                        print("\n[UNKNOWN MESSAGE TYPE]")
                        safe_print(type(message))
                        safe_print(message)
                        await write_log(
                            "unknown_message",
                            {
                                "message_type": str(type(message)),
                                "content": str(message),
                            },
                        )
    finally:
        elapsed = time.time() - session_start

        section("SESSION COMPLETE")
        print(f"Total Runtime: {elapsed:.2f} seconds")
        print(f"Session Logs : {SESSION_LOG_FILE}")

        await write_log(
            "session_complete",
            {
                "elapsed_seconds": elapsed,
                "langfuse_session_id": SESSION_ID,
            },
        )

        if trace_provider is not None:
            trace_provider.force_flush()
            trace_provider.shutdown()


if __name__ == "__main__":
    asyncio.run(main())