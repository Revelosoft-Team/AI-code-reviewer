
from ai_layer.validation import validate_findings
from sqlalchemy import select

from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from database.models import WebhookDelivery

from database.database import AsyncSessionLocal
from database.models import (
    ReviewedCommit,
    ReviewFinding,
    FindingVerification,
    FindingStatusHistory,
)


async def has_commit_been_reviewed(repository, pr_number, commit_sha):
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(ReviewedCommit).where(
                ReviewedCommit.repository == repository,
                ReviewedCommit.pr_number == pr_number,
                ReviewedCommit.commit_sha == commit_sha,
            )
        )
        return result.scalar_one_or_none() is not None


async def save_reviewed_commit(repository, pr_number, commit_sha):
    async with AsyncSessionLocal() as session:
        reviewed_commit = ReviewedCommit(
            repository=repository,
            pr_number=pr_number,
            commit_sha=commit_sha,
        )
        session.add(reviewed_commit)
        await session.commit()


async def save_review_findings(
    repository,
    pr_number,
    commit_sha,
    issues,
):
    """Save verified findings that are actionable in GitHub."""

    validated_issues = validate_findings(issues)

    async with AsyncSessionLocal() as session:
        for issue in validated_issues:
            finding = ReviewFinding(
                repository=repository,
                pr_number=pr_number,
                commit_sha=commit_sha,
                severity=issue["severity"],
                title=issue["title"],
                description=issue["description"],
                suggested_fix=issue["suggested_fix"],
                filename=issue.get("filename"),
                line_number=issue.get("line_number"),
                owasp_category=issue.get("owasp_category"),
                owasp_description=issue.get("owasp_description"),
            )

            session.add(finding)

        await session.commit()


async def save_finding_verifications(
    repository,
    pr_number,
    commit_sha,
    verification_results,
):
    """Save verified, rejected, and inconclusive AI decisions."""

    async with AsyncSessionLocal() as session:
        for issue in verification_results:
            verification = issue.get("verification", {})

            status = verification.get("status")

            # Backward compatibility with older verification responses.
            if status not in {"verified", "rejected", "inconclusive"}:
                status = (
                    "verified"
                    if verification.get("verified") is True
                    else "rejected"
                )

            confidence = verification.get("confidence", 0.0)

            if (
                type(confidence) not in (int, float)
                or not 0 <= confidence <= 1
            ):
                raise ValueError(
                    "Invalid verification confidence for finding: "
                    f"{issue.get('title', 'Unknown')}"
                )

            reason = verification.get("reason")

            if not isinstance(reason, str) or not reason.strip():
                raise ValueError(
                    "Missing verification reason for finding: "
                    f"{issue.get('title', 'Unknown')}"
                )

            record = FindingVerification(
                repository=repository,
                pr_number=pr_number,
                commit_sha=commit_sha,
                finding_title=issue.get("title", "Untitled finding"),
                severity=issue.get("severity"),
                filename=issue.get("filename"),
                line_number=issue.get("line_number"),
                verification_status=status,
                verification_confidence=float(confidence),
                verification_reason=reason.strip(),
            )

            session.add(record)

        await session.commit()


async def record_finding_status_change(
    finding_id,
    old_status,
    new_status,
):
    async with AsyncSessionLocal() as session:
        session.add(
            FindingStatusHistory(
                finding_id=finding_id,
                old_status=old_status,
                new_status=new_status,
            )
        )
        await session.commit()


async def register_webhook_delivery(
    delivery_id,
    event_type,
    repository=None,
):
    """Atomically register a webhook delivery.

    Returns True for a new delivery and False for a duplicate.
    """

    async with AsyncSessionLocal() as session:
        statement = (
            sqlite_insert(WebhookDelivery)
            .values(
                delivery_id=delivery_id,
                event_type=event_type,
                repository=repository,
                status="received",
            )
            .on_conflict_do_nothing(
                index_elements=["delivery_id"]
            )
        )

        result = await session.execute(statement)
        await session.commit()

        return result.rowcount == 1


async def update_webhook_delivery_status(
    delivery_id,
    status,
):
    """Update the processing status of a webhook delivery."""

    allowed_statuses = {
        "processing",
        "completed",
        "failed",
    }

    if status not in allowed_statuses:
        raise ValueError("Invalid webhook delivery status")

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(WebhookDelivery).where(
                WebhookDelivery.delivery_id == delivery_id
            )
        )

        delivery = result.scalar_one_or_none()

        if delivery is None:
            return False

        delivery.status = status

        if status == "completed":
            from datetime import datetime, timezone
            delivery.completed_at = datetime.now(timezone.utc)

        await session.commit()
        return True

