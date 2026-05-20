"""Utility functions for data processing and user operations."""



def calculate_average(numbers: list[float]) -> float:
    """
    Calculate the arithmetic mean of a list of numbers.

    Args:
        numbers: A list of numeric values.

    Returns:
        The average of the numbers. Returns 0.0 if the list is empty.

    Raises:
        TypeError: If numbers is not a list or contains non-numeric values.

    Examples:
        >>> calculate_average([1.0, 2.0, 3.0, 4.0, 5.0])
        3.0
        >>> calculate_average([])
        0.0
    """
    if not isinstance(numbers, list):
        raise TypeError(f"Expected list, got {type(numbers).__name__}")

    if not numbers:
        return 0.0

    # Validate all elements are numeric
    try:
        return sum(numbers) / len(numbers)
    except TypeError as e:
        raise TypeError(f"All elements must be numeric: {e}") from e


def get_user_name(user: dict[str, str | None] | None) -> str:
    """
    Extract and format a user's name from a user dictionary.

    Args:
        user: A dictionary containing user information, or None.

    Returns:
        The user's name in uppercase if present, or an empty string if the user
        is None, has no 'name' key, or the name value is None.

    Raises:
        TypeError: If user is not None or dict, or if name is not a string.

    Examples:
        >>> get_user_name({"name": "alice", "email": "alice@example.com"})
        'ALICE'
        >>> get_user_name({"email": "bob@example.com"})
        ''
        >>> get_user_name(None)
        ''
    """
    if user is None:
        return ""

    if not isinstance(user, dict):
        raise TypeError(f"Expected dict or None, got {type(user).__name__}")

    name = user.get("name")
    if name is None:
        return ""

    if not isinstance(name, str):
        raise TypeError(f"Expected name to be str, got {type(name).__name__}")

    return name.upper()

