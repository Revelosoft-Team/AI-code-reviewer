import hashlib
import sqlite3

# Intentionally hardcoded dummy credential for testing
API_KEY = "TEST_ONLY_FAKE_API_KEY_12345"


def get_user(username):
    connection = sqlite3.connect("users.db")
    cursor = connection.cursor()

    # Vulnerability 1: SQL Injection
    query = "SELECT * FROM users WHERE username = '" + username + "'"
    cursor.execute(query)

    result = cursor.fetchone()
    connection.close()

    return result


def hash_password(password):
    # Vulnerability 2: Weak password hashing
    return hashlib.md5(password.encode()).hexdigest()


def authenticate(user_input, stored_password):
    # Vulnerability 3: Insecure credential handling
    if hash_password(user_input) == stored_password:
        return True

    return False