
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    Text,
    Float,
    Boolean,
    UniqueConstraint,
)
from sqlalchemy.sql import func
from database.database import Base


class ReviewedCommit(Base):
    __tablename__ = "reviewed_commits"

    id = Column(Integer, primary_key=True, index=True)
    repository = Column(String, nullable=False)
    pr_number = Column(Integer, nullable=False)
    commit_sha = Column(String, nullable=False)

    reviewed_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    __table_args__ = (
        UniqueConstraint(
            "repository",
            "pr_number",
            "commit_sha",
            name="unique_reviewed_commit",
        ),
    )


class ReviewFinding(Base):
    __tablename__ = "review_findings"

    id = Column(Integer, primary_key=True, index=True)
    repository = Column(String, nullable=False, index=True)
    pr_number = Column(Integer, nullable=False, index=True)
    commit_sha = Column(String, nullable=False)

    severity = Column(String, nullable=False, default="medium")
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    suggested_fix = Column(Text, nullable=True)

    filename = Column(String, nullable=True)
    line_number = Column(Integer, nullable=True)

    # OWASP Top 10:2025 classification
    owasp_category = Column(String, nullable=True)
    owasp_description = Column(Text, nullable=True)

    status = Column(
        String,
        nullable=False,
        default="open",
        server_default="open",
    )

    resolved_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )


class FindingVerification(Base):
    """Store all AI finding verification decisions."""

    __tablename__ = "finding_verifications"

    id = Column(Integer, primary_key=True, index=True)

    repository = Column(String, nullable=False, index=True)
    pr_number = Column(Integer, nullable=False, index=True)
    commit_sha = Column(String, nullable=False, index=True)

    finding_title = Column(String, nullable=False)
    severity = Column(String, nullable=True)
    filename = Column(String, nullable=True)
    line_number = Column(Integer, nullable=True)

    verification_status = Column(
        String,
        nullable=False,
        index=True,
    )

    verification_confidence = Column(
        Float,
        nullable=False,
    )

    verification_reason = Column(Text, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


class FindingStatusHistory(Base):
    __tablename__ = "finding_status_history"

    id = Column(Integer, primary_key=True, index=True)
    finding_id = Column(Integer, nullable=False, index=True)
    old_status = Column(String, nullable=True)
    new_status = Column(String, nullable=False)

    changed_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


class WebhookDelivery(Base):
    """Track GitHub webhook deliveries and prevent replay."""

    __tablename__ = "webhook_deliveries"

    id = Column(Integer, primary_key=True, index=True)

    delivery_id = Column(
        String,
        nullable=False,
        unique=True,
        index=True,
    )

    event_type = Column(String, nullable=False)

    repository = Column(String, nullable=True)

    status = Column(
        String,
        nullable=False,
        default="received",
        server_default="received",
    )

    received_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    completed_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )


