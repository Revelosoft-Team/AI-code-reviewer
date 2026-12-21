
from unittest.mock import patch

from ai_layer.review_graph import (
    aggregate_findings,
    create_review_graph,
    run_multi_agent_review,
    verification_node,
)


def test_graph_compiles_successfully():
    graph = create_review_graph()
    assert graph is not None


def test_aggregate_combines_all_agent_findings():
    state = {
        "pr_context": {},
        "security_findings": [
            {
                "title": "SQL Injection",
                "severity": "high",
                "filename": "app.py",
                "line_number": 10,
                "owasp_category": "A05:2025 - Injection",
                "owasp_description": "Untrusted input reaches SQL.",
            }
        ],
        "bug_findings": [
            {"title": "Incorrect calculation", "severity": "medium"}
        ],
        "performance_findings": [
            {"title": "Inefficient loop", "severity": "low"}
        ],
        "quality_findings": [
            {"title": "Code duplication", "severity": "low"}
        ],
        "summary": "",
        "issues": [],
    }

    result = aggregate_findings(state)

    assert len(result["issues"]) == 4
    assert "Security: 1" in result["summary"]
    assert "Bugs: 1" in result["summary"]
    assert "Performance: 1" in result["summary"]
    assert "Code Quality: 1" in result["summary"]


def test_aggregate_removes_cross_agent_duplicates():
    duplicate = {
        "title": "SQL Injection",
        "severity": "high",
        "filename": "app.py",
        "line_number": 10,
        "owasp_category": "A05:2025 - Injection",
        "owasp_description": "Untrusted input reaches SQL.",
    }

    state = {
        "pr_context": {},
        "security_findings": [duplicate],
        "bug_findings": [duplicate],
        "performance_findings": [],
        "quality_findings": [],
        "summary": "",
        "issues": [],
    }

    result = aggregate_findings(state)

    assert len(result["issues"]) == 1


def make_verified_finding(finding):
    return {
        **finding,
        "verification": {
            "status": "verified",
            "verified": True,
            "confidence": 0.99,
            "reason": "Evidence supports the finding.",
        },
    }


def make_rejected_finding(finding):
    return {
        **finding,
        "verification": {
            "status": "rejected",
            "verified": False,
            "confidence": 0.98,
            "reason": "The finding is not supported.",
        },
    }


def make_inconclusive_finding(finding):
    return {
        **finding,
        "verification": {
            "status": "inconclusive",
            "verified": False,
            "confidence": 0.50,
            "reason": "There is insufficient evidence.",
        },
    }


def test_verification_node_classifies_three_outcomes():
    issues = [
        {"title": "Verified issue", "severity": "high"},
        {"title": "Rejected issue", "severity": "medium"},
        {"title": "Inconclusive issue", "severity": "low"},
    ]

    verification_results = [
        make_verified_finding,
        make_rejected_finding,
        make_inconclusive_finding,
    ]

    with patch(
        "ai_layer.review_graph.verify_finding",
        side_effect=[
            verifier(issue)
            for issue, verifier in zip(issues, verification_results)
        ],
    ):
        result = verification_node({
            "pr_context": {"files": []},
            "issues": issues,
        })

    assert len(result["verified_issues"]) == 1
    assert len(result["rejected_issues"]) == 1
    assert len(result["inconclusive_issues"]) == 1

    assert result["verified_issues"][0]["title"] == "Verified issue"
    assert result["rejected_issues"][0]["title"] == "Rejected issue"
    assert result["inconclusive_issues"][0]["title"] == "Inconclusive issue"

    # Only verified findings should reach downstream publishing.
    assert result["issues"] == result["verified_issues"]

    assert "Verified: 1" in result["verification_summary"]
    assert "Rejected: 1" in result["verification_summary"]
    assert "Inconclusive: 1" in result["verification_summary"]


def test_verification_node_supports_legacy_boolean_response():
    issue = {"title": "Legacy verified issue", "severity": "high"}

    def mock_verify(finding, pr_context):
        return {
            **finding,
            "verification": {
                "verified": True,
                "confidence": 0.99,
                "reason": "Legacy verification response.",
            },
        }

    with patch(
        "ai_layer.review_graph.verify_finding",
        side_effect=mock_verify,
    ):
        result = verification_node({
            "pr_context": {},
            "issues": [issue],
        })

    assert len(result["verified_issues"]) == 1
    assert len(result["rejected_issues"]) == 0
    assert len(result["inconclusive_issues"]) == 0


def test_multi_agent_review_returns_combined_results():
    security = {
        "security_findings": [
            {"title": "Security issue", "severity": "high"}
        ]
    }

    bugs = {
        "bug_findings": [
            {"title": "Runtime bug", "severity": "medium"}
        ]
    }

    performance = {
        "performance_findings": [
            {"title": "Slow operation", "severity": "low"}
        ]
    }

    quality = {
        "quality_findings": [
            {"title": "Code duplication", "severity": "low"}
        ]
    }

    def mock_verify_finding(finding, pr_context):
        return make_verified_finding(finding)

    with (
        patch(
            "ai_layer.review_graph.security_review_agent",
            return_value=security,
        ),
        patch(
            "ai_layer.review_graph.bug_detection_agent",
            return_value=bugs,
        ),
        patch(
            "ai_layer.review_graph.performance_review_agent",
            return_value=performance,
        ),
        patch(
            "ai_layer.review_graph.code_quality_agent",
            return_value=quality,
        ),
        patch(
            "ai_layer.review_graph.verify_finding",
            side_effect=mock_verify_finding,
        ),
    ):
        result = run_multi_agent_review({
            "title": "Test PR",
            "description": "Testing LangGraph",
            "files": [],
        })

    assert result["status"] == "completed"
    assert len(result["issues"]) == 4
    assert len(result["verified_issues"]) == 4
    assert len(result["rejected_issues"]) == 0
    assert len(result["inconclusive_issues"]) == 0

    assert "Multi-agent code review completed" in result["summary"]
    assert "Verified: 4" in result["verification_summary"]
