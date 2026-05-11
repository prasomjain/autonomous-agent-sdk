# Architecture Diagram

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         My Agent System                          │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                        User Interface                            │
│                                                                   │
│  Command Line Interface (CLI)                                    │
│  ├─ python agent.py                                              │
│  ├─ python validate_improvements.py                              │
│  └─ pytest (for testing)                                         │
└─────────────────────────────────────────────────────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Application Layer                           │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                      agent.py                            │   │
│  │                                                           │   │
│  │  ┌────────────────────────────────────────────────────┐ │   │
│  │  │  main()                                             │ │   │
│  │  │  ├─ Load & validate config                         │ │   │
│  │  │  ├─ Create agent options                           │ │   │
│  │  │  ├─ Initialize logging                             │ │   │
│  │  │  ├─ Run query loop                                 │ │   │
│  │  │  └─ Handle errors gracefully                       │ │   │
│  │  └────────────────────────────────────────────────────┘ │   │
│  │                                                           │   │
│  │  ┌────────────────────────────────────────────────────┐ │   │
│  │  │  create_agent_options()                            │ │   │
│  │  │  └─ Factory for ClaudeAgentOptions                 │ │   │
│  │  └────────────────────────────────────────────────────┘ │   │
│  │                                                           │   │
│  │  ┌────────────────────────────────────────────────────┐ │   │
│  │  │  process_message()                                 │ │   │
│  │  │  └─ Handle different message types                 │ │   │
│  │  └────────────────────────────────────────────────────┘ │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Configuration Layer                            │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                     config.py                            │   │
│  │                                                           │   │
│  │  ┌────────────────────────────────────────────────────┐ │   │
│  │  │  Config Class                                       │ │   │
│  │  │  ├─ Load .env variables                            │ │   │
│  │  │  ├─ Set defaults                                   │ │   │
│  │  │  ├─ Parse lists & paths                            │ │   │
│  │  │  ├─ validate() - Check required config            │ │   │
│  │  │  └─ to_dict() - Export configuration              │ │   │
│  │  └────────────────────────────────────────────────────┘ │   │
│  └─────────────────────────────────────────────────────────┘   │
│                              ▲                                    │
│                              │                                    │
│                      ┌───────┴────────┐                          │
│                      │   .env file     │                          │
│                      │  (Environment)  │                          │
│                      └────────────────┘                          │
└─────────────────────────────────────────────────────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Utility Layer                               │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                      utils.py                            │   │
│  │                                                           │   │
│  │  ┌────────────────────────────────────────────────────┐ │   │
│  │  │  calculate_average(numbers: list[float])           │ │   │
│  │  │  ├─ Validate input type                            │ │   │
│  │  │  ├─ Check for empty list                           │ │   │
│  │  │  ├─ Calculate using sum()                          │ │   │
│  │  │  └─ Return float result                            │ │   │
│  │  └────────────────────────────────────────────────────┘ │   │
│  │                                                           │   │
│  │  ┌────────────────────────────────────────────────────┐ │   │
│  │  │  get_user_name(user: Optional[dict])               │ │   │
│  │  │  ├─ Validate input type                            │ │   │
│  │  │  ├─ Handle None case                               │ │   │
│  │  │  ├─ Extract & validate name                        │ │   │
│  │  │  └─ Return uppercase string                        │ │   │
│  │  └────────────────────────────────────────────────────┘ │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                   External Services Layer                        │
│                                                                   │
│  ┌──────────────────────┐  ┌──────────────────────────────┐     │
│  │   Claude Agent SDK   │  │      MCP Servers             │     │
│  │                      │  │                              │     │
│  │  ├─ Query handling   │  │  ├─ Filesystem Server       │     │
│  │  ├─ Message types    │  │  │   (File operations)      │     │
│  │  ├─ Tool execution   │  │  │                          │     │
│  │  └─ Async support    │  │  └─ Fetch Server           │     │
│  │                      │  │      (HTTP requests)        │     │
│  └──────────────────────┘  └──────────────────────────────┘     │
│            ▲                             ▲                        │
│            │                             │                        │
│            └─────────────────────────────┘                        │
│                          │                                        │
│                  ┌───────┴────────┐                              │
│                  │ Anthropic API   │                              │
│                  │  (Claude LLM)   │                              │
│                  └─────────────────┘                              │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                      Logging Layer                               │
│                                                                   │
│  ┌──────────────┐              ┌────────────────┐               │
│  │   Console    │              │   agent.log    │               │
│  │   (stdout)   │              │  (File Logger) │               │
│  └──────────────┘              └────────────────┘               │
└─────────────────────────────────────────────────────────────────┘
```

## Component Interactions

### 1. Startup Flow

```
User executes python agent.py
         ▼
main() initializes
         ▼
config.py loads .env variables
         ▼
config.validate() checks requirements
         ▼
Logging system initialized
         ▼
create_agent_options() builds configuration
         ▼
MCP servers initialized
         ▼
Agent ready to process queries
```

### 2. Query Processing Flow

```
User prompt received
         ▼
run_query() invoked with prompt
         ▼
Claude Agent SDK processes query
         ▼
Agent may call tools:
  ├─ Local tools (Glob, Edit, Read, LS)
  └─ MCP tools (filesystem, fetch)
         ▼
Messages streamed back:
  ├─ SystemMessage (initialization)
  ├─ AssistantMessage (responses)
  │   ├─ TextBlock
  │   ├─ ThinkingBlock
  │   ├─ ToolUseBlock
  │   └─ ToolResultBlock
  └─ ResultMessage (final result)
         ▼
process_message() handles each message
         ▼
Results displayed & logged
```

### 3. Configuration Flow

```
.env file
    ▼
os.getenv() in config.py
    ▼
Config.__init__() initializes attributes
    ▼
_parse_list_env() parses complex values
    ▼
config instance created (singleton)
    ▼
config.validate() verifies requirements
    ▼
config.to_dict() exports for display
    ▼
Used throughout application
```

### 4. Testing Flow

```
pytest executed
    ▼
Discovers test_*.py files
    ▼
Runs test classes (Test*)
    ▼
Executes test functions (test_*)
    ▼
For each test:
  ├─ Arrange: Set up test data
  ├─ Act: Execute function
  └─ Assert: Verify results
    ▼
Coverage measured
    ▼
Results reported
```

## Data Flow Diagram

```
┌──────────────┐
│ Environment  │
│  Variables   │──┐
│   (.env)     │  │
└──────────────┘  │
                  ▼
             ┌─────────┐      ┌──────────┐
             │ Config  │─────▶│  Agent   │
             │ Module  │      │  Logic   │
             └─────────┘      └──────────┘
                                    │
                                    ▼
                              ┌──────────┐
                              │  Utils   │
                              │ Functions│
                              └──────────┘
                                    │
                                    ▼
                         ┌──────────────────┐
                         │   Claude SDK     │
                         │  ┌────────────┐  │
                         │  │ Query Loop │  │
                         │  └────────────┘  │
                         └──────────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    ▼               ▼               ▼
              ┌──────────┐   ┌──────────┐   ┌──────────┐
              │  Local   │   │   MCP    │   │  Claude  │
              │  Tools   │   │  Servers │   │   API    │
              └──────────┘   └──────────┘   └──────────┘
                    │               │               │
                    └───────────────┼───────────────┘
                                    ▼
                              ┌──────────┐
                              │ Response │
                              │ Messages │
                              └──────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    ▼               ▼               ▼
              ┌──────────┐   ┌──────────┐   ┌──────────┐
              │ Console  │   │   Logs   │   │  User    │
              │  Output  │   │  (File)  │   │ Display  │
              └──────────┘   └──────────┘   └──────────┘
```

## Module Dependency Graph

```
┌────────────────────────────────────────────────┐
│                    agent.py                     │
│  (Main application - orchestrates everything)   │
└────────────────────────────────────────────────┘
        │                    │
        ▼                    ▼
┌─────────────┐      ┌─────────────┐
│  config.py  │      │  utils.py   │
│ (Config Mgmt)│     │ (Utilities) │
└─────────────┘      └─────────────┘
        │
        ▼
┌─────────────────┐
│ python-dotenv   │
│   (External)    │
└─────────────────┘

External Dependencies:
┌────────────────────┐
│ claude-agent-sdk   │────┐
└────────────────────┘    │
                          ├─▶ Used by agent.py
┌────────────────────┐    │
│   python-dotenv    │────┘
└────────────────────┘

Testing Dependencies:
┌──────────────┐
│ test_utils.py│────▶ tests utils.py
└──────────────┘

┌──────────────┐
│test_config.py│────▶ tests config.py
└──────────────┘
        │
        ▼
┌──────────────┐
│    pytest    │
│ pytest-cov   │
│pytest-asyncio│
└──────────────┘
```

## File Structure Tree

```
my-agent/
│
├── 📋 Core Application
│   ├── agent.py           (Main application logic)
│   ├── config.py          (Configuration management)
│   ├── utils.py           (Utility functions)
│   └── main.py            (Legacy entry point)
│
├── 🧪 Testing
│   ├── test_utils.py      (Utility tests)
│   ├── test_config.py     (Config tests)
│   └── validate_improvements.py (Validation script)
│
├── 📚 Documentation
│   ├── PROJECT_README.md          (Full documentation)
│   ├── QUICK_START.md             (Getting started)
│   ├── IMPROVEMENTS_SUMMARY.md    (What changed)
│   ├── MIGRATION_GUIDE.md         (Migration help)
│   ├── ARCHITECTURE_DIAGRAM.md    (This file)
│   └── README.md                  (Original utils docs)
│
├── ⚙️ Configuration
│   ├── pyproject.toml     (Project configuration)
│   ├── .env               (Environment variables - gitignored)
│   ├── .env.example       (Environment template)
│   └── .gitignore         (Git ignore patterns)
│
├── 🔄 CI/CD
│   └── .github/
│       └── workflows/
│           └── ci.yml     (GitHub Actions workflow)
│
└── 📦 Dependencies
    ├── .venv/             (Virtual environment - gitignored)
    └── uv.lock            (Lock file)
```

## Type System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     Type Hierarchy                           │
└─────────────────────────────────────────────────────────────┘

Core Types:
  ├─ list[float]              (calculate_average input)
  ├─ float                    (calculate_average output)
  ├─ dict[str, Optional[str]] (user dictionary structure)
  ├─ Optional[dict[...]]      (nullable user parameter)
  └─ str                      (get_user_name output)

Config Types:
  ├─ str                      (most config values)
  ├─ list[str]                (allowed_tools, parsed lists)
  ├─ bool                     (feature flags)
  ├─ Path                     (file system paths)
  ├─ dict[str, Any]           (to_dict output)
  └─ None                     (optional returns)

Agent Types (from SDK):
  ├─ ClaudeAgentOptions       (configuration object)
  ├─ Message                  (base message type)
  │   ├─ SystemMessage
  │   ├─ AssistantMessage
  │   └─ ResultMessage
  ├─ ContentBlock             (message content)
  │   ├─ TextBlock
  │   ├─ ThinkingBlock
  │   ├─ ToolUseBlock
  │   ├─ ServerToolUseBlock
  │   ├─ ToolResultBlock
  │   └─ ServerToolResultBlock
  └─ AsyncGenerator[Message, None] (query return type)
```

## Error Handling Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    Error Handling Strategy                   │
└─────────────────────────────────────────────────────────────┘

Input Validation (utils.py):
  ├─ Type checking with isinstance()
  ├─ Raise TypeError for wrong types
  └─ Descriptive error messages

Configuration Validation (config.py):
  ├─ Check required values (API key)
  ├─ Validate paths exist
  ├─ Raise ValueError for invalid config
  └─ Fail-fast on startup

Application Level (agent.py):
  ├─ Try-except around main logic
  ├─ Catch ValueError from config
  ├─ Catch Exception from agent execution
  ├─ Log errors with traceback
  ├─ Display user-friendly messages
  └─ Graceful shutdown

Error Flow:
  User Input
      ▼
  Validation Layer
      │
      ├─ Valid ──▶ Process
      │
      └─ Invalid ──▶ Raise Specific Exception
                         ▼
                    Catch at Appropriate Level
                         ▼
                    Log Error Details
                         ▼
                    Show User Message
                         ▼
                    Graceful Handling
```

## Performance Considerations

```
┌─────────────────────────────────────────────────────────────┐
│                    Performance Profile                       │
└─────────────────────────────────────────────────────────────┘

Fast Operations (< 1ms):
  ├─ config.py initialization
  ├─ utils.calculate_average()
  ├─ utils.get_user_name()
  └─ Type checking with isinstance()

Medium Operations (1-100ms):
  ├─ File I/O for .env loading
  ├─ Path validation
  ├─ Logging operations
  └─ Configuration validation

Slow Operations (> 100ms):
  ├─ MCP server initialization
  ├─ Claude API calls
  ├─ Network operations
  └─ Tool executions

Optimization Strategies:
  ├─ Config loaded once at startup
  ├─ Lazy initialization where possible
  ├─ Async operations for I/O
  ├─ Built-in functions (sum()) over loops
  └─ Type hints for runtime optimization
```

## Security Considerations

```
┌─────────────────────────────────────────────────────────────┐
│                    Security Architecture                     │
└─────────────────────────────────────────────────────────────┘

Environment Variables:
  ├─ API keys in .env (gitignored)
  ├─ No secrets in code
  ├─ .env.example without real keys
  └─ Validation checks for required secrets

Input Validation:
  ├─ Type checking on all inputs
  ├─ Path validation for filesystem ops
  ├─ No eval() or exec() of user input
  └─ Proper exception handling

File System:
  ├─ Workspace path validation
  ├─ MCP filesystem server scoped to workspace
  ├─ No arbitrary file access
  └─ Permission mode controls edits

API Security:
  ├─ API key from environment only
  ├─ Base URL configurable
  ├─ No key logging
  └─ Secure credential handling
```

---

This architecture provides:
- ✅ Clear separation of concerns
- ✅ Type safety throughout
- ✅ Comprehensive error handling
- ✅ Testable components
- ✅ Extensible design
- ✅ Security best practices
