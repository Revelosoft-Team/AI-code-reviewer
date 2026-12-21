import hashlib
import hmac
import os
import sqlite3


def get_user(username: str):
    connection = sqlite3.connect("users.db")

    try:
        cursor = connection.cursor()

        # Fixed: Parameterized query prevents SQL injection
        query = "SELECT * FROM users WHERE username = ?"
        cursor.execute(query, (username,))

        return cursor.fetchone()
    finally:
        connection.close()


def hash_password(password: str, salt: bytes) -> bytes:
    # Fixed: Use scrypt instead of MD5
    return hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=16384,
        r=8,
        p=1,
    )


def authenticate(
    user_input: str,
    stored_password: bytes,
    salt: bytes,
) -> bool:
    calculated_hash = hash_password(user_input, salt)

    # Fixed: Constant-time comparison
    return hmac.compare_digest(calculated_hash, stored_password)


def get_api_key() -> str:
    # Fixed: Read secrets from environment variables
    return os.environ.get("API_KEY", "")