import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parents[1] / "archive" / "archive.sqlite3"

def connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as db:
        db.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id TEXT PRIMARY KEY, subreddit TEXT, title TEXT, selftext TEXT,
            author TEXT, created_utc REAL, score INTEGER, permalink TEXT,
            url TEXT, media_path TEXT, is_video INTEGER DEFAULT 0
        )""")
        db.execute("""
        CREATE TABLE IF NOT EXISTS comments (
            id TEXT PRIMARY KEY, post_id TEXT, parent_id TEXT,
            author TEXT, body TEXT, score INTEGER, created_utc REAL
        )""")
        db.commit()
