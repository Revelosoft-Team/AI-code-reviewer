
from unittest.mock import patch

from ai_layer.agents import (
    security_review_agent,
    bug_detection_agent,
)


def test_security_agent_returns_findings():
    mock_result = {
        "summary": "Security review completed",
        "issues": [
            {
                "title": "SQL Injection",
                "severity": "high",
            }
        ],
    }

    with patch(
        "ai_layer.agents.run_specialized_agent",
        return_value=mock_result,
    ):
        result = security_review_agent({
            "pr_context": {
                "title": "Test PR",
                "description": "Testing",
                "files": [],
            }
        })

    assert len(result["security_findings"]) == 1
    assert result["security_findings"][0]["title"] == "SQL Injection"


def test_bug_agent_returns_findings():
    mock_result = {
        "summary": "Bug review completed",
        "issues": [
            {
                "title": "Incorrect calculation",
                "severity": "medium",
            }
        ],
    }

    with patch(
        "ai_layer.agents.run_specialized_agent",
        return_value=mock_result,
    ):
        result = bug_detection_agent({
            "pr_context": {
                "title": "Test PR",
                "description": "Testing",
                "files": [],
            }
        })

    assert len(result["bug_findings"]) == 1
    assert result["bug_findings"][0]["title"] == "Incorrect calculation"


def test_performance_agent_returns_findings():
    from ai_layer.agents import performance_review_agent

    mock_result = {
        "summary": "Performance review completed",
        "issues": [
            {
                "title": "Inefficient loop",
                "severity": "medium",
            }
        ],
    }

    with patch(
        "ai_layer.agents.run_specialized_agent",
        return_value=mock_result,
    ):
        result = performance_review_agent({
            "pr_context": {
                "title": "Test PR",
                "description": "Testing",
                "files": [],
            }
        })

    assert len(result["performance_findings"]) == 1
    assert result["performance_findings"][0]["title"] == "Inefficient loop"


def test_code_quality_agent_returns_findings():
    from ai_layer.agents import code_quality_agent

    mock_result = {
        "summary": "Code quality review completed",
        "issues": [
            {
                "title": "Code duplication",
                "severity": "low",
            }
        ],
    }

    with patch(
        "ai_layer.agents.run_specialized_agent",
        return_value=mock_result,
    ):
        result = code_quality_agent({
            "pr_context": {
                "title": "Test PR",
                "description": "Testing",
                "files": [],
            }
        })

    assert len(result["quality_findings"]) == 1
    assert result["quality_findings"][0]["title"] == "Code duplication"
