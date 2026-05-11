# My Agent

A Claude Agent SDK application with Model Context Protocol (MCP) integration for intelligent file system operations and web fetching.

## Features

- 🤖 **Claude Agent Integration**: Powered by Anthropic's Claude Agent SDK
- 🔌 **MCP Support**: Integrated filesystem and fetch MCP servers
- ⚙️ **Configuration Management**: Environment-based configuration with validation
- 📝 **Type Safety**: Full type hints throughout the codebase
- 🧪 **Comprehensive Testing**: Complete test suite with pytest
- 📊 **Logging**: Structured logging for debugging and monitoring

## Project Structure

```
my-agent/
├── agent.py           # Main agent application
├── config.py          # Configuration management
├── utils.py           # Utility functions
├── main.py            # Entry point (legacy)
├── test_utils.py      # Tests for utils module
├── test_config.py     # Tests for config module
├── pyproject.toml     # Project configuration
├── .env               # Environment variables (not in git)
└── README.md          # This file
```

## Installation

### Prerequisites

- Python 3.13 or higher
- Node.js (for MCP servers)
- UV package manager (recommended)

### Setup

1. Clone the repository:
```bash
git clone <your-repo-url>
cd my-agent
```

2. Install dependencies:
```bash
# Using uv (recommended)
uv sync

# Or using pip
pip install -e .
```

3. Install development dependencies:
```bash
# Using uv
uv sync --extra dev

# Or using pip
pip install -e ".[dev]"
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

## Configuration

Configuration is managed through environment variables in `.env`:

```bash
# API Configuration
ANTHROPIC_API_KEY=your-api-key-here
ANTHROPIC_BASE_URL=https://api.anthropic.com

# Model Configuration
CLAUDE_MODEL=claude-sonnet

# Project Configuration
WORKSPACE_PATH=/path/to/your/workspace

# Tool Configuration
ALLOWED_TOOLS=Glob,Edit,Read,LS
PERMISSION_MODE=acceptEdits

# Feature Flags
CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=0
CLAUDE_CODE_DISABLE_ADAPTIVE_THINKING=0
```

## Usage

### Running the Agent

```bash
python agent.py
```

The agent will:
1. Load configuration from environment variables
2. Validate configuration
3. Initialize MCP servers
4. Execute the configured prompt
5. Display results and tool interactions

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov

# Run specific test file
pytest test_utils.py

# Run specific test
pytest test_utils.py::TestCalculateAverage::test_calculate_average_basic
```

### Code Quality

```bash
# Type checking
mypy agent.py config.py utils.py

# Linting
ruff check .

# Format
ruff format .
```

## Architecture

### Components

1. **config.py**: Centralized configuration management
   - Environment variable parsing
   - Validation logic
   - Default values

2. **agent.py**: Main application logic
   - Agent initialization
   - Message processing
   - Query execution loop

3. **utils.py**: Utility functions
   - Data processing utilities
   - User operations
   - Fully typed with validation

### Design Patterns

- **Configuration Pattern**: Centralized config with validation
- **Factory Pattern**: Agent options creation
- **Async/Await**: Non-blocking I/O operations
- **Type Safety**: Full type hints for better IDE support and error catching

## Testing

The project includes comprehensive tests:

- **test_utils.py**: Tests for utility functions
  - Edge cases (empty lists, None values)
  - Error conditions
  - Type validation

- **test_config.py**: Tests for configuration
  - Environment variable parsing
  - Validation logic
  - Default values

Coverage reports are generated in `htmlcov/index.html`.

## Development

### Adding New Features

1. Create a new module or extend existing ones
2. Add type hints to all functions
3. Write comprehensive tests
4. Update documentation

### Code Style

- Follow PEP 8 guidelines
- Use type hints for all functions
- Maximum line length: 88 characters
- Use docstrings for all public functions

### Commit Messages

Follow conventional commits:
- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation changes
- `test:` Test additions or changes
- `refactor:` Code refactoring

## Troubleshooting

### Common Issues

1. **API Key Error**
   - Ensure `ANTHROPIC_API_KEY` is set in `.env`
   - Check API key validity

2. **MCP Server Errors**
   - Ensure Node.js is installed
   - Check workspace path exists
   - Verify npx is available

3. **Import Errors**
   - Run `uv sync` or `pip install -e .`
   - Check Python version (>=3.13)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Run tests and linters
6. Submit a pull request

## License

[Your License Here]

## Contact

[Your Contact Information]
