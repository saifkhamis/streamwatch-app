import json
from typing import Any, Optional

import redis.asyncio as aioredis

import config

_client: aioredis.Redis | None = None

LATEST_KEY = "streamwatch:latest"
HISTORY_KEY = "streamwatch:history"


async def get_client() -> aioredis.Redis:
    global _client
    if _client is None:
        _client = aioredis.from_url(config.REDIS_URL, decode_responses=True)
    return _client


async def get_latest() -> Optional[dict]:
    r = await get_client()
    raw = await r.get(LATEST_KEY)
    if raw is None:
        return None
    return json.loads(raw)


async def get_history(count: int = 60) -> list[dict[str, Any]]:
    r = await get_client()
    items = await r.lrange(HISTORY_KEY, 0, count - 1)
    result = []
    for item in items:
        try:
            result.append(json.loads(item))
        except json.JSONDecodeError:
            pass
    return result
