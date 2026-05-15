from fastapi import APIRouter, Query

import db

router = APIRouter()


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.get("/history")
async def history(limit: int = Query(default=60, ge=1, le=500)):
    rows = db.get_history(limit)
    # Convert datetime objects to ISO strings for JSON serialisation
    for row in rows:
        for key in ("window_start", "window_end"):
            val = row.get(key)
            if val and hasattr(val, "isoformat"):
                row[key] = val.isoformat()
    return rows


@router.get("/anomalies")
async def anomalies(limit: int = Query(default=20, ge=1, le=200)):
    rows = db.get_anomalies(limit)
    for row in rows:
        for key in ("window_start", "window_end"):
            val = row.get(key)
            if val and hasattr(val, "isoformat"):
                row[key] = val.isoformat()
    return rows


@router.get("/stats")
async def stats():
    return db.get_totals()
