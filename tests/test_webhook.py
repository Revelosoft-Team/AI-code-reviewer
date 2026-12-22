
import hashlib
import hmac

from backend.routes.webhook import verify_github_signature


def create_signature(payload: bytes, secret: str) -> str:
    digest = hmac.new(
        secret.encode("utf-8"),
        payload,
        hashlib.sha256,
    ).hexdigest()

    return f"sha256={digest}"


def test_valid_github_signature(monkeypatch):
    secret = "test-webhook-secret"
    payload = b'{"action":"opened"}'

    monkeypatch.setattr(
        "backend.routes.webhook.settings.github_webhook_secret",
        secret,
    )

    signature = create_signature(payload, secret)

    assert verify_github_signature(payload, signature) is True


def test_invalid_github_signature(monkeypatch):
    monkeypatch.setattr(
        "backend.routes.webhook.settings.github_webhook_secret",
        "test-webhook-secret",
    )

    payload = b'{"action":"opened"}'

    assert verify_github_signature(
        payload,
        "sha256=invalidsignature",
    ) is False


def test_missing_github_signature(monkeypatch):
    monkeypatch.setattr(
        "backend.routes.webhook.settings.github_webhook_secret",
        "test-webhook-secret",
    )

    assert verify_github_signature(
        b'{"action":"opened"}',
        None,
    ) is False


def test_missing_webhook_secret(monkeypatch):
    monkeypatch.setattr(
        "backend.routes.webhook.settings.github_webhook_secret",
        "",
    )

    assert verify_github_signature(
        b'{"action":"opened"}',
        "sha256=some-signature",
    ) is False


def test_modified_payload_is_rejected(monkeypatch):
    secret = "test-webhook-secret"
    original_payload = b'{"action":"opened"}'
    modified_payload = b'{"action":"closed"}'

    monkeypatch.setattr(
        "backend.routes.webhook.settings.github_webhook_secret",
        secret,
    )

    signature = create_signature(original_payload, secret)

    assert verify_github_signature(
        modified_payload,
        signature,
    ) is False



from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def test_webhook_rejects_missing_signature(monkeypatch):
    monkeypatch.setattr(
        "backend.routes.webhook.settings.github_webhook_secret",
        "test-webhook-secret",
    )

    response = client.post(
        "/api/webhook",
        json={"action": "opened"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == (
        "Invalid GitHub webhook signature"
    )


def test_webhook_rejects_invalid_signature(monkeypatch):
    monkeypatch.setattr(
        "backend.routes.webhook.settings.github_webhook_secret",
        "test-webhook-secret",
    )

    response = client.post(
        "/api/webhook",
        headers={
            "X-Hub-Signature-256": "sha256=invalid"
        },
        json={"action": "opened"},
    )

    assert response.status_code == 401



import json
import uuid


def test_webhook_accepts_new_delivery(monkeypatch):
    secret = "test-webhook-secret"
    delivery_id = f"test-{uuid.uuid4()}"

    monkeypatch.setattr(
        "backend.routes.webhook.settings.github_webhook_secret",
        secret,
    )

    payload = {
        "action": "opened",
        "pull_request": {
            "number": 999,
            "user": {"login": "test-user"},
        },
        "repository": {
            "full_name": "test-owner/test-repo",
        },
    }

    body = json.dumps(payload).encode("utf-8")
    signature = create_signature(body, secret)

    response = client.post(
        "/api/webhook",
        content=body,
        headers={
            "Content-Type": "application/json",
            "X-GitHub-Event": "pull_request",
            "X-GitHub-Delivery": delivery_id,
            "X-Hub-Signature-256": signature,
        },
    )

    assert response.status_code == 202
    assert response.json()["status"] == "accepted"


def test_webhook_rejects_duplicate_delivery(monkeypatch):
    secret = "test-webhook-secret"
    delivery_id = f"test-{uuid.uuid4()}"

    monkeypatch.setattr(
        "backend.routes.webhook.settings.github_webhook_secret",
        secret,
    )

    payload = {
        "action": "opened",
        "pull_request": {
            "number": 999,
            "user": {"login": "test-user"},
        },
        "repository": {
            "full_name": "test-owner/test-repo",
        },
    }

    body = json.dumps(payload).encode("utf-8")
    signature = create_signature(body, secret)

    headers = {
        "Content-Type": "application/json",
        "X-GitHub-Event": "pull_request",
        "X-GitHub-Delivery": delivery_id,
        "X-Hub-Signature-256": signature,
    }

    first_response = client.post(
        "/api/webhook",
        content=body,
        headers=headers,
    )

    second_response = client.post(
        "/api/webhook",
        content=body,
        headers=headers,
    )

    assert first_response.status_code == 202
    assert first_response.json()["status"] == "accepted"

    assert second_response.status_code == 202
    assert second_response.json()["status"] == "duplicate"


def test_webhook_rejects_oversized_payload(monkeypatch):
    secret = "test-webhook-secret"

    monkeypatch.setattr(
        "backend.routes.webhook.settings.github_webhook_secret",
        secret,
    )

    from backend.routes import webhook

    monkeypatch.setattr(
        webhook,
        "MAX_WEBHOOK_PAYLOAD_SIZE",
        100,
    )

    payload = b"A" * 101
    signature = create_signature(payload, secret)

    response = client.post(
        "/api/webhook",
        content=payload,
        headers={
            "Content-Type": "application/json",
            "X-GitHub-Event": "pull_request",
            "X-GitHub-Delivery": "oversized-test",
            "X-Hub-Signature-256": signature,
        },
    )

    assert response.status_code == 413


def test_webhook_rejects_oversized_payload_without_content_length(
    monkeypatch,
):
    secret = "test-webhook-secret"

    monkeypatch.setattr(
        "backend.routes.webhook.settings.github_webhook_secret",
        secret,
    )

    from backend.routes import webhook

    monkeypatch.setattr(
        webhook,
        "MAX_WEBHOOK_PAYLOAD_SIZE",
        100,
    )

    payload = b"A" * 101
    signature = create_signature(payload, secret)

    response = client.post(
        "/api/webhook",
        content=payload,
        headers={
            "Content-Type": "application/json",
            "Transfer-Encoding": "chunked",
            "X-GitHub-Event": "pull_request",
            "X-GitHub-Delivery": "oversized-stream-test",
            "X-Hub-Signature-256": signature,
        },
    )

    assert response.status_code == 413


def test_webhook_rejects_non_object_json_payload(monkeypatch):
    secret = "test-webhook-secret"
    monkeypatch.setattr(
        "backend.routes.webhook.settings.github_webhook_secret",
        secret,
    )

    body = b'["not", "an", "object"]'
    signature = create_signature(body, secret)

    response = client.post(
        "/api/webhook",
        content=body,
        headers={
            "Content-Type": "application/json",
            "X-GitHub-Event": "pull_request",
            "X-GitHub-Delivery": "invalid-json-shape",
            "X-Hub-Signature-256": signature,
        },
    )

    assert response.status_code == 400


def test_webhook_rejects_invalid_pull_request_structure(monkeypatch):
    secret = "test-webhook-secret"
    monkeypatch.setattr(
        "backend.routes.webhook.settings.github_webhook_secret",
        secret,
    )

    payload = {
        "action": "opened",
        "pull_request": [],
        "repository": {"full_name": "test-owner/test-repo"},
    }
    body = json.dumps(payload).encode("utf-8")

    response = client.post(
        "/api/webhook",
        content=body,
        headers={
            "Content-Type": "application/json",
            "X-GitHub-Event": "pull_request",
            "X-GitHub-Delivery": "invalid-pr-structure",
            "X-Hub-Signature-256": create_signature(body, secret),
        },
    )

    assert response.status_code == 400


def test_webhook_rejects_malformed_repository_name(monkeypatch):
    secret = "test-webhook-secret"
    monkeypatch.setattr(
        "backend.routes.webhook.settings.github_webhook_secret",
        secret,
    )

    payload = {
        "action": "opened",
        "pull_request": {
            "number": 999,
            "user": {"login": "test-user"},
        },
        "repository": {"full_name": "invalid-repository"},
    }
    body = json.dumps(payload).encode("utf-8")

    response = client.post(
        "/api/webhook",
        content=body,
        headers={
            "Content-Type": "application/json",
            "X-GitHub-Event": "pull_request",
            "X-GitHub-Delivery": "invalid-repository-name",
            "X-Hub-Signature-256": create_signature(body, secret),
        },
    )

    assert response.status_code == 400

def test_webhook_rejects_oversized_delivery_id(monkeypatch):
    secret = "test-webhook-secret"

    monkeypatch.setattr(
        "backend.routes.webhook.settings.github_webhook_secret",
        secret,
    )

    payload = {
        "action": "opened",
        "pull_request": {
            "number": 999,
            "user": {"login": "test-user"},
        },
        "repository": {
            "full_name": "test-owner/test-repo",
        },
    }

    body = json.dumps(payload).encode("utf-8")

    response = client.post(
        "/api/webhook",
        content=body,
        headers={
            "Content-Type": "application/json",
            "X-GitHub-Event": "pull_request",
            "X-GitHub-Delivery": "A" * 101,
            "X-Hub-Signature-256": create_signature(body, secret),
        },
    )

    assert response.status_code == 400



