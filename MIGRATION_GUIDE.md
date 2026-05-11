# Migration Guide

## Overview

This guide helps you migrate from the old codebase to the improved architecture.

## Breaking Changes

### 1. agent.py - Configuration Changes

**Before:**
```python
# Hardcoded configuration in agent.py
options.mcp_servers = {
    "filesystem": {
        "args": ["-y", "@modelcontextprotocol/server-filesystem", "F:/my-agent"]
    }
}
```

**After:**
```python
# Configuration via environment variables
# In .env file:
WORKSPACE_PATH=F:/my-agent
```

**Migration Steps:**
1. Create `.env` file from `.env.example`
2. Set `WORKSPACE_PATH` to your desired path
3. Remove any hardcoded paths from your code

### 2. agent.py - Import Changes

**Before:**
```python
from dotenv import load_dotenv
load_dotenv()

# Configuration directly in main()
```

**After:**
```python
from config import config

# Configuration loaded automatically
config.validate()
```

**Migration Steps:**
1. Import `config` from the new `config` module
2. Remove `load_dotenv()` calls (config module handles this)
3. Use `config.validate()` to ensure proper setup

### 3. utils.py - Function Signatures

**Before:**
```python
# No type hints
def calculate_average(numbers):
    ...

def get_user_name(user):
    ...
```

**After:**
```python
# Full type hints with validation
def calculate_average(numbers: list[float]) -> float:
    ...

def get_user_name(user: Optional[dict[str, Optional[str]]]) -> str:
    ...
```

**Migration Steps:**
1. Update any code that calls these functions to pass correct types
2. Add error handling for potential `TypeError` exceptions
3. Use `list` instead of tuple for `calculate_average`

### 4. Error Handling

**Before:**
```python
# Minimal error handling
result = calculate_average([1, 2, 3])
```

**After:**
```python
# Proper error handling
try:
    result = calculate_average([1.0, 2.0, 3.0])
except TypeError as e:
    logger.error(f"Invalid input: {e}")
    # Handle error appropriately
```

**Migration Steps:**
1. Wrap utility calls in try-except blocks
2. Handle `TypeError` for invalid inputs
3. Add appropriate error recovery logic

## Non-Breaking Changes

### 1. New config.py Module

**Benefits:**
- Centralized configuration
- Environment variable support
- Validation

**Usage:**
```python
from config import config

# Access configuration
print(config.model)
print(config.workspace_path)
print(config.allowed_tools)

# Validate configuration
config.validate()  # Raises ValueError if invalid

# Get as dictionary
cfg_dict = config.to_dict()
```

### 2. Enhanced Logging

**New Feature:**
```python
import logging

logger = logging.getLogger(__name__)

# Log at different levels
logger.debug("Debug information")
logger.info("Informational message")
logger.warning("Warning message")
logger.error("Error message", exc_info=True)
```

**Benefits:**
- Better debugging
- Log files for historical analysis
- Structured logging

### 3. Test Suite

**New Files:**
- `test_utils.py` - Tests for utility functions
- `test_config.py` - Tests for configuration

**Usage:**
```bash
# Run all tests
pytest

# Run specific test
pytest test_utils.py::TestCalculateAverage::test_calculate_average_basic

# Run with coverage
pytest --cov
```

## Environment Variables

### Required Variables

Create a `.env` file with these required variables:

```bash
# API Configuration (REQUIRED)
ANTHROPIC_API_KEY=your-api-key-here
```

### Optional Variables

```bash
# API Configuration
ANTHROPIC_BASE_URL=https://api.anthropic.com  # Default

# Model Configuration
CLAUDE_MODEL=claude-sonnet  # Default

# Project Configuration
WORKSPACE_PATH=/path/to/workspace  # Default: project root

# Tool Configuration
ALLOWED_TOOLS=Glob,Edit,Read,LS  # Default tools

# Permission Mode
PERMISSION_MODE=acceptEdits  # Default

# Feature Flags
CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=0  # Default: false
CLAUDE_CODE_DISABLE_ADAPTIVE_THINKING=0   # Default: false
```

## Step-by-Step Migration

### Step 1: Backup Your Code
```bash
# Create a backup branch
git checkout -b backup-old-version
git add -A
git commit -m "Backup before migration"

# Return to main branch
git checkout main
```

### Step 2: Update Dependencies
```bash
# Install new dev dependencies
uv sync --extra dev

# Or with pip
pip install -e ".[dev]"
```

### Step 3: Create Environment File
```bash
# Copy example
cp .env.example .env

# Edit with your settings
# REQUIRED: Set ANTHROPIC_API_KEY
# OPTIONAL: Set WORKSPACE_PATH if different from project root
```

### Step 4: Update Import Statements

**In your code:**
```python
# Add new import
from config import config

# Remove if present
# from dotenv import load_dotenv
# load_dotenv()
```

### Step 5: Update Configuration Usage

**Replace hardcoded values:**
```python
# Before
workspace = "F:/my-agent"

# After
workspace = config.workspace_path
```

### Step 6: Add Error Handling

**Update utility function calls:**
```python
# Before
result = calculate_average([1, 2, 3])

# After
try:
    result = calculate_average([1.0, 2.0, 3.0])  # Note: list[float]
except TypeError as e:
    # Handle invalid input
    result = 0.0
```

### Step 7: Run Validation
```bash
# Validate all improvements
python validate_improvements.py

# Should output: "✓ ALL VALIDATIONS PASSED!"
```

### Step 8: Run Tests
```bash
# Run test suite
pytest -v

# All tests should pass
```

### Step 9: Test Your Application
```bash
# Run your application
python agent.py

# Check logs
tail -f agent.log
```

## Compatibility Matrix

| Component | Old Version | New Version | Compatible? |
|-----------|-------------|-------------|-------------|
| Python | 3.13+ | 3.13+ | ✅ Yes |
| claude-agent-sdk | 0.1.71+ | 0.1.71+ | ✅ Yes |
| dotenv | 1.0.0+ | 1.0.0+ | ✅ Yes |
| Function signatures | No types | With types | ⚠️ Mostly* |
| Configuration | Hardcoded | Environment | ⚠️ Need .env |
| Error handling | Basic | Comprehensive | ✅ Better |

*Functions now raise `TypeError` for invalid inputs instead of failing silently.

## Common Migration Issues

### Issue 1: "ANTHROPIC_API_KEY environment variable is required"

**Cause:** Missing `.env` file or API key not set

**Solution:**
```bash
# Create .env file
echo "ANTHROPIC_API_KEY=your-key-here" > .env
```

### Issue 2: TypeError from calculate_average

**Cause:** Passing tuple instead of list

**Before:**
```python
calculate_average((1, 2, 3))  # tuple
```

**After:**
```python
calculate_average([1.0, 2.0, 3.0])  # list
```

### Issue 3: TypeError from get_user_name

**Cause:** Name field is not a string

**Before:**
```python
get_user_name({"name": 123})  # number
```

**After:**
```python
get_user_name({"name": "123"})  # string
# Or handle the error
try:
    name = get_user_name(user)
except TypeError:
    name = ""
```

### Issue 4: Import errors

**Cause:** Package not installed in editable mode

**Solution:**
```bash
# Reinstall package
pip install -e .
```

### Issue 5: Workspace path errors

**Cause:** Invalid or non-existent workspace path

**Solution:**
```bash
# In .env, set to existing path
WORKSPACE_PATH=/path/that/exists

# Or remove to use project root (default)
```

## Testing Your Migration

### Checklist

Run through this checklist to ensure successful migration:

- [ ] `.env` file created with API key
- [ ] Dependencies installed: `uv sync --extra dev`
- [ ] Validation passes: `python validate_improvements.py`
- [ ] Tests pass: `pytest -v`
- [ ] Application runs: `python agent.py`
- [ ] No hardcoded paths in code
- [ ] Error handling added for utility functions
- [ ] Logs appear in `agent.log`
- [ ] Configuration loads correctly

### Validation Commands

```bash
# 1. Check syntax
python -m py_compile utils.py config.py agent.py

# 2. Check imports
python -c "import utils; import config; print('OK')"

# 3. Run validation
python validate_improvements.py

# 4. Run tests
pytest -v

# 5. Type checking (optional)
mypy agent.py config.py utils.py

# 6. Linting (optional)
ruff check .
```

## Rollback Procedure

If you need to rollback:

```bash
# Switch to backup branch
git checkout backup-old-version

# Or reset to specific commit
git log --oneline  # Find commit before changes
git reset --hard <commit-hash>
```

## Getting Help

If you encounter issues during migration:

1. **Check the logs:** `tail -f agent.log`
2. **Run validation:** `python validate_improvements.py`
3. **Review error messages:** They now include helpful context
4. **Check environment:** Ensure `.env` is properly configured
5. **Consult documentation:**
   - `PROJECT_README.md` - Full documentation
   - `IMPROVEMENTS_SUMMARY.md` - What changed
   - `QUICK_START.md` - Getting started guide

## Benefits After Migration

Once migrated, you'll have:

✅ **Type Safety** - Catch errors at development time
✅ **Better Testing** - Comprehensive test suite
✅ **Easier Configuration** - Environment-based config
✅ **Better Debugging** - Structured logging
✅ **CI/CD** - Automated quality checks
✅ **Documentation** - Comprehensive guides
✅ **Maintainability** - Clean, modular code
✅ **Error Handling** - Proper validation and messages

## Timeline

Estimated migration time based on project size:

- **Small project** (< 1000 LOC): 30-60 minutes
- **Medium project** (1000-5000 LOC): 2-4 hours
- **Large project** (> 5000 LOC): 1-2 days

This project: **~15 minutes** (already done! ✅)

## Next Steps After Migration

1. **Add pre-commit hooks** for automated checks
2. **Set up CI/CD** in your repository
3. **Write additional tests** for your custom code
4. **Add integration tests** for end-to-end flows
5. **Configure code coverage** requirements
6. **Set up monitoring** for production

---

Need help? Check the documentation or create an issue!
