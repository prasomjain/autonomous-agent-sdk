"""Tests for config.py module."""

import os
from pathlib import Path
from unittest.mock import patch

import pytest

from config import AgentConfig, load_config


class TestAgentConfig:
    """Test suite for AgentConfig dataclass."""

    def test_default_initialization(self, tmp_path: Path) -> None:
        """Test AgentConfig with default values."""
        config = AgentConfig(root_dir=tmp_path)

        assert config.model == "claude-sonnet"
        assert config.thinking_enabled is False
        assert config.permission_mode == "acceptEdits"
        assert config.allowed_tools == ["Read", "Edit", "Glob", "Bash", "LS"]
        assert config.root_dir == tmp_path
        assert config.logs_dir == tmp_path / "logs"
        assert config.notes_data_dir == tmp_path / "notes_data"

    def test_directories_created_on_init(self, tmp_path: Path) -> None:
        """Test that directories are created during initialization."""
        config = AgentConfig(root_dir=tmp_path)

        assert config.logs_dir is not None
        assert config.logs_dir.exists()
        assert config.notes_data_dir is not None
        assert config.notes_data_dir.exists()

    def test_custom_paths(self, tmp_path: Path) -> None:
        """Test AgentConfig with custom directory paths."""
        custom_logs = tmp_path / "custom_logs"
        custom_notes = tmp_path / "custom_notes"

        config = AgentConfig(
            root_dir=tmp_path,
            logs_dir=custom_logs,
            notes_data_dir=custom_notes,
        )

        assert config.logs_dir == custom_logs
        assert config.notes_data_dir == custom_notes
        assert custom_logs.exists()
        assert custom_notes.exists()

    def test_custom_model(self, tmp_path: Path) -> None:
        """Test AgentConfig with custom model."""
        config = AgentConfig(root_dir=tmp_path, model="claude-opus")
        assert config.model == "claude-opus"

    def test_thinking_enabled(self, tmp_path: Path) -> None:
        """Test AgentConfig with thinking enabled."""
        config = AgentConfig(root_dir=tmp_path, thinking_enabled=True)
        assert config.thinking_enabled is True

    def test_get_mcp_server_config(self, tmp_path: Path) -> None:
        """Test MCP server configuration generation."""
        config = AgentConfig(root_dir=tmp_path)
        mcp_config = config.get_mcp_server_config()

        assert "filesystem" in mcp_config
        assert "notes" in mcp_config

        # Check filesystem server config
        fs_config = mcp_config["filesystem"]
        assert fs_config["type"] == "stdio"
        assert fs_config["command"] == "npx"
        assert str(tmp_path) in fs_config["args"]

        # Check notes server config
        notes_config = mcp_config["notes"]
        assert notes_config["type"] == "stdio"
        assert notes_config["command"] == "python"

    def test_validate_success(self, tmp_path: Path) -> None:
        """Test validation with valid configuration."""
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}):
            config = AgentConfig(root_dir=tmp_path)
            issues = config.validate()
            assert issues == []

    def test_validate_missing_api_key(self, tmp_path: Path) -> None:
        """Test validation fails when API key is missing."""
        with patch.dict(os.environ, {}, clear=True):
            config = AgentConfig(root_dir=tmp_path)
            issues = config.validate()
            assert any("ANTHROPIC_API_KEY" in issue for issue in issues)

    def test_validate_empty_model(self, tmp_path: Path) -> None:
        """Test validation fails with empty model."""
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}):
            config = AgentConfig(root_dir=tmp_path, model="")
            issues = config.validate()
            assert any("Model identifier" in issue for issue in issues)

    def test_validate_invalid_permission_mode(self, tmp_path: Path) -> None:
        """Test validation fails with invalid permission mode."""
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}):
            config = AgentConfig(root_dir=tmp_path, permission_mode="invalid")
            issues = config.validate()
            assert any("Invalid permission_mode" in issue for issue in issues)

    def test_validate_nonexistent_root_dir(self, tmp_path: Path) -> None:
        """Test validation fails with non-existent root directory."""
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}):
            # Create config with valid temp path first
            config = AgentConfig(root_dir=tmp_path)

            # Then set root_dir to non-existent path for validation
            fake_dir = tmp_path / "nonexistent_subdir"
            config.root_dir = fake_dir

            issues = config.validate()
            assert any("Root directory does not exist" in issue for issue in issues)


class TestLoadConfig:
    """Test suite for load_config function."""

    def test_load_config_success(self, tmp_path: Path) -> None:
        """Test successful config loading."""
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}):
            config = load_config(root_dir=tmp_path)
            assert isinstance(config, AgentConfig)
            assert config.root_dir == tmp_path

    def test_load_config_validation_failure(self, tmp_path: Path) -> None:
        """Test config loading fails with invalid configuration."""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="Configuration validation failed"):
                load_config(root_dir=tmp_path)

    def test_load_config_default_root_dir(self) -> None:
        """Test config loading with default root directory."""
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}):
            config = load_config()
            assert config.root_dir.exists()
