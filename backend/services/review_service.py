
from config.settings import settings

from backend.services.github_pr_service import GitHubPRService
from backend.services.inline_review_service import InlineReviewService
from backend.services.email_service import EmailService

from ai_layer.review_graph import run_multi_agent_review

from database.repository import (
    has_commit_been_reviewed,
    save_reviewed_commit,
    save_review_findings,
    save_finding_verifications,
)


class ReviewService:

    def __init__(self):
        self.github_service = GitHubPRService()
        self.inline_service = InlineReviewService()
        self.email_service = EmailService()

    async def review_pull_request(self, owner, repo, pr_number):
        """Review a PR, save verification results, publish findings, and notify."""

        # 1. Fetch PR details and changed files.
        pr_context = self.github_service.get_review_context(
            owner=owner,
            repo=repo,
            pr_number=pr_number,
        )

        if (
            not isinstance(pr_context, dict)
            or not isinstance(pr_context.get("head_sha"), str)
            or not pr_context["head_sha"].strip()
            or not isinstance(pr_context.get("title"), str)
            or not pr_context["title"].strip()
            or not isinstance(pr_context.get("files"), list)
            or not all(
                isinstance(file, dict)
                and isinstance(file.get("filename"), str)
                and file["filename"].strip()
                for file in pr_context["files"]
            )
        ):
            raise ValueError("Invalid GitHub PR context")

        commit_id = pr_context["head_sha"]
        repository = f"{owner}/{repo}"

        # 2. Check for duplicate reviews.
        if await has_commit_been_reviewed(
            repository,
            pr_number,
            commit_id,
        ):
            print(
                f"[AI REVIEW] Commit {commit_id} already reviewed. Skipping."
            )

            return {
                "status": "skipped",
                "message": "This commit has already been reviewed.",
            }

        # 3. Run the multi-agent review and verification workflow.
        ai_result = run_multi_agent_review(pr_context)

        if not isinstance(ai_result, dict):
            raise ValueError("Invalid AI review response")

        verified_issues = ai_result.get(
            "verified_issues",
            ai_result.get("issues", []),
        )
        rejected_issues = ai_result.get("rejected_issues", [])
        inconclusive_issues = ai_result.get("inconclusive_issues", [])

        # First: Validate collections
        if not all(
            isinstance(collection, list)
            for collection in (
                verified_issues,
                rejected_issues,
                inconclusive_issues,
            )
        ):
            raise ValueError("Invalid AI issue collections")

        # Second: Validate individual entries
        if not all(
            isinstance(issue, dict)
            for collection in (
                verified_issues,
                rejected_issues,
                inconclusive_issues,
            )
            for issue in collection
        ):
            raise ValueError("Invalid AI finding entries")

        issues = verified_issues

        verification_results = (
            verified_issues
            + rejected_issues
            + inconclusive_issues
        )

        # 4. Save all verification decisions.
        await save_finding_verifications(
            repository=repository,
            pr_number=pr_number,
            commit_sha=commit_id,
            verification_results=verification_results,
        )

        print(
            "[AI REVIEW] Saved "
            f"{len(verification_results)} verification decisions."
        )

        # 5. Save verified actionable findings.
        await save_review_findings(
            repository=repository,
            pr_number=pr_number,
            commit_sha=commit_id,
            issues=issues,
        )

        print(
            f"[AI REVIEW] Saved {len(issues)} verified findings."
        )

        # 6. Prepare inline comments using verified findings only.
        inline_comments = self.inline_service.build_inline_comments(
            issues=issues,
            changed_files=pr_context["files"],
        )

        # 7. Build the review summary.
        review_summary = ai_result.get(
            "summary",
            "Review completed.",
        )

        verification_summary = ai_result.get(
            "verification_summary",
            "Verification summary unavailable.",
        )

        summary = (
            "## AI Code Review\n\n"
            f"**Pull Request:** {pr_context['title']}\n\n"
            f"**Summary:** {review_summary}\n\n"
            f"**Verification:** {verification_summary}\n\n"
            f"**Verified issues:** {len(issues)}\n"
            f"**Inline comments prepared:** {len(inline_comments)}\n\n"
            "*Automated review generated by Claude AI.*"
        )

        # 8. Publish verified findings to GitHub.
        if inline_comments:
            result = self.github_service.post_inline_review(
                owner=owner,
                repo=repo,
                pr_number=pr_number,
                commit_id=commit_id,
                comments=inline_comments,
                summary=summary,
            )
        else:
            result = self.github_service.post_review_comment(
                owner=owner,
                repo=repo,
                pr_number=pr_number,
                review_text=(
                    summary
                    + "\n\nNo actionable inline findings were found."
                ),
            )

        comment_url = result.get("html_url", "")

        # 9. Save reviewed commit.
        await save_reviewed_commit(
            repository,
            pr_number,
            commit_id,
        )

        # 10. Send email notification.
        try:
            recipients = [
                email.strip()
                for email in settings.smtp_to_email.split(",")
                if email.strip()
            ]

            self.email_service.send_review_email(
                recipient_email=recipients,
                pr_title=pr_context["title"],
                repository=repository,
                pr_number=pr_number,
                review_summary=review_summary,
                comment_url=comment_url,
            )

        except Exception as error:
            print("[EMAIL] Notification failed:", repr(error))

        return {
            "status": "completed",
            "summary": review_summary,
            "verification_summary": verification_summary,
            "issues": issues,
            "verified_count": len(
                ai_result.get("verified_issues", issues)
            ),
            "rejected_count": len(
                ai_result.get("rejected_issues", [])
            ),
            "inconclusive_count": len(
                ai_result.get("inconclusive_issues", [])
            ),
            "inline_comments_count": len(inline_comments),
            "comment_url": comment_url,
        }
