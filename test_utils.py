"""Test suite for utils module."""

import pytest

from utils import calculate_average, get_user_name


class TestCalculateAverage:
    """Tests for calculate_average function."""

    def test_calculate_average_basic(self):
        """Test basic average calculation."""
        result = calculate_average([1.0, 2.0, 3.0, 4.0, 5.0])
        assert result == 3.0

    def test_calculate_average_single_element(self):
        """Test average with single element."""
        result = calculate_average([42.0])
        assert result == 42.0

    def test_calculate_average_empty_list(self):
        """Test average with empty list."""
        result = calculate_average([])
        assert result == 0.0

    def test_calculate_average_negative_numbers(self):
        """Test average with negative numbers."""
        result = calculate_average([-1.0, -2.0, -3.0])
        assert result == -2.0

    def test_calculate_average_mixed_numbers(self):
        """Test average with mixed positive and negative numbers."""
        result = calculate_average([-10.0, 0.0, 10.0])
        assert result == 0.0

    def test_calculate_average_float_precision(self):
        """Test average with float precision."""
        result = calculate_average([1.5, 2.5, 3.5])
        assert result == pytest.approx(2.5)

    def test_calculate_average_not_list_raises_error(self):
        """Test that non-list input raises TypeError."""
        with pytest.raises(TypeError, match="Expected list"):
            calculate_average((1.0, 2.0, 3.0))  # tuple instead of list

    def test_calculate_average_non_numeric_raises_error(self):
        """Test that non-numeric elements raise TypeError."""
        with pytest.raises(TypeError, match="All elements must be numeric"):
            calculate_average([1.0, 2.0, "three"])

    def test_calculate_average_none_in_list_raises_error(self):
        """Test that None in list raises TypeError."""
        with pytest.raises(TypeError, match="All elements must be numeric"):
            calculate_average([1.0, None, 3.0])


class TestGetUserName:
    """Tests for get_user_name function."""

    def test_get_user_name_basic(self):
        """Test basic user name extraction."""
        user = {"name": "alice", "email": "alice@example.com"}
        result = get_user_name(user)
        assert result == "ALICE"

    def test_get_user_name_uppercase_input(self):
        """Test with already uppercase name."""
        user = {"name": "ALICE"}
        result = get_user_name(user)
        assert result == "ALICE"

    def test_get_user_name_mixed_case(self):
        """Test with mixed case name."""
        user = {"name": "AlIcE"}
        result = get_user_name(user)
        assert result == "ALICE"

    def test_get_user_name_with_spaces(self):
        """Test name with spaces."""
        user = {"name": "alice smith"}
        result = get_user_name(user)
        assert result == "ALICE SMITH"

    def test_get_user_name_none_user(self):
        """Test with None user."""
        result = get_user_name(None)
        assert result == ""

    def test_get_user_name_missing_name_key(self):
        """Test with missing name key."""
        user = {"email": "bob@example.com"}
        result = get_user_name(user)
        assert result == ""

    def test_get_user_name_none_value(self):
        """Test with None as name value."""
        user = {"name": None, "email": "bob@example.com"}
        result = get_user_name(user)
        assert result == ""

    def test_get_user_name_empty_string(self):
        """Test with empty string as name."""
        user = {"name": ""}
        result = get_user_name(user)
        assert result == ""

    def test_get_user_name_not_dict_raises_error(self):
        """Test that non-dict input raises TypeError."""
        with pytest.raises(TypeError, match="Expected dict or None"):
            get_user_name("not a dict")

    def test_get_user_name_not_string_raises_error(self):
        """Test that non-string name value raises TypeError."""
        with pytest.raises(TypeError, match="Expected name to be str"):
            get_user_name({"name": 123})

    def test_get_user_name_list_raises_error(self):
        """Test that list as name raises TypeError."""
        with pytest.raises(TypeError, match="Expected name to be str"):
            get_user_name({"name": ["alice"]})
