
from unittest.mock import patch

from ai_layer.agent import CodeReviewAgent


@patch("ai_layer.agent.review_code")
def test_agent_validates_owasp_findings(mock_review):

    mock_review.return_value = """
    {
        "summary": "Security review completed",
        "issues": [
            {
                "severity": "high",
                "title": "SQL Injection",
                "description": "Unsafe SQL query",
                "suggested_fix": "Use parameterized queries",
                "owasp_category": "A05 - Injection",
                "owasp_description": "Invalid category format"
            }
        ]
    }
    """

    agent = CodeReviewAgent()

    result = agent.review_pull_request({
        "title": "Security test",
        "description": "Test PR",
        "files": [],
    })

    assert result["issues"][0]["owasp_category"] is None
    assert result["issues"][0]["owasp_description"] is None
