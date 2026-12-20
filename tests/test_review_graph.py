
from unittest.mock import patch

from ai_layer.review_graph import (
    aggregate_findings,
    create_review_graph,
    run_multi_agent_review,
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
            {
                "title": "Incorrect calculation",
                "severity": "medium",
            }
        ],
        "performance_findings": [
            {
                "title": "Inefficient loop",
                "severity": "low",
            }
        ],
        "quality_findings": [
            {
                "title": "Code duplication",
                "severity": "low",
            }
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

    with (
        patch("ai_layer.review_graph.security_review_agent", return_value=security),
        patch("ai_layer.review_graph.bug_detection_agent", return_value=bugs),
        patch("ai_layer.review_graph.performance_review_agent", return_value=performance),
        patch("ai_layer.review_graph.code_quality_agent", return_value=quality),
    ):
        result = run_multi_agent_review({
            "title": "Test PR",
            "description": "Testing LangGraph",
            "files": [],
        })

    assert result["status"] == "completed"
    assert len(result["issues"]) == 4
    assert "Multi-agent code review completed" in result["summary"]
