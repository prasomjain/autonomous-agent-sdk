"""Configuration management for the agent application."""

import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Application configuration with environment variable support."""

    def __init__(self) -> None:
        """Initialize configuration from environment variables."""
        # API Configuration
        self.anthropic_base_url = os.getenv(
            "ANTHROPIC_BASE_URL", "https://api.anthropic.com"
        )
        self.anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")

        # Model Configuration
        self.model = os.getenv("CLAUDE_MODEL", "claude-sonnet")

        # Project paths
        self.project_root = Path(__file__).parent.resolve()
        self.workspace_path = os.getenv(
            "WORKSPACE_PATH", str(self.project_root)
        )

        # Feature flags
        self.disable_experimental_betas = os.getenv(
            "CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS", "0"
        ) == "1"
        self.disable_adaptive_thinking = os.getenv(
            "CLAUDE_CODE_DISABLE_ADAPTIVE_THINKING", "0"
        ) == "1"

        # Tool Configuration
        self.allowed_tools = self._parse_list_env(
            "ALLOWED_TOOLS", ["Glob", "Edit", "Read", "LS"]
        )

        # Permission mode
        self.permission_mode = os.getenv("PERMISSION_MODE", "acceptEdits")

    def _parse_list_env(self, key: str, default: list[str]) -> list[str]:
        """Parse comma-separated environment variable into a list."""
        value = os.getenv(key)
        if value:
            return [item.strip() for item in value.split(",")]
        return default

    def validate(self) -> None:
        """
        Validate required configuration.

        Raises:
            ValueError: If required configuration is missing or invalid.
        """
        if not self.anthropic_api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY environment variable is required"
            )

        if not Path(self.workspace_path).exists():
            raise ValueError(
                f"Workspace path does not exist: {self.workspace_path}"
            )

    def to_dict(self) -> dict[str, Any]:
        """Convert configuration to dictionary."""
        return {
            "anthropic_base_url": self.anthropic_base_url,
            "model": self.model,
            "workspace_path": self.workspace_path,
            "allowed_tools": self.allowed_tools,
            "permission_mode": self.permission_mode,
            "disable_experimental_betas": self.disable_experimental_betas,
            "disable_adaptive_thinking": self.disable_adaptive_thinking,
        }


# Global config instance
config = Config()
