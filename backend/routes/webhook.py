
import hashlib
import hmac
import json
import logging

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Header,
    HTTPException,
    Request,
)

from config.settings import settings
from backend.services.review_service import ReviewService

router = APIRouter()
logger = logging.getLogger(__name__)

SUPPORTED_ACTIONS = {
    "opened",
    "synchronize",
    "reopened",
}


def verify_github_signature(
    payload: bytes,
    signature: str | None
) -> bool:

    secret = settings.github_webhook_secret

    if not secret or not signature:
        return False

    expected_signature = (
        "sha256="
        + hmac.new(
            secret.encode("utf-8"),
            payload,
            hashlib.sha256
        ).hexdigest()
    )

    return hmac.compare_digest(
        expected_signature,
        signature
    )




async def run_ai_review(owner, repo, pr_number):
    """Run Claude review and publish inline comments."""

    print(f"\n[AI REVIEW] Started for {owner}/{repo} PR #{pr_number}")

    try:
        service = ReviewService()

        print("[AI REVIEW] Fetching PR and changed files...")
        print("[AI REVIEW] Sending changes to Claude...")

        result = await service.review_pull_request(
            owner=owner,
            repo=repo,
            pr_number=pr_number,
        )

        if result.get("status") == "skipped":
            print("[AI REVIEW] Skipped:", result.get("message"))
            return

        print("\n[AI REVIEW] Review completed successfully!")
        print("[AI REVIEW] Summary:", result.get("summary", ""))
        print(
            "[AI REVIEW] Inline comments:",
            result["inline_comments_count"]
        )
        print("[AI REVIEW] Comment URL:", result["comment_url"])

    except Exception as error:
        print("\n[AI REVIEW] FAILED:", repr(error))
        logger.exception("Background AI review failed")




@router.post("/webhook", status_code=202)
async def github_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_github_event: str = Header(default=""),
    x_github_delivery: str = Header(default=""),
    x_hub_signature_256: str = Header(default="")
):

    payload = await request.body()

    # 1. Verify GitHub signature
    if not verify_github_signature(
        payload,
        x_hub_signature_256
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid GitHub webhook signature"
        )

    # 2. Parse JSON
    try:
        data = json.loads(payload)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON payload"
        )

    # 3. Handle ping
    if x_github_event == "ping":
        return {
            "status": "success",
            "message": "GitHub webhook connection verified"
        }

    # 4. Ignore other events
    if x_github_event != "pull_request":
        return {
            "status": "ignored",
            "event": x_github_event
        }

    # 5. Check Pull Request action
    action = data.get("action")

    if action not in SUPPORTED_ACTIONS:
        return {
            "status": "ignored",
            "action": action
        }

    # 6. Extract PR information
    pull_request = data.get("pull_request", {})
    repository = data.get("repository", {})

    pr_number = pull_request.get("number")
    repo_name = repository.get("full_name")
    author = pull_request.get("user", {}).get("login")

    if not pr_number or not repo_name:
        raise HTTPException(
            status_code=400,
            detail="Missing repository or PR information"
        )

    owner, repo = repo_name.split("/", 1)

    logger.info(
        "Received PR event: delivery=%s repo=%s pr=%s action=%s author=%s",
        x_github_delivery,
        repo_name,
        pr_number,
        action,
        author
    )

    # 7. Schedule AI review in the background
    background_tasks.add_task(
        run_ai_review,
        owner,
        repo,
        pr_number,
    )

    return {
        "status": "accepted",
        "message": "AI code review scheduled",
        "repository": repo_name,
        "pull_request_number": pr_number,
        "action": action,
    }
