
import requests

from backend.services.github_auth import GitHubAuthService


class GitHubPRService:

    def __init__(self):
        self.auth_service = GitHubAuthService()
        self.api_url = "https://api.github.com"

    def _get_headers(self):
        result = self.auth_service.get_installation_token()

        return {
            "Authorization": f"Bearer {result['token']}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2026-03-10"
        }

    def get_pull_request(self, owner, repo, pr_number):
        """Fetch pull request details."""

        url = (
            f"{self.api_url}/repos/{owner}/{repo}/pulls/{pr_number}"
        )

        response = requests.get(
            url,
            headers=self._get_headers(),
            timeout=30
        )

        response.raise_for_status()
        return response.json()

    def get_changed_files(self, owner, repo, pr_number):
        """Fetch files changed in a pull request."""

        url = (
            f"{self.api_url}/repos/{owner}/{repo}/pulls/"
            f"{pr_number}/files"
        )

        response = requests.get(
            url,
            headers=self._get_headers(),
            params={"per_page": 100},
            timeout=30
        )

        response.raise_for_status()
        return response.json()

    def get_review_context(self, owner, repo, pr_number):
        """Collect PR information and code changes."""

        pr = self.get_pull_request(owner, repo, pr_number)
        files = self.get_changed_files(owner, repo, pr_number)

        return {
            "title": pr["title"],
            "description": pr.get("body") or "",
            "author": pr["user"]["login"],
            "pr_number": pr["number"],
            "base_branch": pr["base"]["ref"],
            "head_branch": pr["head"]["ref"],
            "head_sha": pr["head"]["sha"],
            "files": [
                {
                    "filename": file["filename"],
                    "status": file["status"],
                    "additions": file["additions"],
                    "deletions": file["deletions"],
                    "patch": file.get("patch", "")
                }
                for file in files
            ]
        }

    def post_review_comment(
        self, owner, repo, pr_number, review_text
    ):
        """Post one complete AI review as a PR comment."""

        url = (
            f"{self.api_url}/repos/{owner}/{repo}/issues/"
            f"{pr_number}/comments"
        )

        response = requests.post(
            url,
            headers=self._get_headers(),
            json={"body": review_text},
            timeout=30
        )

        response.raise_for_status()
        return response.json()

    def post_inline_review(
        self, owner, repo, pr_number, commit_id, comments, summary
    ):
        """Post multiple inline comments in one PR review."""

        url = (
            f"{self.api_url}/repos/{owner}/{repo}/pulls/"
            f"{pr_number}/reviews"
        )

        response = requests.post(
            url,
            headers=self._get_headers(),
            json={
                "commit_id": commit_id,
                "body": summary,
                "event": "COMMENT",
                "comments": comments,
            },
            timeout=30
        )

        response.raise_for_status()
        return response.json()
