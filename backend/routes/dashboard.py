
import requests
import re

from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, HTTPException, Query, Path
from sqlalchemy import select, desc, func

from database.database import AsyncSessionLocal
from database.models import (
    ReviewedCommit,
    ReviewFinding,
    FindingStatusHistory,
    FindingVerification,
)
from backend.services.github_pr_service import GitHubPRService
from database.repository import record_finding_status_change

router = APIRouter()



def finding_to_dict(finding):
    return {
        "id": finding.id,
        "repository": finding.repository,
        "pr_number": finding.pr_number,
        "commit_sha": finding.commit_sha,
        "severity": finding.severity,
        "title": finding.title,
        "description": finding.description,
        "suggested_fix": finding.suggested_fix,
        "filename": finding.filename,
        "line_number": finding.line_number,

        # OWASP Top 10:2025 information
        "owasp_category": finding.owasp_category,
        "owasp_description": finding.owasp_description,

        "status": finding.status,
        "resolved_at": (
            finding.resolved_at.isoformat()
            if finding.resolved_at
            else None
        ),
        "created_at": (
            finding.created_at.isoformat()
            if finding.created_at
            else None
        ),
    }



@router.get("/reviews")
async def get_review_history():
    """Return reviewed commits for the dashboard."""

    try:
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(ReviewedCommit).order_by(
                    desc(ReviewedCommit.reviewed_at)
                )
            )

            reviews = result.scalars().all()

            return {
                "total_reviews": len(reviews),
                "reviews": [
                    {
                        "id": review.id,
                        "repository": review.repository,
                        "pr_number": review.pr_number,
                        "commit_sha": review.commit_sha,
                        "reviewed_at": (
                            review.reviewed_at.isoformat()
                            if review.reviewed_at
                            else None
                        ),
                    }
                    for review in reviews
                ],
            }

    except Exception as error:
        print("[DASHBOARD] Failed to fetch review history:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve review history",
        )


@router.get("/findings")
async def get_review_findings(
    severity: str | None = Query(default=None),
    repository: str | None = Query(default=None),
    pr_number: int | None = Query(default=None, gt=0),
    status: str | None = Query(default=None),
):
    """Return AI findings with optional filters."""

    try:
        async with AsyncSessionLocal() as session:
            query = select(ReviewFinding)

            if severity:
                allowed_severities = {
                    "critical",
                    "high",
                    "medium",
                    "low",
                }

                normalized_severity = severity.strip().lower()

                if normalized_severity not in allowed_severities:
                    raise HTTPException(
                        status_code=400,
                        detail="Invalid finding severity",
                    )

                query = query.where(
                    func.lower(ReviewFinding.severity)
                    == normalized_severity
                )

            if repository is not None:
                normalized_repository = repository.strip()

                repository_pattern = r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$"

                if (
                    len(normalized_repository) > 255
                    or not re.fullmatch(
                        repository_pattern,
                        normalized_repository,
                    )
                ):
                    raise HTTPException(
                        status_code=400,
                        detail="Invalid repository format",
                        )

                query = query.where(
                    ReviewFinding.repository == normalized_repository
                )

            if pr_number is not None:
                query = query.where(
                    ReviewFinding.pr_number == pr_number
                )

            if status:
                allowed_statuses = {"open", "resolved", "reopened"}

                if status.lower() not in allowed_statuses:
                    raise HTTPException(
                        status_code=400,
                        detail="Invalid finding status",
                    )

                query = query.where(
                    ReviewFinding.status == status.lower()
                )

            result = await session.execute(
                query.order_by(desc(ReviewFinding.created_at))
            )

            findings = result.scalars().all()

            return {
                "total_findings": len(findings),
                "findings": [
                    finding_to_dict(finding)
                    for finding in findings
                ],
            }

    except HTTPException:
        raise
    except Exception as error:
        print("[DASHBOARD] Failed to fetch findings:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve AI review findings",
        )


@router.patch("/findings/{finding_id}/resolve")
async def resolve_finding(finding_id: int = Path(..., gt=0)):
    """Mark a finding as resolved."""

    try:
        async with AsyncSessionLocal() as session:
            finding = await session.get(ReviewFinding, finding_id)

            if finding is None:
                raise HTTPException(
                    status_code=404,
                    detail="Finding not found",
                )

            if finding.status != "resolved":
                await record_finding_status_change(
                    finding.id, finding.status, "resolved"
                )

            finding.status = "resolved"
            finding.resolved_at = datetime.now(timezone.utc)

            await session.commit()
            await session.refresh(finding)

            return {
                "message": "Finding marked as resolved",
                "finding": finding_to_dict(finding),
            }

    except HTTPException:
        raise
    except Exception as error:
        print("[DASHBOARD] Failed to resolve finding:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Unable to resolve finding",
        )


@router.patch("/findings/{finding_id}/reopen")
async def reopen_finding(finding_id: int = Path(..., gt=0)):
    """Reopen a previously resolved finding."""

    try:
        async with AsyncSessionLocal() as session:
            finding = await session.get(ReviewFinding, finding_id)

            if finding is None:
                raise HTTPException(
                    status_code=404,
                    detail="Finding not found",
                )

            if finding.status != "reopened":
                await record_finding_status_change(
                    finding.id, finding.status, "reopened"
                )

            finding.status = "reopened"
            finding.resolved_at = None

            await session.commit()
            await session.refresh(finding)

            return {
                "message": "Finding reopened",
                "finding": finding_to_dict(finding),
            }

    except HTTPException:
        raise
    except Exception as error:
        print("[DASHBOARD] Failed to reopen finding:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Unable to reopen finding",
        )


@router.get("/findings/{finding_id}/history")
async def get_finding_status_history(finding_id: int = Path(..., gt=0)):
    """Return the status-change timeline for one finding."""

    try:
        async with AsyncSessionLocal() as session:
            finding = await session.get(ReviewFinding, finding_id)

            if finding is None:
                raise HTTPException(
                    status_code=404,
                    detail="Finding not found"
                )

            result = await session.execute(
                select(FindingStatusHistory)
                .where(FindingStatusHistory.finding_id == finding_id)
                .order_by(
                    FindingStatusHistory.changed_at.asc(),
                    FindingStatusHistory.id.asc(),
                )
            )

            events = result.scalars().all()

            return {
                "finding_id": finding_id,
                "history": [
                    {
                        "id": event.id,
                        "old_status": event.old_status,
                        "new_status": event.new_status,
                        "changed_at": (
                            event.changed_at.isoformat()
                            if event.changed_at else None
                        ),
                    }
                    for event in events
                ],
            }

    except HTTPException:
        raise
    except Exception as error:
        print("[DASHBOARD] Failed to fetch finding history:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve finding history",
        )


@router.get("/findings/analytics")
async def get_findings_analytics():
    """Return finding counts grouped by severity and status."""

    try:
        async with AsyncSessionLocal() as session:

            severity_result = await session.execute(
                select(
                    ReviewFinding.severity,
                    func.count(ReviewFinding.id),
                ).group_by(ReviewFinding.severity)
            )

            status_result = await session.execute(
                select(
                    ReviewFinding.status,
                    func.count(ReviewFinding.id),
                ).group_by(ReviewFinding.status)
            )

            severity_counts = {
                severity: count
                for severity, count in severity_result.all()
            }

            status_counts = {
                status: count
                for status, count in status_result.all()
            }

            return {
                "total_findings": sum(severity_counts.values()),
                "by_severity": severity_counts,
                "by_status": status_counts,
            }

    except Exception as error:
        print("[DASHBOARD] Failed to fetch analytics:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve finding analytics",
        )


@router.get("/findings/trends")
async def get_findings_trends(
    days: int = Query(default=30, ge=1, le=365),
):
    """Return daily finding trends and repository/severity breakdowns."""

    try:
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(ReviewFinding).order_by(
                    ReviewFinding.created_at.asc()
                )
            )

            all_findings = result.scalars().all()

        start_date = (
            datetime.now(timezone.utc) - timedelta(days=days - 1)
        ).date()

        date_labels = [
            (start_date + timedelta(days=offset)).isoformat()
            for offset in range(days)
        ]

        daily_totals = {day: 0 for day in date_labels}
        daily_severity = {}
        repository_counts = {}
        status_counts = {}

        for finding in all_findings:
            created_at = finding.created_at

            if created_at is None:
                continue

            day = created_at.date().isoformat()

            if day < date_labels[0] or day > date_labels[-1]:
                continue

            daily_totals[day] += 1

            severity = (finding.severity or "unknown").lower()

            daily_severity.setdefault(
                severity,
                {label: 0 for label in date_labels}
            )

            daily_severity[severity][day] += 1

            repository = finding.repository or "Unknown"

            repository_counts[repository] = (
                repository_counts.get(repository, 0) + 1
            )

            status = (finding.status or "open").lower()

            status_counts[status] = (
                status_counts.get(status, 0) + 1
            )

        return {
            "days": days,
            "labels": date_labels,
            "daily_findings": [
                daily_totals[label] for label in date_labels
            ],
            "severity_trends": {
                severity: [
                    counts[label] for label in date_labels
                ]
                for severity, counts in daily_severity.items()
            },
            "by_repository": dict(
                sorted(
                    repository_counts.items(),
                    key=lambda item: item[1],
                    reverse=True
                )
            ),
            "by_status": status_counts,
            "total_in_period": sum(daily_totals.values()),
        }

    except Exception as error:
        print("[DASHBOARD] Failed to fetch finding trends:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve finding trends",
        )


@router.get("/pull-requests")
async def get_pull_requests():
    """Return recent pull requests from GitHub."""

    try:
        github_service = GitHubPRService()
        token_data = github_service.auth_service.get_installation_token()

        headers = {
            "Authorization": f"Bearer {token_data['token']}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2026-03-10",
        }

        url = (
            "https://api.github.com/repos/"
            "Revelosoft-Team/AI-code-reviewer/pulls"
        )

        response = requests.get(
            url,
            headers=headers,
            params={"state": "all", "per_page": 20},
            timeout=30,
        )

        response.raise_for_status()
        pull_requests = response.json()

        return {
            "total_pull_requests": len(pull_requests),
            "pull_requests": [
                {
                    "number": pr["number"],
                    "title": pr["title"],
                    "author": pr["user"]["login"],
                    "state": pr["state"],
                    "branch": pr["head"]["ref"],
                    "target_branch": pr["base"]["ref"],
                    "html_url": pr["html_url"],
                    "created_at": pr["created_at"],
                    "updated_at": pr["updated_at"],
                }
                for pr in pull_requests
            ],
        }

    except Exception as error:
        print("[DASHBOARD] Failed to fetch pull requests:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve GitHub pull requests",
        )


@router.get("/repositories/health")
async def get_repository_health():
    """Calculate a findings-based health score for each repository."""

    try:
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(ReviewFinding)
            )

            findings = result.scalars().all()

        repositories = {}

        penalties = {
            "critical": 10,
            "high": 6,
            "medium": 3,
            "low": 1,
        }

        for finding in findings:
            repository = finding.repository or "Unknown"

            if repository not in repositories:
                repositories[repository] = {
                    "total_findings": 0,
                    "by_severity": {
                        "critical": 0,
                        "high": 0,
                        "medium": 0,
                        "low": 0,
                    },
                    "by_status": {
                        "open": 0,
                        "resolved": 0,
                        "reopened": 0,
                    },
                    "penalty": 0,
                }

            data = repositories[repository]

            severity = (finding.severity or "medium").lower()
            status = (finding.status or "open").lower()

            data["total_findings"] += 1

            if severity in data["by_severity"]:
                data["by_severity"][severity] += 1

            if status not in data["by_status"]:
                data["by_status"][status] = 0

            data["by_status"][status] += 1

            penalty = penalties.get(severity, 3)

            # Resolved findings receive only 25% penalty.
            if status == "resolved":
                penalty *= 0.25

            data["penalty"] += penalty

        health_results = []

        for repository, data in repositories.items():
            score = max(
                0,
                round(100 - data["penalty"])
            )

            if score >= 90:
                health_label = "Excellent"
            elif score >= 75:
                health_label = "Good"
            elif score >= 50:
                health_label = "Needs Improvement"
            else:
                health_label = "Critical"

            health_results.append({
                "repository": repository,
                "health_score": score,
                "health_label": health_label,
                "total_findings": data["total_findings"],
                "by_severity": data["by_severity"],
                "by_status": data["by_status"],
            })

        health_results.sort(
            key=lambda item: item["health_score"]
        )

        return {
            "total_repositories": len(health_results),
            "repositories": health_results,
        }

    except Exception as error:
        print(
            "[DASHBOARD] Failed to calculate repository health:",
            repr(error)
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to calculate repository health"
        )

@router.get("/owasp/analytics")
async def get_owasp_analytics(
    days: int = Query(default=30, ge=1, le=365),
):
    """Return OWASP Top 10:2025 category, severity, status and trend analytics."""

    try:
        owasp_categories = [
            "A01:2025 - Broken Access Control",
            "A02:2025 - Security Misconfiguration",
            "A03:2025 - Software Supply Chain Failures",
            "A04:2025 - Cryptographic Failures",
            "A05:2025 - Injection",
            "A06:2025 - Insecure Design",
            "A07:2025 - Authentication Failures",
            "A08:2025 - Software or Data Integrity Failures",
            "A09:2025 - Security Logging and Alerting Failures",
            "A10:2025 - Mishandling of Exceptional Conditions",
        ]

        severity_levels = ["critical", "high", "medium", "low"]

        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(ReviewFinding).order_by(
                    ReviewFinding.created_at.asc()
                )
            )
            findings = result.scalars().all()

        category_data = {
            category: {
                "category": category,
                "total": 0,
                "by_severity": {
                    severity: 0 for severity in severity_levels
                },
                "by_status": {
                    "open": 0,
                    "resolved": 0,
                    "reopened": 0,
                },
            }
            for category in owasp_categories
        }

        unclassified_count = 0

        start_date = (
            datetime.now(timezone.utc) - timedelta(days=days - 1)
        ).date()

        date_labels = [
            (start_date + timedelta(days=offset)).isoformat()
            for offset in range(days)
        ]

        daily_counts = {
            category: {day: 0 for day in date_labels}
            for category in owasp_categories
        }

        for finding in findings:
            category = finding.owasp_category

            if not category:
                unclassified_count += 1
                continue

            category = category.strip()

            if category not in category_data:
                unclassified_count += 1
                continue

            data = category_data[category]

            data["total"] += 1

            severity = (finding.severity or "medium").lower()
            status = (finding.status or "open").lower()

            if severity in data["by_severity"]:
                data["by_severity"][severity] += 1

            if status not in data["by_status"]:
                data["by_status"][status] = 0

            data["by_status"][status] += 1

            if finding.created_at:
                day = finding.created_at.date().isoformat()

                if day in daily_counts[category]:
                    daily_counts[category][day] += 1

        categories = sorted(
            category_data.values(),
            key=lambda item: item["total"],
            reverse=True,
        )

        total_classified = sum(
            item["total"] for item in categories
        )

        most_common = (
            categories[0]
            if categories and categories[0]["total"] > 0
            else None
        )

        return {
            "standard": "OWASP Top 10:2025",
            "days": days,
            "total_classified_findings": total_classified,
            "unclassified_findings": unclassified_count,
            "most_common_category": (
                most_common["category"] if most_common else None
            ),
            "categories": categories,
            "trend": {
                "labels": date_labels,
                "categories": {
                    category: [
                        daily_counts[category][day]
                        for day in date_labels
                    ]
                    for category in owasp_categories
                },
            },
        }

    except Exception as error:
        print(
            "[DASHBOARD] Failed to fetch OWASP analytics:",
            repr(error),
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve OWASP analytics",
        )

@router.get("/verification-analytics")
async def get_verification_analytics():
    """Return analytics for all AI finding verification decisions."""

    try:
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(FindingVerification)
            )

            verifications = result.scalars().all()

        allowed_statuses = {
            "verified",
            "rejected",
            "inconclusive",
        }

        status_counts = {
            status: 0 for status in allowed_statuses
        }

        repository_stats = {}

        confidence_total = 0.0

        for record in verifications:
            status = (record.verification_status or "").lower()

            if status not in allowed_statuses:
                continue

            status_counts[status] += 1
            confidence_total += record.verification_confidence

            repository = record.repository or "Unknown"

            if repository not in repository_stats:
                repository_stats[repository] = {
                    "total_verifications": 0,
                    "verified": 0,
                    "rejected": 0,
                    "inconclusive": 0,
                    "confidence_total": 0.0,
                }

            data = repository_stats[repository]

            data["total_verifications"] += 1
            data[status] += 1
            data["confidence_total"] += (
                record.verification_confidence
            )

        total_verifications = sum(status_counts.values())

        if total_verifications:
            percentages = {
                status: round(
                    count / total_verifications * 100,
                    2,
                )
                for status, count in status_counts.items()
            }

            average_confidence = round(
                confidence_total / total_verifications,
                4,
            )
        else:
            percentages = {
                status: 0.0
                for status in allowed_statuses
            }

            average_confidence = 0.0

        repositories = {}

        for repository, data in repository_stats.items():
            repositories[repository] = {
                "total_verifications": data["total_verifications"],
                "verified": data["verified"],
                "rejected": data["rejected"],
                "inconclusive": data["inconclusive"],
                "average_confidence": round(
                    data["confidence_total"]
                    / data["total_verifications"],
                    4,
                ),
            }

        return {
            "total_verifications": total_verifications,
            "by_status": status_counts,
            "verification_percentages": percentages,
            "average_confidence": average_confidence,
            "by_repository": repositories,
        }

    except Exception as error:
        print(
            "[DASHBOARD] Failed to fetch verification analytics:",
            repr(error),
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve verification analytics",
        )

