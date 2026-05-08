def calculate_average(numbers):
    if not numbers:
        return 0
    total = 0
    for num in numbers:
        if not isinstance(num, (int, float)):
            raise TypeError(f"Expected numeric value, got {type(num).__name__}")
        total += num
    return total / len(numbers)


def get_user_name(user):
    if user is None:
        return ""
    name = user.get("name")
    if name is None:
        return ""
    return name.upper()

def divide(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b