
from ai_layer.validation import validate_finding


def test_valid_owasp_category():
    finding = {
        "severity": "high",
        "title": "SQL Injection",
        "description": "Unsafe SQL query",
        "suggested_fix": "Use parameterized queries",
        "owasp_category": "A05:2025 - Injection",
        "owasp_description": "Untrusted input reaches a SQL query.",
    }

    result = validate_finding(finding)

    assert result["owasp_category"] == "A05:2025 - Injection"


def test_invalid_owasp_category():
    finding = {
        "severity": "high",
        "title": "Security issue",
        "owasp_category": "A05 - Injection",
        "owasp_description": "Invalid category format",
    }

    result = validate_finding(finding)

    assert result["owasp_category"] is None
    assert result["owasp_description"] is None


def test_non_security_finding():
    finding = {
        "severity": "medium",
        "title": "Code quality issue",
        "owasp_category": None,
        "owasp_description": None,
    }

    result = validate_finding(finding)

    assert result["owasp_category"] is None


def test_invalid_severity():
    finding = {
        "severity": "urgent",
        "title": "Test issue",
    }

    result = validate_finding(finding)

    assert result["severity"] == "medium"
