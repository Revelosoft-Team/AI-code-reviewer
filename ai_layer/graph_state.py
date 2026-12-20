
"""Shared state for the LangGraph multi-agent code reviewer."""

from typing import TypedDict, Any


class CodeReviewState(TypedDict):
    """Data shared between specialized code review agents."""

    # GitHub Pull Request information
    pr_context: dict[str, Any]

    # Individual agent findings
    security_findings: list[dict[str, Any]]
    bug_findings: list[dict[str, Any]]
    performance_findings: list[dict[str, Any]]
    quality_findings: list[dict[str, Any]]

    # Aggregated findings
    summary: str
    issues: list[dict[str, Any]]

    # Finding verification results
    verified_issues: list[dict[str, Any]]
    rejected_issues: list[dict[str, Any]]
    inconclusive_issues: list[dict[str, Any]]
    verification_summary: str
