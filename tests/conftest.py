import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("SECRET_KEY", "test-secret-key")

from app import create_app  # noqa: E402


@pytest.fixture()
def app():
    return create_app({
        "TESTING": True,
        "RATELIMIT_ENABLED": False,
        "SITE_URL": "https://example.test",
        "FORM_MIN_SECONDS": 0,
        "MAIL_SERVER": "smtp.example.test",
        "MAIL_USERNAME": "user",
        "MAIL_PASSWORD": "pw",
        "MAIL_SENDER": "user@example.test",
    })


@pytest.fixture()
def client(app):
    return app.test_client()
