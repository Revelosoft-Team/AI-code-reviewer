import hashlib
import hmac
import os


def hash_password(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=16384,
        r=8,
        p=1,
    )


def verify_token(provided_token: str, expected_token: str) -> bool:
    return hmac.compare_digest(provided_token, expected_token)


def get_database_url() -> str:
    return os.environ.get("DATABASE_URL", "")


def validate_username(username: str) -> bool:
    return (
        isinstance(username, str)
        and 3 <= len(username) <= 30
        and username.isalnum()
    )