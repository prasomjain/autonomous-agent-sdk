# My Agent - Claude Agent SDK Application

A production-ready autonomous software engineering agent built with the Claude Agent SDK and Model Context Protocol (MCP) integration.

## Features

- **Autonomous Agent Orchestration**: Self-directed task execution with structured planning
- **MCP Integration**: Custom note-taking server for persistent memory
- **Langfuse Tracing**: Production-grade LLM observability via OpenTelemetry
- **Structured Observability**: JSONL-based logging for debugging and analytics
- **Type-Safe Configuration**: Centralized config management with validation
- **Comprehensive Testing**: Full test coverage with pytest
- **CI/CD Pipeline**: Multi-platform testing with GitHub Actions

## Architecture

### Core Components

```
my-agent/
├── agent.py                 # Main agent orchestration and message routing
├── config.py                # Configuration management with validation
├── notes_mcp_server.py      # Custom MCP server for persistent notes
├── utils.py                 # Utility functions
├── logs/                    # Session logs (gitignored)
├── notes_data/              # Persistent note storage (gitignored)
└── tests/                   # Test suite
    ├── test_agent.py
    ├── test_config.py
    ├── test_notes_mcp_server.py
    └── test_utils.py
```

### Agent Design Pattern

The agent uses a **monolithic async orchestration pattern** with:

- Message streaming from Claude Agent SDK
- Event-driven tool execution (local and MCP)
- Structured logging for all agent actions
- Configurable permission policies

### MCP Server Architecture

Custom FastMCP server providing:

- **save_note**: Store architectural findings and insights
- **list_notes**: Retrieve all stored notes
- **search_notes**: Query notes by keyword
- **delete_note**: Remove notes by ID

## Installation

### Prerequisites

- Python 3.13+
- [uv](https://github.com/astral-sh/uv) package manager
- Node.js (for filesystem MCP server)

### Setup

```bash
# Install dependencies
uv sync

# Install dev dependencies
uv sync --extra dev

# Set up environment variables
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

## Usage

### Running the Agent

```bash
# Run the agent
uv run python agent.py
```

The agent will:

1. Initialize with configured MCP servers
2. Execute the autonomous task from the prompt
3. Log all actions to `logs/session_<timestamp>.jsonl`
4. Provide structured output of findings and improvements

### Configuration

Edit `config.py` or override via environment variables:

```python
from config import AgentConfig

config = AgentConfig(
    model="claude-sonnet",           # Model to use
    thinking_enabled=False,          # Extended thinking mode
    permission_mode="acceptEdits",   # Permission policy
    allowed_tools=["Read", "Edit", "Glob", "Bash", "LS"]
)
```

### Environment Variables

```bash
# Required for Claude Agent SDK
ANTHROPIC_API_KEY=your_api_key_here

# Optional: Langfuse tracing (get keys from https://cloud.langfuse.com)
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_HOST=https://cloud.langfuse.com
LANGFUSE_TRACE_NAME=my-agent
```

See [LANGFUSE_TRACING.md](./LANGFUSE_TRACING.md) for detailed setup and usage.

## Testing

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov --cov-report=html

# Run specific test file
uv run pytest test_config.py

# Run with verbose output
uv run pytest -v
```

## Code Quality

```bash
# Type checking
uv run mypy agent.py config.py utils.py notes_mcp_server.py

# Linting
uv run ruff check .

# Format checking
uv run ruff format --check .

# Auto-format
uv run ruff format .
```

## CI/CD

GitHub Actions workflow runs on push/PR to `main` and `develop`:

- **Multi-platform testing**: Ubuntu, Windows, macOS
- **Type checking**: mypy validation
- **Linting**: ruff checks
- **Test coverage**: pytest with coverage reports
- **Code formatting**: ruff format validation

## Observability

All agent actions are logged to `logs/session_<timestamp>.jsonl`:

```json
{
  "timestamp": "2026-05-12T10:30:00Z",
  "event_type": "local_tool_call",
  "payload": {
    "tool": "Read",
    "input": { "file_path": "/path/to/file" }
  }
}
```

Event types tracked:

- `session_start` / `session_complete`
- `system_message` / `assistant_text`
- `thinking_trace`
- `local_tool_call` / `local_tool_result`
- `mcp_tool_call` / `mcp_tool_result`

When Langfuse credentials are present, the agent also propagates `session_id`, `trace_name`, tags, and metadata into the active Langfuse trace so each run is easy to find in the UI.

## Project Structure

### agent.py (386 lines)

Main orchestration logic:

- Configuration setup
- MCP server registration
- Message streaming and routing
- Observability logging
- Session lifecycle management

### config.py (135 lines)

Centralized configuration:

- Type-safe dataclass configuration
- Environment variable loading
- Path management
- Validation with error reporting
- MCP server config generation

### notes_mcp_server.py (150 lines)

Custom MCP server:

- FastMCP framework integration
- JSON-based persistence
- CRUD operations for notes
- Full-text search capability
- Input validation

### utils.py (73 lines)

Utility functions:

- `calculate_average`: Statistical computations
- `get_user_name`: User data extraction

## Development

### Adding New MCP Servers

1. Edit `config.py` and add to `get_mcp_server_config()`:

```python
"your-server": {
    "type": "stdio",
    "command": "python",
    "args": ["your_server.py"],
}
```

2. Register in `agent.py`:

```python
options.mcp_servers = config.get_mcp_server_config()
```

### Adding New Tools

Built-in tools are configured in `config.py`:

```python
allowed_tools: list[str] = field(default_factory=lambda: [
    "Read", "Edit", "Glob", "Bash", "LS", "YourNewTool"
])
```

## Security

- **API Keys**: Never commit `.env` file
- **Logs**: Automatically gitignored to prevent leaking sensitive data
- **Notes**: Persistent storage gitignored for security
- **Permission Mode**: Configurable to control agent capabilities

## Contributing

1. Run tests: `uv run pytest`
2. Check types: `uv run mypy .`
3. Lint: `uv run ruff check .`
4. Format: `uv run ruff format .`
5. Ensure CI passes before merging

## License

MIT License - See LICENSE file for details

## Support

For issues, questions, or contributions, please open an issue on GitHub.
