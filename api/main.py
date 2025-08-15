# api/main.py
import os, time, traceback
from typing import Optional
from fastapi import FastAPI, Query, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, text

app = FastAPI(title="NewsPsy API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # se quiser, restrinja ao http://localhost:3010
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def eng():
    url = f"postgresql+psycopg2://{os.getenv('PGUSER')}:{os.getenv('PGPASSWORD')}@{os.getenv('PGHOST')}:{os.getenv('PGPORT')}/{os.getenv('PGDATABASE')}"
    return create_engine(url, pool_pre_ping=True)

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/topics")
def topics():
    return [
        {"id":"psicologia","label":"Psicologia"},
        {"id":"psicoterapia","label":"Psicoterapia"},
        {"id":"neurociencia","label":"Neurociência"},
    ]

@app.get("/sources")
def sources(topic: Optional[str] = None):
    q = "SELECT id, name, url, topic, lang FROM source"
    params = {}
    if topic:
        q += " WHERE topic = :t"
        params["t"] = topic
    with eng().begin() as conn:
        rows = conn.execute(text(q), params).mappings().all()
    return {"sources": rows}

@app.get("/articles")
def articles(
    topic: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100)
):
    where, params = [], {}
    if topic:
        where.append("topic = :topic"); params["topic"] = topic
    if q:
        where.append("(title ILIKE :q OR summary ILIKE :q)"); params["q"] = f"%{q}%"
    sql = "SELECT id, title, summary, url, published_at, topic, lang, author, image_url FROM article"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY COALESCE(published_at, created_at) DESC LIMIT :limit"
    params["limit"] = limit
    with eng().begin() as conn:
        rows = conn.execute(text(sql), params).mappings().all()
    return {"articles": rows}

# ---------- Refresh em background + status ----------
LAST_STATUS = {
    "running": False,
    "last_start": None,
    "last_end": None,
    "inserted": 0,
    "error": None,
    "trace": None,
}

def run_refresh_job():
    global LAST_STATUS
    import etl.fetch as etl_fetch
    try:
        LAST_STATUS.update({"running": True, "last_start": time.time(), "error": None, "trace": None, "inserted": 0})
        before = count_articles()
        etl_fetch.fetch_and_store()
        after = count_articles()
        LAST_STATUS.update({"inserted": max(0, after - before)})
    except Exception as e:
        LAST_STATUS.update({"error": str(e), "trace": traceback.format_exc()})
    finally:
        LAST_STATUS.update({"running": False, "last_end": time.time()})

def count_articles() -> int:
    with eng().begin() as conn:
        return conn.execute(text("SELECT COUNT(*) FROM article")).scalar()

@app.post("/refresh")
def refresh(background_tasks: BackgroundTasks):
    # dispara em background e responde imediatamente
    if not LAST_STATUS["running"]:
        background_tasks.add_task(run_refresh_job)
        return {"status": "started"}
    return {"status": "already_running"}

@app.get("/refresh/status")
def refresh_status():
    return LAST_STATUS
