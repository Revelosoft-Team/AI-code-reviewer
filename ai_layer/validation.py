
"""Validation utilities for AI-generated code review findings."""

OWASP_CATEGORIES = {
    "A01:2025 - Broken Access Control",
    "A02:2025 - Security Misconfiguration",
    "A03:2025 - Software Supply Chain Failures",
    "A04:2025 - Cryptographic Failures",
    "A05:2025 - Injection",
    "A06:2025 - Insecure Design",
    "A07:2025 - Authentication Failures",
    "A08:2025 - Software or Data Integrity Failures",
    "A09:2025 - Security Logging and Alerting Failures",
    "A10:2025 - Mishandling of Exceptional Conditions",
}

SEVERITIES = {"critical", "high", "medium", "low"}


def validate_filename(filename) -> str | None:
    """Validate a relative source-code filename."""

    if not isinstance(filename, str):
        return None

    filename = filename.strip()

    if not filename:
        return None

    # Reject absolute paths and directory traversal.
    if filename.startswith(("/", "\\")):
        return None

    if "\x00" in filename:
        return None

    path_parts = filename.replace("\\", "/").split("/")

    if ".." in path_parts:
        return None

    return filename


def validate_line_number(line_number) -> int | None:
    """Accept only positive integer line numbers."""

    if type(line_number) is not int:
        return None

    if line_number <= 0:
        return None

    return line_number


def validate_finding(issue: dict) -> dict:
    """Validate and normalize one AI-generated finding."""

    if not isinstance(issue, dict):
        raise ValueError("Finding must be a dictionary")

    finding = dict(issue)

    # Validate severity
    severity = str(finding.get("severity", "medium")).lower()

    if severity not in SEVERITIES:
        severity = "medium"

    finding["severity"] = severity

    # Validate required text fields
    finding["title"] = str(
        finding.get("title") or "Code issue"
    ).strip()

    finding["description"] = str(
        finding.get("description") or ""
    ).strip()

    finding["suggested_fix"] = str(
        finding.get("suggested_fix") or ""
    ).strip()

    # Validate filename and line number
    finding["filename"] = validate_filename(
        finding.get("filename")
    )

    finding["line_number"] = validate_line_number(
        finding.get("line_number")
    )

    # Validate OWASP classification
    category = finding.get("owasp_category")

    if category is not None:
        category = str(category).strip()

    if category not in OWASP_CATEGORIES:
        finding["owasp_category"] = None
        finding["owasp_description"] = None
    else:
        explanation = finding.get("owasp_description")

        if not isinstance(explanation, str) or not explanation.strip():
            finding["owasp_category"] = None
            finding["owasp_description"] = None
        else:
            finding["owasp_category"] = category
            finding["owasp_description"] = explanation.strip()

    return finding



def validate_findings(issues: list) -> list:
    """Validate findings and remove duplicates."""

    if not isinstance(issues, list):
        raise ValueError("AI issues must be a list")

    validated_issues = [
        validate_finding(issue)
        for issue in issues
    ]

    unique_findings = []
    seen = set()

    for finding in validated_issues:

        duplicate_key = (
            (finding.get("filename") or "").casefold(),
            finding.get("line_number"),
            finding.get("title", "").casefold(),
            finding.get("severity"),
        )

        if duplicate_key in seen:
            continue

        seen.add(duplicate_key)
        unique_findings.append(finding)

    return unique_findings

