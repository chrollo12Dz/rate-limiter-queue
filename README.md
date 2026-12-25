# Rate Limiter and Job Queue (a solution for the challenge)

FastAPI app with a Redis token bucket rate limiter and Celery background jobs

## Run

```bash
docker compose up -d
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

In a second terminal:

```bash
source .venv/bin/activate
celery -A app.tasks worker --loglevel=info
```

## Test

Queue a job:

```bash
curl -i -X POST localhost:8000/emails -H "Content-Type: application/json" -d '{"to":"test@example.com"}'
```

Test retries (delays of 1s, 2s, 4s):

```bash
curl -X POST localhost:8000/emails -H "Content-Type: application/json" -d '{"to":"test@example.com","fail":true}'
```

Test the rate limit:

```bash
for i in $(seq 1 8); do curl -i -s localhost:8000/jobs/test | grep -iE "^HTTP|ratelimit|retry"; done
```
