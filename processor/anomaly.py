import math
from collections import deque
from typing import Optional

import config

_HISTORY_SIZE = 20
_MIN_HISTORY = 5

_rate_history: deque = deque(maxlen=_HISTORY_SIZE)
_action_histories: dict[str, deque] = {}


def _zscore(value: float, history: deque) -> Optional[float]:
    if len(history) < _MIN_HISTORY:
        return None
    mean = sum(history) / len(history)
    variance = sum((x - mean) ** 2 for x in history) / len(history)
    std = math.sqrt(variance)
    if std == 0:
        return 0.0
    return (value - mean) / std


def score(window: dict) -> dict:
    """
    Receives an aggregated window dict and returns anomaly metadata.
    Mutates nothing — returns a new dict with is_anomaly, zscore, anomaly_action.
    """
    eps = window["events_per_second"]
    action_counts: dict = window.get("action_counts", {})

    # Score overall rate
    overall_z = _zscore(eps, _rate_history)
    is_anomaly = False
    anomaly_action: Optional[str] = None

    if overall_z is not None and overall_z > config.ANOMALY_ZSCORE_THRESHOLD:
        is_anomaly = True

    # Score per-action rates
    best_action_z: Optional[float] = None
    for action, count in action_counts.items():
        if action not in _action_histories:
            _action_histories[action] = deque(maxlen=_HISTORY_SIZE)
        az = _zscore(float(count), _action_histories[action])
        if az is not None and az > config.ANOMALY_ZSCORE_THRESHOLD:
            is_anomaly = True
            if best_action_z is None or az > best_action_z:
                best_action_z = az
                anomaly_action = action

    # Update histories AFTER scoring so current window doesn't inflate its own z-score
    _rate_history.append(eps)
    for action, count in action_counts.items():
        _action_histories[action].append(float(count))

    return {
        "is_anomaly": is_anomaly,
        "zscore": round(overall_z, 4) if overall_z is not None else 0.0,
        "anomaly_action": anomaly_action,
    }
