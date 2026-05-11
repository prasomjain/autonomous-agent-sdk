"""Validation script to verify all improvements."""

import sys
from pathlib import Path


def validate_syntax():
    """Validate Python syntax of all modules."""
    print("=" * 60)
    print("VALIDATING PYTHON SYNTAX")
    print("=" * 60)

    files_to_check = ["utils.py", "config.py", "agent.py"]
    all_valid = True

    for file in files_to_check:
        try:
            with open(file) as f:
                compile(f.read(), file, "exec")
            print(f"✓ {file}: Syntax OK")
        except SyntaxError as e:
            print(f"✗ {file}: Syntax Error - {e}")
            all_valid = False

    return all_valid


def validate_imports():
    """Validate that all modules can be imported."""
    print("\n" + "=" * 60)
    print("VALIDATING IMPORTS")
    print("=" * 60)

    modules = ["utils", "config"]
    all_valid = True

    for module in modules:
        try:
            __import__(module)
            print(f"✓ {module}: Import OK")
        except Exception as e:
            print(f"✗ {module}: Import Error - {e}")
            all_valid = False

    return all_valid


def validate_utils_functions():
    """Validate utils functions work correctly."""
    print("\n" + "=" * 60)
    print("VALIDATING UTILS FUNCTIONS")
    print("=" * 60)

    try:
        from utils import calculate_average, get_user_name

        # Test calculate_average
        assert calculate_average([1.0, 2.0, 3.0]) == 2.0
        print("✓ calculate_average: Basic test passed")

        assert calculate_average([]) == 0.0
        print("✓ calculate_average: Empty list test passed")

        try:
            calculate_average((1, 2, 3))
            print("✗ calculate_average: Should raise TypeError for tuple")
            return False
        except TypeError:
            print("✓ calculate_average: TypeError validation works")

        # Test get_user_name
        assert get_user_name({"name": "alice"}) == "ALICE"
        print("✓ get_user_name: Basic test passed")

        assert get_user_name(None) == ""
        print("✓ get_user_name: None test passed")

        assert get_user_name({"email": "test@test.com"}) == ""
        print("✓ get_user_name: Missing name test passed")

        try:
            get_user_name({"name": 123})
            print("✗ get_user_name: Should raise TypeError for non-string")
            return False
        except TypeError:
            print("✓ get_user_name: TypeError validation works")

        return True

    except Exception as e:
        print(f"✗ Error during utils validation: {e}")
        return False


def validate_config():
    """Validate config module."""
    print("\n" + "=" * 60)
    print("VALIDATING CONFIG MODULE")
    print("=" * 60)

    try:
        from config import Config

        cfg = Config()
        print(f"✓ Config created successfully")
        print(f"  - Model: {cfg.model}")
        print(f"  - Workspace: {cfg.workspace_path}")
        print(f"  - Allowed tools: {len(cfg.allowed_tools)} tools")

        # Test to_dict
        cfg_dict = cfg.to_dict()
        assert isinstance(cfg_dict, dict)
        print("✓ Config to_dict works")

        # Test _parse_list_env
        result = cfg._parse_list_env("NONEXISTENT", ["default"])
        assert result == ["default"]
        print("✓ Config _parse_list_env works")

        return True

    except Exception as e:
        print(f"✗ Error during config validation: {e}")
        import traceback
        traceback.print_exc()
        return False


def validate_file_structure():
    """Validate project file structure."""
    print("\n" + "=" * 60)
    print("VALIDATING FILE STRUCTURE")
    print("=" * 60)

    required_files = [
        "utils.py",
        "config.py",
        "agent.py",
        "test_utils.py",
        "test_config.py",
        "pyproject.toml",
        ".gitignore",
        ".env.example",
        "PROJECT_README.md",
    ]

    all_exist = True
    for file in required_files:
        if Path(file).exists():
            print(f"✓ {file}: Exists")
        else:
            print(f"✗ {file}: Missing")
            all_exist = False

    return all_exist


def main():
    """Run all validations."""
    print("\n" + "=" * 60)
    print("IMPROVEMENT VALIDATION SUITE")
    print("=" * 60)

    results = {
        "Syntax": validate_syntax(),
        "Imports": validate_imports(),
        "Utils Functions": validate_utils_functions(),
        "Config": validate_config(),
        "File Structure": validate_file_structure(),
    }

    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)

    all_passed = all(results.values())

    for name, passed in results.items():
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{name:20s}: {status}")

    print("\n" + "=" * 60)
    if all_passed:
        print("✓ ALL VALIDATIONS PASSED!")
        print("=" * 60)
        return 0
    else:
        print("✗ SOME VALIDATIONS FAILED")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
