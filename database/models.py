
from sqlalchemy import Column, Integer, String, DateTime, UniqueConstraint
from sqlalchemy.sql import func
from database.database import Base


class ReviewedCommit(Base):
    __tablename__ = "reviewed_commits"

    id = Column(Integer, primary_key=True, index=True)
    repository = Column(String, nullable=False)
    pr_number = Column(Integer, nullable=False)
    commit_sha = Column(String, nullable=False)
    reviewed_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint(
            "repository",
            "pr_number",
            "commit_sha",
            name="unique_reviewed_commit",
        ),
    )
