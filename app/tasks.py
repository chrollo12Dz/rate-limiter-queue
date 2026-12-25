import time

from celery import Celery
from celery.utils.log import get_task_logger

from app.config import REDIS_URL

celery = Celery("tasks", broker=REDIS_URL, backend=REDIS_URL)
logger = get_task_logger(__name__)


@celery.task(bind=True, max_retries=3)
def send_email(self, to, fail=False):
    try:
        time.sleep(5)
        if fail:
            raise ConnectionError("email server unavailable")
        logger.info("email sent to %s", to)
        return f"sent to {to}"
    except ConnectionError as error:
        delay = 2 ** self.request.retries
        logger.warning("attempt %d failed", self.request.retries + 1)
        raise self.retry(exc=error, countdown=delay)
