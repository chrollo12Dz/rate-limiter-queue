import math

from fastapi import Request
from fastapi.responses import JSONResponse
from redis.asyncio import Redis

from app.config import CAPACITY, REDIS_URL, REFILL_RATE

redis = Redis.from_url(REDIS_URL)

TOKEN_BUCKET = """
local capacity = tonumber(ARGV[1])
local rate = tonumber(ARGV[2])
local time = redis.call('TIME')
local now = tonumber(time[1]) + tonumber(time[2]) / 1000000

local data = redis.call('HMGET', KEYS[1], 'tokens', 'last')
local tokens = tonumber(data[1]) or capacity
local last = tonumber(data[2]) or now

tokens = math.min(capacity, tokens + math.max(0, now - last) * rate)

local allowed = 0
if tokens >= 1 then
    tokens = tokens - 1
    allowed = 1
end

redis.call('HSET', KEYS[1], 'tokens', tokens, 'last', now)
redis.call('EXPIRE', KEYS[1], math.ceil(capacity / rate))

return {allowed, tostring(tokens)}
"""

token_bucket = redis.register_script(TOKEN_BUCKET)


async def rate_limit(request: Request, call_next):
    key = f"ratelimit:{request.client.host}"
    allowed, tokens = await token_bucket(keys=[key], args=[CAPACITY, REFILL_RATE])
    tokens = float(tokens)

    if not allowed:
        retry_after = math.ceil((1 - tokens) / REFILL_RATE)
        return JSONResponse(
            status_code=429,
            content={"detail": "Too Many Requests"},
            headers={
                "Retry-After": str(retry_after),
                "X-RateLimit-Remaining": "0",
            },
        )

    response = await call_next(request)
    response.headers["X-RateLimit-Remaining"] = str(int(tokens))
    return response
