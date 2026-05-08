# Utils Module Documentation

This document describes the utility functions available in `utils.py`.

## Functions

### `calculate_average(numbers: List[float]) -> float`

Calculate the arithmetic mean of a list of numbers.

**Parameters:**
- `numbers` (List[float]): A list of numeric values.

**Returns:**
- `float`: The average of the numbers. Returns `0.0` if the list is empty.

**Example:**
```python
from utils import calculate_average

result = calculate_average([1.0, 2.0, 3.0, 4.0, 5.0])
print(result)  # Output: 3.0

empty_result = calculate_average([])
print(empty_result)  # Output: 0.0
```

---

### `get_user_name(user: Optional[Dict[str, Optional[str]]]) -> str`

Extract and format a user's name from a user dictionary.

**Parameters:**
- `user` (Optional[Dict[str, Optional[str]]]): A dictionary containing user information, or `None`.

**Returns:**
- `str`: The user's name in uppercase if present, or an empty string if the user is `None`, has no `'name'` key, or the name value is `None`.

**Example:**
```python
from utils import get_user_name

user = {"name": "alice", "email": "alice@example.com"}
print(get_user_name(user))  # Output: "ALICE"

user_without_name = {"email": "bob@example.com"}
print(get_user_name(user_without_name))  # Output: ""

print(get_user_name(None))  # Output: ""
```