from collections import Counter
from datetime import datetime, timezone
from typing import Any

import anomaly
import config


def aggregate(events: list[dict], window_start: datetime, window_end: datetime) -> dict[str, Any]:
    """
    Aggregates a list of raw event dicts into a single window summary,
    scores it for anomalies, and returns the full window dict.
    """
    total = len(events)
    duration = (window_end - window_start).total_seconds() or config.WINDOW_SECONDS
    eps = total / duration

    action_counts = dict(Counter(e.get("action", "unknown") for e in events))

    window = {
        "window_start": window_start.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
        "window_end": window_end.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
        "total_events": total,
        "events_per_second": round(eps, 4),
        "action_counts": action_counts,
    }

    anomaly_result = anomaly.score(window)
    window.update(anomaly_result)
    return window
