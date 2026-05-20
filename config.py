"""Configuration management for the Claude agent application."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass
class AgentConfig:
    """
    Configuration for Claude Agent SDK.

    Attributes:
        model: Claude model identifier
        thinking_enabled: Whether to enable extended thinking
        permission_mode: Permission handling strategy
        allowed_tools: List of built-in tools to enable
        root_dir: Project root directory
        logs_dir: Directory for session logs
        notes_data_dir: Directory for persistent notes storage
        api_key: Anthropic API key (loaded from environment)
    """

    model: str = "claude-sonnet"
    thinking_enabled: bool = False
    permission_mode: str = "acceptEdits"
    allowed_tools: list[str] = field(default_factory=lambda: [
        "Read",
        "Edit",
        "Glob",
        "Bash",
        "LS",
    ])
    root_dir: Path = field(default_factory=lambda: Path.cwd())
    logs_dir: Path | None = None
    notes_data_dir: Path | None = None
    api_key: str | None = field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY"))

    def __post_init__(self) -> None:
        """Initialize derived paths and create necessary directories."""
        if self.logs_dir is None:
            self.logs_dir = self.root_dir / "logs"

        if self.notes_data_dir is None:
            self.notes_data_dir = self.root_dir / "notes_data"

        # Ensure directories exist
        self.logs_dir.mkdir(exist_ok=True)
        self.notes_data_dir.mkdir(exist_ok=True)

    def get_mcp_server_config(self) -> dict[str, dict]:
        """
        Generate MCP server configuration dictionary.

        Returns:
            Dictionary mapping server names to their configurations
        """
        return {
            "filesystem": {
                "type": "stdio",
                "command": "npx",
                "args": [
                    "-y",
                    "@modelcontextprotocol/server-filesystem",
                    str(self.root_dir),
                ],
            },
            "notes": {
                "type": "stdio",
                "command": "python",
                "args": [
                    str(self.root_dir / "notes_mcp_server.py"),
                ],
            },
        }

    def validate(self) -> list[str]:
        """
        Validate configuration and return list of issues.

        Returns:
            List of validation error messages (empty if valid)
        """
        issues = []

        if not self.api_key:
            issues.append("ANTHROPIC_API_KEY environment variable not set")

        if not self.model:
            issues.append("Model identifier cannot be empty")

        if self.permission_mode not in ["acceptEdits", "prompt", "reject"]:
            issues.append(f"Invalid permission_mode: {self.permission_mode}")

        if not self.root_dir.exists():
            issues.append(f"Root directory does not exist: {self.root_dir}")

        return issues


def load_config(root_dir: Path | None = None) -> AgentConfig:
    """
    Load configuration with optional root directory override.

    Args:
        root_dir: Optional root directory path

    Returns:
        Configured AgentConfig instance

    Raises:
        ValueError: If configuration is invalid
    """
    if root_dir is None:
        root_dir = Path(__file__).parent.resolve()

    config = AgentConfig(root_dir=root_dir)

    issues = config.validate()
    if issues:
        error_msg = "Configuration validation failed:\n"
        error_msg += "\n".join(f"  - {issue}" for issue in issues)
        raise ValueError(error_msg)

    return config
