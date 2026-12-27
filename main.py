from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .database import init_db, connect
from .archiver import archive_subreddit

BASE = Path(__file__).resolve().parents[1]
app = FastAPI(title="Reddit Archive", version="0.1")
init_db()
app.mount("/media", StaticFiles(directory=BASE / "archive" / "media"), name="media")
app.mount("/static", StaticFiles(directory=BASE / "frontend"), name="static")

class ArchiveRequest(BaseModel):
    subreddit: str = Field(min_length=2, max_length=24)
    limit: int = Field(default=100, ge=1, le=1000)

@app.get("/")
def home():
    return FileResponse(BASE / "frontend" / "index.html")

@app.post("/api/archive")
def start_archive(req: ArchiveRequest):
    try:
        return archive_subreddit(req.subreddit, req.limit)
    except PermissionError as e:
        raise HTTPException(403, str(e))
    except Exception as e:
        raise HTTPException(400, str(e))

@app.get("/api/posts")
def posts(subreddit: str = "", q: str = "", limit: int = 200):
    sql = "SELECT * FROM posts WHERE 1=1"
    args = []
    if subreddit:
        sql += " AND lower(subreddit)=lower(?)"; args.append(subreddit.removeprefix("r/"))
    if q:
        sql += " AND (title LIKE ? OR selftext LIKE ?)"; args.extend([f"%{q}%", f"%{q}%"])
    sql += " ORDER BY created_utc DESC LIMIT ?"; args.append(max(1, min(limit, 500)))
    with connect() as db:
        rows = [dict(r) for r in db.execute(sql, args).fetchall()]
    for row in rows:
        row["media_url"] = f"/media/{Path(row['media_path']).name}" if row.get("media_path") else None
    return rows
