from ai_layer.validation import validate_findings
from sqlalchemy import select
from database.database import AsyncSessionLocal
from database.models import (
    ReviewedCommit,
    ReviewFinding,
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
    # Validate findings before database persistence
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
