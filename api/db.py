import time
from typing import Any

import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor

import config

_pool: pool.ThreadedConnectionPool | None = None
_start_time = time.time()


def get_pool() -> pool.ThreadedConnectionPool:
    global _pool
    if _pool is None:
        _pool = pool.ThreadedConnectionPool(
            minconn=2,
            maxconn=10,
            dsn=config.DATABASE_URL,
        )
    return _pool


def _fetch(query: str, params: tuple = ()) -> list[dict[str, Any]]:
    p = get_pool()
    conn = p.getconn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, params)
            return [dict(row) for row in cur.fetchall()]
    finally:
        p.putconn(conn)


def get_history(limit: int = 60) -> list[dict]:
    return _fetch(
        """
        SELECT window_start, window_end, total_events, events_per_second,
               action_counts, is_anomaly, anomaly_zscore, anomaly_action
        FROM window_aggregates
        ORDER BY window_start DESC
        LIMIT %s
        """,
        (limit,),
    )


def get_anomalies(limit: int = 20) -> list[dict]:
    return _fetch(
        """
        SELECT window_start, window_end, total_events, events_per_second,
               action_counts, is_anomaly, anomaly_zscore, anomaly_action
        FROM window_aggregates
        WHERE is_anomaly = TRUE
        ORDER BY window_start DESC
        LIMIT %s
        """,
        (limit,),
    )


def get_totals() -> dict[str, Any]:
    rows = _fetch(
        """
        SELECT
          COUNT(*) AS total_windows,
          COALESCE(SUM(total_events), 0) AS total_events,
          COALESCE(SUM(CASE WHEN is_anomaly THEN 1 ELSE 0 END), 0) AS total_anomalies
        FROM window_aggregates
        """
    )
    row = rows[0] if rows else {}
    return {
        "total_events_all_time": int(row.get("total_events", 0)),
        "total_anomalies": int(row.get("total_anomalies", 0)),
        "uptime_seconds": int(time.time() - _start_time),
    }
