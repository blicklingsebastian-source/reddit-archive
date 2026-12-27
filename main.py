from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from database import connect, init_db
from archiver import archive_subreddit

BASE_DIR = Path(__file__).resolve().parent
ARCHIVE_DIR = BASE_DIR / "archive"
MEDIA_DIR = ARCHIVE_DIR / "media"
ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Reddit Archive", version="0.2")
init_db()

# Serve only the intended public media directory.
app.mount("/media", StaticFiles(directory=MEDIA_DIR), name="media")


class ArchiveRequest(BaseModel):
    subreddit: str = Field(min_length=2, max_length=24)
    limit: int = Field(default=100, ge=1, le=1000)


@app.get("/")
def home():
    return FileResponse(BASE_DIR / "index.html")


@app.get("/static/style.css")
def stylesheet():
    return FileResponse(BASE_DIR / "style.css", media_type="text/css")


@app.get("/static/app.js")
def javascript():
    return FileResponse(BASE_DIR / "app.js", media_type="application/javascript")


@app.post("/api/archive")
def start_archive(req: ArchiveRequest):
    try:
        return archive_subreddit(req.subreddit, req.limit)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/posts")
def posts(subreddit: str = "", q: str = "", limit: int = 200):
    sql = "SELECT * FROM posts WHERE 1=1"
    args = []
    if subreddit:
        sql += " AND lower(subreddit)=lower(?)"
        args.append(subreddit.removeprefix("r/"))
    if q:
        sql += " AND (title LIKE ? OR selftext LIKE ?)"
        args.extend([f"%{q}%", f"%{q}%"])
    sql += " ORDER BY created_utc DESC LIMIT ?"
    args.append(max(1, min(limit, 500)))

    with connect() as db:
        rows = [dict(row) for row in db.execute(sql, args).fetchall()]

    for row in rows:
        row["media_url"] = (
            f"/media/{Path(row['media_path']).name}"
            if row.get("media_path")
            else None
        )
    return rows
