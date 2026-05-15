import json

import redis

import config

_client: redis.Redis | None = None

LATEST_KEY = "streamwatch:latest"
HISTORY_KEY = "streamwatch:history"
HISTORY_MAX = 60
LATEST_TTL = 10


def get_client() -> redis.Redis:
    global _client
    if _client is None:
        _client = redis.from_url(config.REDIS_URL, decode_responses=True)
    return _client


def write_window(window: dict) -> None:
    r = get_client()
    payload = json.dumps(window)
    pipe = r.pipeline()
    pipe.set(LATEST_KEY, payload, ex=LATEST_TTL)
    pipe.lpush(HISTORY_KEY, payload)
    pipe.ltrim(HISTORY_KEY, 0, HISTORY_MAX - 1)
    pipe.execute()
