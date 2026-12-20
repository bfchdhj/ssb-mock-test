import os
import tempfile

# Isolated database + settings for the test run (must be set before importing the app).
_tmp = tempfile.mkdtemp()
os.environ["SSB_DATA_DIR"] = _tmp
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"
os.environ["ADMIN_TOKEN"] = "test-token"
os.environ["OLLAMA_URL"] = "http://127.0.0.1:9"  # unreachable -> rule-based fallback

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

ADMIN = {"X-Admin-Token": "test-token"}


@pytest.fixture()
def client():
    return TestClient(app)
