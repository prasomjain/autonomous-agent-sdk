"""Tests for utils.py module."""

import pytest

from utils import calculate_average, get_user_name


class TestCalculateAverage:
    """Test suite for calculate_average function."""

    def test_calculate_average_normal_list(self) -> None:
        """Test average calculation with normal numeric list."""
        result = calculate_average([1.0, 2.0, 3.0, 4.0, 5.0])
        assert result == 3.0

    def test_calculate_average_empty_list(self) -> None:
        """Test average calculation with empty list."""
        result = calculate_average([])
        assert result == 0.0

    def test_calculate_average_single_element(self) -> None:
        """Test average calculation with single element."""
        result = calculate_average([42.0])
        assert result == 42.0

    def test_calculate_average_negative_numbers(self) -> None:
        """Test average calculation with negative numbers."""
        result = calculate_average([-1.0, -2.0, -3.0])
        assert result == -2.0

    def test_calculate_average_mixed_numbers(self) -> None:
        """Test average calculation with mixed positive and negative."""
        result = calculate_average([-10.0, 0.0, 10.0])
        assert result == 0.0

    def test_calculate_average_type_error_not_list(self) -> None:
        """Test that non-list input raises TypeError."""
        with pytest.raises(TypeError, match="Expected list"):
            calculate_average("not a list")  # type: ignore

    def test_calculate_average_type_error_non_numeric(self) -> None:
        """Test that list with non-numeric values raises TypeError."""
        with pytest.raises(TypeError, match="All elements must be numeric"):
            calculate_average([1.0, "two", 3.0])  # type: ignore

    def test_calculate_average_large_numbers(self) -> None:
        """Test average calculation with large numbers."""
        result = calculate_average([1e10, 2e10, 3e10])
        assert result == 2e10


class TestGetUserName:
    """Test suite for get_user_name function."""

    def test_get_user_name_valid_user(self) -> None:
        """Test name extraction from valid user dict."""
        user = {"name": "alice", "email": "alice@example.com"}
        assert get_user_name(user) == "ALICE"

    def test_get_user_name_none_user(self) -> None:
        """Test handling of None user."""
        assert get_user_name(None) == ""

    def test_get_user_name_missing_name_key(self) -> None:
        """Test handling of user dict without name key."""
        user = {"email": "bob@example.com"}
        assert get_user_name(user) == ""

    def test_get_user_name_none_value(self) -> None:
        """Test handling of user dict with None name value."""
        user = {"name": None, "email": "charlie@example.com"}
        assert get_user_name(user) == ""

    def test_get_user_name_empty_string(self) -> None:
        """Test handling of empty string name."""
        user = {"name": ""}
        assert get_user_name(user) == ""

    def test_get_user_name_uppercase_conversion(self) -> None:
        """Test uppercase conversion of mixed case names."""
        user = {"name": "JoHn DoE"}
        assert get_user_name(user) == "JOHN DOE"

    def test_get_user_name_type_error_not_dict(self) -> None:
        """Test that non-dict input raises TypeError."""
        with pytest.raises(TypeError, match="Expected dict or None"):
            get_user_name("not a dict")  # type: ignore

    def test_get_user_name_type_error_non_string_name(self) -> None:
        """Test that non-string name value raises TypeError."""
        with pytest.raises(TypeError, match="Expected name to be str"):
            get_user_name({"name": 123})  # type: ignore

    def test_get_user_name_whitespace_only(self) -> None:
        """Test handling of whitespace-only name."""
        user = {"name": "   "}
        assert get_user_name(user) == "   "

    def test_get_user_name_special_characters(self) -> None:
        """Test handling of names with special characters."""
        user = {"name": "josé"}
        assert get_user_name(user) == "JOSÉ"
