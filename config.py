"""Application configuration.

Every secret or deployment-specific value comes from environment variables
(or from a local ``.env`` file in development). Nothing sensitive is hardcoded.
See ``.env.example`` for the full list.
"""
from __future__ import annotations

import logging
import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

# Loads .env if present (development). In production, set real environment variables.
load_dotenv(BASE_DIR / ".env")


def _bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


def load_config() -> dict:
    """Build the configuration dictionary from the current environment."""
    env = os.getenv("APP_ENV", "development").strip().lower()
    production = env == "production"

    secret_key = os.getenv("SECRET_KEY", "").strip()
    if not secret_key:
        if production:
            raise RuntimeError(
                "SECRET_KEY is not set. Define it as an environment variable "
                "before starting the application in production."
            )
        # Development only: a random key (sessions reset on every restart).
        secret_key = secrets.token_hex(32)

    mail_user = os.getenv("MAIL_USERNAME", "").strip()

    if production and not os.getenv("SITE_URL", "").strip():
        logging.getLogger(__name__).warning(
            "SITE_URL is not set: canonical links, the sitemap and social previews will use localhost. "
            "Set SITE_URL to your public address, for example https://yourname.onrender.com"
        )

    return {
        "APP_ENV": env,
        "DEBUG": env == "development",
        "SECRET_KEY": secret_key,
        # Public base URL, used for canonical links, sitemap and Open Graph tags.
        "SITE_URL": os.getenv("SITE_URL", "http://127.0.0.1:5000").rstrip("/"),
        "DEFAULT_LANG": "en",
        "SUPPORTED_LANGS": ("en", "fr"),
        # Paths
        "CONTENT_DIR": BASE_DIR / "content",
        "TRANSLATIONS_DIR": BASE_DIR / "translations",
        "CV_DIR": BASE_DIR / "static" / "cv",
        # Sessions / cookies
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SAMESITE": "Lax",
        "SESSION_COOKIE_SECURE": production,
        # Forms
        "WTF_CSRF_TIME_LIMIT": 4 * 60 * 60,
        "MAX_CONTENT_LENGTH": 64 * 1024,
        "FORM_MIN_SECONDS": int(os.getenv("FORM_MIN_SECONDS", "3")),
        # Static files: long cache in production (URLs are versioned with ?v=)
        "SEND_FILE_MAX_AGE_DEFAULT": 60 * 60 * 24 * 365 if production else 0,
        # Rate limiting
        "RATELIMIT_STORAGE_URI": os.getenv("RATELIMIT_STORAGE_URI", "memory://"),
        "RATELIMIT_ENABLED": _bool("RATELIMIT_ENABLED", True),
        # Outgoing email (contact form). MAIL_PROVIDER is "smtp", "resend" or "brevo".
        # Free hosts often block SMTP, so the HTTP providers are the reliable choice there.
        # Leave everything empty to disable sending safely (the page then shows your email address).
        "MAIL_PROVIDER": os.getenv("MAIL_PROVIDER", "smtp").strip().lower(),
        "MAIL_API_KEY": os.getenv("MAIL_API_KEY", "").strip(),
        "MAIL_SERVER": os.getenv("MAIL_SERVER", "").strip(),
        "MAIL_PORT": int(os.getenv("MAIL_PORT", "587")),
        "MAIL_USE_TLS": _bool("MAIL_USE_TLS", True),
        "MAIL_USE_SSL": _bool("MAIL_USE_SSL", False),
        "MAIL_USERNAME": mail_user,
        "MAIL_PASSWORD": os.getenv("MAIL_PASSWORD", ""),
        "MAIL_SENDER": os.getenv("MAIL_SENDER", "").strip() or mail_user,
        "CONTACT_RECIPIENT": os.getenv("CONTACT_RECIPIENT", "").strip(),
    }
