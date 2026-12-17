
from backend.services.github_auth import GitHubAuthService


def test_github_app_jwt():
    service = GitHubAuthService()

    token = service.generate_jwt()

    assert isinstance(token, str)
    assert len(token) > 100
