"""Write complete window snapshots with a per-key atomic retry guard."""
import os
import time
from datetime import datetime, timezone
from typing import Any

# Check the generation and batch ID, replace the hash fields, and renew its TTL
# in one atomic operation per key. This guard lasts as long as the key exists.
WRITE = """
local gen = redis.call('HGET',KEYS[1],'generation')
if gen and gen ~= ARGV[1] then return redis.error_reply('checkpoint generation conflict') end
local prev = redis.call('HGET',KEYS[1],'batch_id')
if prev and tonumber(prev) >= tonumber(ARGV[2]) then return 0 end
redis.call('HSET',KEYS[1],'generation',ARGV[1],'batch_id',ARGV[2],unpack(ARGV,4))
redis.call('EXPIRE',KEYS[1],ARGV[3])
return 1
"""


def snapshot(namespace: str, row: dict) -> tuple[str, dict[str, str]]:
    """Spark workers and driver run in UTC. Empty strings represent null metrics."""
    fields = {k: (v.replace(tzinfo=timezone.utc).isoformat() if isinstance(v, datetime)
                  else '' if v is None else str(v)) for k, v in row.items()}
    suffix = ':'.join(fields[k] for k in ('location_id', 'sensor_id', 'parameter_name', 'series_kind',
                                         'unit', 'window_start'))
    return f'aq:v1:{namespace}:window:{suffix}', fields


def publish(frame: Any, batch_id: int, namespace: str, generation: str) -> None:
    """Stream bounded result rows to Redis. Fail the Spark batch on exhausted retries."""
    import redis
    ttl = int(os.getenv('REDIS_TTL_SECONDS', '172800'))
    if ttl <= 0:
        raise ValueError('Redis TTL must be positive')
    with redis.Redis(host=os.getenv('REDIS_HOST', 'redis'), socket_timeout=3,
                     socket_connect_timeout=3) as client:
        write = client.register_script(WRITE)
        for row in frame.toLocalIterator():
            key, fields = snapshot(namespace, row.asDict())
            args = [generation, batch_id, ttl, *(value for pair in fields.items() for value in pair)]
            for attempt in range(3):
                try:
                    write(keys=[key], args=args)
                    break
                except (redis.ConnectionError, redis.TimeoutError):
                    if attempt == 2:
                        raise
                    time.sleep(2 ** attempt)
