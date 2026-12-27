import os
import re
from pathlib import Path
from urllib.parse import urlparse

import praw
import requests
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
ARCHIVE_DIR = BASE_DIR / "archive"
MEDIA_DIR = ARCHIVE_DIR / "media"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

load_dotenv(BASE_DIR / ".env")


def reddit_client():
    required = ["REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET", "REDDIT_USER_AGENT"]
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise RuntimeError(
            "Reddit-API-Zugangsdaten fehlen als Umgebungsvariablen: "
            + ", ".join(missing)
        )

    return praw.Reddit(
        client_id=os.environ["REDDIT_CLIENT_ID"],
        client_secret=os.environ["REDDIT_CLIENT_SECRET"],
        user_agent=os.environ["REDDIT_USER_AGENT"],
        ratelimit_seconds=5,
    )


def safe_subreddit_name(value: str) -> str:
    name = value.strip().removeprefix("r/").strip("/")
    if not re.fullmatch(r"[A-Za-z0-9_]{2,21}", name):
        raise ValueError("Ungültiger Subreddit-Name.")
    return name


def download_media(url: str, post_id: str):
    if not url or not url.startswith("https://"):
        return None

    parsed = urlparse(url)
    if parsed.hostname not in {
        "i.redd.it",
        "preview.redd.it",
        "external-preview.redd.it",
    }:
        return None

    suffix = Path(parsed.path).suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
        return None

    target = MEDIA_DIR / f"{post_id}{suffix}"
    if target.exists():
        return str(target.relative_to(ARCHIVE_DIR))

    response = requests.get(
        url,
        timeout=30,
        stream=True,
        headers={"User-Agent": "RedditArchive/0.2"},
    )
    response.raise_for_status()

    size = 0
    try:
        with target.open("wb") as output:
            for chunk in response.iter_content(1024 * 128):
                if not chunk:
                    continue
                size += len(chunk)
                if size > 100 * 1024 * 1024:
                    raise ValueError("Mediendatei überschreitet das 100-MB-Limit.")
                output.write(chunk)
    except Exception:
        target.unlink(missing_ok=True)
        raise

    return str(target.relative_to(ARCHIVE_DIR))
