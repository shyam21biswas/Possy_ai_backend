from celery import Celery

from app.config import settings

celery_app = Celery(
    "pose_recreation",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_default_queue="gpu",
    task_routes={"app.workers.tasks.*": {"queue": "gpu"}},
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    broker_connection_retry_on_startup=True,
)
