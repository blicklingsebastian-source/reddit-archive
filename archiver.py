from .database import connect
from .reddit_client import reddit_client, safe_subreddit_name, download_media

def archive_subreddit(raw_name: str, limit: int = 100):
    name = safe_subreddit_name(raw_name)
    reddit = reddit_client()
    sub = reddit.subreddit(name)
    # Sicherheitsprüfung: keine als nicht jugendfrei markierten Communities archivieren.
    if sub.over18:
        raise PermissionError("Dieser Subreddit ist als nicht jugendfrei markiert und wird nicht archiviert.")
    archived = 0
    with connect() as db:
        for post in sub.new(limit=max(1, min(limit, 1000))):
            media_path = None
            try:
                media_path = download_media(post.url, post.id)
            except Exception:
                pass  # Post-Metadaten bleiben auch bei nicht abrufbaren Medien erhalten.
            db.execute("""
                INSERT OR IGNORE INTO posts
                (id, subreddit, title, selftext, author, created_utc, score, permalink, url, media_path, is_video)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                post.id, name, post.title, post.selftext, str(post.author) if post.author else "[deleted]",
                post.created_utc, post.score, "https://reddit.com" + post.permalink,
                post.url, media_path, int(bool(post.is_video))
            ))
            archived += 1
        db.commit()
    return {"subreddit": name, "checked": archived}
