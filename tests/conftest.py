
import pytest
from fastapi.testclient import TestClient

from backend.main import app


@pytest.fixture(scope="session", autouse=True)
def initialize_test_database():
    """Initialize database tables once before the test session."""
    with TestClient(app):
        yield