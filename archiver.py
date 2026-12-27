from database import connect
from reddit_client import download_media, reddit_client, safe_subreddit_name


def archive_subreddit(raw_name: str, limit: int = 100):
    name = safe_subreddit_name(raw_name)
    reddit = reddit_client()
    subreddit = reddit.subreddit(name)

    # Block communities marked as not safe for work.
    if subreddit.over18:
        raise PermissionError(
            "Dieser Subreddit ist als nicht jugendfrei markiert und wird nicht archiviert."
        )

    checked = 0
    with connect() as db:
        for post in subreddit.new(limit=max(1, min(limit, 1000))):
            media_path = None
            try:
                media_path = download_media(post.url, post.id)
            except Exception:
                # Keep post metadata even if its media cannot be downloaded.
                pass

            db.execute(
                """
                INSERT OR IGNORE INTO posts
                (id, subreddit, title, selftext, author, created_utc, score,
                 permalink, url, media_path, is_video)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    post.id,
                    name,
                    post.title,
                    post.selftext,
                    str(post.author) if post.author else "[deleted]",
                    post.created_utc,
                    post.score,
                    "https://reddit.com" + post.permalink,
                    post.url,
                    media_path,
                    int(bool(post.is_video)),
                ),
            )
            checked += 1
        db.commit()

    return {"subreddit": name, "checked": checked}
