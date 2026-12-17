
import json

from ai_layer.review_chain import review_code


class CodeReviewAgent:
    """Agent responsible for reviewing GitHub Pull Requests."""

    def review_pull_request(self, pr_context):
        """Generate structured code review findings."""

        raw_review = review_code(
            pr_title=pr_context.get("title", ""),
            pr_description=pr_context.get("description", ""),
            changed_files=pr_context.get("files", []),
        )

        if isinstance(raw_review, str):
            review_data = json.loads(raw_review)
        else:
            review_data = raw_review

        return {
            "status": "completed",
            "summary": review_data.get("summary", ""),
            "issues": review_data.get("issues", []),
        }
