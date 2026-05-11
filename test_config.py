"""Test suite for config module."""

import os
from pathlib import Path
from unittest.mock import patch

import pytest

from config import Config


class TestConfig:
    """Tests for Config class."""

    def test_config_defaults(self):
        """Test default configuration values."""
        with patch.dict(os.environ, {}, clear=True):
            cfg = Config()
            assert cfg.model == "claude-sonnet"
            assert cfg.permission_mode == "acceptEdits"
            assert "Glob" in cfg.allowed_tools
            assert "Edit" in cfg.allowed_tools

    def test_config_from_environment(self):
        """Test configuration from environment variables."""
        env = {
            "ANTHROPIC_API_KEY": "test-key",
            "ANTHROPIC_BASE_URL": "http://test.com",
            "CLAUDE_MODEL": "claude-opus",
            "PERMISSION_MODE": "requireApproval",
            "ALLOWED_TOOLS": "Read,Write,Bash",
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = Config()
            assert cfg.anthropic_api_key == "test-key"
            assert cfg.anthropic_base_url == "http://test.com"
            assert cfg.model == "claude-opus"
            assert cfg.permission_mode == "requireApproval"
            assert cfg.allowed_tools == ["Read", "Write", "Bash"]

    def test_config_workspace_path_default(self):
        """Test workspace path defaults to project root."""
        with patch.dict(os.environ, {}, clear=True):
            cfg = Config()
            assert Path(cfg.workspace_path).exists()

    def test_config_feature_flags(self):
        """Test feature flag configuration."""
        env = {
            "CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS": "1",
            "CLAUDE_CODE_DISABLE_ADAPTIVE_THINKING": "1",
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = Config()
            assert cfg.disable_experimental_betas is True
            assert cfg.disable_adaptive_thinking is True

    def test_config_feature_flags_false(self):
        """Test feature flags default to False."""
        with patch.dict(os.environ, {}, clear=True):
            cfg = Config()
            assert cfg.disable_experimental_betas is False
            assert cfg.disable_adaptive_thinking is False

    def test_config_validate_missing_api_key(self):
        """Test validation fails without API key."""
        with patch.dict(os.environ, {}, clear=True):
            cfg = Config()
            with pytest.raises(ValueError, match="ANTHROPIC_API_KEY"):
                cfg.validate()

    def test_config_validate_invalid_workspace(self):
        """Test validation fails with invalid workspace path."""
        env = {
            "ANTHROPIC_API_KEY": "test-key",
            "WORKSPACE_PATH": "/nonexistent/path",
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = Config()
            with pytest.raises(ValueError, match="Workspace path does not exist"):
                cfg.validate()

    def test_config_validate_success(self):
        """Test successful validation."""
        env = {
            "ANTHROPIC_API_KEY": "test-key",
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = Config()
            cfg.validate()  # Should not raise

    def test_config_to_dict(self):
        """Test configuration serialization to dict."""
        env = {
            "ANTHROPIC_API_KEY": "test-key",
            "CLAUDE_MODEL": "claude-haiku",
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = Config()
            result = cfg.to_dict()
            assert isinstance(result, dict)
            assert result["model"] == "claude-haiku"
            assert "anthropic_api_key" not in result  # Should not expose API key

    def test_parse_list_env_empty(self):
        """Test parsing empty list environment variable."""
        with patch.dict(os.environ, {}, clear=True):
            cfg = Config()
            result = cfg._parse_list_env("NONEXISTENT", ["default"])
            assert result == ["default"]

    def test_parse_list_env_single_value(self):
        """Test parsing single value list."""
        with patch.dict(os.environ, {"TEST_LIST": "value1"}, clear=True):
            cfg = Config()
            result = cfg._parse_list_env("TEST_LIST", [])
            assert result == ["value1"]

    def test_parse_list_env_multiple_values(self):
        """Test parsing multiple values with spaces."""
        with patch.dict(os.environ, {"TEST_LIST": "val1, val2 , val3"}, clear=True):
            cfg = Config()
            result = cfg._parse_list_env("TEST_LIST", [])
            assert result == ["val1", "val2", "val3"]
