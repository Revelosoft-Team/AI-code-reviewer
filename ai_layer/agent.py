
import json

from ai_layer.review_chain import review_code
from ai_layer.validation import validate_findings


class CodeReviewAgent:
    """Agent responsible for reviewing GitHub Pull Requests."""

    def review_pull_request(self, pr_context):
        """Generate and validate structured code review findings."""

        raw_review = review_code(
            pr_title=pr_context.get("title", ""),
            pr_description=pr_context.get("description", ""),
            changed_files=pr_context.get("files", []),
        )

        if isinstance(raw_review, str):
            review_data = json.loads(raw_review)
        else:
            review_data = raw_review

        if not isinstance(review_data, dict):
            raise ValueError("AI review response must be a JSON object")

        issues = review_data.get("issues", [])

        validated_issues = validate_findings(issues)

        return {
            "status": "completed",
            "summary": review_data.get("summary", ""),
            "issues": validated_issues,
        }
