import json
import time

import psycopg2
from psycopg2 import pool

import config

_pool: pool.ThreadedConnectionPool | None = None


def get_pool() -> pool.ThreadedConnectionPool:
    global _pool
    if _pool is None:
        retries = 10
        delay = 2.0
        for attempt in range(1, retries + 1):
            try:
                _pool = pool.ThreadedConnectionPool(
                    minconn=2,
                    maxconn=10,
                    dsn=config.DATABASE_URL,
                )
                print("[DB] Connection pool created")
                break
            except psycopg2.OperationalError as exc:
                print(f"[DB] Postgres not ready (attempt {attempt}/{retries}): {exc}")
                if attempt == retries:
                    raise
                time.sleep(delay)
    return _pool


def save_events(events: list[dict]) -> None:
    if not events:
        return
    p = get_pool()
    conn = p.getconn()
    try:
        with conn.cursor() as cur:
            rows = [
                (
                    e.get("user_id"),
                    e.get("action"),
                    e.get("page"),
                    e.get("session_id", ""),
                    e.get("timestamp"),
                )
                for e in events
            ]
            cur.executemany(
                """
                INSERT INTO events (user_id, action, page, session_id, timestamp)
                VALUES (%s, %s, %s, %s, %s)
                """,
                rows,
            )
        conn.commit()
    except Exception as exc:
        conn.rollback()
        print(f"[DB] Error saving events: {exc}")
    finally:
        p.putconn(conn)


def save_window(window: dict) -> None:
    p = get_pool()
    conn = p.getconn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO window_aggregates
                  (window_start, window_end, total_events, events_per_second,
                   action_counts, is_anomaly, anomaly_zscore, anomaly_action)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    window["window_start"],
                    window["window_end"],
                    window["total_events"],
                    window["events_per_second"],
                    json.dumps(window["action_counts"]),
                    window["is_anomaly"],
                    window.get("zscore"),
                    window.get("anomaly_action"),
                ),
            )
        conn.commit()
    except Exception as exc:
        conn.rollback()
        print(f"[DB] Error saving window: {exc}")
    finally:
        p.putconn(conn)
