import os

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
CAPACITY = int(os.getenv("RATE_LIMIT_CAPACITY", "5"))
REFILL_RATE = float(os.getenv("RATE_LIMIT_REFILL_RATE", "0.1"))
