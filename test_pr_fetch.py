
from backend.services.github_pr_service import GitHubPRService

service = GitHubPRService()

OWNER = "naveenchintalapudi95-maker"
REPO = "AI-code-reviewer"
PR_NUMBER = 1  # Replace with an existing PR number

try:
    result = service.get_review_context(
        OWNER,
        REPO,
        PR_NUMBER
    )

    print("\nPull Request:", result["title"])
    print("Author:", result["author"])
    print("Changed files:")

    for file in result["files"]:
        print("\nFile:", file["filename"])
        print("Status:", file["status"])
        print("Additions:", file["additions"])
        print("Deletions:", file["deletions"])
        print("Patch:\n", file["patch"][:1000])

except Exception as error:
    print("Error:", error)

X+y=10opseureseYUOOOONHJDDH
