import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ARCHIVE_DIR = BASE_DIR / "archive"
DB_PATH = ARCHIVE_DIR / "archive.sqlite3"


def connect():
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with connect() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS posts (
                id TEXT PRIMARY KEY,
                subreddit TEXT,
                title TEXT,
                selftext TEXT,
                author TEXT,
                created_utc REAL,
                score INTEGER,
                permalink TEXT,
                url TEXT,
                media_path TEXT,
                is_video INTEGER DEFAULT 0
            )
            """
        )
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS comments (
                id TEXT PRIMARY KEY,
                post_id TEXT,
                parent_id TEXT,
                author TEXT,
                body TEXT,
                score INTEGER,
                created_utc REAL
            )
            """
        )
        db.commit()
