
import asyncio

from backend.services.review_service import ReviewService

OWNER = "naveenchintalapudi95-maker"
REPO = "AI-code-reviewer"
PR_NUMBER = 1


async def main():
    service = ReviewService()

    try:
        print("\nFetching GitHub PR and reviewing with Claude...")

        result = await service.review_pull_request(
            owner=OWNER,
            repo=REPO,
            pr_number=PR_NUMBER,
        )

        print("\n========== AI CODE REVIEW ==========")
        print("Status:", result.get("status"))
        print("Summary:", result.get("summary", result.get("message", "")))
        print("Issues:")

        for issue in result.get("issues", []):
            print(issue)

        print("Inline comments:", result.get("inline_comments_count", 0))
        print("Comment URL:", result.get("comment_url", ""))
        print("\n====================================")

    except Exception as error:
        print("\nReview failed:")
        print(type(error).__name__, error)


if __name__ == "__main__":
    asyncio.run(main())
