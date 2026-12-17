
from backend.services.github_pr_service import GitHubPRService

github_service = GitHubPRService()

OWNER = "naveenchintalapudi95-maker"
REPO = "AI-code-reviewer"
PR_NUMBER = 1

test_comment = """
## 🤖 AI Code Reviewer - Connection Test

Your AI Code Reviewer successfully connected to GitHub!

This is a test comment confirming that the application
can post review summaries to Pull Requests.

**Status:** GitHub comment integration successful.
"""

try:
    print("Posting test comment to GitHub...")

    result = github_service.post_review_comment(
        owner=OWNER,
        repo=REPO,
        pr_number=PR_NUMBER,
        review_text=test_comment,
    )

    print("\nSUCCESS! Comment posted.")
    print("Comment ID:", result["id"])
    print("Comment URL:", result["html_url"])

except Exception as error:
    print("\nFailed to post comment:")
    print(type(error).__name__, error)
