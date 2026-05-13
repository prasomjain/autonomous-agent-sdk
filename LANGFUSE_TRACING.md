# Langfuse Tracing Integration

This application uses [Langfuse](https://langfuse.com) for LLM observability and tracing via OpenTelemetry.

## What's Tracked

The Langfuse integration automatically captures:

- **Model Calls**: Every Claude API call with the agent
- **Token Usage**: Input/output tokens for cost tracking
- **Span Hierarchy**: Nested operations showing which tools were called
- **Session Grouping**: All traces from a single agent session grouped together
- **Tool Execution**: Both local tools (Read, Edit, Bash) and MCP tools (filesystem, notes)
- **Timing**: Duration of each operation
- **Errors**: Failed tool calls and exceptions

## Setup

### 1. Get Langfuse API Keys

1. Sign up at [cloud.langfuse.com](https://cloud.langfuse.com) (or use self-hosted)
2. Create a project
3. Go to **Settings → API Keys**
4. Copy your Public Key and Secret Key

### 2. Configure Environment Variables

Add to your `.env` file:

```bash
LANGFUSE_PUBLIC_KEY="pk-lf-..."
LANGFUSE_SECRET_KEY="sk-lf-..."
LANGFUSE_HOST="https://cloud.langfuse.com"  # or "https://us.cloud.langfuse.com" for US region
LANGFUSE_TRACE_NAME="agent-session"
```

**Important**: The application loads `.env` BEFORE initializing Langfuse. If credentials are missing, tracing is disabled but the agent still works.

### 3. Run Your Agent

```bash
uv run python agent.py
```

On startup, you'll see:

```
✓ Langfuse tracing initialized: https://cloud.langfuse.com
  → Traces will appear at: https://cloud.langfuse.com
```

The agent uses `propagate_attributes()` to attach a stable session ID, trace name, tags, and metadata to the active trace. That makes it easier to filter runs in Langfuse by session or project.

On shutdown, traces are flushed:

```
Flushing traces to Langfuse...
✓ Traces sent to Langfuse
  → View at: https://cloud.langfuse.com/project/<your-project-id>/traces
  → Filter by session: agent-session-1715532000
```

## Viewing Traces

### In the Langfuse UI

1. Go to [cloud.langfuse.com](https://cloud.langfuse.com)
2. Navigate to **Traces**
3. You'll see all agent sessions with:
   - **Session ID**: `agent-session-<timestamp>`
   - **Model**: `claude-sonnet`
   - **Duration**: Total runtime
   - **Token Count**: Input/output tokens
   - **Cost**: Automatically calculated

### Filtering by Session

Each agent run has a unique session ID. To view all traces from a specific session:

1. In the Traces view, use the filter bar
2. Add filter: `session_id = agent-session-<timestamp>`
3. Or use the Langfuse CLI:

```bash
export LANGFUSE_PUBLIC_KEY=pk-lf-...
export LANGFUSE_SECRET_KEY=sk-lf-...
export LANGFUSE_HOST=https://cloud.langfuse.com

npx langfuse-cli api traces list --filter-session-id "agent-session-1715532000"
```

## Architecture

### OpenTelemetry + Langfuse

This application uses **OpenTelemetry** for instrumentation and exports to Langfuse via OTLP:

```
Claude Agent SDK → OpenTelemetry Instrumentation → OTLP Exporter → Langfuse
```

**Why OpenTelemetry?**

- The Claude Agent SDK doesn't have a native Langfuse integration yet
- OpenTelemetry provides vendor-neutral instrumentation
- `openinference-instrumentation-claude-agent-sdk` automatically captures model calls
- Langfuse accepts OTLP traces via its `/api/public/otel/v1/traces` endpoint

### Key Components

1. **TracerProvider**: OpenTelemetry's main tracing interface
2. **BatchSpanProcessor**: Batches spans before sending (more efficient than sending one-by-one)
3. **OTLPSpanExporter**: Exports spans to Langfuse's OTLP endpoint
4. **ClaudeAgentSDKInstrumentor**: Automatically instruments `query()` calls

### Import Order

**Critical**: The import order matters for proper instrumentation:

```python
# 1. Load environment variables first
from dotenv import load_dotenv
load_dotenv()

# 2. Configure OpenTelemetry + Langfuse
from opentelemetry import trace
# ... setup code ...

# 3. THEN import Claude Agent SDK
from claude_agent_sdk import query
```

If you import Claude Agent SDK before setting up OpenTelemetry, instrumentation won't work.

## Metadata and Context

### Session ID

Each agent run generates a unique session ID:

```python
session_id = f"agent-session-{int(time.time())}"
```

This groups all traces from a single agent execution together.

### Agent Metadata

Additional context passed to traces:

```python
with propagate_attributes(
  session_id=session_id,
  trace_name="agent-session",
  tags=["claude-agent-sdk", "mcp", "my-agent"],
  metadata={
    "agent_version": "0.1.0",
    "orchestrator": "claude-agent-sdk",
    "workspace": "/path/to/project",
  },
):
  await query(...)
```

This appears in Langfuse as span attributes.

### Local Logging

The application also logs events to `logs/session_<timestamp>.jsonl` for debugging. This is independent of Langfuse and provides a local backup.

## Best Practices

### ✅ Do

- **Always flush traces on exit**: The application calls `trace_provider.force_flush()` and `shutdown()` to ensure traces are sent
- **Use descriptive session IDs**: Makes it easy to find related traces
- **Check credentials early**: The app warns if Langfuse credentials are missing
- **Load env vars first**: Use `load_dotenv()` before initializing the Langfuse client or the OTLP exporter

### ❌ Don't

- **Don't log sensitive data**: The current implementation doesn't mask PII. Be careful what you trace
- **Don't skip flushing**: Without `force_flush()`, traces may be lost in the batch processor
- **Don't commit API keys**: Always use `.env` (which is gitignored)

## Advanced: Using the Langfuse CLI

The Langfuse CLI provides programmatic access to your traces:

### Installation

```bash
# Run via npx (no install needed)
npx langfuse-cli --help

# Or install globally
npm install -g langfuse-cli
```

### Common Commands

```bash
# List all traces
npx langfuse-cli api traces list

# Get a specific trace by ID
npx langfuse-cli api traces get --id <trace-id>

# Filter traces by session
npx langfuse-cli api traces list --filter-session-id "agent-session-1715532000"

# List prompts (if you use Langfuse prompt management)
npx langfuse-cli api prompts list

# Discover all available resources
npx langfuse-cli api __schema

# Get help for a specific resource
npx langfuse-cli api traces --help
```

### Authentication

The CLI uses the same environment variables:

```bash
export LANGFUSE_PUBLIC_KEY=pk-lf-...
export LANGFUSE_SECRET_KEY=sk-lf-...
export LANGFUSE_HOST=https://cloud.langfuse.com
```

Or pass them as flags:

```bash
npx langfuse-cli api traces list \
  --public-key pk-lf-... \
  --secret-key sk-lf-... \
  --host https://cloud.langfuse.com
```

## Troubleshooting

### Traces Not Appearing

1. **Check credentials**: Ensure `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` are set
2. **Check host**: Use `https://cloud.langfuse.com` (EU) or `https://us.cloud.langfuse.com` (US)
3. **Check import order**: OpenTelemetry must be configured before Claude SDK import
4. **Check flush**: Look for "Flushing traces to Langfuse..." in the output
5. **Wait a moment**: Traces may take 10-30 seconds to appear in the UI

### Traces Incomplete

- The batch processor sends traces in batches. If the app crashes before flushing, traces are lost
- Solution: Always call `force_flush()` before exit (already implemented)

### High Latency

- Langfuse ingestion is async and shouldn't block your agent
- If you see slowdowns, check the batch processor settings

### Authentication Failed

```
Error flushing traces: 401 Unauthorized
```

- Your API keys are incorrect or expired
- Regenerate keys in Langfuse UI → Settings → API Keys

## Cost Tracking

Langfuse automatically calculates costs based on:

- Token usage (input/output)
- Model pricing (from Langfuse's model database)

View costs in:

- **Dashboard**: Overall spend trends
- **Traces view**: Per-trace cost
- **Sessions view**: Per-session cost

## Next Steps

### Add User ID (for multi-user apps)

If your agent serves multiple users, add `user_id`:

```python
options.metadata = {
    "session_id": session_id,
    "user_id": "user-123",  # Add this
    "agent_type": "claude-agent-sdk",
}
```

### Add Tags (for filtering)

Tags help filter traces by feature or category:

```python
options.metadata = {
    "session_id": session_id,
    "tags": ["production", "feature-xyz"],  # Add tags
}
```

### Capture User Feedback as Scores

If users rate agent responses, capture as Langfuse scores:

```bash
npx langfuse-cli api scores create \
  --trace-id <trace-id> \
  --name "user-rating" \
  --value 5 \
  --data-type numeric
```

This enables quality filtering and trend analysis.

### Migrate to Langfuse Prompt Management

Instead of hardcoding prompts in code, store them in Langfuse:

1. Create prompt templates in Langfuse UI
2. Fetch at runtime via API
3. Version and A/B test prompts without redeploying

See: [Langfuse Prompt Management](https://langfuse.com/docs/prompts/get-started)

## Resources

- **Langfuse Docs**: https://langfuse.com/docs
- **OpenTelemetry Integration**: https://langfuse.com/docs/integrations/opentelemetry
- **Langfuse CLI**: https://langfuse.com/docs/langfuse-cli
- **Claude Agent SDK Instrumentation**: https://github.com/Arize-ai/openinference/tree/main/python/instrumentation/openinference-instrumentation-claude-agent-sdk

## Support

- **Langfuse Discord**: https://langfuse.com/discord
- **GitHub Issues**: https://github.com/langfuse/langfuse/issues
- **Documentation Search**: https://langfuse.com/api/search-docs?query=<your-question>
