from fastapi import FastAPI
from pydantic import BaseModel

from app.limiter import rate_limit
from app.tasks import celery, send_email

app = FastAPI()
app.middleware("http")(rate_limit)


class Email(BaseModel):
    to: str
    fail: bool = False


@app.post("/emails", status_code=202)
def create_email(email: Email):
    job = send_email.delay(email.to, email.fail)
    return {"job_id": job.id}


@app.get("/jobs/{job_id}")
def get_job(job_id: str):
    job = celery.AsyncResult(job_id)
    return {"job_id": job_id, "status": job.status}
