
from unittest.mock import patch, MagicMock, AsyncMock

import pytest

from backend.services.review_service import ReviewService


@pytest.mark.asyncio
async def test_review_service_uses_langgraph_and_completes_workflow():

    service = ReviewService()

    pr_context = {
        "title": "Test PR",
        "description": "Testing LangGraph integration",
        "head_sha": "test-commit-123",
        "files": [],
    }

    ai_result = {
        "status": "completed",
        "summary": "Multi-agent review completed.",
        "issues": [
            {
                "severity": "high",
                "title": "Test security finding",
                "description": "Example security issue.",
                "suggested_fix": "Apply the recommended fix.",
                "filename": "app.py",
                "line_number": 10,
                "owasp_category": None,
                "owasp_description": None,
            }
        ],
    }

    service.github_service.get_review_context = MagicMock(
        return_value=pr_context
    )

    service.inline_service.build_inline_comments = MagicMock(
        return_value=[]
    )

    service.github_service.post_review_comment = MagicMock(
        return_value={
            "html_url": "https://github.com/example/review/1"
        }
    )

    service.email_service.send_review_email = MagicMock()

    with (
        patch(
            "backend.services.review_service.has_commit_been_reviewed",
            new_callable=AsyncMock,
            return_value=False,
        ),
        patch(
            "backend.services.review_service.run_multi_agent_review",
            return_value=ai_result,
        ) as mock_graph,
        patch(
            "backend.services.review_service.save_review_findings",
            new_callable=AsyncMock,
        ) as mock_save_findings,
        patch(
            "backend.services.review_service.save_reviewed_commit",
            new_callable=AsyncMock,
        ) as mock_save_commit,
    ):

        result = await service.review_pull_request(
            owner="example",
            repo="test-repository",
            pr_number=1,
        )

    mock_graph.assert_called_once_with(pr_context)

    mock_save_findings.assert_awaited_once()

    mock_save_commit.assert_awaited_once()

    service.github_service.post_review_comment.assert_called_once()

    assert result["status"] == "completed"
    assert len(result["issues"]) == 1
    assert result["summary"] == "Multi-agent review completed."
