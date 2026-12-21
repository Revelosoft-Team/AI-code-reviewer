
from ai_layer.validation import (
    validate_filename,
    validate_line_number,
    validate_finding,
)


def test_valid_filename():
    assert validate_filename("backend/main.py") == "backend/main.py"


def test_empty_filename():
    assert validate_filename("") is None


def test_absolute_filename():
    assert validate_filename("/etc/passwd") is None


def test_directory_traversal_filename():
    assert validate_filename("../secrets.py") is None


def test_valid_line_number():
    assert validate_line_number(25) == 25


def test_zero_line_number():
    assert validate_line_number(0) is None


def test_negative_line_number():
    assert validate_line_number(-5) is None


def test_string_line_number():
    assert validate_line_number("25") is None


def test_boolean_line_number():
    assert validate_line_number(True) is None


def test_finding_location_validation():
    finding = validate_finding({
        "title": "Example issue",
        "filename": "../invalid.py",
        "line_number": -10,
        "severity": "high",
    })

    assert finding["filename"] is None
    assert finding["line_number"] is None
