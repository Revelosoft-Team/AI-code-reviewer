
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
from database.repository import (
    register_webhook_delivery,
    update_webhook_delivery_status,
)

router = APIRouter()
logger = logging.getLogger(__name__)

SUPPORTED_ACTIONS = {
    "opened",
    "synchronize",
    "reopened",
}
MAX_WEBHOOK_PAYLOAD_SIZE = 1 * 1024 * 1024  # 1 MB


def verify_github_signature(
    payload: bytes,
    signature: str | None,
) -> bool:
    secret = settings.github_webhook_secret

    if not secret or not signature:
        return False

    expected_signature = (
        "sha256="
        + hmac.new(
            secret.encode("utf-8"),
            payload,
            hashlib.sha256,
        ).hexdigest()
    )

    return hmac.compare_digest(
        expected_signature,
        signature,
    )


async def run_ai_review(owner, repo, pr_number, delivery_id):
    """Run AI review and update webhook delivery status."""

    repository = f"{owner}/{repo}"

    print(
        f"\n[AI REVIEW] Started for "
        f"{repository} PR #{pr_number}"
    )

    try:
        await update_webhook_delivery_status(
            delivery_id,
            "processing",
        )

        service = ReviewService()

        result = await service.review_pull_request(
            owner=owner,
            repo=repo,
            pr_number=pr_number,
        )

        if result.get("status") == "skipped":
            print(
                "[AI REVIEW] Skipped:",
                result.get("message"),
            )

        else:
            print("\n[AI REVIEW] Review completed successfully!")
            print("[AI REVIEW] Summary:", result.get("summary", ""))
            print(
                "[AI REVIEW] Inline comments:",
                result.get("inline_comments_count", 0),
            )
            print(
                "[AI REVIEW] Comment URL:",
                result.get("comment_url", ""),
            )

        await update_webhook_delivery_status(
            delivery_id,
            "completed",
        )

    except Exception:
        await update_webhook_delivery_status(
            delivery_id,
            "failed",
        )

        logger.exception(
            "Background AI review failed for delivery %s",
            delivery_id,
        )


@router.post("/webhook", status_code=202)
async def github_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_github_event: str = Header(default=""),
    x_github_delivery: str = Header(default=""),
    x_hub_signature_256: str = Header(default=""),
):
        # Reject oversized requests using Content-Length when available.
    content_length = request.headers.get("content-length")

    if content_length:
        try:
            if int(content_length) > MAX_WEBHOOK_PAYLOAD_SIZE:
                raise HTTPException(
                    status_code=413,
                    detail="Webhook payload too large",
                )
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Invalid Content-Length header",
            )

    # Enforce the limit while reading the actual request body.
    payload_buffer = bytearray()

    async for chunk in request.stream():
        if len(payload_buffer) + len(chunk) > MAX_WEBHOOK_PAYLOAD_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Webhook payload too large",
            )

        payload_buffer.extend(chunk)

    payload = bytes(payload_buffer)

    # 1. Verify GitHub signature.
    if not verify_github_signature(
        payload,
        x_hub_signature_256,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid GitHub webhook signature",
        )

    # 2. Validate delivery ID.
    if not x_github_delivery.strip() or len(x_github_delivery.strip()) > 100:
        raise HTTPException(
            status_code=400,
            detail="Missing or invalid GitHub delivery ID",
        )

        # 3. Parse and validate JSON structure.
    try:
        data = json.loads(payload)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON payload",
        )

    if not isinstance(data, dict):
        raise HTTPException(
            status_code=400,
            detail="Webhook payload must be a JSON object",
        )

    # 4. Handle ping.
    if x_github_event == "ping":
        return {
            "status": "success",
            "message": "GitHub webhook connection verified",
        }

    # 5. Ignore unsupported events.
    if x_github_event != "pull_request":
        return {
            "status": "ignored",
            "event": x_github_event,
        }

    # 6. Validate PR action.
    action = data.get("action")

    if action not in SUPPORTED_ACTIONS:
        return {
            "status": "ignored",
            "action": action,
        }

        # 7. Extract and validate repository and PR information.
    pull_request = data.get("pull_request")
    repository_data = data.get("repository")

    if not isinstance(pull_request, dict):
        raise HTTPException(
            status_code=400,
            detail="Invalid pull request structure",
        )

    if not isinstance(repository_data, dict):
        raise HTTPException(
            status_code=400,
            detail="Invalid repository structure",
        )

    user_data = pull_request.get("user")

    if not isinstance(user_data, dict):
        raise HTTPException(
            status_code=400,
            detail="Invalid pull request user structure",
        )

    pr_number = pull_request.get("number")
    repo_name = repository_data.get("full_name")
    author = user_data.get("login")

    if (
        not isinstance(pr_number, int)
        or isinstance(pr_number, bool)
        or pr_number <= 0
        or not isinstance(repo_name, str)
        or repo_name.count("/") != 1
    ):
        raise HTTPException(
            status_code=400,
            detail="Missing or invalid repository or PR information",
        )

    owner, repo = repo_name.split("/", 1)

    if not owner or not repo:
        raise HTTPException(
            status_code=400,
            detail="Invalid repository name",
        )

    # 8. Atomically register the delivery.
    is_new_delivery = await register_webhook_delivery(
        delivery_id=x_github_delivery,
        event_type=x_github_event,
        repository=repo_name,
    )

    if not is_new_delivery:
        logger.warning(
            "Duplicate GitHub webhook delivery ignored: %s",
            x_github_delivery,
        )

        return {
            "status": "duplicate",
            "message": "Webhook delivery already received",
            "delivery_id": x_github_delivery,
        }

    logger.info(
        "Received PR event: delivery=%s repo=%s pr=%s "
        "action=%s author=%s",
        x_github_delivery,
        repo_name,
        pr_number,
        action,
        author,
    )

    # 9. Schedule AI review.
    background_tasks.add_task(
        run_ai_review,
        owner,
        repo,
        pr_number,
        x_github_delivery,
    )

    return {
        "status": "accepted",
        "message": "AI code review scheduled",
        "repository": repo_name,
        "pull_request_number": pr_number,
        "action": action,
        "delivery_id": x_github_delivery,
    }
