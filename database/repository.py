
from sqlalchemy import select
from database.database import AsyncSessionLocal
from database.models import ReviewedCommit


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
