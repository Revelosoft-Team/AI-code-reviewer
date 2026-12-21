
from unittest.mock import MagicMock, patch

import pytest

from backend.services.review_service import ReviewService


def test_review_service_initializes_dependencies():
    service = ReviewService()

    assert service.github_service is not None
    assert service.inline_service is not None
    assert service.email_service is not None


@pytest.mark.asyncio
async def test_review_pull_request_rejects_invalid_github_context():
    service = ReviewService()

    service.github_service.get_review_context = MagicMock(
        return_value=None
    )

    with pytest.raises(ValueError, match="Invalid GitHub PR context"):
        await service.review_pull_request(
            owner="test-owner",
            repo="test-repo",
            pr_number=1,
        )


@pytest.mark.asyncio
@patch("backend.services.review_service.run_multi_agent_review")
async def test_review_pull_request_rejects_invalid_ai_response(mock_ai_review):
    service = ReviewService()

    service.github_service.get_review_context = MagicMock(
        return_value={
            "head_sha": "abc123",
            "title": "Test PR",
            "files": [],
        }
    )

    mock_ai_review.return_value = None

    with patch(
        "backend.services.review_service.has_commit_been_reviewed",
        return_value=False,
    ):
        with pytest.raises(ValueError, match="Invalid AI review response"):
            await service.review_pull_request(
                owner="test-owner",
                repo="test-repo",
                pr_number=1,
            )


@pytest.mark.asyncio
@patch("backend.services.review_service.run_multi_agent_review")
async def test_review_pull_request_rejects_invalid_issue_collections(
    mock_ai_review,
):
    service = ReviewService()

    service.github_service.get_review_context = MagicMock(
        return_value={
            "head_sha": "abc123",
            "title": "Test PR",
            "files": [],
        }
    )

    mock_ai_review.return_value = {
        "verified_issues": "invalid",
        "rejected_issues": [],
        "inconclusive_issues": [],
    }

    with patch(
        "backend.services.review_service.has_commit_been_reviewed",
        return_value=False,
    ):
        with pytest.raises(
            ValueError,
            match="Invalid AI issue collections",
        ):
            await service.review_pull_request(
                owner="test-owner",
                repo="test-repo",
                pr_number=1,
            )

@pytest.mark.asyncio
async def test_review_pull_request_rejects_invalid_changed_files():
    service = ReviewService()

    service.github_service.get_review_context = MagicMock(
        return_value={
            "head_sha": "abc123",
            "title": "Test PR",
            "files": ["invalid-file-entry"],
        }
    )

    with pytest.raises(ValueError, match="Invalid GitHub PR context"):
        await service.review_pull_request(
            owner="test-owner",
            repo="test-repo",
            pr_number=1,
        )

@pytest.mark.asyncio
@patch("backend.services.review_service.run_multi_agent_review")
async def test_review_pull_request_rejects_invalid_finding_entries(
    mock_ai_review,
):
    service = ReviewService()

    service.github_service.get_review_context = MagicMock(
        return_value={
            "head_sha": "abc123",
            "title": "Test PR",
            "files": [],
        }
    )

    mock_ai_review.return_value = {
        "verified_issues": ["invalid finding"],
        "rejected_issues": [],
        "inconclusive_issues": [],
    }

    with patch(
        "backend.services.review_service.has_commit_been_reviewed",
        return_value=False,
    ):
        with pytest.raises(
            ValueError,
            match="Invalid AI finding entries",
        ):
            await service.review_pull_request(
                owner="test-owner",
                repo="test-repo",
                pr_number=1,
            )


