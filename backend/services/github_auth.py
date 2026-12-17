
import os
import time
from pathlib import Path

import jwt
import requests
from dotenv import load_dotenv

load_dotenv()

GITHUB_API_URL = "https://api.github.com"
GITHUB_API_VERSION = "2026-03-10"


class GitHubAuthError(Exception):
    """Raised when GitHub App authentication fails."""


class GitHubAuthService:

    def __init__(self):
        self.app_id = os.getenv("GITHUB_APP_ID")
        self.installation_id = os.getenv("GITHUB_INSTALLATION_ID")
        self.private_key_path = os.getenv("GITHUB_PRIVATE_KEY_PATH")

        if not all([self.app_id, self.installation_id, self.private_key_path]):
            raise GitHubAuthError("Missing GitHub App configuration in .env")

        key_path = Path(self.private_key_path)

        if not key_path.is_absolute():
            key_path = Path.cwd() / key_path

        if not key_path.exists():
            raise GitHubAuthError(f"GitHub private key not found: {key_path}")

        self.private_key = key_path.read_text(encoding="utf-8")

    def generate_jwt(self):
        now = int(time.time())

        payload = {
            "iat": now - 60,
            "exp": now + 540,
            "iss": self.app_id
        }

        try:
            return jwt.encode(
                payload,
                self.private_key,
                algorithm="RS256"
            )
        except Exception as exc:
            raise GitHubAuthError("Failed to generate GitHub App JWT") from exc

    def get_installation_token(self):
        app_jwt = self.generate_jwt()

        url = (
            f"{GITHUB_API_URL}/app/installations/"
            f"{self.installation_id}/access_tokens"
        )

        headers = {
            "Authorization": f"Bearer {app_jwt}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": GITHUB_API_VERSION
        }

        try:
            response = requests.post(url, headers=headers, timeout=20)

            if response.status_code != 201:
                raise GitHubAuthError(
                    f"GitHub token generation failed: "
                    f"HTTP {response.status_code}: {response.text[:500]}"
                )

            data = response.json()

            return {
                "token": data["token"],
                "expires_at": data["expires_at"],
                "permissions": data.get("permissions", {})
            }

        except requests.RequestException as exc:
            raise GitHubAuthError("Could not connect to GitHub API") from exc
if __name__ == "__main__":
    service = GitHubAuthService()
    result = service.get_installation_token()

    print("GitHub authentication successful!")
    print("Token expires at:", result["expires_at"])
    print("Granted permissions:", result["permissions"])
    print("Access token generated successfully.")
