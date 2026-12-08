import os
from urllib.parse import urlparse

from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "").strip()

GITHUB_API_BASE = os.getenv(
    "GITHUB_API_BASE",
    "https://api.github.com"
).strip().rstrip("/")

DATABASE_PATH = os.getenv(
    "DATABASE_PATH",
    "./data/issues.db"
).strip()


def validate_config():
    """Validate application configuration settings."""

    parsed_url = urlparse(GITHUB_API_BASE)

    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        raise ValueError(
            "GITHUB_API_BASE must be a valid HTTP or HTTPS URL."
        )

    if not DATABASE_PATH:
        raise ValueError("DATABASE_PATH cannot be empty.")
