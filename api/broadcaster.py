import asyncio
from datetime import datetime, timezone

import cache as redis_cache
import db
import websocket_manager
import config

_last_window_start: str | None = None


async def broadcast_loop() -> None:
    global _last_window_start
    print("[Broadcaster] Starting broadcast loop")
    while True:
        try:
            latest = await redis_cache.get_latest()
            if latest and latest.get("window_start") != _last_window_start:
                _last_window_start = latest.get("window_start")
                totals = db.get_totals()
                message = {
                    "type": "stats_update",
                    "timestamp": datetime.now(timezone.utc).strftime(
                        "%Y-%m-%dT%H:%M:%S.%f"
                    )[:-3] + "Z",
                    "window": {
                        "start": latest.get("window_start"),
                        "end": latest.get("window_end"),
                        "total_events": latest.get("total_events", 0),
                        "events_per_second": latest.get("events_per_second", 0.0),
                        "action_counts": latest.get("action_counts", {}),
                        "is_anomaly": latest.get("is_anomaly", False),
                        "anomaly_zscore": latest.get("zscore", 0.0),
                        "anomaly_action": latest.get("anomaly_action"),
                    },
                    "totals": totals,
                }
                await websocket_manager.broadcast(message)
        except Exception as exc:
            print(f"[Broadcaster] Error: {exc}")

        await asyncio.sleep(config.BROADCAST_INTERVAL_SECONDS)
