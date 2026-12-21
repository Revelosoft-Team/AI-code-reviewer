
from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_findings_rejects_invalid_severity():
    response = client.get(
        "/api/dashboard/findings",
        params={"severity": "invalid"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid finding severity"

def test_findings_rejects_zero_pr_number():
    response = client.get(
        "/api/dashboard/findings",
        params={"pr_number": 0},
    )

    assert response.status_code == 422

def test_finding_endpoints_reject_zero_finding_id():
    endpoints = [
        ("/api/dashboard/findings/0/resolve", "patch"),
        ("/api/dashboard/findings/0/reopen", "patch"),
        ("/api/dashboard/findings/0/history", "get"),
    ]

    for url, method in endpoints:
        response = getattr(client, method)(url)
        assert response.status_code == 422

def test_findings_rejects_invalid_repository_format():
    response = client.get(
        "/api/dashboard/findings",
        params={"repository": "invalid-repository"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid repository format"


def test_findings_accepts_valid_repository_format():
    response = client.get(
        "/api/dashboard/findings",
        params={"repository": "owner/repository"},
    )

    assert response.status_code == 200
