
from ai_layer.validation import validate_findings


def test_removes_exact_duplicate_findings():
    issues = [
        {
            "filename": "app.py",
            "line_number": 10,
            "title": "SQL Injection",
            "severity": "high",
        },
        {
            "filename": "app.py",
            "line_number": 10,
            "title": "SQL Injection",
            "severity": "high",
        },
    ]

    result = validate_findings(issues)

    assert len(result) == 1


def test_preserves_findings_with_different_line_numbers():
    issues = [
        {
            "filename": "app.py",
            "line_number": 10,
            "title": "SQL Injection",
            "severity": "high",
        },
        {
            "filename": "app.py",
            "line_number": 20,
            "title": "SQL Injection",
            "severity": "high",
        },
    ]

    result = validate_findings(issues)

    assert len(result) == 2


def test_preserves_findings_with_different_filenames():
    issues = [
        {
            "filename": "app.py",
            "line_number": 10,
            "title": "SQL Injection",
            "severity": "high",
        },
        {
            "filename": "database.py",
            "line_number": 10,
            "title": "SQL Injection",
            "severity": "high",
        },
    ]

    result = validate_findings(issues)

    assert len(result) == 2


def test_preserves_findings_with_different_titles():
    issues = [
        {
            "filename": "app.py",
            "line_number": 10,
            "title": "SQL Injection",
            "severity": "high",
        },
        {
            "filename": "app.py",
            "line_number": 10,
            "title": "Hardcoded Password",
            "severity": "high",
        },
    ]

    result = validate_findings(issues)

    assert len(result) == 2


def test_preserves_findings_with_different_severities():
    issues = [
        {
            "filename": "app.py",
            "line_number": 10,
            "title": "SQL Injection",
            "severity": "high",
        },
        {
            "filename": "app.py",
            "line_number": 10,
            "title": "SQL Injection",
            "severity": "critical",
        },
    ]

    result = validate_findings(issues)

    assert len(result) == 2


def test_duplicate_detection_ignores_title_case():
    issues = [
        {
            "filename": "app.py",
            "line_number": 10,
            "title": "SQL Injection",
            "severity": "high",
        },
        {
            "filename": "app.py",
            "line_number": 10,
            "title": "sql injection",
            "severity": "HIGH",
        },
    ]

    result = validate_findings(issues)

    assert len(result) == 1
